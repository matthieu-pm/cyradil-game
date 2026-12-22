#include "Cyradil.h"
#include "Habitats.h"
#include "Monster.h"
#include "WideWorld.h"
#include "Voxel.h"
#include "Components/InputComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
/** How far from the field the foes are already standing there when the band arrives. */
constexpr double Scouted = 9000;
/** Seconds the band stays on a field it has won. */
constexpr float Cheering = 7;
constexpr float AidSeconds = 2.5f;

const FQuarry Hunts[] = {
    {TEXT("TollCamp"),"Toll Camp",Members::Fort,4},
    {TEXT("QuarryYard"),"Quarry Yard",Members::GuildPost,4},
    {TEXT("WhiteDen"),"White Muzzle's Den",Members::WorldBoss,5},
    {TEXT("SwallowPit"),"Swallow Pit",Members::Fort,6},
    {TEXT("StandingStones"),"Standing Stones",Members::GuildPost,7},
    {TEXT("BuriedOven"),"The Buried Oven",Members::WorldBoss,9},
    {TEXT("Briarwell"),"Briarwell",Members::Defence,3}
};

FString Words(const std::string& Text) { return UTF8_TO_TCHAR(Text.c_str()); }

/** A flat ring on the ground with a sign for each order, one mesh section per order. */
UProceduralMeshComponent* MakeRing(USceneComponent* Root, FLinearColor Tint)
{
    auto* Mesh = NewObject<UProceduralMeshComponent>(Root->GetOwner());
    Mesh->SetupAttachment(Root);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCastShadow(false);
    Mesh->SetAbsolute(true,true,true);
    Mesh->RegisterComponent();
    for (int32 Order=0; Order<Squad::OrderCount; ++Order)
    {
        TArray<FVector> Points, Normals;
        TArray<int32> Faces;
        TArray<FLinearColor> Paint;
        auto Quad = [&](FVector2D A, FVector2D B, FVector2D C, FVector2D D) {
            const int32 V = Points.Num();
            for (const auto& P : {A,B,C,D})
            {
                Points.Emplace(P.X,P.Y,0);
                Normals.Add(FVector::UpVector);
                Paint.Add(Tint*.22f);
            }
            Faces.Append({V,V+1,V+2,V,V+2,V+3,V,V+2,V+1,V,V+3,V+2});
        };
        auto Bar = [&](FVector2D From, FVector2D To, double Half) {
            const FVector2D Side = (To-From).GetSafeNormal().GetRotated(90)*Half;
            Quad(From-Side,To-Side,To+Side,From+Side);
        };
        constexpr int32 Steps = 24;
        const double Outer = 105, Inner = Order==Squad::Follow ? 97 : 90;
        for (int32 I=0; I<Steps; ++I)
        {
            // Short gaps keep it reading as a marker rather than a puddle.
            if (I%3==2) continue;
            const FVector2D A(FMath::Cos(2*PI*I/Steps),FMath::Sin(2*PI*I/Steps)), B(FMath::Cos(2*PI*(I+1)/Steps),FMath::Sin(2*PI*(I+1)/Steps));
            Quad(A*Inner,B*Inner,B*Outer,A*Outer);
        }
        if (Order==Squad::Attack)
        {
            Bar({-46,-46},{46,46},9);
            Bar({-46,46},{46,-46},9);
        }
        else if (Order==Squad::Hold)
            for (double S : {-1.,1.}) { Bar({-38,S*38},{38,S*38},8); Bar({S*38,-38},{S*38,38},8); }
        else if (Order==Squad::FallBack)
            for (double X : {-4.,30.}) { Bar({X,-44},{X-34,0},8); Bar({X-34,0},{X,44},8); }
        Mesh->CreateMeshSection_LinearColor(Order,Points,Faces,Normals,{},{},{},{},Paint,{},false,false);
        Mesh->SetMaterial(Order,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow")));
    }
    return Mesh;
}
}

TConstArrayView<FQuarry> ACyradilController::Quarries() { return Hunts; }

bool ACyradilController::FieldOf(int32 Place, FVector& Where) const
{
    if (!Wide || Place<0 || Place>=Realms::Places) return false;
    const auto& P = Wide->Land.Places[Place];
    // Holdings are fair game when nobody rules them or their ruler is at war with the guild.
    const int32 Owner = RealmOwner(Place);
    if (Realms::Sites[Place].Held && (Owner==Realms::You || (Owner>=0 && !AtWarWith(Owner)))) return false;
    Where = FWideWorld::Spot(P.X,P.Y,P.Z);
    return true;
}

void ACyradilController::BindMemberKeys()
{
    InputComponent->BindKey(EKeys::G,IE_Pressed,this,&ACyradilController::OpenGuildPanel);
    InputComponent->BindKey(EKeys::Tab,IE_Pressed,this,&ACyradilController::NextSquad);
    const FKey Keys[] = {EKeys::F1,EKeys::F2,EKeys::F3,EKeys::F4};
    for (int32 What=0; What<Squad::OrderCount; ++What)
        InputComponent->KeyBindings.Emplace_GetRef(FInputChord(Keys[What]),IE_Pressed).KeyDelegate.GetDelegateForManualSet()
            .BindLambda([this,What] { Order(What); });
}

Members::FFighter* ACyradilController::Fighter(int32 Id)
{
    if (Raiding())
    {
        for (auto& F : Raid.Band)
            if (F.Id==Id && !F.Dead) return &F;
        return nullptr;
    }
    if (!Look->Party.Contains(Id)) return nullptr;
    if (auto* Known = Beside.Find(Id)) return Known;
    return &Beside.Add(Id,Crew().Ready(Members::Slot(Id)));
}

std::vector<Members::FFoe> ACyradilController::HostFor(const FRaidPlan& Plan, int32 Fighters) const
{
    const int32 N = FMath::Max(1,Fighters), Lead = Plan.Level+2;
    if (Plan.Place<0 || Plan.Place>=Realms::Places) return Members::Host(Plan.Aim,Plan.Level,N);
    if (Plan.Aim!=Members::WorldBoss)
    {
        const int32 Owner = RealmOwner(Plan.Place), Arms = Owner>=0 && Owner<Realms::Kingdoms ? Owner : Realms::Sites[Plan.Place].Realm;
        return {{Beast::Soldier(Arms,2),Lead,1+N/9},{Beast::Soldier(Arms,0),Plan.Level,1+N/3},{Beast::Soldier(Arms,1),Plan.Level,1+N/4}};
    }
    const auto* Home = Beast::HomeOf(Plan.Place);
    if (!Home) return Members::Host(Plan.Aim,Plan.Level,N);
    return {{Home->Elite,Lead,1},{Beast::Dweller(*Home,0),Plan.Level,1+N/6},{Beast::Dweller(*Home,1),Plan.Level,N/4}};
}

constexpr int32 SiegeWares[] = {Loot::Ladder,Loot::FirePots,Loot::RamHead};

int32 ACyradilController::SiegeKinds() const
{
    int32 Kinds = 0;
    for (int32 Ware : SiegeWares) Kinds += Look->Count(Loot::Ware,Ware)>0;
    return Kinds;
}

bool ACyradilController::AwayFromWork(int32 Id) const
{
    const auto& P = Look->Company.State.People[Members::Slot(Id)];
    return Look->Party.Contains(Id) || P.Errand || P.InRaid || P.Wound>0;
}

void ACyradilController::StartRaid(const FRaidPlan& Plan, FVector Where)
{
    if (!Hero || Hero->bCreating || Town || Raiding() || Besieged() || Dying>0) return;
    SyncMembers();
    FRaidPlan Ready = Plan;
    if (Ready.Picks.empty()) Crew().Fill(Ready);
    if (Ready.Where.empty()) Ready.Where = Ready.Place>=0 && Ready.Place<int32(Atlas.size()) ? Atlas[Ready.Place].Name : "Briarwell";
    if (Ready.Foes.empty() && Ready.Place>=0) Ready.Foes = HostFor(Ready,int32(Ready.Picks.size()));
    Ready.Siege = Ready.Siege && Ready.Walled() ? SiegeKinds() : 0;
    if (Speaker!=INDEX_NONE) LeaveConversation();
    if (!Crew().March(Raid,Ready,Look->Village.State))
    {
        Raid = {};
        Notice = TEXT("The band can’t march. Check who is free and what is in the stores.");
        NoticeTime = 4;
        return;
    }
    if (Ready.Siege)
        for (int32 Ware : SiegeWares) SpendItem(Loot::Ware,Ware,1);
    ClosePanels();
    for (const auto& F : Raid.Band) Stationed.Remove(F.Id);
    Battlefield = Where;
    Host.Reset();
    Arrivals.Reset();
    for (const auto& Foes : Raid.Plan.Foes)
        for (int32 I=0; I<Foes.Count; ++I) Arrivals.Emplace(Foes.Species,Foes.Level);
    for (auto& Rank : Ranks) Rank = {};
    Commanded = INDEX_NONE;
    Aftermath = 0;
    Minds.Reset();
    Swings.Reset();
    if (Wide && RoomIndex>=WideRoom)
    {
        Wide->StepOutside(true);
        if (RoomIndex==DelveRoom) Wide->ClimbOut();
    }
    while (RoomIndex!=INDEX_NONE) Travel(INDEX_NONE);
    // The raid's own host stands in for whoever is out there now.
    for (auto& Den : Dens)
        if (Den.Place!=INDEX_NONE && Den.Place==Raid.Plan.Place)
            if (auto* Beast = Den.Beast.Get())
            {
                Pack.Remove(Beast);
                Beast->Destroy();
            }
    SyncMembers();
    Notice = Raid.Plan.Aim==Members::Defence ? FString(TEXT("To arms! Briarwell is under attack")) :
        TEXT("The band gathers    ·    March on ")+Words(Raid.Plan.Where);
    NoticeTime = 5;
    // Nobody marches a band of sixteen across the world by hand: they make camp within sight of the place.
    if (Wide && Raid.Plan.Place>=0 && FVector::Dist2D(Where,Hero->GetActorLocation())>30000)
    {
        const auto& P = Wide->Land.Places[Raid.Plan.Place];
        FVector2D Camp = Wide->Way(Raid.Plan.Place)-FVector2D(P.X,P.Y);
        Camp = FVector2D(P.X,P.Y)+Camp.GetSafeNormal()*FMath::Max(Camp.Size(),P.Radius+34);
        Wide->Depart(Raid.Plan.Place,Camp,Wide->Trek(Raid.Plan.Place)*1.6,TEXT("The band has made camp near ")+Words(Raid.Plan.Where));
    }
    Save();
}

void ACyradilController::EndRaid(bool Won)
{
    if (!Raiding()) return;
    const auto Haul = Crew().Settle(Raid,Won,Look->Village.State);
    Unpack(Haul);
    for (auto& Beast : Host)
    {
        if (!Beast) continue;
        if (Foe==Beast) Foe = nullptr;
        Pack.Remove(Beast);
        Beast->Destroy();
    }
    Host.Reset();
    Arrivals.Reset();
    TArray<int32> Band;
    for (const auto& F : Raid.Band) Band.Add(F.Id);
    const FString Name = Words(Crew().Reports.front().Title);
    const int32 Lost = Crew().Reports.front().Lost, Prize = Won && Raid.Plan.Aim!=Members::WorldBoss ? Raid.Plan.Place : INDEX_NONE;
    const int32 Cleared = Raid.Plan.Place;
    Raid = {};
    Beside.Reset();
    Minds.Reset();
    Swings.Reset();
    for (auto* Ring : Rings) Ring->SetVisibility(false);
    ThinParty();
    for (int32 Id : Band)
        if (!Look->Party.Contains(Id)) DropBody(Id);
    Notice = Name+(Won ? FString::Printf(TEXT(" is won    ·    +%d gold    ·    +%d reputation"),Haul.Gold,Haul.Fame) : FString(TEXT(" has failed")));
    if (Lost) Notice += FString::Printf(TEXT("    ·    %d fell"),Lost);
    Notice += TEXT("    ·    G   Read the report");
    NoticeTime = 7;
    if (Won && Cleared>=0)
        for (auto& Den : Dens)
            if (Den.Place==Cleared) Den.Empty = Beast::RespawnSeconds(Den.Species);
    if (Prize>=0 && Prize<Realms::Places && Realms::Sites[Prize].Held) TakePlace(Prize);
    Save();
}

void ACyradilController::Order(int32 What)
{
    if (!Raiding() || Busy() || Dying>0) return;
    const FVector Leader = Hero->GetActorLocation();
    FVector Threat = FVector::ZeroVector;
    int32 Foes = 0;
    AMonster* Nearest = Foe && Foe->Combat.Health ? Foe.Get() : nullptr;
    double Best = 4000;
    for (const auto& Beast : Pack)
    {
        if (!Beast->Combat.Health) continue;
        const double Gap = FVector::Dist2D(Beast->GetActorLocation(),Leader);
        if (Gap<2500) { Threat += Beast->GetActorLocation(); ++Foes; }
        if (Gap<Best && !(Foe && Foe->Combat.Health)) { Best = Gap; Nearest = Beast; }
    }
    for (int32 S=0; S<Members::Squads; ++S)
    {
        if (Commanded!=INDEX_NONE && S!=Commanded) continue;
        auto& Rank = Ranks[S];
        FVector Middle = FVector::ZeroVector;
        int32 Count = 0;
        for (int32 K=0; K<WalkerIds.Num(); ++K)
            if (const auto* F = Fighter(WalkerIds[K]); F && F->Squad==S && F->Up()) { Middle += Walkers[K]->GetActorLocation(); ++Count; }
        Rank.Order = What;
        Rank.Age = 0;
        Rank.At = What==Squad::Hold && Count ? Middle/Count :
            What==Squad::Attack ? (Nearest ? Nearest->GetActorLocation() : Battlefield+FVector(0,0,100)) :
            What==Squad::FallBack ? Leader-(Foes ? (Threat/Foes-Leader).GetSafeNormal2D() : Heading)*1300 : Leader;
    }
    for (auto& Entry : Minds)
    {
        Entry.Value.Think = 0;
        if (What==Squad::FallBack || What==Squad::Hold) Entry.Value.Enemy = nullptr;
    }
    CombatNote = (Commanded==INDEX_NONE ? FString(TEXT("Everyone")) : UTF8_TO_TCHAR(Members::SquadNames[Commanded])+FString(TEXT(" squad")))+
        TEXT("    ·    ")+Squad::OrderNames[What];
    NoteTime = 1.6f;
}

void ACyradilController::NextSquad()
{
    if (!Raiding() || Busy()) return;
    for (int32 Try=0; Try<=Members::Squads; ++Try)
    {
        Commanded = Commanded==Members::Squads-1 ? INDEX_NONE : Commanded+1;
        if (Commanded==INDEX_NONE || std::any_of(Raid.Band.begin(),Raid.Band.end(),
            [&](const Members::FFighter& F) { return F.Squad==Commanded && !F.Dead; })) return;
    }
}

FVector ACyradilController::PostOf(const Members::FFighter& F) const
{
    int32 Place = 0, Count = 0;
    for (const auto& Other : Raid.Band)
    {
        if (Other.Squad!=F.Squad || Other.Dead) continue;
        if (Other.Id==F.Id) Place = Count;
        ++Count;
    }
    const auto& Rank = Ranks[F.Squad];
    constexpr int32 Files = 3;
    const int32 InRow = FMath::Min(Files,Count-Place/Files*Files);
    const double Across = (Place%Files-(InRow-1)*.5)*125, Back = Place/Files*125;
    const FVector Right(-Heading.Y,Heading.X,0);
    if (Rank.Order==Squad::Hold || Rank.Order==Squad::FallBack) return Rank.At+Right*Across-Heading*Back;
    // Shields and blades walk just behind the hero, bows and healers behind them.
    const double Side = F.Squad%2 ? 215 : -215, Depth = F.Squad<2 ? 150 : 440;
    return Hero->GetActorLocation()+Right*(Side+Across)-Heading*(Depth+Back);
}

FVector ACyradilController::MusterPoint(const Members::FFighter& F) const
{
    const FVector Leader = Hero->GetActorLocation();
    FVector At = PostOf(F);
    const FCollisionQueryParams Query(NAME_None,false,Hero);
    if (GetWorld()->LineTraceTestByChannel(Leader,FVector(At.X,At.Y,Leader.Z),ECC_Visibility,Query)) At = Leader;
    At.Z = Leader.Z;
    Ground(At,70);
    return At+FVector(0,0,102);
}

AMonster* ACyradilController::ChooseEnemy(int32 Id, const Members::FFighter& F, FVector Here) const
{
    if (Dying>0 || !InTheWild()) return nullptr;
    const FVector Leader = Hero->GetActorLocation();
    const bool InRaid = Raiding();
    const int32 Order = InRaid ? Ranks[F.Squad].Order : int32(Squad::Follow);
    if (Order==Squad::FallBack) return nullptr;
    const int32 Job = Calling(Id);
    const bool Ranged = Job==Training::Mage || Job==Training::Priest || Job==Training::Archer;
    const double Sight = Order==Squad::Attack ? 2600 : Order==Squad::Hold ? (Ranged ? 640 : 380) : 900;
    const auto* Known = Minds.Find(Id);
    TArray<TPair<double,AMonster*>,TInlineAllocator<24>> Seen;
    for (const auto& Beast : Pack)
    {
        if (!Beast->Combat.Health || (!Beast->Combat.Engaged && Order!=Squad::Attack)) continue;
        const FVector At = Beast->GetActorLocation();
        double Gap = FVector::Dist2D(At,Here);
        // A squad told to attack marches on the raid's own foes, however far across the field they stand.
        const double Reach = Order==Squad::Attack && Host.Contains(Beast) ? Scouted : Sight;
        if (Gap>=Reach || (Order==Squad::Follow && FVector::Dist2D(At,Leader)>(InRaid ? 1100 : 850))) continue;
        if (Known && Known->Enemy==Beast) Gap -= 140;
        if (InRaid && Foe==Beast) Gap -= 200;
        Seen.Emplace(Gap,Beast);
    }
    Seen.Sort([](const auto& A, const auto& B) { return A.Key<B.Key; });
    const int32 Index = WalkerIds.Find(Id);
    for (int32 K=0; K<FMath::Min(3,Seen.Num()) && Index!=INDEX_NONE; ++K)
        if (Seen[K].Value->CanSee(Walkers[Index])) return Seen[K].Value;
    // Under orders to attack, walk round whatever hides them.
    return Order==Squad::Attack && Seen.Num() ? Seen[0].Value : nullptr;
}

void ACyradilController::Advance(int32 Id, AHeir* Person, FVector Goal, FVector Facing, float Speed, float Delta)
{
    const FVector Leader = Hero->GetActorLocation(), Here = Person->GetActorLocation();
    auto& M = Mind(Id);
    auto* Move = Person->GetCharacterMovement();
    const int32 Order = Fighter(Id) ? Ranks[Fighter(Id)->Squad].Order : int32(Squad::Follow);
    if (Delta<=0) return;
    if ((Order==Squad::Follow && FVector::Dist2D(Here,Leader)>3400) || M.Stuck>5)
    {
        // Lost from sight: they catch up along the way the hero came.
        FVector At = Trail.Num() ? Trail[FMath::Max(0,Trail.Num()-1-(Id%5)*4)] : Leader;
        Ground(At,70);
        M.Stuck = 0;
        Move->Velocity = FVector::ZeroVector;
        Person->SetActorLocation(At+FVector(0,0,100));
        return;
    }
    if (M.Stuck>1 && Trail.Num()) Goal = Trail[Trail.Num()/2];
    const FVector Gap(Goal.X-Here.X,Goal.Y-Here.Y,0);
    FVector Drive = Gap.Size()<22 ? FVector::ZeroVector : Gap.GetSafeNormal()*FMath::Min(double(Speed),Gap.Size()*5);
    FVector Push = FVector::ZeroVector;
    auto Shy = [&](FVector From, double Room) {
        const FVector Away(Here.X-From.X,Here.Y-From.Y,0);
        const double Near = Away.Size();
        if (Near>=Room) return;
        const FVector Out = Near>1 ? Away/Near : FRotator(0,Id*47,0).Vector();
        Push += Out*(1-Near/Room)*420;
    };
    for (int32 K=0; K<Walkers.Num(); ++K)
        if (Walkers[K]!=Person) Shy(Walkers[K]->GetActorLocation(),88);
    Shy(Leader,95);
    if (Push.Size()<45) Push = FVector::ZeroVector;
    Drive = (Drive+Push).GetClampedToMaxSize2D(Speed);
    if (Drive.IsNearlyZero(5))
    {
        M.Stuck = FMath::Max(0.f,M.Stuck-Delta);
        Move->Velocity = FVector::ZeroVector;
    }
    else
    {
        const FCollisionQueryParams Query(NAME_None,false,Hero);
        FHitResult Wall;
        const FVector Lead = Drive.GetSafeNormal()*42;
        if (GetWorld()->LineTraceSingleByChannel(Wall,Here,Here+Drive*Delta+Lead,ECC_Visibility,Query))
        {
            M.Stuck += Delta;
            const FVector Along = FVector::VectorPlaneProject(Drive,Wall.ImpactNormal.GetSafeNormal2D()).GetSafeNormal2D()*Drive.Size2D();
            Drive = Along.IsNearlyZero(5) || GetWorld()->LineTraceTestByChannel(Here,Here+Along*Delta+Along.GetSafeNormal()*42,ECC_Visibility,Query) ?
                FVector::ZeroVector : Along;
        }
        else M.Stuck = FMath::Max(0.f,M.Stuck-Delta*2);
        FVector Foot = Here+Drive*Delta-FVector(0,0,100);
        Ground(Foot,70);
        Move->Velocity = Drive;
        Person->SetActorLocation(Foot+FVector(0,0,100));
    }
    const FVector Direction = !Facing.IsNearlyZero() ? Facing : Drive.IsNearlyZero(5) ? Heading : Drive;
    Person->SetActorRotation(FMath::RInterpTo(Person->GetActorRotation(),Direction.GetSafeNormal2D().Rotation(),Delta,12));
    Person->Work = NAME_None;
}

bool ACyradilController::Tend(int32 Id, FVector Here, FVector& Goal, float Delta)
{
    auto& M = Mind(Id);
    bool Calm = true;
    for (const auto& Beast : Pack)
        Calm &= !Beast->Combat.Health || !Beast->Combat.Engaged || FVector::Dist2D(Beast->GetActorLocation(),Here)>1800;
    auto Able = [&](int32 Who) {
        const int32 I = Members::Slot(Who);
        return Calm || Crew().People[I].Role==Members::Healer || Crew().Class(I)==Training::Priest;
    };
    if (!Able(Id)) { M.Aid = 0; return false; }
    int32 Patient = INDEX_NONE;
    double Closest = 1500;
    for (int32 K=0; K<WalkerIds.Num(); ++K)
    {
        const auto* F = Fighter(WalkerIds[K]);
        if (!F || F->Down<=0) continue;
        const FVector At = Walkers[K]->GetActorLocation();
        const double Gap = FVector::Dist2D(At,Here);
        if (Gap>=Closest) continue;
        bool Mine = true;
        for (int32 L=0; L<WalkerIds.Num() && Mine; ++L)
            if (const auto* Other = Fighter(WalkerIds[L]); L!=K && WalkerIds[L]!=Id && Other && Other->Up() && Able(WalkerIds[L]))
                Mine = FVector::Dist2D(Walkers[L]->GetActorLocation(),At)>=Gap;
        if (!Mine) continue;
        Closest = Gap;
        Patient = K;
    }
    if (Patient==INDEX_NONE) { M.Aid = 0; return false; }
    const FVector At = Walkers[Patient]->GetActorLocation();
    Goal = At+(Here-At).GetSafeNormal2D()*70;
    if (Closest>130) return true;
    Goal = Here;
    if ((M.Aid+=Delta)<AidSeconds) return true;
    M.Aid = 0;
    Fighter(WalkerIds[Patient])->Raise();
    Walkers[Patient]->Rise();
    CombatNote = WorkerName(Id)+TEXT(" helps ")+Words(Crew().FirstName(Members::Slot(WalkerIds[Patient])))+TEXT(" up");
    NoteTime = 2.5f;
    return true;
}

void ACyradilController::HurtMember(int32 Id, int32 Damage)
{
    auto* F = Fighter(Id);
    const int32 Index = WalkerIds.Find(Id);
    if (!F || Index==INDEX_NONE || !F->Up() || Damage<=0) return;
    if (!F->Hurt(Damage))
    {
        Walkers[Index]->Flinch();
        return;
    }
    Walkers[Index]->Fall();
    Swings.Remove(Id);
    Mind(Id).Enemy = nullptr;
    CombatNote = FString::Printf(TEXT("%s is down    ·    Help them up within %d seconds"),*WorkerName(Id),int32(Members::DownSeconds));
    NoteTime = 3.5f;
}

void ACyradilController::BuryMember(int32 Id, const FString& Cause)
{
    const FString Name = WorkerName(Id);
    if (Raiding()) Raid.Fallen.push_back(TCHAR_TO_UTF8(*Name));
    Crew().Kill(Members::Slot(Id),TCHAR_TO_UTF8(*Cause),Look->Village.State);
    Look->Craft.State.Forget(Id);
    Look->Party.Remove(Id);
    Beside.Remove(Id);
    Minds.Remove(Id);
    Swings.Remove(Id);
    if (const int32 Index = WalkerIds.Find(Id); Index!=INDEX_NONE)
    {
        Bodies.Add(Walkers[Index]);
        BodyTime = 6;
        Walkers.RemoveAtSwap(Index);
        WalkerIds.RemoveAtSwap(Index);
    }
    SyncMembers();
    Notice = Name+TEXT(" is dead    ·    ")+Cause;
    NoticeTime = 6;
    Save();
}

void ACyradilController::ShareKill(int32 Xp)
{
    for (int32 K=0; K<WalkerIds.Num(); ++K)
    {
        const int32 Id = WalkerIds[K], I = Members::Slot(Id);
        auto* F = Fighter(Id);
        if (!F || !F->Up() || FVector::Dist2D(Walkers[K]->GetActorLocation(),Hero->GetActorLocation())>3000) continue;
        auto& P = Crew().People[I];
        if (Id==Striker) ++P.Kills;
        if (!Crew().Learn(I,FMath::Max(1,Xp*3/5))) continue;
        const float Most = Crew().MaxHealth(I);
        F->Health += FMath::Max(0.f,Most-F->Most);
        F->Most = FMath::Max(F->Most,Most);
        if (Raiding()) continue;
        Notice = FString::Printf(TEXT("%s reached level %d"),*WorkerName(Id),P.Level);
        NoticeTime = 3;
    }
}

void ACyradilController::ReceiveHost()
{
    if (Arrivals.IsEmpty() || Raid.Stage<Members::Travel || FVector::Dist2D(Hero->GetActorLocation(),Battlefield)>Scouted) return;
    // One each frame, so nobody notices them being made.
    const auto [Species,Level] = Arrivals[0];
    Arrivals.RemoveAt(0);
    const int32 K = Host.Num();
    const float Half = Beast::Species[Species].Half, Radius = Beast::Species[Species].Radius;
    const bool Defending = Raid.Plan.Aim==Members::Defence;
    const FVector Toward = (Hero->GetActorLocation()-Battlefield).GetSafeNormal2D();
    FVector Best = Battlefield;
    Ground(Best,600);
    for (int32 Try=0; Try<14; ++Try)
    {
        const double Turn = Defending ? 200+17*(K%7-3)+23*Try : 137.5*(K+Try*3);
        const double Far = Defending ? 1450+110*(K%3) : K ? 260+150*FMath::Sqrt(double(K))-14*Try : 40*Try;
        FVector At = Battlefield+FRotator(0,Turn,0).Vector()*Far;
        At.Z = Best.Z;
        Ground(At,600);
        if (FMath::Abs(At.Z-Best.Z)>350) continue;
        if (GetWorld()->OverlapBlockingTestByChannel(At+FVector(0,0,Half+14),FQuat::Identity,ECC_Pawn,
            FCollisionShape::MakeCapsule(Radius,FMath::Max(Radius,Half)))) continue;
        Best = At;
        break;
    }
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto* Fresh = GetWorld()->SpawnActor<AMonster>(Best+FVector(0,0,Half+4),Toward.Rotation(),Params);
    if (!Fresh) return;
    if (!Fresh->Init(Species,Level))
    {
        Fresh->Destroy();
        return;
    }
    Fresh->Combat.Health = FMath::Max(1,FMath::RoundToInt(Fresh->Combat.Health*Raid.Plan.Shaken()));
    Host.Add(Fresh);
    Pack.Add(Fresh);
}

void ACyradilController::TickRaid(float Delta)
{
    if (BodyTime>0 && (BodyTime-=Delta)<=0)
    {
        for (auto& Body : Bodies) if (Body) Body->Destroy();
        Bodies.Reset();
    }
    TArray<int32> Dead;
    if (Raid.Stage<=Members::Fight)
        for (auto& F : Raid.Band) if (F.Tick(Delta)) Dead.Add(F.Id);
    if (InTheWild())
        for (auto& Entry : Beside) if (Entry.Value.Tick(Delta)) Dead.Add(Entry.Key);
    for (int32 Id : Dead)
        BuryMember(Id,Raiding() ? TEXT("Fell in the raid on ")+Words(Raid.Plan.Where) :
            TEXT("Fell at ")+PlaceName()+TEXT(", fighting beside ")+Look->HeirName);
    if (!Raiding()) return;

    const FVector Leader = Hero->GetActorLocation();
    if (Trail.Num()>12)
    {
        const FVector Way = (Leader-Trail[Trail.Num()-13]).GetSafeNormal2D();
        if (!Way.IsNearlyZero()) Heading = FMath::VInterpNormalRotationTo(Heading,Way,Delta,160).GetSafeNormal2D();
    }
    ReceiveHost();
    int32 Left = Arrivals.Num();
    for (int32 I=Host.Num()-1; I>=0; --I)
    {
        auto* Beast = Host[I].Get();
        if (Beast && Beast->Combat.Health) { ++Left; continue; }
        if (Beast && Beast->Combat.Dead<3) continue;
        if (Foe==Beast) Foe = nullptr;
        if (Beast)
        {
            Pack.Remove(Beast);
            Beast->Destroy();
        }
        Host.RemoveAt(I);
    }
    if (Raid.Tick(Delta,FVector::Dist2D(Leader,Battlefield)*.01,Left,Dying>0))
    {
        const FString Where = Words(Raid.Plan.Where);
        if (Raid.Stage==Members::Fight)
        {
            Notice = Raid.Plan.Aim==Members::Defence ? FString(TEXT("They are here! Hold the village!")) : Where+TEXT("    ·    F1 to F4 give the orders, Tab picks a squad");
            NoticeTime = 5;
        }
        else if (Raid.Stage==Members::Won)
        {
            Aftermath = Cheering;
            Notice = TEXT("The field is ours!");
            NoticeTime = Cheering;
        }
    }
    if (Raid.Plan.Aim==Members::Defence && Raid.Stage==Members::Fight)
        for (auto& Beast : Host)
            if (Beast && Beast->Combat.Health) Beast->Combat.Engaged = true;
    ShowOrders(Delta);
    if (Raid.Stage==Members::Won && (Aftermath-=Delta)<=0) EndRaid(true);
    else if (Raid.Stage==Members::Lost && Dying<=0) EndRaid(false);
}

void ACyradilController::ShowOrders(float Delta)
{
    if (Rings.IsEmpty())
        for (uint32 Tint : Squad::Colors)
            Rings.Add(MakeRing(Stage,FLinearColor::FromSRGBColor(FColor(Tint>>16,Tint>>8,Tint))));
    for (int32 S=0; S<Members::Squads; ++S)
    {
        auto& Rank = Ranks[S];
        Rank.Age += Delta;
        auto* Ring = CastChecked<UProceduralMeshComponent>(Rings[S]);
        const bool Manned = std::any_of(Raid.Band.begin(),Raid.Band.end(),[S](const Members::FFighter& F) { return F.Squad==S && !F.Dead; });
        const bool Visible = Manned && Raid.Running() && RoomIndex==INDEX_NONE && Rank.Age<(Rank.Order==Squad::Follow ? 2.f : 60.f);
        if (Ring->IsVisible()!=Visible) Ring->SetVisibility(Visible);
        if (!Visible) continue;
        FVector At = Rank.At;
        if (Rank.Order==Squad::Follow) At = Hero->GetActorLocation();
        else if (Rank.Order==Squad::Attack)
        {
            // The mark walks with whoever most of the squad is fighting.
            for (const auto& F : Raid.Band)
                if (const auto* M = Minds.Find(F.Id); F.Squad==S && F.Up() && M && M->Enemy.IsValid()) { At = M->Enemy->GetActorLocation(); break; }
        }
        // Squads given the same spot show as rings inside each other.
        const double Size = 1.25-.17*S;
        FHitResult Hit;
        FCollisionQueryParams Query(NAME_None,false,Hero);
        for (const auto& Beast : Pack) Query.AddIgnoredActor(Beast.Get());
        FQuat Tilt = FQuat::Identity;
        if (GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(0,0,120),At-FVector(0,0,500),ECC_Visibility,Query))
        {
            At = Hit.ImpactPoint;
            Tilt = FQuat::FindBetweenNormals(FVector::UpVector,Hit.ImpactNormal);
        }
        for (int32 K=0; K<Squad::OrderCount; ++K) Ring->SetMeshSectionVisible(K,K==Rank.Order);
        const double Pop = 1+.6*FMath::Max(0.,.35-Rank.Age)/.35;
        Ring->SetWorldTransform(FTransform(Tilt*FQuat(FVector::UpVector,Rank.Order==Squad::Attack ? Rank.Age*.8 : 0),At+Tilt.GetUpVector()*(9+S*2),FVector(Size*Pop)));
    }
}
