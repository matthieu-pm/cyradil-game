#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Habitats.h"
#include "Monster.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"

namespace BeastShow
{
using namespace Beast;

constexpr int32 Lineup[] = {
    Burrdog,SnowHound,Lynx,ShaleGrazer,HollowBoar,GlassStag,ShoreDrake,GlassNewt,GranaryRat,Bellmouth,
    BrothSlime,AntlerBeetle,SeedTick,SaltScorpion,NeedleBee,AshWasp,PaperMoth,ChainKite,Bellbat,MirrorHawk,
    Plover,SaltGull,IronGull,SandSkate,InkEel,SlagCrawler,CoralCrab,PrismCrab,LedgerWraith,Folio,
    MaskSpirit,IceClerk,Rootling,Sentinel,FenLantern,Strawman,Rattle,Skitter,Veil,Regent,
    Bellwether,SnowAlpha,OldMilkstone,SlabCalf,Soloist,DawnStag,TwinwakeMother,RatKing,GreatBass,Stockpot,
    BeetleQueen,BroodTick,SaltKing,NeedleQueen,PowderMoth,KiteMatriarch,OldClapper,MaskThief,BrassGull,OldSlosher,
    SlagMother,Reefback,Postmaster,GrandFolio,LastJudge,HeadClerk,Rootwarden,SandMason,OchreGolem,Hammerman,
    DrumOni,HighWatcher,Ferryman,Vintner,Bastion,AshQueen,CollarNewt,LockEel,BlankGull,Vintner,
    FirstSoldier,FirstSoldier+1,FirstSoldier+2,FirstSoldier+3,FirstSoldier+4,FirstSoldier+5,FirstSoldier+6,FirstSoldier+7,FirstSoldier+8,FirstSoldier+9,
    FirstSoldier+10,FirstSoldier+11,FirstSoldier+12,FirstSoldier+13,FirstSoldier+14,FirstSoldier+15,FirstSoldier+16,FirstSoldier+17,FirstSoldier+18,FirstSoldier+19,
    FirstSoldier+20,FirstSoldier+21,FirstSoldier+22,FirstSoldier+23,FirstSoldier+24,FirstSoldier+25,FirstSoldier+26,FirstSoldier+27,FirstSoldier+28,FirstSoldier+29,
    FirstSoldier+30,FirstSoldier+31,FirstSoldier+32};
constexpr int32 PerPage = 10, Pages = (UE_ARRAY_COUNT(Lineup)+PerPage-1)/PerPage;
constexpr int32 Titanic[] = {RimeAuditor,KiteMother,CloudRay,Archivore,WalkingKiln};

void Snap(const FString& Name) { FScreenshotRequest::RequestScreenshot(Name+TEXT(".png"),true,false); }

struct FStage
{
    FVector Arena;
    TArray<TWeakObjectPtr<AMonster>> Cast;
    TArray<TWeakObjectPtr<AActor>> Decoys;
    double Frames = 0, Seconds = 0, Worst = 0;
    int32 Hits = 0;
    float Clock = 0;

    AActor* Decoy(UWorld* World, FVector At)
    {
        auto* Made = World->SpawnActor<AActor>();
        auto* Pivot = NewObject<USceneComponent>(Made);
        Made->SetRootComponent(Pivot);
        Pivot->RegisterComponent();
        Made->SetActorLocation(At);
        Decoys.Add(Made);
        return Made;
    }
    void Clear()
    {
        for (auto& Each : Cast) if (Each.IsValid()) Each->Destroy();
        for (auto& Each : Decoys) if (Each.IsValid()) Each->Destroy();
        Cast.Reset();
        Decoys.Reset();
    }
} Scene;
}

/**
 * Shows every creature idle, running and striking, or only one page of ten with -BeastsPage=N. With -BeastsFights it tests
 * targets, bolts and a full pack instead, and with -BeastsBosses every world boss's rites and helpers.
 */
void ACyradilController::SmokeBeasts(float Delta)
{
    using namespace Beast;
    using namespace BeastShow;
    enum { Setup, Gallery = 10, Choice = 1000, Archery = 1100, Bosses = 1200, Crowd = 1500, Done = 1600 };
    auto* World = GetWorld();
    const auto Conjure=[&](int32 Id, int32 Level, FVector At) {
        Ground(At,300);
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        auto* Beast = World->SpawnActor<AMonster>(At+FVector(0,0,Species[Id].Half+4),FRotator(0,180,0),Params);
        checkf(Beast && Beast->Init(Id,Level),TEXT("%hs does not load"),Species[Id].Name);
        Scene.Cast.Add(Beast);
        return Beast;
    };
    const auto Stand=[&](FVector At) {
        Ground(At,300);
        Hero->SetActorLocation(At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
    };
    const auto Next=[&](int32 Step) { SmokeStep = Step; SmokeTime = 0; Scene.Clock = 0; };
    SmokeTime += Delta;
    Scene.Clock += Delta;
    const int32 Step = SmokeStep;
    if (Step==Setup)
    {
        if (SmokeTime<2) return;
        StartHeir();
        bConfirmReplacement = true;
        EnterHall();
        Look->Level = 90;
        Look->Validate();
        Travel(INDEX_NONE);
        Dens.Reset();
        Hero->Distance = 1500;
        return Next(1);
    }
    if (Step==1)
    {
        if (SmokeTime<1) return;
        // The flattest open field in the vale.
        double Best = 1e9;
        for (int32 X=-14000; X<=14000; X+=1000)
            for (int32 Y=-14000; Y<=14000; Y+=1000)
            {
                const FVector Middle = Square+FVector(X,Y,0);
                double Low = 1e9, High = -1e9;
                int32 Blocked = 0, Missing = 0;
                for (int32 A=0; A<24; ++A)
                {
                    FVector At = Middle+FRotator(0,A*45,0).Vector()*(500+A/8*550);
                    const double Before = At.Z += .123;
                    Ground(At,900);
                    Missing += At.Z==Before;
                    Low = FMath::Min(Low,At.Z);
                    High = FMath::Max(High,At.Z);
                    Blocked += World->OverlapBlockingTestByChannel(At+FVector(0,0,260),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeSphere(200));
                }
                if (Missing || Low<Square.Z-60) continue;
                const double Score = High-Low+Blocked*60;
                if (Score>=Best) continue;
                Best = Score;
                Scene.Arena = Middle;
            }
        Ground(Scene.Arena,900);
        UE_LOG(LogTemp,Display,TEXT("BEASTS arena %s, score %.0f"),*(Scene.Arena-Square).ToString(),Best);
        int32 Only = 0;
        FParse::Value(FCommandLine::Get(),TEXT("BeastsPage="),Only);
        return Next(FParse::Param(FCommandLine::Get(),TEXT("BeastsBosses")) ? int32(Bosses) :
            FParse::Param(FCommandLine::Get(),TEXT("BeastsFights")) ? int32(Choice) : Gallery+Only*4);
    }
    if (Step>=Gallery && Step<Gallery+Pages*4)
    {
        const int32 Page = (Step-Gallery)/4, Phase = (Step-Gallery)%4;
        const int32 Count = FMath::Min<int32>(PerPage,UE_ARRAY_COUNT(Lineup)-Page*PerPage);
        const auto Place=[&](int32 I) { return Scene.Arena+FVector(210-I/5*430,(I%5-2)*330.,0); };
        if (Phase==0)
        {
            Scene.Clear();
            Hero->Distance = 1450;
            Stand(Scene.Arena+FVector(-60,0,0));
            Hero->SetActorHiddenInGame(true);
            for (int32 I=0; I<Count; ++I)
            {
                auto* Beast = Conjure(Lineup[Page*PerPage+I],50,Place(I));
                Scene.Decoy(World,Beast->GetActorLocation()+FVector(-3300,0,0));
            }
            return Next(Step+1);
        }
        for (int32 I=0; I<Scene.Cast.Num(); ++I)
        {
            auto* Beast = Scene.Cast[I].Get();
            AActor* Decoy = Scene.Decoys[I].Get();
            const auto& Kind = Beast->Kind();
            // The bait runs ahead of it, then lets itself be caught.
            if (Phase==2) Decoy->SetActorLocation(Beast->GetActorLocation()+FVector(-Kind.Reach-160,0,0));
            if (Phase==3) Decoy->SetActorLocation(Beast->GetActorLocation()+FVector(-Kind.Reach*.7,0,0));
            if (Phase==2 && !Beast->Combat.Engaged) Beast->Strike(1);
            AActor* Bait[] = {Decoy};
            for (const auto& Blow : Beast->Update(Delta,Bait)) Scene.Hits += Blow.Who==Decoy && Blow.Damage>0;
            if (Phase==3 && Scene.Clock-Delta<.05f) { Beast->Combat.Swing = 0; Beast->Combat.Cooldown = 0; }
        }
        static const TCHAR* Names[] = {TEXT(""),TEXT("Idle"),TEXT("Run"),TEXT("Attack")};
        const float At = Phase==1 ? 1.f : Phase==2 ? .55f : .5f;
        if (SmokeTime-Delta<At && SmokeTime>=At) Snap(FString::Printf(TEXT("Beasts%02d%s"),Page,Names[Phase]));
        if (SmokeTime<(Phase==3 ? 1.5f : At+.12f)) return;
        if (Phase==3)
        {
            checkf(Scene.Hits>=Count/2,TEXT("Page %d landed only %d blows"),Page,Scene.Hits);
            Scene.Hits = 0;
            if (Page+1==Pages || FCString::Strifind(FCommandLine::Get(),TEXT("BeastsPage="))) return Next(Done);
        }
        return Next(Step+1);
    }
    if (Step==Choice)
    {
        // Three to choose from: the nearest first, then whoever hurts it.
        Scene.Clear();
        Hero->SetActorHiddenInGame(false);
        auto* Beast = Conjure(OchreGolem,40,Scene.Arena);
        const FVector Here = Beast->GetActorLocation();
        Scene.Decoy(World,Here+FVector(0,250,0));
        Scene.Decoy(World,Here+FVector(0,-420,0));
        Scene.Decoy(World,Here+FVector(2700,0,0));
        return Next(Step+1);
    }
    if (Step==Choice+1)
    {
        auto* Beast = Scene.Cast[0].Get();
        AActor* Bait[] = {Scene.Decoys[0].Get(),Scene.Decoys[1].Get(),Scene.Decoys[2].Get()};
        static TSet<int32> Hit;
        for (const auto& Blow : Beast->Update(Delta,Bait))
            for (int32 I=0; I<3; ++I) if (Blow.Who==Bait[I]) Hit.Add(I);
        if (SmokeTime<1.3f) return;
        if (SmokeTime-Delta<1.3f)
        {
            check(Beast->GetActorForwardVector().Y>.6f);
            Beast->Strike(900,Bait[1]);
        }
        if (SmokeTime<4) return;
        checkf(Beast->GetActorForwardVector().Y<-.6f && !Hit.Contains(2),TEXT("It ignores whoever hurts it"));
        // With nobody left it goes home and heals.
        Beast->Update(Delta,MakeArrayView(Bait+2,1));
        check(!Beast->Combat.Engaged && Beast->Combat.Health==Beast->Combat.Stats.Health);
        UE_LOG(LogTemp,Display,TEXT("BEASTS targets ok"));
        // Given a new post it walks there.
        Beast->March(Beast->GetActorLocation()+FVector(700,0,0));
        return Next(Step+1);
    }
    if (Step==Choice+2)
    {
        auto* Beast = Scene.Cast[0].Get();
        Beast->Update(Delta,{});
        if (SmokeTime<5) return;
        checkf(Beast->GetActorLocation().X>Scene.Arena.X+480,TEXT("It never marched: %s"),*(Beast->GetActorLocation()-Scene.Arena).ToString());
        Scene.Clear();
        return Next(Archery);
    }
    if (Step>=Archery && Step<Archery+4)
    {
        // Stand still and be hit, step aside and be missed, hide behind a wall and be safe.
        const int32 Phase = Step-Archery;
        static bool bLoosed;
        static TWeakObjectPtr<AActor> Wall;
        if (SmokeTime<=Delta)
        {
            Stand(Scene.Arena);
            Hero->Distance = 1500;
            Health = Look->Effective().MaxHealth();
            auto* Beast = Summon(Soldier(Phase==3 ? 5 : 0,1),20,Scene.Arena+FVector(0,620,0));
            Beast->Combat.Engaged = true;
            bLoosed = false;
            return;
        }
        auto* Archer = Pack[0].Get();
        if (!bLoosed && Archer->Combat.Swing>0 && Archer->Combat.Swing<SwingSeconds-Archer->Kind().Contact-.06f)
        {
            bLoosed = true;
            Snap(FString::Printf(TEXT("BeastsArcher%d"),Phase));
            if (Phase==1) Stand(Scene.Arena+FVector(190,0,0));
            if (Phase==2)
            {
                Wall = World->SpawnActor<AActor>();
                auto* Box = NewObject<UBoxComponent>(Wall.Get());
                Wall->SetRootComponent(Box);
                Box->SetBoxExtent(FVector(200,10,200));
                Box->SetCollisionProfileName(TEXT("BlockAll"));
                Box->RegisterComponent();
                Wall->SetActorLocation(Hero->GetActorLocation()+FVector(0,110,0));
            }
            Scene.Clock = 0;
        }
        if (!bLoosed || Scene.Clock<.95f) return;
        const bool Hurt = Health<Look->Effective().MaxHealth();
        checkf(Hurt==(Phase==0 || Phase==3),TEXT("Archer test %d: %s"),Phase,Hurt ? TEXT("hit") : TEXT("missed"));
        if (Wall.IsValid()) Wall->Destroy();
        if (Phase==3) UE_LOG(LogTemp,Display,TEXT("BEASTS bolts ok"));
        return Next(Phase==3 ? int32(Crowd) : Step+1);
    }
    if (Step>=Bosses && Step<Bosses+2*int32(UE_ARRAY_COUNT(Titanic)))
    {
        const int32 Which = (Step-Bosses)/2;
        static int32 Before;
        static bool bInside, bShot;
        static const FRite* Watched;
        static int32 Seen;
        static int32 Dodged, Caught, Called;
        if ((Step-Bosses)%2==0)
        {
            Stand(Scene.Arena+FVector(-420,0,0));
            Hero->Distance = 2600;
            auto* Beast = Summon(Titanic[Which],Species[Titanic[Which]].First,Scene.Arena);
            Beast->Combat.Engaged = true;
            Health = Before = 100000;
            Watched = nullptr;
            Seen = 0;
            bShot = false;
            return Next(Step+1);
        }
        auto* Beast = Pack[0].Get();
        const auto* Omen = Beast->Omen();
        if (SmokeTime-Delta<1 && SmokeTime>=1) Snap(FString::Printf(TEXT("Boss%dStand"),Which));
        if (Omen && Omen!=Watched)
        {
            Watched = Omen;
            Scene.Clock = 0;
            bShot = false;
            bInside = Seen&1;
            Before = Health;
        }
        if (Watched && Omen && !bShot && Scene.Clock>Watched->Warn*.75f)
        {
            bShot = true;
            Snap(FString::Printf(TEXT("Boss%dRite%d"),Which,Seen));
            // Every other time somebody steps well out of the way.
            if (!bInside && Watched->Deed!=Call)
            {
                const FVector Way = Beast->GetActorForwardVector();
                Stand(Watched->Deed==Charge ? Beast->GetActorLocation()+Way*400+FVector(-Way.Y,Way.X,0)*(Watched->Breadth+320) :
                    Beast->GetActorLocation()-Way*(Watched->Range+500));
                Before = Health;
            }
        }
        if (Watched && !Omen && Scene.Clock>Watched->Warn+.9f)
        {
            if (Watched->Deed==Call)
            {
                checkf(Pack.Num()>=1+Watched->Count,TEXT("Nobody answered %s"),*Beast->Title());
                ++Called;
                for (int32 I=Pack.Num()-1; I>0; --I) Pack[I]->Combat.Health = 0;
            }
            else (Before-Health>=Beast->Combat.Stats.Damage*Watched->Percent/100 ? Caught : Dodged)++;
            Watched = nullptr;
            ++Seen;
            Stand(Beast->GetActorLocation()+FVector(-430,0,0));
        }
        const bool Calls = Which!=2;
        if ((Seen<4 || (Calls && Called<=Which-(Which>2))) && SmokeTime<34) return;
        UE_LOG(LogTemp,Display,TEXT("BEASTS %s: %d rites seen; so far %d caught, %d dodged, %d called"),*Beast->Title(),Seen,Caught,Dodged,Called);
        checkf(Seen>=3,TEXT("%s is too quiet"),*Beast->Title());
        if (Which+1==UE_ARRAY_COUNT(Titanic)) check(Caught>=5 && Dodged>=5 && Called>=4);
        return Next(Which+1==UE_ARRAY_COUNT(Titanic) ? int32(Done) : Step+1);
    }
    if (Step==Crowd)
    {
        for (auto& Beast : Pack) Beast->Destroy();
        Pack.Reset();
        Dens.Reset();
        Foe = nullptr;
        Stand(Scene.Arena);
        Hero->Distance = 2300;
        Health = 1000000;
        Scene.Frames = Scene.Seconds = Scene.Worst = 0;
        return Next(Crowd+1);
    }
    if (Step==Crowd+1 || Step==Crowd+3)
    {
        if (SmokeTime<2) return;
        ++Scene.Frames;
        Scene.Seconds += Delta;
        Scene.Worst = FMath::Max<double>(Scene.Worst,Delta);
        if (SmokeTime<7) return;
        int32 Pieces = 0;
        for (auto& Beast : Pack)
        {
            TArray<USceneComponent*> All;
            Beast->GetRootComponent()->GetChildrenComponents(true,All);
            Pieces += All.Num();
        }
        UE_LOG(LogTemp,Display,TEXT("BEASTS %d awake with %d pieces: %.1f ms a frame, worst %.1f"),Pack.Num(),Pieces,
            1000*Scene.Seconds/Scene.Frames,1000*Scene.Worst);
        if (Step==Crowd+3)
        {
            check(Pack.Num()==MostAwake);
            Snap(TEXT("BeastsCrowd"));
            return Next(Done);
        }
        return Next(Step+1);
    }
    if (Step==Crowd+2)
    {
        for (int32 I=0; I<MostAwake; ++I)
        {
            auto& Den = Dens.AddDefaulted_GetRef();
            Den.Species = Lineup[I*3];
            Den.Level = 50;
            Den.At = Scene.Arena+FRotator(0,I*360.f/MostAwake,0).Vector()*(500+I%3*260);
            Den.bOnce = true;
        }
        Scene.Frames = Scene.Seconds = Scene.Worst = 0;
        return Next(Step+1);
    }
    if (Step==Done && SmokeTime>1)
    {
        UE_LOG(LogTemp,Display,TEXT("PASS every creature, target, bolt, rite and a full pack"));
        FPlatformMisc::RequestExit(false);
        SmokeStep = Done+1;
    }
}
#endif
