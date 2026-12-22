#include "Cyradil.h"
#include "Voxel.h"
#include "Monster.h"
#include "GuildLayout.h"
#include "RealmsLetters.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/SOverlay.h"

/** Raids on Briarwell played out in the village, the envoy at the hall's desk, and what the screen says about both. */
namespace
{
constexpr float MusterSeconds=75, BurnSeconds=30, EmberSeconds=45;
const FVector Desk(-60,-830,0), EnvoySpot(42,-830,103);

/** How a defender of each class fights when nobody leads them. */
constexpr Training::FSkill Drill[]={
    {"Ember bolt",12,620,.42f,1.7f,0xff6935},
    {"Cleave",13,185,.3f,1.18f,0xfadca4},
    {"Sunstrike",9,540,.36f,1.6f,0xffdc56},
    {"Quick stab",9,165,.18f,.78f,0xa680ff},
    {"Loose arrow",11,680,.45f,1.45f,0xb8e07a}
};

FString Guild_(int32 Realm) { return UTF8_TO_TCHAR(Realms::Lands[Realm].Guild); }
FString Clock(int32 Seconds) { return FString::Printf(TEXT("%d:%02d"),FMath::Max(0,Seconds)/60,FMath::Max(0,Seconds)%60); }
}

struct FRaidFight
{
    enum EMood { Come, Work, Flee, Gone };
    struct FRaider
    {
        TWeakObjectPtr<AMonster> Body;
        int32 Mood=Come, Site=0, Wave=0, Step=0, Prey=INDEX_NONE;
        TArray<FVector> Path;
        FVector Last=FVector::ZeroVector;
        float Busy=0, Stuck=0, Look=0, Lane=0;
        bool Thief=false, Loaded=false, Counted=false;
    };
    struct FGuard
    {
        TWeakObjectPtr<AHeir> Body;
        /** Guild member, or INDEX_NONE for a friend's fighter or a hired soldier. */
        int32 Id=INDEX_NONE, Job=1, Health=1, Most=1, Step=0;
        FString Name;
        Training::FAttack Swing;
        TArray<FVector> Path;
        TWeakObjectPtr<AMonster> Hunting;
        float Plan=0;
        bool Party=false, Down=false, Cut=false;
    };
    struct FFire
    {
        int32 Site=0;
        float Age=0;
        USceneComponent* Root=nullptr;
        UPointLightComponent* Light=nullptr;
        TArray<USceneComponent*> Flames, Smoke;
        TArray<FVector> Vents;
        bool Out=false;
        bool Burned() const { return !Out && Age>=BurnSeconds; }
    };
    /** Prey index of the hero. Guards count up from 0. */
    static constexpr int32 Heir=1000;

    ACyradilController& C;
    int32 Raid=0, Realm=0, Total=0, Felled=0, Escaped=0, Thieves=0, Next=0;
    std::vector<Realms::FWave> Waves;
    TArray<FVector> Entries;
    TArray<int32> Aims;
    TArray<FRaider> Raiders;
    TArray<FGuard> Guards;
    TArray<FFire> Fires;
    TArray<TPair<TWeakObjectPtr<AHeir>,FVector>> Neighbours;
    float Time=0, Quiet=0, Away=0, After=0;
    bool bOver=false, bRout=false;

    explicit FRaidFight(ACyradilController& Owner) : C(Owner) {}
    ~FRaidFight() { Clear(); }

    auto& World() const { return C.Look->Realms.State; }
    int32 Standing() const
    {
        int32 N=0;
        for (const auto& R : Raiders) N+=R.Mood!=Gone && R.Body.IsValid() && R.Body->Combat.Health;
        return N;
    }
    int32 Defenders() const
    {
        int32 N=0;
        for (const auto& G : Guards) N+=!G.Down;
        return N;
    }
    FVector Step(int32 Site) const { return C.Front(Site)+FVector(-420,0,0); }

    TArray<int32> Targets() const
    {
        TArray<int32> List;
        const auto& G=C.Look->Village.State;
        for (int32 I=0; I<Briar::Parcels; ++I) if (G.Site[I].Level>0) List.Add(I);
        if (List.IsEmpty()) List.Add(Briar::Guild);
        return List;
    }

    /** Somewhere on a road to Site, a way off on the given side, from where the raiders can walk in. */
    FVector Entry(int32 Side,int32 Site) const
    {
        const FVector Ways[]={{1,0,0},{0,-1,0},{-1,0,0},{0,1,0}};
        const FVector Goal=Step(Site), Way=Ways[Side];
        TArray<TPair<double,FVector>> Found;
        for (const auto& At : C.Crossings)
        {
            const FVector Gap=At-Goal;
            const double Far=Gap.Size2D();
            if (Far>4200 && Far<8200) Found.Add({-FVector::DotProduct(Gap.GetSafeNormal2D(),Way),At});
        }
        Found.Sort([](const auto& A,const auto& B){ return A.Key<B.Key; });
        for (const auto& Each : Found)
        {
            TArray<FVector> Path;
            if (!C.FindWay(Each.Value,Goal,Path)) continue;
            double Length=0;
            for (int32 I=1; I<Path.Num(); ++I) Length+=FVector::Dist2D(Path[I-1],Path[I]);
            if (Length<15000) return Each.Value;
        }
        return Goal+FVector(-900,0,0);
    }

    AHeir* Person(FVector At,int32 Job,const FString& Folk,int32 Held)
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* Body=C.GetWorld()->SpawnActor<AHeir>(At,FRotator(0,180,0),Params);
        Body->SetActorEnableCollision(false);
        Body->GetCharacterMovement()->DisableMovement();
        Body->bCreating=false;
        Body->Allegiance=AHeir::EAllegiance::Recruited;
        auto* Clothes=NewObject<UHeirSave>(Body);
        Clothes->Job=Job;
        Clothes->Held=Held;
        Clothes->Folk=Folk;
        Body->InitAttackEffects(Body->GetRootComponent());
        Body->Dress(*Clothes);
        return Body;
    }
    AHeir* Member(int32 Id,FVector At)
    {
        const int32 Job=C.Calling(Id), Who=Id-Recruit::First;
        return Person(At,Job,Who>=0 ? FString(UTF8_TO_TCHAR(Recruit::Band[Who].Look)) : FString::Printf(TEXT("Hand%d"),Id%8),
            Who>=0 ? Recruit::Band[Who].Held : Job);
    }

    void Begin(const Realms::FRaid& R)
    {
        Raid=R.Id;
        Realm=R.Realm;
        Waves=Realms::FState::Waves(R);
        const auto All=Targets();
        for (const auto& W : Waves)
        {
            Total+=W.Size();
            const bool Bank=W.Side==Realms::West || (W.Side!=Realms::East && R.Id%2);
            auto Near=All.FilterByPredicate([&](int32 I){ return (C.Front(I).Y<0)==Bank; });
            if (Near.IsEmpty()) Near=All;
            Aims.Add(Near[(R.Id*3+Aims.Num()*5)%Near.Num()]);
            Entries.Add(Entry(W.Side,Aims.Last()));
        }
        for (const auto& Person : C.Family)
        {
            const FVector At=Person->GetActorLocation(), Here=At-C.Square;
            if (FMath::Abs(Here.X)>9000 || FMath::Abs(Here.Y)>15000) continue;
            Neighbours.Add({Person.Get(),At});
            Person->GetCharacterMovement()->StopMovementImmediately();
            Person->GetCharacterMovement()->SetComponentTickEnabled(false);
            // Everyone who can't fight hides, far out of the way.
            Person->SetActorLocation(At+FVector(0,300000,0));
        }
        const int32 Level=C.Look->Level;
        auto Post=[&]{
            const int32 I=Guards.Num();
            FVector At=C.Square+Step(Aims[I%Aims.Num()])+FRotator(0,I*67,0).Vector()*(120+I%3*110);
            C.Ground(At);
            return At+FVector(0,0,102);
        };
        auto Enroll=[&](AHeir* Body,int32 Id,int32 Job,const FString& Name,int32 Strength){
            FGuard G;
            G.Body=Body;
            G.Id=Id;
            G.Job=Job;
            G.Name=Name;
            G.Health=G.Most=36*(4+Strength)/5;
            G.Party=Id>=0 && C.Look->Party.Contains(Id);
            Guards.Add(G);
        };
        TArray<int32> Members;
        for (int32 I=0; I<C.Look->Village.State.Size; ++I) Members.Add(I);
        for (int32 I=0; I<Recruit::Count; ++I) if (C.Look->Village.Band.Joined[I]) Members.Add(Recruit::First+I);
        for (int32 Id : Members)
        {
            const bool Party=C.Look->Party.Contains(Id);
            Enroll(Party ? nullptr : Member(Id,Post()),Id,C.Calling(Id),C.WorkerName(Id),Level+(Id>=Recruit::First ? 3 : 0));
        }
        auto Friend=[&](const FString& Name,const FString& Folk,int32 Strength){
            const int32 Job=1+Guards.Num()%2*3;
            Enroll(Person(Post(),Job,Folk,Job),INDEX_NONE,Job,Name,Strength);
        };
        for (int32 F=0; F<Realms::Kingdoms; ++F)
            for (int32 I=0; I<R.Help[F]; ++I) Friend(Guild_(F),FString::Printf(TEXT("Hand%d"),(F+I*3)%8),R.Level);
        for (int32 I=0; I<FMath::Min(4,World().Power[Realms::You].Army/8); ++I) Friend(TEXT("Hired soldier"),FString::Printf(TEXT("Hand%d"),(I*5+1)%8),Level);
        if (C.Look->Village.State.Restored(Briar::Watchtower))
            for (int32 I=0; I<2; ++I) Friend(TEXT("Tower watch"),FString::Printf(TEXT("Hand%d"),I*4+3),Level+1);
    }

    void Send(int32 Index)
    {
        const auto& W=Waves[Index];
        const auto All=Targets();
        auto Near=All.FilterByPredicate([&](int32 I){ return FVector::Dist2D(C.Front(I),C.Front(Aims[Index]))<4200; });
        if (Near.IsEmpty()) Near.Add(Aims[Index]);
        int32 N=0;
        for (int32 Rank=0; Rank<3; ++Rank)
            for (int32 I=0; I<W.Count[Rank]; ++I,++N)
            {
                const int32 Species=Beast::Soldier(Realm,Rank);
                FVector At=C.Square+Entries[Index]+FVector((N%4-1.5)*130,(N/4-1)*130,0);
                C.Ground(At,500);
                FActorSpawnParameters Params;
                Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
                auto* Body=C.GetWorld()->SpawnActor<AMonster>(At+FVector(0,0,Beast::Species[Species].Half+4),FRotator::ZeroRotator,Params);
                if (!Body || !Body->Init(Species,W.Level))
                {
                    if (Body) Body->Destroy();
                    --Total;
                    continue;
                }
                Body->bRaider=true;
                C.Pack.Add(Body);
                FRaider R;
                R.Body=Body;
                R.Wave=Index;
                R.Site=Near[N/2%Near.Num()];
                R.Lane=(N%3-1)*70;
                R.Last=Body->GetActorLocation();
                R.Thief=N%2==0;
                Thieves+=R.Thief;
                if (Rank==2)
                {
                    TArray<FVector> Way;
                    if (C.FindWay(Entries[Index],Step(Briar::Guild),Way)) R.Site=Briar::Guild;
                    // Nobody burns the hall, so its captain comes for the stores.
                    if (R.Site==Briar::Guild && !R.Thief) { R.Thief=true; ++Thieves; }
                }
                Route(R,Step(R.Site));
                R.Path.Add(C.Front(R.Site)+FVector(-190,(N%5-2)*80,0));
                Raiders.Add(MoveTemp(R));
            }
    }

    void Route(FRaider& R,FVector Goal)
    {
        R.Path.Reset();
        R.Step=0;
        R.Stuck=0;
        if (!C.FindWay(R.Body->GetActorLocation()-C.Square,Goal,R.Path)) R.Path={Goal};
    }

    bool HeroOut() const { return C.RoomIndex==INDEX_NONE && C.Dying<=0 && C.Health>0; }
    AActor* PreyOf(const FRaider& R) const
    {
        if (R.Prey==Heir) return HeroOut() ? C.Hero.Get() : nullptr;
        return Guards.IsValidIndex(R.Prey) && !Guards[R.Prey].Down ? Guards[R.Prey].Body.Get() : nullptr;
    }

    void Choose(FRaider& R)
    {
        const FVector Here=R.Body->GetActorLocation();
        double Best=R.Mood==Flee ? 260 : R.Prey==INDEX_NONE ? 720 : 1000;
        const int32 Old=R.Prey;
        R.Prey=INDEX_NONE;
        auto Try=[&](int32 Id,const AActor* Who,int32 Most){
            int32 Crowd=0;
            for (const auto& O : Raiders) Crowd+=&O!=&R && O.Prey==Id && O.Body.IsValid() && O.Body->Combat.Health;
            if (Crowd>=Most) return;
            const double Gap=FVector::Dist2D(Here,Who->GetActorLocation())-(Id==Old ? 150 : 0);
            if (Gap>=Best || !R.Body->CanSee(Who)) return;
            Best=Gap;
            R.Prey=Id;
        };
        if (HeroOut()) Try(Heir,C.Hero,3);
        for (int32 I=0; I<Guards.Num(); ++I) if (!Guards[I].Down && Guards[I].Body.IsValid()) Try(I,Guards[I].Body.Get(),2);
    }

    void Strike(FGuard& G,int32 Damage)
    {
        G.Health=FMath::Max(0,G.Health-Damage);
        if (G.Health) { G.Body->Flinch(); return; }
        G.Down=true;
        if (G.Id>=0) C.FallenMembers.Add(G.Id);
        if (G.Party)
        {
            // Followers belong to the village walk, which drops them once they leave the party.
            const auto At=G.Body->GetActorLocation();
            C.Look->Party.Remove(G.Id);
            G.Body=Member(G.Id,At);
        }
        G.Body->Fall();
        C.CombatNote=G.Name+TEXT(" is down");
        C.NoteTime=3;
    }

    void Move(FRaider& R,float Delta)
    {
        auto* Body=R.Body.Get();
        if (!Body->Combat.Health)
        {
            if (!R.Counted)
            {
                R.Counted=true;
                ++Felled;
            }
            Body->Obey(Delta,Body->GetActorLocation(),nullptr);
            return;
        }
        if ((R.Look-=Delta)<=0)
        {
            R.Look=.5f;
            Choose(R);
        }
        if (auto* Prey=PreyOf(R))
        {
            const int32 Damage=Body->Obey(Delta,Prey->GetActorLocation(),Prey);
            if (Damage>0 && R.Prey!=Heir) Strike(Guards[R.Prey],Damage);
            else if (Damage>0) Wound(Body,Damage);
            Unstick(R,Delta,FVector::Dist2D(Prey->GetActorLocation(),Body->GetActorLocation())>Body->Kind().Reach);
            return;
        }
        const FVector Here=Body->GetActorLocation();
        if (R.Mood==Work)
        {
            Body->Obey(Delta,Here,nullptr);
            if ((R.Busy-=Delta)>0) return;
            if (R.Thief) R.Loaded=true;
            else Ignite(R.Site);
            Turn(R);
            return;
        }
        if (R.Step>=R.Path.Num())
        {
            if (R.Mood==Come)
            {
                R.Mood=Work;
                R.Busy=R.Thief ? 9 : 6;
                return;
            }
            R.Mood=Gone;
            Escaped+=R.Loaded;
            Drop(R);
            return;
        }
        FVector Goal=C.Square+R.Path[R.Step];
        if (R.Step+1<R.Path.Num()) Goal+=FRotator(0,90,0).RotateVector((Goal-Here).GetSafeNormal2D())*R.Lane;
        if (FVector::Dist2D(Goal,Here)<130) ++R.Step;
        Body->Obey(Delta,Goal,nullptr);
        Unstick(R,Delta,true);
    }
    void Turn(FRaider& R)
    {
        R.Mood=Flee;
        Route(R,Entries[R.Wave]);
    }
    void Unstick(FRaider& R,float Delta,bool Walking)
    {
        const FVector Here=R.Body->GetActorLocation();
        if (!Walking || FVector::Dist2D(Here,R.Last)>60)
        {
            R.Last=Here;
            R.Stuck=0;
            return;
        }
        if ((R.Stuck+=Delta)<2.5f) return;
        R.Stuck=0;
        if (R.Prey!=INDEX_NONE)
        {
            R.Prey=INDEX_NONE;
            R.Look=2;
            Route(R,R.Mood==Flee ? Entries[R.Wave] : Step(R.Site));
            return;
        }
        if (R.Path.IsEmpty()) return;
        // A fence they can't get round: put them back on the road.
        R.Step=FMath::Min(R.Step,R.Path.Num()-1);
        FVector At=C.Square+R.Path[R.Step];
        C.Ground(At);
        R.Body->SetActorLocation(At+FVector(0,0,R.Body->Kind().Half+4),false,nullptr,ETeleportType::TeleportPhysics);
    }
    void Wound(const AMonster* By,int32 Damage)
    {
        Damage=C.Boons.Incoming(Damage,By->Ailments.Amount[Spells::Weaken]);
        if (Damage<=0 || C.Dying>0) return;
        C.Health=FMath::Max(0,C.Health-Damage);
        if (C.Health) C.Hero->Flinch();
        else C.Collapse();
    }
    void Drop(FRaider& R)
    {
        if (auto* Body=R.Body.Get())
        {
            if (C.Foe==Body) C.Foe=nullptr;
            C.Pack.Remove(Body);
            Body->Destroy();
        }
        R.Body=nullptr;
    }

    /** Where a building catches: along its front wall and wherever its roof really is. */
    TArray<FVector> Tinder(int32 Site) const
    {
        const FVector Front=C.Front(Site);
        constexpr int32 Across=5, Deep=20;
        constexpr double Lane=125, Pace=35;
        double Top[Across][Deep]={};
        TArray<USceneComponent*> Parts;
        C.VillageRoot->GetChildrenComponents(true,Parts);
        for (auto* Part : Parts)
        {
            auto* Mesh=Cast<UProceduralMeshComponent>(Part);
            const auto* Section=Mesh && Mesh->IsVisible() ? Mesh->GetProcMeshSection(0) : nullptr;
            if (!Section) continue;
            const auto Move=Mesh->GetComponentTransform().GetRelativeTransform(C.VillageRoot->GetComponentTransform());
            const FBox Bounds=Section->SectionLocalBox.TransformBy(Move).ShiftBy(-Front);
            if (Bounds.GetSize().GetMax()>2400 || Bounds.Max.X<-80 || Bounds.Min.X>640 || Bounds.Max.Y<-260 || Bounds.Min.Y>260) continue;
            for (int32 I=0; I+2<Section->ProcIndexBuffer.Num(); I+=3)
            {
                FVector P[3];
                for (int32 J=0; J<3; ++J) P[J]=Move.TransformPosition(Section->ProcVertexBuffer[Section->ProcIndexBuffer[I+J]].Position)-Front;
                const double Area=(P[1].X-P[0].X)*(P[2].Y-P[0].Y)-(P[2].X-P[0].X)*(P[1].Y-P[0].Y);
                if (FMath::Abs(Area)<1) continue;
                const FBox Face(P,3);
                for (int32 L=0; L<Across; ++L)
                {
                    const double Y=(L-Across/2)*Lane;
                    if (Y<Face.Min.Y || Y>Face.Max.Y) continue;
                    for (int32 D=FMath::Max(0,FMath::CeilToInt32((Face.Min.X+80)/Pace)); D<Deep && D*Pace-80<=Face.Max.X; ++D)
                    {
                        const double X=D*Pace-80;
                        const double U=((X-P[0].X)*(P[2].Y-P[0].Y)-(P[2].X-P[0].X)*(Y-P[0].Y))/Area;
                        const double V=((P[1].X-P[0].X)*(Y-P[0].Y)-(X-P[0].X)*(P[1].Y-P[0].Y))/Area;
                        if (U>=0 && V>=0 && U+V<=1) Top[L][D]=FMath::Max(Top[L][D],P[0].Z+U*(P[1].Z-P[0].Z)+V*(P[2].Z-P[0].Z));
                    }
                }
            }
        }
        TArray<FVector> Spots;
        for (int32 L=0; L<Across; ++L)
        {
            const double Y=(L-Across/2)*Lane;
            int32 Eave=0;
            while (Eave<Deep && Top[L][Eave]<230) ++Eave;
            if (Eave==Deep) continue;
            const double Edge=Eave*Pace-80;
            Spots.Add({Edge-30,Y,L%2 ? 150. : 5.});
            for (int32 D=Eave+1+L%2; D<Deep; D+=5)
                if (Top[L][D]>230) Spots.Add({D*Pace-80,Y,Top[L][D]-15});
        }
        if (Spots.IsEmpty()) Spots={{-60,-120,5},{-60,0,5},{-60,120,5}};
        return Spots;
    }
    /** A lick of flame built of blocks, or a puff of smoke. */
    static UProceduralMeshComponent* Blocks(USceneComponent* Parent,FVector At,int32 Seed,int32 Height,bool bSmoke)
    {
        FRandomStream Dice(Seed*7919+17);
        TArray<FVector> Points, Normals;
        TArray<int32> Order;
        TArray<FLinearColor> Paint;
        const auto Block=[&](FVector Mid,double Half,FLinearColor Color)
        {
            for (int32 Axis=0; Axis<3; ++Axis) for (int32 Side=-1; Side<=1; Side+=2)
            {
                FVector N(0), U(0), V(0);
                N[Axis]=Side; U[(Axis+1)%3]=Half; V[(Axis+2)%3]=Half*Side;
                const int32 First=Points.Num();
                Points.Append({Mid+N*Half-U-V,Mid+N*Half+U-V,Mid+N*Half+U+V,Mid+N*Half-U+V});
                for (int32 I=0; I<4; ++I) { Normals.Add(N); Paint.Add(Color); }
                Order.Append({First,First+2,First+1,First,First+3,First+2});
            }
        };
        if (bSmoke)
            for (int32 I=0; I<4; ++I)
            {
                const float Shade=Dice.FRandRange(.035f,.09f);
                Block({Dice.FRandRange(-26.f,26.f),Dice.FRandRange(-26.f,26.f),Dice.FRandRange(-20.f,20.f)},Dice.FRandRange(18.f,30.f),{Shade,Shade*.92f,Shade*.9f});
            }
        else
        {
            const FLinearColor Heat[]={{1.f,.24f,.012f},{.85f,.085f,.004f},{.5f,.022f,.002f}};
            double Z=0;
            for (int32 I=0; I<Height; ++I)
            {
                const double Half=26*(1-double(I)/(Height+1))+3;
                Z+=Half;
                Block({Dice.FRandRange(-8.f,8.f),Dice.FRandRange(-10.f,10.f),Z},Half,Heat[FMath::Min(2,I*3/Height)]);
                Block({Dice.FRandRange(-16.f,16.f),Dice.FRandRange(-1.f,1.f)*Half*1.3,Z+Half*.4},Half*.6,Heat[FMath::Min(2,I*3/Height+1)]);
                Z+=Half*.8;
            }
        }
        auto* Mesh=NewObject<UProceduralMeshComponent>(Parent->GetOwner());
        Mesh->SetupAttachment(Parent);
        Mesh->SetRelativeLocation(At);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCastShadow(false);
        Mesh->RegisterComponent();
        Mesh->CreateMeshSection_LinearColor(0,Points,Order,Normals,{},{},{},{},Paint,{},false,false);
        Mesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Voxel.M_Voxel")));
        return Mesh;
    }

    void Ignite(int32 Site)
    {
        if (Site==Briar::Guild || !C.VillageRoot) return;
        for (const auto& F : Fires) if (F.Site==Site && !F.Out) return;
        FFire F;
        F.Site=Site;
        F.Root=NewObject<USceneComponent>(C.VillageRoot->GetOwner());
        F.Root->SetupAttachment(C.VillageRoot);
        F.Root->SetRelativeLocation(C.Front(Site));
        F.Root->RegisterComponent();
        auto* Bright=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"));
        const auto Spots=Tinder(Site);
        for (int32 I=0; I<Spots.Num(); ++I)
            for (int32 Lick=0; Lick<3; ++Lick)
            {
                auto* Flame=Blocks(F.Root,Spots[I]+FVector(0,(Lick-1)*42,0),I*3+Lick,Lick==1 ? 5 : 3,false);
                Flame->SetMaterial(0,Bright);
                F.Flames.Add(Flame);
            }
        for (int32 I=0; I<9; ++I)
        {
            F.Smoke.Add(Blocks(F.Root,Spots[I%Spots.Num()],90+I,0,true));
            F.Vents.Add(Spots[I%Spots.Num()]);
        }
        F.Light=NewObject<UPointLightComponent>(C.VillageRoot->GetOwner());
        F.Light->SetupAttachment(F.Root);
        F.Light->SetRelativeLocation({-180,0,260});
        F.Light->SetIntensity(9000);
        F.Light->SetLightColor(FLinearColor(1.f,.31f,.08f));
        F.Light->SetAttenuationRadius(1100);
        F.Light->SetCastShadows(false);
        F.Light->RegisterComponent();
        Fires.Add(F);
        C.CombatNote=C.SiteName(Site)+TEXT(" is on fire");
        C.NoteTime=4;
    }
    void Quench(FFire& F)
    {
        F.Out=true;
        if (!F.Root) return;
        TArray<USceneComponent*> Parts;
        F.Root->GetChildrenComponents(true,Parts);
        for (auto* Part : Parts) Part->DestroyComponent();
        F.Root->DestroyComponent();
        F.Root=nullptr;
        F.Light=nullptr;
        F.Flames.Reset();
        F.Smoke.Reset();
    }
    FFire* Reachable()
    {
        if (bOver || C.RoomIndex!=INDEX_NONE) return nullptr;
        for (auto& F : Fires)
            if (!F.Out && !F.Burned() && FVector::Dist2D(C.Hero->GetActorLocation(),C.Square+C.Front(F.Site)+FVector(-150,0,0))<330) return &F;
        return nullptr;
    }
    void Burn(float Delta)
    {
        for (auto& F : Fires)
        {
            if (F.Out) continue;
            F.Age+=Delta;
            const float Grown=FMath::Clamp(F.Age/6,.25f,1.f)*(bOver ? FMath::Clamp((EmberSeconds-After)/20,0.f,1.f) : 1);
            for (int32 I=0; I<F.Flames.Num(); ++I)
                F.Flames[I]->SetRelativeScale3D(FVector(1,1,.95+.3*FMath::Sin(F.Age*(6+I%5)+I*2)+.1*FMath::Sin(F.Age*19+I))*Grown);
            for (int32 I=0; I<F.Smoke.Num(); ++I)
            {
                const float Life=FMath::Frac(F.Age*.22f+I/float(F.Smoke.Num()));
                F.Smoke[I]->SetRelativeLocation(F.Vents[I]+FVector(Life*90,Life*Life*150,90+Life*420));
                F.Smoke[I]->SetRelativeScale3D(FVector(FMath::Max(.02f,Grown*FMath::Sin(Life*PI)*(.7f+Life*.6f))));
            }
            if (F.Light) F.Light->SetIntensity(9000*Grown*(.85f+.15f*FMath::Sin(F.Age*11)));
        }
    }

    void Guard(FGuard& G,int32 Index,float Delta)
    {
        if (G.Party && !G.Down)
        {
            const int32 At=C.WalkerIds.Find(G.Id);
            G.Body=At>=0 ? C.Walkers[At].Get() : nullptr;
            return;
        }
        auto* Body=G.Body.Get();
        if (!Body) return;
        if (G.Down) { Body->Animate(Delta,2); return; }
        const FVector Here=Body->GetActorLocation();
        AMonster* Enemy=nullptr;
        double Best=12000, Cheapest=1e9;
        for (const auto& R : Raiders)
        {
            if (R.Mood==Gone || !R.Body.IsValid() || !R.Body->Combat.Health) continue;
            const double Gap=FVector::Dist2D(Here,R.Body->GetActorLocation());
            int32 Crowd=0;
            for (const auto& O : Guards) Crowd+=&O!=&G && !O.Down && O.Hunting==R.Body;
            // They spread out, but nobody walks past a fight to find a fairer one.
            const double Cost=Gap+Crowd*FMath::Min(Gap*.3,500.)-(R.Prey==Index ? 200 : 0);
            if (Gap<12000 && Cost<Cheapest) { Cheapest=Cost; Best=Gap; Enemy=R.Body.Get(); }
        }
        G.Hunting=Enemy;
        auto Skill=Drill[G.Job];
        Skill.Damage=FMath::Max(1,Skill.Damage*(4+C.Look->Level)/10);
        FVector Goal=C.Square+Step(Aims[FMath::Min(Next,Aims.Num()-1)])+FRotator(0,Index*67,0).Vector()*(120+Index%3*110);
        FVector Aim=Here+Body->GetActorForwardVector()*200, Facing=FVector::ZeroVector;
        if (Enemy)
        {
            Aim=Enemy->GetActorLocation();
            Facing=Aim-Here;
            const double Gap=Facing.Size2D(), Reach=Skill.Reach+(Skill.Reach<300 ? Enemy->Kind().Radius : 0);
            if (Gap<=Reach && G.Swing.Attack(Skill,FMath::Min(Gap,double(Skill.Reach)))) Body->StartAttack(Skill);
            Goal=Gap>Reach*.85 ? Aim-Facing.GetSafeNormal2D()*Reach*.7 : Here;
            if (G.Swing.Advance(Delta) && Gap<=Reach+80) Enemy->Strike(Skill.Damage);
        }
        else G.Swing.Advance(Delta);
        if (FVector::Dist2D(Goal,Here)>900)
        {
            if ((G.Plan-=Delta)<=0)
            {
                G.Plan=2;
                G.Path.Reset();
                G.Step=1;
                // A fallen bridge between them.
                G.Cut=!C.FindWay(Here-C.Square,Goal-C.Square,G.Path);
            }
            if (G.Cut) Goal=Here;
            while (G.Path.IsValidIndex(G.Step) && FVector::Dist2D(C.Square+G.Path[G.Step],Here)<120) ++G.Step;
            if (G.Path.IsValidIndex(G.Step)) Goal=C.Square+G.Path[G.Step];
        }
        else G.Plan=0;
        FVector Next_=FMath::VInterpConstantTo(Here,FVector(Goal.X,Goal.Y,Here.Z),Delta,330);
        if (Enemy && Best<900 && C.GetWorld()->LineTraceTestByChannel(Here,Next_,ECC_Visibility,FCollisionQueryParams(NAME_None,false,Enemy))) Next_=Here;
        FVector Foot=Next_-FVector(0,0,102);
        C.Ground(Foot,120);
        Next_.Z=Foot.Z+102;
        const FVector Walked=Next_-Here;
        Body->GetCharacterMovement()->Velocity=Delta>0 ? FVector(Walked.X,Walked.Y,0)/Delta : FVector::ZeroVector;
        if (!Enemy || Best>900) Facing=Walked;
        Body->SetActorLocationAndRotation(Next_,Facing.Size2D()<.5 ? Body->GetActorRotation() :
            FMath::RInterpTo(Body->GetActorRotation(),Facing.GetSafeNormal2D().Rotation(),Delta,12));
        Body->AnimateAttack(Delta,G.Swing,Skill,Aim);
    }

    /** Returns true once nothing is left to show. */
    bool Tick(float Delta)
    {
        Burn(Delta);
        if (bOver)
        {
            After+=Delta;
            for (auto& G : Guards) if (G.Down && G.Body.IsValid()) G.Body->Animate(Delta,2);
            if (After>8) Dismiss();
            return After>EmberSeconds;
        }
        Time+=Delta;
        while (Next<int32(Waves.size()) && Time>=Waves[Next].At)
        {
            Send(Next);
            ++Next;
            C.Notice=FString::Printf(TEXT("The %s come from the %s"),*Guild_(Realm),
                Waves[Next-1].Side==Realms::North ? TEXT("north") : Waves[Next-1].Side==Realms::West ? TEXT("west") : Waves[Next-1].Side==Realms::South ? TEXT("south") : TEXT("east"));
            C.NoticeTime=4;
        }
        for (int32 I=0; I<Guards.Num(); ++I) Guard(Guards[I],I,Delta);
        for (auto& R : Raiders) if (R.Mood!=Gone && R.Body.IsValid()) Move(R,Delta);
        const bool AllIn=Next==int32(Waves.size());
        const float Late=Time-Waves.back().At;
        if (!bRout && AllIn && (Felled*10>=Total*7 || Late>110))
        {
            bRout=true;
            for (auto& R : Raiders) if (R.Body.IsValid() && R.Mood!=Gone && R.Mood!=Flee) Turn(R);
        }
        // The hero rode away and left them to it.
        Away=C.GuildNow().HeroHome ? 0 : Away+Delta;
        if (AllIn && !Standing()) Quiet+=Delta;
        if (Quiet>2.5f || Late>200 || Away>12) Finish();
        return false;
    }

    void Finish()
    {
        auto& W=World();
        const auto* R=W.FindRaid(Raid);
        const auto Now=C.GuildNow();
        int32 Share=Total ? Felled*100/Total : 100;
        if (R && Standing()) Share+=(100-Share)*W.Hope(*R,Now)/140;
        const bool Won=Share>=60;
        TArray<int32> Down=C.FallenMembers;
        int32 Dead=0;
        for (int32 I=0; I<Down.Num(); ++I) Dead+=W.Percent(Won ? 25 : 60);
        TArray<int32> Burned;
        for (const auto& F : Fires) if (F.Burned()) Burned.Add(F.Site);
        const int32 Looted=FMath::Clamp(FMath::Max(Escaped*100/FMath::Max(1,Thieves),30),0,100);
        const auto Outcome=W.Finish(Raid,Now,Share,Burned.Num(),Looted,Dead);
        UE_LOG(LogTemp,Display,TEXT("RAID %d by %s: %d of %d felled, %d fires, %d sacks, %d down, %s"),
            Raid,*Guild_(Realm),Felled,Total,Burned.Num(),Escaped,Down.Num(),Won ? TEXT("won") : TEXT("lost"));
        bOver=true;
        for (auto& Each : Raiders) Drop(Each);
        for (auto& F : Fires) if (Won || !F.Burned()) Quench(F);
        for (const auto& [Person,At] : Neighbours)
            if (Person.IsValid())
            {
                Person->SetActorLocation(At,false,nullptr,ETeleportType::TeleportPhysics);
                Person->GetCharacterMovement()->SetComponentTickEnabled(true);
            }
        Neighbours.Reset();
        for (auto& G : Guards) if (!G.Down && !G.Party && G.Body.IsValid()) G.Body->Destroy();
        C.EndSiege(Outcome,Burned);
    }
    void Dismiss()
    {
        for (auto& G : Guards) if ((G.Down || !G.Party) && G.Body.IsValid()) G.Body->Destroy();
        Guards.Reset();
    }
    void Clear()
    {
        if (IsEngineExitRequested()) return;
        for (auto& R : Raiders) Drop(R);
        for (auto& F : Fires) Quench(F);
        Dismiss();
    }
};

bool ACyradilController::Besieged() const { return Siege && !Siege->bOver; }

int32 ACyradilController::BurningSite() const
{
    if (Siege) for (const auto& F : Siege->Fires) if (!F.Out) return F.Site;
    return INDEX_NONE;
}

void ACyradilController::TickSiege(float Delta)
{
    if (Siege)
    {
        if (Siege->Tick(Delta)) Siege.Reset();
        if (Besieged()) return;
    }
    if (bAway || (Raiding() && GuildNow().HeroHome)) return;
    for (const auto& R : Look->Realms.State.Raids)
        if (R.Here) return StartSiege(R.Id,Delta);
}

void ACyradilController::StartSiege(int32 Id,float Delta)
{
    auto& W=Look->Realms.State;
    const auto* R=W.FindRaid(Id);
    if (!R) return;
    const auto Now=GuildNow();
    if (Muster<=0)
    {
        Muster=MusterSeconds;
        Notice=FString::Printf(TEXT("The %s are at the edge of the village"),*Guild_(R->Realm));
        NoticeTime=6;
    }
    Muster-=Delta;
    const bool Outside=Now.HeroHome && RoomIndex==INDEX_NONE;
    if (!Outside && Muster>0) return;
    Muster=0;
    if (VillageRoot && Now.HeroHome)
    {
        FallenMembers.Reset();
        Siege=MakeShared<FRaidFight>(*this);
        Siege->Begin(*R);
        return;
    }
    Realms::FRaidOutcome Outcome;
    WithGuild([&](Realms::FGuild& G){ Outcome=W.Resolve(Id,G); return true; });
    EndSiege(Outcome,{});
}

// The envoy's desk ------------------------------------------------------------------------------------------------------

void ACyradilController::PlaceEnvoyDesk(USceneComponent* Root)
{
    Voxel::Add(Root,TEXT("Renovation/Desk"),Desk);
    auto* Wall=NewObject<UBoxComponent>(Root->GetOwner());
    Wall->SetupAttachment(Root);
    Wall->SetRelativeLocation(Desk+FVector(0,0,51));
    Wall->SetBoxExtent({56,137,51});
    Wall->SetCollisionProfileName(TEXT("BlockAll"));
    Wall->RegisterComponent();
}

bool ACyradilController::AtEnvoyDesk() const
{
    return RoomIndex==0 && Look->Village.State.Rank()>0 && !AtTable() && FVector::Dist2D(Hero->GetActorLocation(),Desk)<215;
}

void ACyradilController::TickEnvoy(float Delta)
{
    const auto& W=Look->Realms.State;
    const Realms::FLetter* Best=nullptr;
    if (RoomIndex==0 && Look->Village.State.Rank()>0)
        for (const auto& L : W.Letters)
            if (L.Realm>=0 && L.Realm<Realms::Kingdoms && (L.Waiting() || (!L.Read && W.Time-L.Time<Realms::Day)) &&
                (!Best || L.Waiting()>=Best->Waiting())) Best=&L;
    if (!Best || (Visitor.IsValid() && VisitorLetter!=Best->Id))
    {
        if (Visitor.IsValid()) Visitor->Destroy();
        Visitor=nullptr;
        VisitorLetter=0;
        if (!Best) return;
    }
    if (!Visitor.IsValid())
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* Body=GetWorld()->SpawnActor<AHeir>(EnvoySpot,FRotator(0,180,0),Params);
        Body->SetActorEnableCollision(false);
        Body->GetCharacterMovement()->DisableMovement();
        Body->bCreating=false;
        Body->bTalksBack=true;
        auto* Clothes=NewObject<UHeirSave>(Body);
        Clothes->bUnarmed=true;
        Clothes->Folk=FString::Printf(TEXT("Folk%d"),(Best->Realm*3+1)%16);
        Body->Dress(*Clothes);
        Visitor=Body;
        VisitorLetter=Best->Id;
    }
    Visitor->bTalking=AtEnvoyDesk();
    Visitor->Animate(Delta,2);
}

bool ACyradilController::UseRealms()
{
    if (Siege)
        if (auto* Fire=Siege->Reachable())
        {
            Siege->Quench(*Fire);
            Notice=SiteName(Fire->Site)+TEXT(" is safe    ·    The fire is out");
            NoticeTime=3;
            return true;
        }
    if (!AtEnvoyDesk()) return false;
    OpenDiplomacy();
    if (Visitor.IsValid() && bCourt)
    {
        Court.Page=FCourt::Letters;
        Court.Letter=VisitorLetter;
        Diplomacy();
    }
    return true;
}

FString ACyradilController::RealmsPrompt() const
{
    if (Siege && Siege->Reachable()) return TEXT("E   Put out the fire");
    if (!AtEnvoyDesk()) return {};
    if (Visitor.IsValid())
        for (const auto& L : Look->Realms.State.Letters)
            if (L.Id==VisitorLetter) return FString(TEXT("E   Speak with the envoy of "))+UTF8_TO_TCHAR(Realms::NameOf(L.Realm).c_str());
    return TEXT("E   Envoy's desk");
}

// What the screen says --------------------------------------------------------------------------------------------------

class SRealmHerald : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SRealmHerald) {}
    SLATE_END_ARGS()
    void Construct(const FArguments&,ACyradilController* Owner)
    {
        Player=Owner;
        SetVisibility(EVisibility::HitTestInvisible);
        ForceVolatile(true);
    }
    FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
    int32 OnPaint(const FPaintArgs&,const FGeometry& Bounds,const FSlateRect&,FSlateWindowElementList& Out,
        int32 Layer,const FWidgetStyle&,bool) const override
    {
        using namespace Guild;
        const auto* P=Player.Get();
        if (!P || !P->Hero || !P->Look || P->Town || P->Hero->bCreating || P->Busy()) return Layer;
        const float Scale=FMath::Clamp(Bounds.GetLocalSize().Y/750.f,.8f,1.25f);
        const auto Geo=Bounds.MakeChild(Bounds.GetLocalSize()/Scale,FSlateLayoutTransform(Scale));
        const float W=Geo.GetLocalSize().X, H=Geo.GetLocalSize().Y;
        const auto Measure=FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
        auto Box=[&](float X,float Y,float Wide,float High,FLinearColor Tint){
            if (Wide>0 && High>0) FSlateDrawElement::MakeBox(Out,++Layer,Geo.ToPaintGeometry(FVector2f(Wide,High),FSlateLayoutTransform(FVector2f(X,Y))),
                FCoreStyle::Get().GetBrush("WhiteBrush"),ESlateDrawEffect::None,Tint);
        };
        auto Label=[&](const FString& Value,float X,float Y,float Pixels,FLinearColor Tint,float Limit=0){
            auto Style=Font(Pixels);
            auto Extent=Measure->Measure(Value,Style);
            if (Limit>0 && Extent.X>Limit)
            {
                Style=Font(Pixels*Limit/Extent.X);
                Extent=Measure->Measure(Value,Style);
            }
            for (const auto& Shift : {FVector2f(-1,0),FVector2f(1,0),FVector2f(0,-1),FVector2f(0,2),FVector2f(0,0)})
                FSlateDrawElement::MakeText(Out,++Layer,Geo.ToPaintGeometry(FVector2f(Extent.X,Extent.Y),
                    FSlateLayoutTransform(FVector2f(X-Extent.X*.5f+Shift.X,Y-Extent.Y*.5f+Shift.Y))),Value,Style,ESlateDrawEffect::None,Shift.IsZero() ? Tint : Edge);
        };
        int32 ScreenX, ScreenY;
        P->GetViewportSize(ScreenX,ScreenY);
        auto Project=[&](const FVector& World,FVector2D& At){
            if (!ScreenX || !ScreenY || !P->ProjectWorldLocationToScreen(World,At,true)) return false;
            At.X*=W/ScreenX;
            At.Y*=H/ScreenY;
            return At.X>30 && At.Y>90 && At.X<W-30 && At.Y<H-100;
        };
        const auto& State=P->Look->Realms.State;
        FVector2D At;
        if (P->Visitor.IsValid() && P->RoomIndex==0 && Project(P->Visitor->GetActorLocation()+FVector(0,0,142),At))
            for (const auto& L : State.Letters)
                if (L.Id==P->VisitorLetter) Label(FString(TEXT("Envoy of "))+UTF8_TO_TCHAR(Realms::NameOf(L.Realm).c_str()),At.X,At.Y,14,Gold);
        if (const int32 New=State.Unread())
        {
            const FString Value=FString::Printf(TEXT("%d new letter%s"),New,New>1 ? TEXT("s") : TEXT(""));
            const float Y=P->Look->Burdened() ? 146 : 122;
            Box(22,Y,164,27,Brass);
            Box(24,Y+2,160,23,Color(0x3a2734));
            Box(27,Y+4,20,19,Gold);
            Label(TEXT("N"),37,Y+13,13,Edge);
            Label(Value,115,Y+13,14,Gold,126);
        }
        const auto* Siege=P->Besieged() ? P->Siege.Get() : nullptr;
        const auto* Raid=State.NextOnHall();
        for (const auto& R : State.Raids) if (R.Here) Raid=&R;
        if (!Raid && !Siege) return Layer;
        const float Pulse=.5f+.5f*FMath::Sin(P->GetWorld()->GetTimeSeconds()*5);
        const int32 Left=Raid ? Raid->Due-State.Time : 0;
        const bool Close=Siege || (Raid && (Raid->Here || Left<=60));
        const float X=W/2-206, Y=P->Raiding() ? 130 : 18;
        Box(X,Y,412,58,Close ? FMath::Lerp(Color(0x8a2430),Color(0xff6a4a),Pulse) : Color(0xc4553c));
        Box(X+2,Y+2,408,54,Color(0x2a0f18));
        Box(X+2,Y+2,6,54,Color(Realms::Lands[Siege ? Siege->Realm : Raid->Realm].Color));
        if (Siege)
        {
            const int32 Foes=Siege->Standing(), Coming=Siege->Waves.size()-Siege->Next;
            Label(FString::Printf(TEXT("The %s are in Briarwell"),*Guild_(Siege->Realm)),W/2,Y+18,19,Red,390);
            int32 Fires=0;
            for (const auto& F : Siege->Fires) Fires+=!F.Out;
            FString Note=FString::Printf(TEXT("%d raiders here"),Foes);
            if (Coming) Note+=TEXT("    ·    more on the way");
            Note+=FString::Printf(TEXT("    ·    %d defenders up"),Siege->Defenders());
            if (Fires) Note+=FString::Printf(TEXT("    ·    %d on fire"),Fires);
            Label(Note,W/2,Y+41,14,Paper,390);
            if (P->RoomIndex!=INDEX_NONE) return Layer;
            for (const auto& G : Siege->Guards)
            {
                if (G.Down || !G.Body.IsValid() || FVector::Dist2D(G.Body->GetActorLocation(),P->Hero->GetActorLocation())>2400 ||
                    !Project(G.Body->GetActorLocation()+FVector(0,0,128),At)) continue;
                Label(G.Name,At.X,At.Y-9,12,G.Id>=0 ? Green : Color(0x9fd3e6),110);
                Box(At.X-31,At.Y,62,7,Edge);
                Box(At.X-30,At.Y+1,60.f*G.Health/G.Most,5,Color(0x55cc71));
            }
            for (const auto& F : Siege->Fires)
                if (!F.Out && !F.Burned() && Project(P->Square+P->Front(F.Site)+FVector(-60,0,520),At))
                    Label(FString::Printf(TEXT("Burning    %d"),FMath::CeilToInt(BurnSeconds-F.Age)),At.X,At.Y,16,Color(0xff9a4a));
            // Points the way when the nearest of them is out of sight.
            const AMonster* Nearest=nullptr;
            double Best=1e9;
            for (const auto& R : Siege->Raiders)
                if (R.Body.IsValid() && R.Body->Combat.Health)
                    if (const double Gap=FVector::Dist2D(R.Body->GetActorLocation(),P->Hero->GetActorLocation()); Gap<Best) { Best=Gap; Nearest=R.Body.Get(); }
            if (!Nearest || Project(Nearest->GetActorLocation(),At)) return Layer;
            const FVector Toward=Nearest->GetActorLocation()-P->Hero->GetActorLocation();
            const FVector2D Way=FVector2D(Toward.Y,-Toward.X).GetSafeNormal();
            At=FVector2D(W/2,H/2)+Way*FMath::Min((W/2-70)/FMath::Max(FMath::Abs(Way.X),.001),(H/2-130)/FMath::Max(FMath::Abs(Way.Y),.001));
            Box(At.X-48,At.Y-15,96,30,Red);
            Box(At.X-46,At.Y-13,92,26,Color(0x2a0f18));
            Label(FString::Printf(TEXT("Raiders %d m"),int32(Best*.01)),At.X,At.Y,13,Red,86);
            return Layer;
        }
        const FString Who=Guild_(Raid->Realm);
        const FString Where=Raid->Target==Realms::Hall ? FString(TEXT("Briarwell")) : Raid->Target==Realms::Post ? FString(UTF8_TO_TCHAR(Realms::PlaceNamed(Raid->Place))) : FString(TEXT("your caravan"));
        if (Raid->Here)
        {
            Label(TEXT("RAID    ")+Clock(FMath::CeilToInt(P->Muster)),W/2,Y+18,21,Red);
            Label(FString::Printf(TEXT("The %s are at the edge of the village. Get out there"),*Who),W/2,Y+41,14,Paper,390);
            return Layer;
        }
        Label(TEXT("RAID IN    ")+Clock(Left),W/2,Y+18,21,Close ? FMath::Lerp(Red,Paper,Pulse) : Red);
        Label(FString::Printf(TEXT("%d of the %s are coming for %s    ·    N"),Raid->Troops,*Who,*Where),W/2,Y+41,14,Paper,390);
        return Layer;
    }
private:
    TWeakObjectPtr<ACyradilController> Player;
};

TSharedRef<SWidget> ACyradilController::Herald(TSharedRef<SWidget> Under)
{
    return SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
        +SOverlay::Slot()[Under]
        +SOverlay::Slot()[SNew(SRealmHerald,this)];
}

/** Stand-in until the Members crew's version is merged: members leave from the end of the list, and named recruits are spared. */
int32 ACyradilController::LoseFallen(int32 Count, const FString& Cause)
{
    int32 Lost=0;
    for (const int32 Id : FallenMembers)
    {
        if (Lost>=Count) break;
        if (!Crew().People[Members::Slot(Id)].Here) continue;
        BuryMember(Id,Cause);
        ++Lost;
    }
    return Lost<Count ? Lost+LoseMembers(Count-Lost,Cause) : Lost;
}
