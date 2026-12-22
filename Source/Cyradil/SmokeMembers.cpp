#include "Smoke.h"
#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Kismet/GameplayStatics.h"
#include "Monster.h"
#include "UnrealClient.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "Misc/App.h"
#include "Widgets/Input/SButton.h"

namespace
{
/** Frame times of one stretch of the run, in milliseconds. */
struct FFrames
{
    TArray<float> Each;
    void Add() { Each.Add(float(FApp::GetDeltaTime()*1000)); }
    void Tell(const TCHAR* Name)
    {
        if (Each.IsEmpty()) return;
        Each.Sort();
        float Sum = 0;
        for (float One : Each) Sum += One;
        UE_LOG(LogTemp,Display,TEXT("MEMBERS FRAME PASS %s: %d frames, mean %.1f ms, median %.1f, 95th %.1f, worst %.1f"),Name,Each.Num(),Sum/Each.Num(),
            Each[Each.Num()/2],Each[Each.Num()*95/100],Each.Last());
    }
};
FFrames Quiet, Marching, Fighting;

/** Without what Sync works out again after every load. */
Members::FState Kept(Members::FState State)
{
    for (auto& P : State.People) P.Works = P.Follows = P.InRaid = false;
    return State;
}
}

void ACyradilController::SmokeMembers(float Delta)
{
    using namespace Members;
    static float Wait = 2;
    static int32 Shot = 0, Fallen = INDEX_NONE, Deaths = 0, Angriest = 0;
    static TMap<int32,FVector> Stood;
    static FVector Away;
    static float Clock = 0;
    if (SmokeStep==17) Quiet.Add();
    if (SmokeStep==22) Marching.Add();
    if (SmokeStep>=24 && Raid.Stage==Fight) Fighting.Add();
    // The hero is only here to give orders.
    if (Raiding() && SmokeStep<35) Health = Look->Effective().MaxHealth();
    // Orders wait until the picture before them is taken.
    static TFunction<void()> After;
    if (After)
    {
        After();
        After = nullptr;
    }
    SmokeTime += Delta;
    if (SmokeTime<Wait) return;
    SmokeTime = 0;
    Wait = .7f;
    auto Press = [this](const FKey& Key) {
        for (auto Event : {IE_Pressed,IE_Released})
            InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,FInputDeviceId::CreateFromInternalId(0),Key,Event,FPlatformTime::Cycles64()));
        // Keys are read once a frame; read these now, so their effect can be checked at once.
        TickPlayerInput(0,false);
        checkf(GetWorld()->GetGameViewport()->ViewModeIndex==VMI_Lit,TEXT("%s changed the view mode"),*Key.ToString());
    };
    auto Click = [this](FString Name) {
        auto Button = FindControl(Overlay.ToSharedRef(),FName(*Name));
        checkf(Button,TEXT("Missing guild button %s"),*Name);
        Button->SimulateClick();
    };
    auto Snap = [](const TCHAR* Name) { FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Members%02d%s.png"),++Shot,Name),true,false); };
    auto Finish = [this] { for (int32 K=0; K<60 && !Crew().Out.empty(); ++K) AdvanceMembers(15); check(Crew().Out.empty()); };
    auto& G = Look->Village.State;
    switch (SmokeStep++)
    {
    case 0:
    {
        StartHeir();
        bConfirmReplacement = true;
        EnterHall();
        // A new heir has a new village, so G is stale here.
        auto& V = Look->Village.State;
        V.Site[Briar::Guild] = {Briar::Hall,5,0};
        for (int32 I=0; I<6; ++I) V.Site[I] = {Briar::House,3,I%4};
        V.Site[6] = {Briar::Farm,1,0};
        while (V.Recruit()) {}
        V.Stock[Briar::Bakery] = 60;
        V.Stock[Briar::Apothecary] = 40;
        check(V.Assign(0,Briar::Farm));
        Look->Level = 8;
        ResumeHall();
        Travel(INDEX_NONE);
        for (int32 K=0; K<8; ++K) AdvanceMembers(1);
        checkf(Atlas.size()==std::size(Far) && Crew().Living()==V.Living() && Crew().Living()>=20 && !Crew().Board.empty(),
            TEXT("%d places, %d members of %d, %d papers"),int32(Atlas.size()),Crew().Living(),V.Living(),int32(Crew().Board.size()));
        check(Crew().People[0].Status()==Working);
        for (int32 I=0; I<Slots; ++I) if (Crew().People[I].Here) Crew().People[I].Level = 6+I%4;
        for (int32 I=0; I<3; ++I)
            for (int32 Base=0; Base<Loot::SlotCount; ++Base) Look->Add(FHeirItem::From({Loot::Gear,Base,0,Loot::Rare}));
        Hero->SetActorLocation(Square+FVector(-700,700,103));
        break;
    }
    case 1:
        Press(EKeys::G);
        check(bGuild && Busy());
        Click(TEXT("Level"));
        break;
    case 2:
    {
        const auto List = Roster();
        check(Sorting==3 && Crew().People[List[0]].Level>=Crew().People[List.Last()].Level);
        Click(FString::Printf(TEXT("Member%d"),List[2]));
        check(ChosenMember==List[2]);
        Snap(TEXT("Roster"));
        break;
    }
    case 3:
        Click(TEXT("Give gear from your pack"));
        Snap(TEXT("Give"));
        break;
    case 4:
    {
        const int32 Gear = Crew().People[ChosenMember].GearScore(), Pack1 = Look->Items.Num();
        Click(TEXT("Give"));
        check(Crew().People[ChosenMember].GearScore()>Gear && Look->Items.Num()<=Pack1);
        Click(TEXT("Back to the sheet"));
        Click(TEXT("Join your party"));
        check(Look->Party.Contains(IdOf(ChosenMember)) && Crew().People[ChosenMember].Status()==WithHero);
        Snap(TEXT("Sheet"));
        break;
    }
    case 5:
        Click(TEXT("Missions"));
        Click(TEXT("Paper0"));
        Click(TEXT("Best party"));
        check(!Picked.empty());
        for (auto& Button : {FString::Printf(TEXT("Food  %d / %d"),int32(Picked.size()),FState::Meals(G)),
            FString::Printf(TEXT("Tonics  %d / %d"),FState::TonicsFor(int32(Picked.size())),FState::Tonics(G))}) Click(Button);
        check(bFood && bPotions);
        Snap(TEXT("Contract"));
        break;
    case 6:
    {
        const int32 Meals = FState::Meals(G);
        Click(TEXT("Send the party"));
        check(Crew().Out.size()==1 && FState::Meals(G)<Meals);
        for (int I : Crew().Out[0].Party) check(Crew().People[I].Status()==OnMission && !Look->Party.Contains(IdOf(I)));
        const auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->Company.State==Kept(Crew()));
        Snap(TEXT("Road"));
        break;
    }
    case 7:
    {
        const int32 Gold = Look->Gold;
        const auto Party = Crew().Out[0].Party;
        Finish();
        const auto& R = Crew().Reports.front();
        check(!R.Read && R.Lines.size()>1 && Look->Gold==Gold+R.Gold);
        for (int I : Party) check(!Crew().People[I].Errand);
        UE_LOG(LogTemp,Display,TEXT("MEMBERS MISSION PASS %s, %s, %d gold"),UTF8_TO_TCHAR(R.Title.c_str()),UTF8_TO_TCHAR(OutcomeNames[R.Outcome]),R.Gold);
        Click(TEXT("Reports  (1)"));
        check(Crew().Reports.front().Read);
        Snap(TEXT("Report"));
        break;
    }
    case 8:
    {
        // Perilous delves with a weak pair, until somebody comes home hurt and somebody does not come home.
        int32 Tries = 0;
        bool Hurt = false;
        for (; Tries<80 && (!Hurt || Crew().Graves.empty()); ++Tries)
        {
            std::vector<int> Weak;
            for (int32 I=0; I<Slots && Weak.size()<2; ++I)
                if (Crew().People[I].Free() && !Crew().People[I].Works && !Crew().People[I].Follows) Weak.push_back(I);
            check(Weak.size()==2);
            FContract C;
            for (int32 I=0; I<int32(Atlas.size()); ++I) if (Atlas[I].Kind==Terra::Dungeon) { C.Place = I; break; }
            C.Kind = Delve;
            C.Hard = 2;
            C.Level = 14;
            C.Gold = 40;
            Crew().Board.insert(Crew().Board.begin(),C);
            check(Crew().Odds(C,Weak,false,false).Death>0 && Crew().Send(0,Weak,false,false,G));
            Finish();
            for (int I : Weak) Hurt |= Crew().People[I].Here && Crew().People[I].Status()==Wounded;
            if (Crew().Graves.empty())
                for (auto& P : Crew().People) if (Tries%3==2) P.Wound = 0;
        }
        check(Hurt && !Crew().Graves.empty() && !Crew().Graves[0].Name.empty() && !Crew().Graves[0].Cause.empty());
        UE_LOG(LogTemp,Display,TEXT("MEMBERS DEATH PASS after %d delves: %s, %s"),Tries,UTF8_TO_TCHAR(Crew().Graves[0].Name.c_str()),UTF8_TO_TCHAR(Crew().Graves[0].Cause.c_str()));
        check(Crew().Living()==G.Living());
        for (int32 I=0; I<Slots; ++I) if (Crew().People[I].Status()==Wounded) { ChosenMember = I; break; }
        Click(TEXT("Members"));
        Snap(TEXT("Wounded"));
        break;
    }
    case 9:
    {
        const float Before = Crew().People[ChosenMember].Wound;
        Click(FString::Printf(TEXT("Give a tonic  (%d)"),FState::Tonics(G)));
        check(Crew().People[ChosenMember].Wound<Before);
        Click(TEXT("Memorial"));
        Snap(TEXT("Memorial"));
        break;
    }
    case 10:
    {
        ClosePanels();
        const int32 Before = Crew().Living();
        check(LoseMembers(3,TEXT("Killed when the hall was stormed"))==3 && Crew().Living()==Before-3 && G.Living()==Crew().Living());
        TendGraves();
        check(Headstones.Num()==int32(Crew().Graves.size()));
        Hero->SetActorLocation(Headstones.Last()->GetComponentLocation()+FVector(-130,0,103));
        Hero->Distance = 1100;
        break;
    }
    case 11:
        check(Within().Kind==FReach::Grave);
        Press(EKeys::E);
        check(Notice.Contains(TEXT("Killed when the hall was stormed")));
        Snap(TEXT("Grave"));
        break;
    case 12:
        Hero->Distance = 2600;
        Hero->SetActorLocation(Yard->GetComponentLocation()+FVector(-900,0,103));
        break;
    case 13:
        Snap(TEXT("Yard"));
        break;
    case 14:
    {
        // Anywhere in the world: here a guard on the road to the camp.
        const int32 Id = WalkerIds.Num() ? WalkerIds[0] : IdOf(Roster()[0]);
        const FVector Post = Hero->GetActorLocation()+FVector(0,500,0);
        SpawnMember(Id,Post);
        Fallen = Id;
        Away = Post;
        Hero->Distance = 1400;
        break;
    }
    case 15:
    {
        const int32 At = WalkerIds.Find(Fallen);
        check(At!=INDEX_NONE && FVector::Dist2D(Walkers[At]->GetActorLocation(),Away)<200);
        RetireMember(Fallen);
        for (auto& P : Crew().People) P.Wound = 0;
        FVector Field1;
        FRaidPlan Plan;
        check(QuarryAt(0,Plan,Field1));
        Away = Field1;
        Hero->SetActorLocation(Field1+FVector(-6500,0,103));
        FVector Foot = Hero->GetActorLocation()-FVector(0,0,103);
        Ground(Foot,2500);
        Hero->SetActorLocation(Foot+FVector(0,0,103));
        break;
    }
    case 16:
        Wait = 3;
        break;
    case 17:
        Press(EKeys::G);
        Click(TEXT("Raid"));
        Click(TEXT("Field0"));
        Click(TEXT("Pick the strongest"));
        checkf(Draft.Picks.size()==MostFighters,TEXT("%d picked"),int32(Draft.Picks.size()));
        Click(FString::Printf(TEXT("Food  %d / %d"),MostFighters,FState::Meals(G)));
        Click(FString::Printf(TEXT("Tonics  %d / %d"),FState::TonicsFor(MostFighters),FState::Tonics(G)));
        for (int32 Ware : {Loot::Ladder,Loot::FirePots,Loot::RamHead}) Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Ware,Ware,2)));
        ShowGuildPanel();
        check(Draft.Walled() && Draft.Siege==0);
        Click(TEXT("Siege supplies  3 / 3   ·   foes -36%"));
        check(Draft.Siege==3);
        Snap(TEXT("RaidPlan"));
        break;
    case 18:
        Deaths = int32(Crew().Graves.size());
        Draft.Foes = {{Beast::Knuckle,Draft.Level+2,6},{Beast::Bog,Draft.Level,5},{Beast::Shard,Draft.Level,5}};
        Click(TEXT("Lead the raid"));
        check(Raiding() && !bGuild && Raid.Band.size()==MostFighters);
        check(Raid.Plan.Siege==3 && Look->Count(Loot::Ware,Loot::Ladder)==1 && Look->Count(Loot::Ware,Loot::RamHead)==1);
        Hero->Distance = 1500;
        Wait = 5;
        break;
    case 19:
        check(WalkerIds.Num()>=MostFighters);
        for (const auto& F : Raid.Band) check(FVector::Dist2D(Walkers[WalkerIds.Find(F.Id)]->GetActorLocation(),Hero->GetActorLocation())<1300);
        check(Raid.Stage==Members::Travel);
        Snap(TEXT("Band"));
        Press(EKeys::F2);
        for (const auto& Rank : Ranks) check(Rank.Order==Squad::Hold);
        for (int32 K=0; K<WalkerIds.Num(); ++K) Stood.Add(WalkerIds[K],Walkers[K]->GetActorLocation());
        Wait = 1.5f;
        break;
    case 20:
    {
        // Near enough to keep the squads in the picture.
        FVector Foot = Hero->GetActorLocation()+FVector(420,0,-103);
        Ground(Foot,600);
        Hero->SetActorLocation(Foot+FVector(0,0,103));
        Wait = 2;
        break;
    }
    case 21:
        for (const auto& F : Raid.Band)
            checkf(FVector::Dist2D(Walkers[WalkerIds.Find(F.Id)]->GetActorLocation(),Stood[F.Id])<450,TEXT("%d left their post"),F.Id);
        Snap(TEXT("Hold"));
        After = [Press] { Press(EKeys::F3); };
        Wait = 4;
        break;
    case 22:
    {
        int32 Near = 0;
        for (const auto& F : Raid.Band) Near += FVector::Dist2D(Walkers[WalkerIds.Find(F.Id)]->GetActorLocation(),Hero->GetActorLocation())<1100;
        checkf(Near>=13,TEXT("Only %d came along"),Near);
        checkf(Host.Num()==16 && Arrivals.IsEmpty(),TEXT("%d foes"),Host.Num());
        // Tab walks through the squads that have people in them, then back to everyone.
        Press(EKeys::Tab);
        check(Commanded!=INDEX_NONE);
        const int32 One = Commanded;
        Press(EKeys::F1);
        for (int32 S=0; S<Squads; ++S) check((Ranks[S].Order==Squad::Attack)==(S==One));
        for (int32 K=0; K<5 && Commanded!=INDEX_NONE; ++K) Press(EKeys::Tab);
        check(Commanded==INDEX_NONE);
        Press(EKeys::F3);
        FVector Foot = Away+FVector(-1900,0,0);
        Ground(Foot,2500);
        Hero->SetActorLocation(Foot+FVector(0,0,103));
        Hero->Distance = 1900;
        Wait = 1.5f;
        break;
    }
    case 23:
        check(Raid.Stage==Fight);
        Press(EKeys::F1);
        Wait = 3;
        break;
    case 24:
        for (const auto& F : Raid.Band)
            if (F.Up())
            {
                // Into the thick of it, for the picture.
                Hero->SetActorLocation(Walkers[WalkerIds.Find(F.Id)]->GetActorLocation()+FVector(-120,60,5));
                break;
            }
        Wait = 1;
        break;
    case 25:
        Snap(TEXT("Attack"));
        After = [this,Press] {
            Press(EKeys::F4);
            for (const auto& Rank : Ranks) check(Rank.Order==Squad::FallBack);
        };
        Wait = 5.5f;
        break;
    case 26:
    {
        int32 Back = 0, Up = 0;
        for (const auto& F : Raid.Band)
            if (F.Up()) { ++Up; Back += FVector::Dist2D(Walkers[WalkerIds.Find(F.Id)]->GetActorLocation(),Ranks[F.Squad].At)<900; }
        checkf(Back*3>=Up*2,TEXT("%d of %d fell back"),Back,Up);
        Snap(TEXT("FallBack"));
        After = [Press] { Press(EKeys::F1); };
        Wait = 1;
        break;
    }
    case 27:
    {
        for (const auto& F : Raid.Band) if (F.Up()) { Fallen = F.Id; break; }
        HurtMember(Fallen,99999);
        check(Fighter(Fallen)->Down>0);
        Hero->SetActorLocation(Walkers[WalkerIds.Find(Fallen)]->GetActorLocation()+FVector(-60,0,5));
        check(Within().Kind==FReach::Fallen);
        Press(EKeys::E);
        check(Fighter(Fallen)->Up());
        for (const auto& F : Raid.Band) if (F.Up() && F.Id!=Fallen) { Fallen = F.Id; break; }
        HurtMember(Fallen,99999);
        Wait = .25f;
        break;
    }
    case 28:
        Snap(TEXT("Down"));
        if (auto* F = Fighter(Fallen); F && F->Down>0) F->Down = .1f;
        Wait = .5f;
        break;
    case 29:
        checkf(int32(Crew().Graves.size())>Deaths && !Fighter(Fallen),TEXT("Nobody was buried"));
        Snap(TEXT("Fight"));
        Clock = 0;
        break;
    case 30:
        // Everyone presses on until the field is won.
        if (Raid.Stage==Fight)
        {
            check((Clock += .7f)<100);
            for (const auto& Beast : Host)
                for (const auto& Walker : Walkers) Angriest = FMath::Max(Angriest,Beast->Anger(Walker));
            Press(EKeys::F1);
            --SmokeStep;
            break;
        }
        check(Raid.Stage==Won && Angriest>0);
        Snap(TEXT("Won"));
        Wait = 8;
        break;
    case 31:
        check(!Raiding() && Host.IsEmpty() && Crew().Reports.front().Raid && Crew().Reports.front().Lost==int32(Crew().Graves.size())-Deaths);
        for (const auto& P : Crew().People) check(!P.InRaid);
        UE_LOG(LogTemp,Display,TEXT("MEMBERS RAID PASS won in %.0f s after the first blows, %d lost, %d wounded"),Clock,Crew().Reports.front().Lost,
            int32(std::count_if(std::begin(Crew().People),std::end(Crew().People),[](const auto& P) { return P.Here && P.Wound>0; })));
        Press(EKeys::G);
        Click(TEXT("Memorial"));
        Click(FString::Printf(TEXT("Reports  (%d)"),int32(std::count_if(Crew().Reports.begin(),Crew().Reports.end(),[](const FReport& R) { return !R.Read; }))));
        Snap(TEXT("RaidReport"));
        break;
    case 32:
    {
        ClosePanels();
        // Load what is on disk and carry on from it.
        check(Save());
        const FState Before = Crew();
        const auto Party = Look->Party;
        auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->Company.State==Kept(Before));
        Look = Saved;
        ResumeHall();
        check(Crew()==Before && Look->Party==Party);
        // An hour away: missions sent before leaving are home, wounds have healed.
        std::vector<int> Party1;
        for (int32 I=0; I<Slots && Party1.empty(); ++I) if (Crew().People[I].Free()) Party1.push_back(I);
        check(!Crew().Board.empty() && Crew().Send(0,Party1,false,false,Look->Village.State));
        Look->Company.Clock = FDateTime::UtcNow().ToUnixTimestamp()-3600;
        FolkClock = 1;
        Wait = 1.5f;
        break;
    }
    case 33:
        check(Crew().Out.empty() && Crew().People[0].Here);
        check(Headstones.Num()==FMath::Min(30,int32(Crew().Graves.size())));
        // The call a lost realm war makes: a plan with no names on it, at the well.
        for (auto& P : Crew().People) P.Wound = 0;
        {
            FRaidPlan Plan;
            Plan.Aim = Defence;
            Plan.Level = 12;
            StartRaid(Plan,Square);
        }
        Hero->SetActorLocation(Square+FVector(-700,700,103));
        Hero->Distance = 1900;
        check(Raiding() && Raid.Band.size()==MostFighters && Raid.Plan.Where=="Briarwell");
        Deaths = int32(Crew().Graves.size());
        Wait = 9;
        break;
    case 34:
        check(Raid.Stage==Fight && !Host.IsEmpty());
        for (const auto& Beast : Host) check(Beast->Combat.Engaged || !Beast->Combat.Health);
        Snap(TEXT("Defence"));
        After = [this] { Health = 0; Collapse(); };
        Wait = 4;
        break;
    case 35:
        check(!Raiding() && Dying<=0 && Host.IsEmpty());
        check(Crew().Reports.front().Raid && Crew().Reports.front().Outcome==Failure);
        for (const auto& P : Crew().People) check(!P.InRaid);
        UE_LOG(LogTemp,Display,TEXT("MEMBERS DEFEAT PASS %d lost"),int32(Crew().Graves.size())-Deaths);
        Quiet.Tell(TEXT("before the raid"));
        Marching.Tell(TEXT("band on the march"));
        Fighting.Tell(TEXT("16 against 16"));
        {
            // A save from before the guild kept records has no such entry at all.
            check(Save());
            auto* Old = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
            check(Old && !Old->Company.State.Graves.empty());
            TArray<uint8> Bytes;
            auto Recorded = [&] { return std::string_view(reinterpret_cast<const char*>(Bytes.GetData()),Bytes.Num()).find("MembersSave")!=std::string_view::npos; };
            check(UGameplayStatics::SaveGameToMemory(Old,Bytes) && Recorded());
            Old->Company = {};
            check(UGameplayStatics::SaveGameToMemory(Old,Bytes) && !Recorded());
            Look = Cast<UHeirSave>(UGameplayStatics::LoadGameFromMemory(Bytes));
            check(Look && Look->Company.Clock==0);
            ResumeHall();
            FolkClock = 1;
        }
        Wait = 1.5f;
        break;
    case 36:
        check(Crew().Living()>0 && Crew().Graves.empty() && Crew().Out.empty() && Crew().Reports.empty() && !Crew().Board.empty());
        for (int32 I=0; I<Slots; ++I)
        {
            const auto& P = Crew().People[I];
            check(P.Here==(I<Numbered ? G.Present(I) : Look->Village.Band.Joined[I-Numbered]));
            check(!P.Here || (P.Level>=1 && P.Free()));
        }
        check(FMath::Abs(Look->Company.Clock-FDateTime::UtcNow().ToUnixTimestamp())<10);
        UE_LOG(LogTemp,Display,TEXT("MEMBERS OLD SAVE PASS %d members start afresh"),Crew().Living());
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL MEMBERS PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}
#else
void ACyradilController::SmokeMembers(float) {}
#endif
