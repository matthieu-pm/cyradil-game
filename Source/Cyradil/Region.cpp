#include "Cyradil.h"
#include "Monster.h"
#include "Voxel.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

const FVector ACyradilController::OvenOrigin(12000,0,0);

namespace
{
constexpr double Wake = 8500;
constexpr double Sleep = 11000;
constexpr float Regrow = 90;

const TCHAR* const Houses[] = {TEXT("Guild"),TEXT("West"),TEXT("Home"),TEXT("Forge"),TEXT("South"),TEXT("TownHall")};

struct FTitle { const TCHAR* Key; const TCHAR* Name; const TCHAR* Levels; };
const FTitle Titles[] = {
    {TEXT("Briarwell"),TEXT("Briarwell"),TEXT("1")},
    {TEXT("BrambleKiln"),TEXT("Bramble Kiln"),TEXT("2-3")},
    {TEXT("MirrorMere"),TEXT("Mirror Mere"),TEXT("2-3")},
    {TEXT("BeeField"),TEXT("Barnaby's Bees"),TEXT("2-3")},
    {TEXT("OldTower"),TEXT("Old Tower"),TEXT("2-3")},
    {TEXT("SwallowPit"),TEXT("Swallow Pit"),TEXT("3-6")},
    {TEXT("QuarryYard"),TEXT("Quarry Yard"),TEXT("3-5")},
    {TEXT("CrockMeadow"),TEXT("Crock Meadow"),TEXT("3-7")},
    {TEXT("TollCamp"),TEXT("Toll Camp"),TEXT("2-6")},
    {TEXT("FallenChapel"),TEXT("Fallen Chapel"),TEXT("4-6")},
    {TEXT("TallowCopse"),TEXT("Tallow Copse"),TEXT("4-8")},
    {TEXT("BuriedOven"),TEXT("The Buried Oven"),TEXT("5-9")},
    {TEXT("LoneOak"),TEXT("Lone Oak"),TEXT("5-6")},
    {TEXT("StandingStones"),TEXT("Standing Stones"),TEXT("6-7")},
    {TEXT("WhiteDen"),TEXT("White Muzzle's Den"),TEXT("6-9")},
    {TEXT("HermitHut"),TEXT("Hazel's Hut"),TEXT("5")},
    {TEXT("Rockfall"),TEXT("The Rockfall"),TEXT("1")}
};

const TCHAR* Bars(int32 Count)
{
    return Count==1 ? TEXT("one bar") : Count==2 ? TEXT("two bars") : TEXT("three bars");
}

void Show(USceneComponent* Part, bool Visible)
{
    if (Part && Part->IsVisible()!=Visible) Part->SetVisibility(Visible,true);
}
}

TArray<ACyradilController::FSpot> ACyradilController::ReadSpots(const TCHAR* File)
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels")/File));
    TArray<FSpot> List;
    for (const auto& Row : Rows)
    {
        TArray<FString> Words;
        if (Row.ParseIntoArrayWS(Words)!=7) continue;
        auto Number=[&](int32 I) { return FCString::Atod(*Words[I]); };
        List.Add({Words[0],Words[1],FVector(Number(2),Number(3),Number(4)),float(Number(5)),Number(6)});
    }
    return List;
}

const ACyradilController::FSpot* ACyradilController::FindSpot(const TCHAR* Kind, const FString& Name) const
{
    return Spots.FindByPredicate([&](const FSpot& S) { return S.Kind==Kind && S.Name==Name; });
}

void ACyradilController::ReadRegion()
{
    Spots = ReadSpots(TEXT("Village/spots.txt"));
    for (const TCHAR* Name : Houses)
    {
        const auto* House = FindSpot(TEXT("house"),Name);
        checkf(House,TEXT("The village has no %s"),Name);
        Doorsteps.Add(House->At);
    }
    Landmarks.SetNum(Briar::Sites-Briar::Works);
    for (const auto& S : Spots)
        if (S.Kind==TEXT("work")) Landmarks[int32(S.Tag)] = FVector(S.At.X,S.At.Y,0);
    for (const auto& Title : Titles)
        if (const auto* At = FindSpot(TEXT("place"),Title.Key))
            Places.Add({Title.Name,Title.Levels,At->At,At->Tag*100+(At->Name==TEXT("Briarwell") ? 3000 : 700)});
    check(Places.Num()==UE_ARRAY_COUNT(Titles));
    const auto* Mouth = FindSpot(TEXT("door"),TEXT("Oven"));
    check(Mouth);
    OvenDoor = Mouth->At;
    ReadWays();
}

int32 ACyradilController::PlaceAt(FVector Here) const
{
    int32 Best = INDEX_NONE;
    double Closest = 1;
    for (int32 I=0; I<Places.Num(); ++I)
    {
        const double Gap = FVector::Dist2D(Here,Places[I].At)/Places[I].Radius;
        if (Gap<Closest)
        {
            Closest = Gap;
            Best = I;
        }
    }
    return Best;
}

void ACyradilController::AddGlow(USceneComponent* Root, FVector At, bool Street, bool Inside)
{
    auto* Light = NewObject<UPointLightComponent>(Root->GetOwner());
    Light->SetupAttachment(Root);
    Light->SetRelativeLocation(At);
    Light->SetIntensity(Inside ? 3600 : 2300);
    Light->SetLightColor(FLinearColor(1.f,.31f,.08f));
    Light->SetAttenuationRadius(Inside ? 900 : 430);
    Light->SetCastShadows(false);
    Light->SetVisibility(false);
    Light->RegisterComponent();
    Glows.Add({Light,Street,Inside});
}

void ACyradilController::AddTrove(TArray<FTrove>& List, const FSpot& Spot, USceneComponent* Root, FVector Origin, bool Inside)
{
    FTrove T;
    T.Kind = Spot.Name;
    T.At = Origin+Spot.At;
    T.Level = int32(Spot.Tag);
    T.bInside = Inside;
    const bool Chest = &List==&Chests;
    auto Mesh=[&](const TCHAR* Name) {
        auto* Part = Voxel::Add(Root,FString(TEXT("Props/"))+Name,Spot.At);
        Part->SetCullDistance(7000);
        return Part;
    };
    T.Full = Mesh(Chest ? TEXT("Chest") : Spot.Name==TEXT("Shoal") ? TEXT("Ripple") : *Spot.Name);
    if (Chest) T.Spent = Mesh(TEXT("ChestOpen"));
    List.Add(T);
}

void ACyradilController::ShowChests()
{
    for (int32 I=0; I<Chests.Num(); ++I)
    {
        const bool Empty = Look->Village.Opened>>I&1;
        Show(Chests[I].Full,!Empty);
        Show(Chests[I].Spent,Empty);
    }
}

void ACyradilController::AddDen(const FSpot& Spot, FVector Origin, bool Inside, bool Once)
{
    for (int32 Id=0; Id<Beast::SpeciesCount; ++Id)
    {
        const FString Name = Id==Beast::Wolf ? TEXT("Wolf") : Id==Beast::AlphaWolf ? TEXT("AlphaWolf") : UTF8_TO_TCHAR(Beast::Species[Id].Name);
        if (Name!=Spot.Name) continue;
        FDen Den;
        Den.Species = Id;
        Den.Level = FMath::Max(1,int32(Spot.Tag));
        Den.At = Origin+Spot.At;
        Den.bInside = Inside;
        Den.bOnce = Once;
        Dens.Add(Den);
        return;
    }
    UE_LOG(LogTemp,Error,TEXT("No such beast as %s"),*Spot.Name);
}

void ACyradilController::BuildRegion(AActor* Settlement)
{
    auto* Root = Settlement->GetRootComponent();
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Village/parts.txt")));
    Voxel::FLand Land;
    Land.Read();
    for (const auto& Row : Rows)
    {
        FString Kind, Name;
        if (!Row.Split(TEXT(" "),&Kind,&Name)) continue;
        auto* Part = Voxel::Add(Root,TEXT("Village/")+Name,FVector::ZeroVector,FColor::White,Kind==TEXT("walk"),
            Name.StartsWith(TEXT("Hills")) ? &Land : nullptr);
        if (Kind==TEXT("canopy")) Canopies.Add(Part);
        if (Name==TEXT("Cage")) Cage = Part;
    }
    for (const auto& S : Spots)
    {
        if (S.Kind==TEXT("lamp")) AddGlow(Root,S.At+FVector(0,0,235),true,false);
        else if (S.Kind==TEXT("light")) AddGlow(Root,S.At+FVector(0,0,S.Tag),false,false);
        else if (S.Kind==TEXT("node")) AddTrove(Nodes,S,Root,Square,false);
        else if (S.Kind==TEXT("cache")) AddTrove(Chests,S,Root,Square,false);
        else if (S.Kind==TEXT("den")) AddDen(S,Square,false);
        else if (S.Kind==TEXT("swallows"))
            for (int32 I=0; I<9; ++I)
            {
                auto* Bird = NewObject<USceneComponent>(Settlement);
                Bird->SetupAttachment(Root);
                Bird->SetRelativeLocation(S.At);
                Bird->RegisterComponent();
                Voxel::Add(Bird,TEXT("Props/Swallow"));
                Swallows.Add(Bird);
            }
    }
    BuildOven();
    ShowChests();
}

void ACyradilController::TickDens(float Delta)
{
    const FVector Here = Hero->GetActorLocation();
    const bool Inside = InOven(), Below = RoomIndex==DelveRoom;
    bool Spawned = false;
    for (int32 I=Dens.Num()-1; I>=0; --I)
    {
        auto& Den = Dens[I];
        Den.Empty = FMath::Max(0.f,Den.Empty-Delta);
        auto* Beast = Den.Beast.Get();
        const double Gap = FVector::Dist2D(Here,Den.At);
        const bool Awake = InTheWild() && Den.bInside==Inside && Den.bDelve==Below;
        if (Beast)
        {
            const bool Gone = !Beast->Combat.Health && Beast->Combat.Dead>3;
            if (Gone) Den.Empty = Den.bTroop ? 3600 : Beast::RespawnSeconds(Den.Species);
            if (Gone || !Awake || (Gap>Sleep && !Beast->Combat.Engaged))
            {
                if (Foe==Beast) Foe = nullptr;
                Pack.Remove(Beast);
                Beast->Destroy();
                Den.Beast = nullptr;
                if (Gone && Den.bOnce) Dens.RemoveAt(I);
            }
            continue;
        }
        if (Den.bOnce && !Awake)
        {
            Dens.RemoveAt(I);
            continue;
        }
        // A raid's own host stands in for whoever lives there.
        if (Raid.Running() && Den.Place!=INDEX_NONE && Raid.Plan.Place==Den.Place) continue;
        if (Spawned || Den.Empty>0 || !Awake || Gap>(Below ? 3000 : Wake) || Hero->bCreating) continue;
        if (Den.Species==Beast::OvenKeeper && OvenGate && OvenGate->IsVisible()) continue;
        const float Half = Beast::Species[Den.Species].Half;
        FVector At = Den.At;
        FHitResult Ground;
        if (GetWorld()->LineTraceSingleByChannel(Ground,At+FVector(0,0,Inside || Below ? 150 : 500),At-FVector(0,0,500),ECC_Visibility))
            At = Ground.Location;
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* Fresh = GetWorld()->SpawnActor<AMonster>(At+FVector(0,0,Half+4),FRotator(0,FMath::RandRange(0,359),0),Params);
        if (!Fresh) continue;
        if (!Fresh->Init(Den.Species,Den.Level))
        {
            Fresh->Destroy();
            Den.Empty = 1e6f;
            continue;
        }
        if (Den.bOnce) Fresh->Combat.Engaged = true;
        Den.Beast = Fresh;
        Pack.Add(Fresh);
        Spawned = true;
    }
}

void ACyradilController::TickRegion(float Delta)
{
    TickDens(Delta);
    const FVector Here = Hero->GetActorLocation();
    for (auto& Node : Nodes)
        if (Node.Empty>0 && (Node.Empty-=Delta)<=0) Show(Node.Full,true);
    if ((GlowTime-=Delta)<=0)
    {
        GlowTime = .3f;
        const bool Lit = Look->Village.State.Restored(Briar::Lamps);
        for (auto& Glow : Glows)
            Glow.Light->SetVisibility((!Glow.bStreet || Lit) && Glow.bInside==InOven() && InTheWild() &&
                FVector::Dist2D(Glow.Light->GetComponentLocation(),Here)<4600);
        if (Cage) Show(Cage,!Look->Village.Band.Joined[Recruit::Sera]);
    }
    if (MillWheel) MillWheel->AddRelativeRotation(FRotator(-24*Delta,0,0));
    if (RoomIndex==INDEX_NONE)
    {
        const double T = GetWorld()->GetTimeSeconds();
        for (int32 I=0; I<Swallows.Num(); ++I)
        {
            // Loose loops above the pit, each bird on its own beat.
            const double A = T*(.75+.05*I)+I*1.7;
            const FVector Loop(FMath::Cos(A)*(620+90*(I%4)),FMath::Sin(A*1.3)*(560+70*(I%3)),520+60*(I%5)+130*FMath::Sin(A*.7));
            const auto* Pit = FindSpot(TEXT("swallows"),TEXT("Swallows"));
            const FVector Next = Pit->At+Loop;
            const FVector Step = Next-Swallows[I]->GetRelativeLocation();
            Swallows[I]->SetRelativeLocationAndRotation(Next,Step.IsNearlyZero() ? FRotator::ZeroRotator : (-Step).Rotation()+FRotator(0,0,25*FMath::Sin(A*5)));
        }
        const int32 Place = PlaceAt(Here-Square);
        if (Place!=LastPlace && Place!=INDEX_NONE && NoticeTime<=0)
        {
            Notice = Places[Place].Name+(Place ? TEXT("    ·    Level ")+Places[Place].Levels : FString());
            NoticeTime = 3;
        }
        if (Place!=INDEX_NONE || FVector::Dist2D(Here-Square,Places[FMath::Max(LastPlace,0)].At)>Places[FMath::Max(LastPlace,0)].Radius+1500)
            LastPlace = Place;
    }
    if (InOven())
        for (auto& Beast : Pack)
            if (Beast->Species==Beast::OvenKeeper && Beast->Combat.Health && !Beast->bRallied &&
                Beast->Combat.Health*2<Beast->Combat.Stats.Health)
            {
                Beast->bRallied = true;
                for (int32 Side : {-1,1}) AddDen({TEXT("den"),TEXT("Cinderling"),FVector(6900,Side*700,0),0,6},OvenOrigin,true,true);
                Notice = TEXT("The Keeper rakes the coals. Cinderlings climb out!");
                NoticeTime = 3;
                break;
            }
}

ACyradilController::FReach ACyradilController::Within() const
{
    FReach Best;
    if (Town || !Hero || !InTheWild()) return Best;
    const FVector Here = Hero->GetActorLocation()-FVector(0,0,100);
    double Closest = 190;
    auto Try=[&](FReach::EKind Kind, int32 Id, FVector At, double Bonus = 0) {
        const double Gap = FVector::Dist2D(Here,At)-Bonus;
        if (Gap>=Closest || FMath::Abs(Here.Z-At.Z)>190) return;
        Closest = Gap;
        Best = {Kind,Id};
    };
    for (int32 I=0; I<Nodes.Num(); ++I)
        if (Nodes[I].Empty<=0 && !Nodes[I].bInside && !InOven()) Try(FReach::Node,I,Nodes[I].At);
    for (int32 I=0; I<Chests.Num(); ++I)
        if (Chests[I].bInside==InOven() && !(Look->Village.Opened>>I&1)) Try(FReach::Chest,I,Chests[I].At);
    if (InOven())
        for (int32 I=0; I<Furnaces.Num(); ++I) Try(FReach::Furnace,I,OvenOrigin+Furnaces[I].At,40);
    else
    {
        if (const auto* Stones = FindSpot(TEXT("visit"),TEXT("Stones"))) Try(FReach::Stones,0,Square+Stones->At,120);
        if (Look->Village.State.Restored(Briar::Shrine)) Try(FReach::Shrine,0,Square+Landmarks[Briar::Shrine-Briar::WestBridge],160);
        for (int32 I=0; I<Walkers.Num(); ++I)
            if (WalkerIds[I]>=LostFolk && !Escorted.Contains(WalkerIds[I]-LostFolk))
                Try(FReach::Lost,WalkerIds[I]-LostFolk,Walkers[I]->GetActorLocation()-FVector(0,0,100),40);
    }
    NearGraves([&](int32 Kind, int32 Id, FVector At, double Bonus) { Try(FReach::EKind(Kind),Id,At,Bonus); });
    return Best;
}

FString ACyradilController::ReachPrompt(const FReach& Reach) const
{
    switch (Reach.Kind)
    {
    case FReach::Node: return GatherPrompt(Nodes[Reach.Id].Kind,Glints.IsValidIndex(Reach.Id) && Glints[Reach.Id].bRich);
    case FReach::Chest: return Chests[Reach.Id].Kind==TEXT("Charter") ? TEXT("E   Dig up the buried charter") : TEXT("E   Open chest");
    case FReach::Furnace:
        return int32(Furnaces[Reach.Id].Tag)<=Burning ? FString(TEXT("The furnace burns steadily")) :
            FString(TEXT("E   Light the furnace stamped with "))+Bars(int32(Furnaces[Reach.Id].Tag));
    case FReach::Stones: return TEXT("E   Read the stones");
    case FReach::Shrine: return TEXT("E   Pray at the shrine");
    case FReach::Lost: return TEXT("E   Walk ")+WorkerName(LostFolk+Reach.Id)+TEXT(" home");
    case FReach::Grave: case FReach::Memorial: case FReach::Fallen: return MemberPrompt(Reach);
    default: return {};
    }
}

bool ACyradilController::UseReach()
{
    const FReach Reach = Within();
    auto Tell=[this](const FString& Text, float Seconds = 4) {
        Notice = Text;
        NoticeTime = Seconds;
    };
    switch (Reach.Kind)
    {
    case FReach::Node: GatherNode(Reach.Id); return true;
    case FReach::Chest: OpenChest(Reach.Id); return true;
    case FReach::Furnace: LightFurnace(Reach.Id); return true;
    case FReach::Stones:
        Tell(TEXT("Three stones: one bar, then two, then three. Under them, a stamp like a small oven."),6);
        return true;
    case FReach::Shrine:
        Health = Look->Effective().MaxHealth();
        Boons.Amount[Spells::Empower] = FMath::Max(Boons.Amount[Spells::Empower],15);
        Boons.Remaining[Spells::Empower] = Briar::Day;
        Tell(TEXT("Health restored    ·    15% more damage for a day"));
        return true;
    case FReach::Lost:
        Escorted.Add(Reach.Id);
        Tell(WorkerName(LostFolk+Reach.Id)+TEXT(" will follow you. Get them back to Briarwell."));
        return true;
    case FReach::Grave: case FReach::Memorial: case FReach::Fallen: UseMemberReach(Reach); return true;
    default: return false;
    }
}

void ACyradilController::GatherNode(int32 Id)
{
    const auto& Node = Nodes[Id];
    const int32 Place = PlaceAt(Node.At-Square);
    FString Levels = Place==INDEX_NONE ? FString(TEXT("3")) : Places[Place].Levels;
    Levels.Split(TEXT("-"),nullptr,&Levels);
    GatherResource(Node.Kind,FCString::Atoi(*Levels),Node.At,Glints.IsValidIndex(Id) && Glints[Id].bRich,[this,Id] {
        Nodes[Id].Empty = Regrow;
        Show(Nodes[Id].Full,false);
    });
}

void ACyradilController::OpenChest(int32 Id)
{
    const auto& Chest = Chests[Id];
    Look->Village.Opened |= 1u<<Id;
    ShowChests();
    Loot::FRandom Random(FMath::Rand32());
    const int32 Luck = Look->Effective().Value[Training::Luck];
    const bool Rich = Chest.Kind!=TEXT("Cache");
    auto& Bag = Bags[PlaceBag(Chest.At+(Hero->GetActorLocation()-Chest.At).GetSafeNormal2D()*95)];
    Bag.Gold = (Rich ? 40 : 12)+Chest.Level*(Rich ? 14 : 6);
    Bag.Items.Add(FHeirItem::From(Loot::RollGear(Random,FMath::Max<int32>(Rich ? Loot::Rare : Loot::Uncommon,Loot::RollRarity(Random,true,Luck)))));
    Bag.Items.Add(FHeirItem::From(Loot::FItem::Stack(Loot::Potion,Chest.Level>4 ? Loot::Greater : Loot::Minor,2)));
    if (Chest.Kind==TEXT("Hoard")) Bag.Items.Add(FHeirItem::From(Loot::RollLegendary(Random)));
    LightBag(Bag);
    if (Chest.Kind==TEXT("Charter"))
    {
        Look->Village.State.Reputation += 40;
        Notice = TEXT("The guild's lost charter!    +40 reputation");
    }
    else Notice = TEXT("The lid gives way");
    NoticeTime = 4;
    Save();
}

void ACyradilController::BuildOven()
{
    auto* Oven = GetWorld()->SpawnActor<AActor>();
    OvenRoot = NewObject<USceneComponent>(Oven);
    Oven->SetRootComponent(OvenRoot);
    OvenRoot->RegisterComponent();
    Oven->SetActorLocation(OvenOrigin);
    for (const TCHAR* Name : {TEXT("Floor"),TEXT("Walls"),TEXT("Fittings")}) Voxel::Add(OvenRoot,FString(TEXT("Oven/"))+Name);
    Voxel::Barriers(OvenRoot,TEXT("Oven/collision.txt"));
    OvenGate = Voxel::Add(OvenRoot,TEXT("Oven/Gate"));
    auto* Bars = NewObject<UBoxComponent>(Oven);
    Bars->SetupAttachment(OvenGate);
    Bars->SetRelativeLocation(FVector(4520,0,125));
    Bars->SetBoxExtent(FVector(30,320,150));
    Bars->SetCollisionProfileName(TEXT("BlockAll"));
    Bars->RegisterComponent();
    for (const auto& S : ReadSpots(TEXT("Oven/spots.txt")))
    {
        if (S.Kind==TEXT("light")) AddGlow(OvenRoot,S.At+FVector(0,0,S.Tag),false,true);
        else if (S.Kind==TEXT("den")) AddDen(S,OvenOrigin,true);
        else if (S.Kind==TEXT("cache")) AddTrove(Chests,S,OvenRoot,OvenOrigin,true);
        else if (S.Kind==TEXT("furnace"))
        {
            Furnaces.Add(S);
            Fires.Add(Voxel::Add(OvenRoot,TEXT("Oven/Fire"),S.At));
        }
    }
    check(Chests.Num()<=32 && Furnaces.Num()==3);
    ResetOven();
}

void ACyradilController::OpenOvenGate(bool Open)
{
    Show(OvenGate,!Open);
    TArray<USceneComponent*> Parts;
    OvenGate->GetChildrenComponents(true,Parts);
    for (auto* Part : Parts)
        if (auto* Bars = Cast<UBoxComponent>(Part)) Bars->SetCollisionEnabled(Open ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}

void ACyradilController::ResetOven()
{
    Burning = 0;
    for (auto* Fire : Fires) Show(Fire,false);
    OpenOvenGate(false);
    for (auto& Den : Dens)
        if (Den.bInside) Den.Empty = 0;
}

void ACyradilController::LightFurnace(int32 Id)
{
    const int32 Stamp = int32(Furnaces[Id].Tag);
    if (Stamp<=Burning) return;
    NoticeTime = 4;
    if (Stamp!=Burning+1)
    {
        // The order is stamped on the standing stones: one bar, two, three.
        Burning = 0;
        for (auto* Fire : Fires) Show(Fire,false);
        for (int32 Side : {-1,1})
            AddDen({TEXT("den"),TEXT("Cinderling"),Furnaces[Id].At+FVector(-260,Side*240,0),0,5},OvenOrigin,true,true);
        Notice = TEXT("The draught turns. Every fire goes out, and something crawls from the ash!");
        return;
    }
    ++Burning;
    Show(Fires[Id],true);
    if (Burning==3)
    {
        OpenOvenGate(true);
        Look->Village.Board.Reach(Quest::Dungeon,Quest::LightOven,3);
        Notice = TEXT("All three furnaces roar. The gate to the heart swings open.");
    }
    else Notice = FString::Printf(TEXT("The furnace catches    ·    %d of 3"),Burning);
    Save();
}
