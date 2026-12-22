#include "Cyradil.h"
#include "GuildLayout.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
using namespace Members;

constexpr int32 RosterRows = 13, HandRows = 12, ReportRows = 13, GraveRows = 16, GiftRows = 5;

FString Words(const std::string& Text) { return UTF8_TO_TCHAR(Text.c_str()); }

FString Span(float Seconds)
{
    const int32 S = FMath::CeilToInt(FMath::Max(0.f,Seconds));
    return S<60 ? FString::Printf(TEXT("%d s"),S) : FString::Printf(TEXT("%d min %02d s"),S/60,S%60);
}

FLinearColor RoleColor(int32 Role)
{
    constexpr uint32 Tints[RoleCount] = {0x6aa8ff,0xffd76a,0xff8a6c,0x8fe07a};
    return Guild::Color(Tints[Role]);
}

FLinearColor StatusColor(EStatus S)
{
    return S==Wounded ? Guild::Red : S==OnMission || S==Raiding ? Guild::Gold : S==WithHero ? Guild::Green : S==Idle ? Guild::Paper : Guild::Soft;
}

FLinearColor OutcomeColor(int32 How)
{
    return How==Great ? Guild::Green : How==Success ? Guild::Color(0xa8e08a) : How==Partial ? Guild::Gold : Guild::Red;
}

void Paragraph(Guild::FLayout& UI, float X, float Y, float W, float H, const FString& Value, float Size, FLinearColor Tint)
{
    UI.Put(X,Y,W,H,SNew(SBox).Visibility(EVisibility::HitTestInvisible)
        [SNew(STextBlock).Text(FText::FromString(Value)).Font(Guild::Font(Size)).ColorAndOpacity(Tint).AutoWrapText(true)
            .ShadowOffset(FVector2D(0,1)).ShadowColorAndOpacity(Guild::Edge)]);
}

void Pages(Guild::FLayout& UI, float X, float Y, float W, int32& Page, int32 Count, int32 Rows, TFunction<void()> Redraw)
{
    const int32 Most = FMath::Max(0,(Count-1)/Rows);
    Page = FMath::Clamp(Page,0,Most);
    if (!Most) return;
    int32* Where = &Page;
    UI.Button(X,Y,44,34,TEXT("<"),[Where,Redraw] { --*Where; Redraw(); },false,Page>0);
    UI.Text(X+48,Y,W-96,34,FString::Printf(TEXT("Page %d of %d"),Page+1,Most+1),15,Guild::Soft);
    UI.Button(X+W-44,Y,44,34,TEXT(">"),[Where,Redraw] { ++*Where; Redraw(); },false,Page<Most);
}
}

void ACyradilController::OpenGuildPanel()
{
    if (!Hero || Hero->bCreating || Town || Speaker!=INDEX_NONE || Dying>0) return;
    if (bGuild) return ClosePanels();
    if (Busy()) ClosePanels();
    bGuild = true;
    bConfirm = bGiving = false;
    GuildNote.Reset();
    Hero->GetCharacterMovement()->StopMovementImmediately();
    SyncMembers();
    ShowGuildPanel();
}

void ACyradilController::ShowGuildPanel()
{
    if (!bGuild) return;
    using namespace Guild;
    const auto& State = Crew();
    FLayout UI;
    UI.Panel(0,0,1200,740,TEXT("THE GUILD   /   Members, missions and raids"));
    UI.Icon(18,13,39,TEXT("arch"));
    UI.Text(66,15,240,38,FString::Printf(TEXT("%d members    ·    Strength %d"),State.Living(),State.Strength()),15,Gold,HAlign_Left);
    UI.Button(1060,14,119,39,TEXT("Close   Esc"),[this] { ClosePanels(); });
    int32 Unread = 0;
    for (const auto& R : State.Reports) Unread += !R.Read;
    const FString Tabs[] = {TEXT("Members"),TEXT("Missions"),TEXT("Raid"),Unread ? FString::Printf(TEXT("Reports  (%d)"),Unread) : FString(TEXT("Reports")),TEXT("Memorial")};
    for (int32 I=0; I<5; ++I)
        UI.Button(28+I*229,68,226,42,Tabs[I],[this,I] {
            GuildTab = I;
            bConfirm = bGiving = false;
            GuildNote.Reset();
            ShowGuildPanel();
        },GuildTab==I);
    UI.Box(28,116,1143,576,Color(0x19192b));
    switch (GuildTab)
    {
    case 0: MembersTab(UI); break;
    case 1: MissionsTab(UI); break;
    case 2: RaidTab(UI); break;
    case 3: ReportsTab(UI); break;
    default: MemorialTab(UI); break;
    }
    constexpr const TCHAR* Hints[] = {
        TEXT("Give gear from your pack to make somebody stronger. Weapons fit only the class that wields them."),
        TEXT("Parties travel on their own, and keep going while you are away from the game."),
        TEXT("You lead a raid in person. F1 attack, F2 hold, F3 follow, F4 fall back. Tab picks a squad."),
        TEXT("The newest report is at the top."),
        TEXT("The graveyard lies on the east bank, south of the village lane.")
    };
    UI.Text(40,696,1120,32,GuildNote.IsEmpty() ? FString(Hints[GuildTab]) : GuildNote,15,Gold);
    ShowPanel(UI.Fit(1200,740));
}

TArray<int32> ACyradilController::Roster() const
{
    const auto& State = Crew();
    TArray<int32> List;
    for (int32 I=0; I<Slots; ++I) if (State.People[I].Here) List.Add(I);
    auto Key = [&](int32 I) {
        const auto& P = State.People[I];
        const int32 Keys[] = {0,State.Class(I),P.Role,P.Level*1000+P.Xp,P.GearScore(),P.Mood,P.Status()};
        return Keys[Sorting];
    };
    // Names and classes read best from the top down, numbers from the highest.
    const bool Up = (Sorting>=3 && Sorting<=5) == bRising;
    List.StableSort([&](int32 A, int32 B) {
        if (!Sorting) return Up ? State.Name(A)<State.Name(B) : State.Name(B)<State.Name(A);
        const int32 Left = Key(A), Right = Key(B);
        return Up ? Left<Right : Right<Left;
    });
    return List;
}

void ACyradilController::MembersTab(Guild::FLayout& UI)
{
    using namespace Guild;
    auto& State = Crew();
    auto& Village = Look->Village.State;
    const auto List = Roster();
    struct FColumn { const TCHAR* Name; float X, Wide; };
    constexpr FColumn Columns[] = {{TEXT("Name"),38,192},{TEXT("Class"),232,88},{TEXT("Role"),322,80},{TEXT("Level"),404,64},{TEXT("Gear"),470,62},{TEXT("Mood"),534,64},{TEXT("Status"),600,122}};
    for (int32 K=0; K<UE_ARRAY_COUNT(Columns); ++K)
        UI.Button(Columns[K].X,124,Columns[K].Wide,32,FString(Columns[K].Name)+(Sorting==K ? (bRising ? TEXT("  -") : TEXT("  +")) : TEXT("")),[this,K] {
            bRising = Sorting==K && !bRising;
            Sorting = K;
            RosterPage = 0;
            ShowGuildPanel();
        },Sorting==K);
    if (List.IsEmpty())
    {
        UI.Text(60,330,640,60,TEXT("Nobody has joined yet. Build a guild house at the planning table to welcome your first recruit."),17,Soft);
        return;
    }
    if (!State.People[FMath::Clamp(ChosenMember,0,Slots-1)].Here) ChosenMember = List[0];
    Pages(UI,40,654,684,RosterPage,List.Num(),RosterRows,[this] { ShowGuildPanel(); });
    for (int32 Row=0; Row<RosterRows; ++Row)
    {
        const int32 At = RosterPage*RosterRows+Row;
        if (!List.IsValidIndex(At)) break;
        const int32 I = List[At];
        const auto& P = State.People[I];
        const float Y = 160+Row*37.5f;
        UI.Box(38,Y,684,35,I==ChosenMember ? Color(0x6b3a2a) : Row%2 ? Color(0x22223a) : Color(0x1d1d32));
        UI.Box(38,Y,3,35,RoleColor(P.Role));
        UI.Text(48,Y,184,34,Words(State.Name(I)),16,I>=Numbered ? Gold : Paper,HAlign_Left);
        UI.Text(234,Y,84,34,ClassNames[State.Class(I)],15,Paper);
        UI.Text(324,Y,76,34,RoleNames[P.Role],15,RoleColor(P.Role));
        UI.Text(406,Y,60,34,FString::FromInt(P.Level),16);
        UI.Text(472,Y,58,34,FString::FromInt(P.GearScore()),15);
        UI.Text(536,Y,60,34,FString::FromInt(P.Mood),15,P.Mood<35 ? Red : P.Mood>75 ? Green : Paper);
        UI.Text(602,Y,118,34,StatusNames[P.Status()],15,StatusColor(P.Status()));
        UI.Hit(38,Y,684,35,[this,I] { ChosenMember = I; bConfirm = bGiving = false; GiftPage = 0; GuildNote.Reset(); ShowGuildPanel(); },{},
            FName(*FString::Printf(TEXT("Member%d"),I)));
    }

    const int32 I = ChosenMember, Id = IdOf(I);
    const auto& P = State.People[I];
    const float X = 742, W = 420;
    UI.Box(X-8,122,1,562,Brass);
    UI.Text(X,122,W,34,Words(State.Name(I)),23,Gold);
    UI.Text(X,154,W,24,FString::Printf(TEXT("Level %d %s    ·    %s    ·    Since day %d"),P.Level,
        *FString(ClassNames[State.Class(I)]).ToLower(),UTF8_TO_TCHAR(StatusNames[P.Status()]),P.Since),15,StatusColor(P.Status()));
    UI.Box(X+20,182,W-40,9,Edge);
    UI.Box(X+21,183,(W-42)*(P.Level>=Training::MaxLevel ? 1.f : float(P.Xp)/Training::XpToNext(P.Level)),7,Gold);
    const FString Facts[] = {FString::Printf(TEXT("%d health"),State.MaxHealth(I)),FString::Printf(TEXT("%d per blow"),State.Blow(I,11)),
        FString::Printf(TEXT("Gear %d / 100"),P.GearScore()),FString::Printf(TEXT("Mood %d"),P.Mood)};
    for (int32 K=0; K<4; ++K) UI.Text(X+K*105,194,105,26,Facts[K],14,Paper);
    for (int32 K=0; K<2; ++K)
    {
        const auto& T = Traits[P.Trait[K]];
        UI.Text(X,220+K*23,W,22,FString::Printf(TEXT("%s    ·    %s"),UTF8_TO_TCHAR(T.Name),UTF8_TO_TCHAR(T.Effect)),13,Color(0xd8c6ff));
    }
    UI.Text(X,266,W,22,FString::Printf(TEXT("%d missions    ·    %d raids    ·    %d kills"),P.Missions,P.Raids,P.Kills),14,Soft);

    if (bGiving)
    {
        TArray<int32> Gifts;
        for (int32 K=0; K<Look->Items.Num(); ++K)
            if (const auto& Item = Look->Items[K]; !Item.bWorn && !Item.Outfit && State.Suits(I,Item.Rule())) Gifts.Add(K);
        Gifts.StableSort([&](int32 A, int32 B) { return State.Gain(I,Look->Items[A].Rule())>State.Gain(I,Look->Items[B].Rule()); });
        UI.Text(X,296,W,30,TEXT("Give from your pack"),18,Gold);
        if (Gifts.IsEmpty()) UI.Text(X,420,W,40,TEXT("Nothing in your pack would fit them."),16,Soft);
        Pages(UI,X+20,602,W-40,GiftPage,Gifts.Num(),GiftRows,[this] { ShowGuildPanel(); });
        for (int32 Row=0; Row<GiftRows; ++Row)
        {
            const int32 At = GiftPage*GiftRows+Row;
            if (!Gifts.IsValidIndex(At)) break;
            const int32 K = Gifts[At];
            const auto& Item = Look->Items[K];
            const int32 Gain = State.Gain(I,Item.Rule());
            const float Y = 330+Row*54;
            UI.Box(X,Y,W,50,Color(0x22223a));
            UI.Art(X+5,Y+5,40,40,GuildArt::Item(Item,0));
            UI.Text(X+52,Y+3,226,24,Item.Name(),16,RarityColor(Item.Rarity),HAlign_Left);
            UI.Text(X+52,Y+26,226,21,Item.Details(),13,Soft,HAlign_Left);
            UI.Text(X+280,Y,58,49,FString::Printf(TEXT("%+d gear"),Gain),15,Gain>0 ? Green : Gain<0 ? Red : Soft);
            UI.Button(X+342,Y+6,72,38,TEXT("Give"),[this,Id,K] { GiveItem(Id,K); ShowGuildPanel(); },Gain>0);
        }
        UI.Button(X+110,644,200,38,TEXT("Back to the sheet"),[this] { bGiving = false; ShowGuildPanel(); });
        return;
    }

    for (int32 Part=0; Part<Loot::SlotCount; ++Part)
    {
        const float At = X+3+Part*70;
        const auto& Piece = P.Gear[Part];
        UI.Plate(At,294,62,64,Color(0x2a2942));
        if (Piece.Base>=0)
        {
            const auto Item = FHeirItem::From(Piece.Item(Part));
            UI.Box(At+5,300,52,3,RarityColor(Piece.Rarity));
            UI.Art(At+9,304,44,44,GuildArt::Item(Item,0));
            UI.Hit(At,294,62,64,[] {},Item.Name()+TEXT("\n")+Item.Details());
        }
        else
        {
            constexpr const TCHAR* Empty[] = {TEXT("Head"),TEXT("Cloak"),TEXT("Chest"),TEXT("Hands"),TEXT("Feet"),TEXT("Weapon")};
            UI.Text(At+4,294,54,62,Empty[Part],12,Color(0x7d7591));
        }
    }
    const bool Home = P.Free();
    UI.Button(X,366,W,38,TEXT("Give gear from your pack"),[this] { bGiving = true; GiftPage = 0; ShowGuildPanel(); },false,!P.Errand);

    UI.Text(X,412,90,34,TEXT("Role"),16,Soft,HAlign_Left);
    for (int32 K=0; K<2; ++K)
    {
        const int32 Role = Parts[State.Class(I)][K];
        UI.Button(X+96+K*163,412,160,34,RoleNames[Role],[this,I,Role] { Crew().People[I].Role = Role; Save(); ShowGuildPanel(); },P.Role==Role,!P.Errand && !P.InRaid);
    }
    UI.Text(X,452,90,34,TEXT("Job"),16,Soft,HAlign_Left);
    if (I<Numbered)
    {
        const int32 Job = Village.People[I].Job;
        auto Turn = [this,I](int32 Step) {
            auto& G = Look->Village.State;
            for (int32 K=1; K<=Briar::Market; ++K)
            {
                const int32 Next = (G.People[I].Job+Step*K+(Briar::Market+1)*2)%(Briar::Market+1);
                if (Next==Briar::House || !G.Assign(I,Next)) continue;
                if (Next) Look->Party.Remove(I);
                SyncMembers();
                Save();
                break;
            }
            ShowGuildPanel();
        };
        UI.Button(X+96,452,44,34,TEXT("<"),[Turn] { Turn(-1); });
        UI.Text(X+144,452,229,34,Job ? FString(UTF8_TO_TCHAR(Briar::Roles[Job])) : FString(TEXT("Adventurer on patrol")),16);
        UI.Button(X+376,452,43,34,TEXT(">"),[Turn] { Turn(1); });
    }
    else UI.Text(X+96,452,323,34,TEXT("Named adventurers take no village work"),14,Soft);

    if (P.Wound>0)
    {
        UI.Live(X,494,W-172,40,[this,I] { return TEXT("Resting    ·    ")+Span(Crew().People[I].Wound); },16,Red);
        const int32 Tonics = FState::Tonics(Village);
        UI.Button(X+W-168,494,168,38,FString::Printf(TEXT("Give a tonic  (%d)"),Tonics),[this,I] {
            auto& G = Look->Village.State;
            if (G.Stock[Briar::Apothecary]<1 || !Crew().Treat(I)) return;
            --G.Stock[Briar::Apothecary];
            GuildNote = TEXT("A tonic halves what is left of a wound");
            Save();
            ShowGuildPanel();
        },false,Tonics>0);
    }
    else if (P.Errand)
        UI.Live(X,494,W,40,[this,I] {
            for (const auto& M : Crew().Out)
                if (M.Id==Crew().People[I].Errand) return Words(Work[M.Job.Kind].Name)+TEXT(" at ")+
                    (M.Job.Place<int32(Atlas.size()) ? Words(Atlas[M.Job.Place].Name) : FString())+TEXT("    ·    Back in ")+Span(M.Left);
            return FString();
        },15,Gold);
    else
    {
        const bool With = Look->Party.Contains(Id), Works = I<Numbered && Village.People[I].Job;
        UI.Button(X,494,W,38,With ? TEXT("Send home") : Look->Party.Num()>=Recruit::Party ? TEXT("Your party is full") : TEXT("Join your party"),[this,Id,I,With] {
            if (With) Look->Party.Remove(Id);
            else
            {
                if (I<Numbered) Look->Village.State.Assign(I,Briar::Empty);
                Stationed.Remove(Id);
                Look->Party.Add(Id);
            }
            Beside.Remove(Id);
            Swings.Remove(Id);
            SyncMembers();
            Save();
            ShowGuildPanel();
        },With,Home && !Raiding() && (With || Look->Party.Num()<Recruit::Party));
        if (Works && !With) UI.Text(X,532,W,20,TEXT("They leave their job to walk with you"),12,Soft);
    }
    const FString Name = Words(State.FirstName(I));
    if (bConfirm) UI.Text(X,556,W,30,I<Numbered ? TEXT("They will leave for good, with what they wear.") : TEXT("They go back to where you met them."),15,Red);
    UI.Button(X,590,W,38,bConfirm ? TEXT("Yes, let ")+Name+TEXT(" go") : TEXT("Dismiss ")+Name,[this,Id] {
        if (!bConfirm) { bConfirm = true; return ShowGuildPanel(); }
        bConfirm = false;
        DismissMember(Id);
        ShowGuildPanel();
    },bConfirm,Home && !Raiding());
    if (bConfirm) UI.Button(X,634,W,38,TEXT("Keep them"),[this] { bConfirm = false; ShowGuildPanel(); });
}

void ACyradilController::MissionsTab(Guild::FLayout& UI)
{
    using namespace Guild;
    auto& State = Crew();
    auto& Village = Look->Village.State;
    auto PlaceOf = [this](int32 Place) { return Place>=0 && Place<int32(Atlas.size()) ? Words(Atlas[Place].Name) : FString(TEXT("the vale")); };
    if (Contract>=int32(State.Board.size())) Contract = INDEX_NONE;
    UI.Text(40,120,300,32,TEXT("Contracts"),20,Gold,HAlign_Left);
    UI.Text(300,120,240,32,FString::Printf(TEXT("%d of %d parties out"),int32(State.Out.size()),FState::MostOut(Village.Rank())),15,Soft,HAlign_Right);
    if (State.Board.empty()) UI.Text(40,330,500,40,TEXT("No contracts on the board. New ones come in every few minutes."),16,Soft);
    for (int32 K=0; K<int32(State.Board.size()); ++K)
    {
        const auto& C = State.Board[K];
        const float Y = 156+K*58;
        UI.Box(38,Y,506,54,K==Contract ? Color(0x6b3a2a) : Color(0x22223a));
        UI.Box(38,Y,4,54,C.Hard==2 ? Red : C.Hard ? Gold : Green);
        UI.Text(52,Y+2,340,27,Words(Work[C.Kind].Name)+TEXT("   /   ")+PlaceOf(C.Place),17,Paper,HAlign_Left);
        const int32 Realm = C.Place<int32(Atlas.size()) ? Atlas[C.Place].Realm : 0;
        constexpr const TCHAR* Realms[] = {TEXT("the vale"),TEXT("Rime"),TEXT("Osric"),TEXT("Toll"),TEXT("Enshu"),TEXT("Ur"),TEXT("Kai"),TEXT("Amat"),TEXT("Nai"),TEXT("Sula"),TEXT("Keld")};
        UI.Text(52,Y+28,340,22,FString::Printf(TEXT("Level %d    ·    %s    ·    %s    ·    %.1f km, %s"),C.Level,UTF8_TO_TCHAR(Hardness[C.Hard]),*Span(C.Seconds),
            Distance(C.Place)*.1f,Realms[FMath::Clamp(Realm,0,10)]),13,Soft,HAlign_Left);
        UI.Text(396,Y+2,140,27,FString::Printf(TEXT("%d gold"),C.Gold),16,Gold,HAlign_Right);
        UI.Text(396,Y+28,140,22,FString::Printf(TEXT("%d reputation"),C.Fame),13,Soft,HAlign_Right);
        UI.Hit(38,Y,506,54,[this,K] {
            Contract = Contract==K ? INDEX_NONE : K;
            Picked.clear();
            HandPage = 0;
            GuildNote.Reset();
            ShowGuildPanel();
        },{},FName(*FString::Printf(TEXT("Paper%d"),K)));
    }

    const float X = 562, W = 600;
    UI.Box(X-9,122,1,562,Brass);
    if (Contract==INDEX_NONE)
    {
        UI.Text(X,120,W,32,TEXT("Parties on the road"),20,Gold);
        if (State.Out.empty()) UI.Text(X,320,W,50,TEXT("Everyone is home. Pick a contract to send a party."),17,Soft);
        for (int32 K=0; K<int32(State.Out.size()) && K<6; ++K)
        {
            const auto& M = State.Out[K];
            const float Y = 160+K*86;
            UI.Box(X,Y,W,80,Color(0x22223a));
            UI.Text(X+12,Y+4,370,28,Words(Work[M.Job.Kind].Name)+TEXT(" at ")+PlaceOf(M.Job.Place),18,Paper,HAlign_Left);
            const int32 Number = M.Id;
            auto Left = [this,Number] {
                for (const auto& Out : Crew().Out) if (Out.Id==Number) return Out.Left;
                return 0.f;
            };
            UI.Live(X+W-190,Y+4,180,28,[Left] { return Span(Left()); },16,Gold);
            std::vector<std::string> Names;
            for (int I : M.Party) Names.push_back(State.FirstName(I)+" "+std::to_string(State.People[I].Level));
            UI.Text(X+12,Y+32,W-24,24,Words(FState::Listed(Names)),15,Soft,HAlign_Left);
            UI.Box(X+12,Y+62,W-24,9,Edge);
            const float Total = FMath::Max(1.f,M.Total);
            UI.Put(X+13,Y+63,W-26,7,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush")).ColorAndOpacity(Gold).Visibility(EVisibility::HitTestInvisible)
                .RenderTransformPivot(FVector2D(0,.5)).RenderTransform_Lambda([Left,Total] {
                    return FSlateRenderTransform(FScale2D(FMath::Clamp(1-Left()/Total,0.f,1.f),1.f)); }));
        }
        return;
    }

    const auto C = State.Board[Contract];
    const auto& Job = Work[C.Kind];
    std::erase_if(Picked,[&](int I) { return !State.People[I].Free(); });
    UI.Text(X,118,W,30,Words(Job.Name)+TEXT(" at ")+PlaceOf(C.Place)+FString::Printf(TEXT("    ·    Level %d"),C.Level),20,Gold);
    std::vector<std::string> Wanted;
    for (int32 R=0; R<RoleCount; ++R) if (Job.Wants>>R&1) Wanted.push_back(R==Damage ? "damage" : R==Tank ? "a tank" : R==Healer ? "a healer" : "a scout");
    UI.Text(X,146,W,22,FString::Printf(TEXT("%s.    ·    Best with %d hands, and %s"),UTF8_TO_TCHAR(Job.Task),Job.Need,*Words(FState::Listed(Wanted))),14,Soft);
    for (int32 K=0; K<MostHands; ++K)
    {
        const float At = X+K*120;
        UI.Plate(At,172,116,50,Color(0x2a2942));
        if (K>=int32(Picked.size())) { UI.Text(At+4,172,108,47,TEXT("Empty"),13,Color(0x7d7591)); continue; }
        const int32 I = Picked[K];
        UI.Text(At+6,175,104,23,Words(State.Name(I)),15,Paper);
        UI.Text(At+6,195,104,20,FString::Printf(TEXT("%s  %d"),UTF8_TO_TCHAR(RoleNames[State.People[I].Role]),State.People[I].Level),12,RoleColor(State.People[I].Role));
        UI.Hit(At,172,116,50,[this,I] { std::erase(Picked,I); ShowGuildPanel(); },TEXT("Take them off the party"));
    }
    TArray<int32> Free;
    for (int32 I=0; I<Slots; ++I)
        if (State.People[I].Free() && std::find(Picked.begin(),Picked.end(),I)==Picked.end()) Free.Add(I);
    Free.StableSort([&](int32 A, int32 B) { return State.People[A].Level>State.People[B].Level; });
    HandPage = FMath::Clamp(HandPage,0,FMath::Max(0,(Free.Num()-1)/HandRows));
    for (int32 K=0; K<HandRows; ++K)
    {
        const int32 At = HandPage*HandRows+K;
        if (!Free.IsValidIndex(At)) break;
        const int32 I = Free[At];
        const auto& P = State.People[I];
        const float XX = X+K%3*201, Y = 228+K/3*32;
        UI.Box(XX,Y,198,29,Color(0x2b2a45));
        UI.Box(XX,Y,3,29,RoleColor(P.Role));
        UI.Text(XX+9,Y,106,28,Words(State.Name(I)),14,P.Follows ? Green : Paper,HAlign_Left);
        UI.Text(XX+118,Y,76,28,FString::Printf(TEXT("%s %d"),UTF8_TO_TCHAR(RoleNames[P.Role]),P.Level),13,RoleColor(P.Role),HAlign_Right);
        UI.Hit(XX,Y,198,29,[this,I] {
            if (int32(Picked.size())<MostHands) Picked.push_back(I);
            ShowGuildPanel();
        },Words(Traits[P.Trait[0]].Name)+TEXT(", ")+FString(Traits[P.Trait[1]].Name).ToLower()+FString::Printf(TEXT("\nGear %d, mood %d"),P.GearScore(),P.Mood),
            FName(*FString::Printf(TEXT("Hand%d"),I)));
    }
    if (Free.IsEmpty()) UI.Text(X,270,W,40,TEXT("Nobody else is free."),15,Soft);
    Pages(UI,X,360,196,HandPage,Free.Num(),HandRows,[this] { ShowGuildPanel(); });
    const int32 Hands = int32(Picked.size());
    const int32 Meals = FState::Meals(Village), Tonics = FState::Tonics(Village), Doses = FState::TonicsFor(FMath::Max(1,Hands));
    bFood &= Meals>=FMath::Max(1,Hands);
    bPotions &= Tonics>=Doses;
    UI.Button(X+201,360,128,34,TEXT("Best party"),[this,C] { Picked = Crew().Suggest(C,FMath::Min(MostHands,Work[C.Kind].Need+1),bFood,bPotions); ShowGuildPanel(); });
    UI.Button(X+333,360,131,34,FString::Printf(TEXT("%sFood  %d / %d"),bFood ? TEXT("+ ") : TEXT(""),FMath::Max(1,Hands),Meals),[this] { bFood = !bFood; ShowGuildPanel(); },bFood,Meals>=FMath::Max(1,Hands));
    UI.Button(X+468,360,132,34,FString::Printf(TEXT("%sTonics  %d / %d"),bPotions ? TEXT("+ ") : TEXT(""),Doses,Tonics),[this] { bPotions = !bPotions; ShowGuildPanel(); },bPotions,Tonics>=Doses);
    if (!Hands)
    {
        UI.Text(X,480,W,60,TEXT("Pick up to five people. The odds show as soon as somebody is on the list."),16,Soft);
        return;
    }
    const auto O = State.Odds(C,Picked,bFood,bPotions);
    UI.Text(X,400,190,44,FString::Printf(TEXT("%d%% success"),O.Chance),23,O.Chance>=70 ? Green : O.Chance>=45 ? Gold : Red,HAlign_Left);
    UI.Text(X+190,402,W-190,24,FString::Printf(TEXT("Great %d%%    ·    Partial %d%%    ·    Failure %d%%    ·    %s"),O.Great,O.Partial,O.Failure,*Span(O.Seconds)),14,Paper,HAlign_Right);
    const int32 Shares[] = {O.Great,O.Chance-O.Great,O.Partial,O.Failure};
    float Run = X+190;
    for (int32 K=0; K<4; ++K)
    {
        const float Broad = (W-190)*Shares[K]/100.f;
        UI.Box(Run,428,Broad-1,11,OutcomeColor(K));
        Run += Broad;
    }
    const int32 Half = FMath::Max(1,FMath::DivideAndRoundUp(int32(O.Reasons.size()),2));
    const float Gap = FMath::Min(23.f,164.f/Half);
    for (int32 K=0; K<int32(O.Reasons.size()); ++K)
    {
        const auto& R = O.Reasons[K];
        const float XX = X+K/Half*304, Y = 448+K%Half*Gap;
        UI.Text(XX,Y,40,Gap,FString::Printf(TEXT("%+d"),R.Points),14,R.Points>0 ? Green : Red,HAlign_Right);
        UI.Text(XX+50,Y,244,Gap,Words(R.Text),14,Paper,HAlign_Left);
    }
    UI.Text(X,614,W,26,O.Death ? FString::Printf(TEXT("Deadly work: each of them has a %d%% risk of dying and a %d%% risk of a wound"),O.Death,O.Wound) :
        FString::Printf(TEXT("Nobody will die on this job    ·    %d%% risk of a wound each"),O.Wound),15,O.Death ? Red : Green);
    const bool Full = int32(State.Out.size())>=FState::MostOut(Village.Rank());
    UI.Button(X,642,W,42,Full ? TEXT("Every party the hall can support is out") : TEXT("Send the party"),[this] {
        const std::vector<int> Party = Picked;
        const FString Where = Words(Atlas[Crew().Board[Contract].Place].Name);
        if (!Crew().Send(Contract,Party,bFood,bPotions,Look->Village.State)) { GuildNote = TEXT("The party can’t leave. Check who is free and what is in the stores."); return ShowGuildPanel(); }
        for (int I : Party)
        {
            Stationed.Remove(IdOf(I));
            DropBody(IdOf(I));
        }
        ThinParty();
        Picked.clear();
        Contract = INDEX_NONE;
        GuildNote = TEXT("The party is on the road to ")+Where;
        Save();
        ShowGuildPanel();
    },true,!Full && State.CanSend(Picked,bFood,bPotions,Village));
}

bool ACyradilController::QuarryAt(int32 Id, FRaidPlan& Plan, FVector& Where) const
{
    if (Id<Quarries().Num())
    {
        const auto& Q = Quarries()[Id];
        const auto* Spot = FindSpot(TEXT("place"),Q.Key);
        if (!Spot) return false;
        Plan.Aim = Q.Aim;
        Plan.Level = Q.Level;
        Plan.Place = -1;
        Plan.Where = Q.Name;
        Where = Square+Spot->At;
        return true;
    }
    for (int32 I=0, Seen=Quarries().Num(); I<int32(Atlas.size()); ++I)
    {
        const auto& P = Atlas[I];
        if ((P.Kind!=Terra::Boss && P.Kind!=Terra::Fort && P.Kind!=Terra::Guild) || !FieldOf(I,Where)) continue;
        if (Seen++!=Id) continue;
        Plan.Aim = P.Kind==Terra::Boss ? WorldBoss : P.Kind==Terra::Fort ? Fort : GuildPost;
        Plan.Level = P.Low;
        Plan.Place = I;
        Plan.Where = P.Name;
        return true;
    }
    return false;
}

void ACyradilController::ChooseQuarry(int32 Id)
{
    FVector Where;
    const auto Picks = Draft.Picks;
    Quarry = Id;
    Draft.Foes.clear();
    if (!QuarryAt(Id,Draft,Where)) return;
    Draft.Picks = Picks;
}

void ACyradilController::RaidTab(Guild::FLayout& UI)
{
    using namespace Guild;
    auto& State = Crew();
    auto& Village = Look->Village.State;
    if (Raiding())
    {
        UI.Text(100,190,1000,50,Words(Raid.Plan.Where),25,Gold);
        UI.Live(100,250,1000,40,[this] { return FString::Printf(TEXT("%s    ·    %d of %d still standing"),UTF8_TO_TCHAR(StageNames[Raid.Stage]),Raid.Standing(),int32(Raid.Band.size())); },19);
        for (int32 K=0; K<int32(Raid.Band.size()); ++K)
        {
            const auto& F = Raid.Band[K];
            const float X = 100+K%5*202, Y = 320+K/5*62;
            UI.Box(X,Y,194,54,Color(0x22223a));
            UI.Text(X+8,Y+3,178,26,F.Dead ? FString(TEXT("Fallen")) : WorkerName(F.Id),15,F.Dead ? Soft : Color(Squad::Colors[F.Squad]));
            UI.Box(X+10,Y+34,174,9,Edge);
            UI.Box(X+11,Y+35,172*(F.Up() ? F.Health/F.Most : 0),7,Green);
        }
        UI.Button(400,570,400,46,bConfirm ? TEXT("Yes, fall back to Briarwell") : TEXT("Sound the retreat"),[this] {
            if (!bConfirm) { bConfirm = true; return ShowGuildPanel(); }
            bConfirm = false;
            EndRaid(false);
            ClosePanels();
        },bConfirm,Raid.Running());
        UI.Text(300,622,600,26,TEXT("A retreat counts as a defeat. Whoever lies on the field may be lost."),14,Soft);
        return;
    }
    FRaidPlan Look1;
    FVector Where;
    if (Draft.Where.empty()) ChooseQuarry(Quarry);
    std::erase_if(Draft.Picks,[&](const FPick& P) { return !State.People[Members::Slot(P.Id)].Free(); });
    UI.Text(40,120,360,30,TEXT("Where to"),20,Gold,HAlign_Left);
    int32 Known = 0;
    while (Known<200 && QuarryAt(Known,Look1,Where)) ++Known;
    constexpr int32 Rows = 7;
    static int32 FieldPage = 0;
    for (int32 K=0; K<Rows; ++K)
    {
        const int32 Id = FieldPage*Rows+K;
        if (Id>=Known || !QuarryAt(Id,Look1,Where)) break;
        const float Y = 154+K*38;
        UI.Box(38,Y,362,35,Id==Quarry ? Color(0x6b3a2a) : Color(0x22223a));
        UI.Text(48,Y,190,34,Words(Look1.Where),16,Paper,HAlign_Left);
        UI.Text(240,Y,152,34,FString::Printf(TEXT("%s   %d+"),*(Look1.Aim==Defence ? FString(TEXT("Defence")) : FString(AimNames[Look1.Aim])),Look1.Level),14,Soft,HAlign_Right);
        UI.Hit(38,Y,362,35,[this,Id] { ChooseQuarry(Id); ShowGuildPanel(); },{},FName(*FString::Printf(TEXT("Field%d"),Id)));
    }
    Pages(UI,38,424,362,FieldPage,Known,Rows,[this] { ShowGuildPanel(); });
    QuarryAt(Quarry,Look1,Where);
    const int32 Low = Look1.Level, High = FMath::Min(100,FMath::Max(Low,State.Best())+8);
    Draft.Level = FMath::Clamp(Draft.Level,Low,High);
    UI.Text(38,464,120,34,TEXT("Their level"),16,Soft,HAlign_Left);
    UI.Button(164,464,44,34,TEXT("-"),[this] { --Draft.Level; ShowGuildPanel(); },false,Draft.Level>Low);
    UI.Text(212,464,140,34,FString::FromInt(Draft.Level),20);
    UI.Button(356,464,44,34,TEXT("+"),[this] { ++Draft.Level; ShowGuildPanel(); },false,Draft.Level<High);
    const int32 N = int32(Draft.Picks.size());
    Draft.Foes = HostFor(Draft,N);
    const auto& Foes = Draft.Foes;
    UI.Text(38,504,362,24,TEXT("Waiting there"),16,Gold,HAlign_Left);
    for (int32 K=0; K<int32(Foes.size()) && K<4; ++K)
        UI.Text(48,528+K*21,352,21,FString::Printf(TEXT("%d x %s, level %d"),Foes[K].Count,UTF8_TO_TCHAR(Beast::Species[Foes[K].Species].Label),Foes[K].Level),14,Paper,HAlign_Left);
    const int32 Meals = FState::Meals(Village), Tonics = FState::Tonics(Village), Doses = FState::TonicsFor(FMath::Max(1,N));
    Draft.Food &= Meals>=FMath::Max(1,N);
    Draft.Potions &= Tonics>=Doses;
    UI.Button(38,620,179,34,FString::Printf(TEXT("%sFood  %d / %d"),Draft.Food ? TEXT("+ ") : TEXT(""),FMath::Max(1,N),Meals),[this] { Draft.Food = !Draft.Food; ShowGuildPanel(); },Draft.Food,Meals>=FMath::Max(1,N));
    UI.Button(221,620,179,34,FString::Printf(TEXT("%sTonics  %d / %d"),Draft.Potions ? TEXT("+ ") : TEXT(""),Doses,Tonics),[this] { Draft.Potions = !Draft.Potions; ShowGuildPanel(); },Draft.Potions,Tonics>=Doses);
    const int32 Kinds = Draft.Walled() ? SiegeKinds() : 0;
    Draft.Siege = Draft.Siege ? Kinds : 0;
    if (Kinds) UI.Button(38,656,362,28,FString::Printf(TEXT("%sSiege supplies  %d / 3   ·   foes -%d%%"),Draft.Siege ? TEXT("+ ") : TEXT(""),Kinds,12*Kinds),
        [this,Kinds] { Draft.Siege = Draft.Siege ? 0 : Kinds; ShowGuildPanel(); },Draft.Siege>0);
    else UI.Text(38,656,362,24,Draft.Walled() ? TEXT("Ladders, fire pots and a ram weaken their defenders.") : TEXT("Food adds health. Tonics are drunk in time of need."),13,Soft);

    const float X = 418;
    UI.Box(X-9,122,1,562,Brass);
    constexpr const TCHAR* Duty[] = {TEXT("Stands in front"),TEXT("Close fighters"),TEXT("Fights from afar"),TEXT("Healers")};
    constexpr int32 Listed = 8;
    for (int32 S=0; S<Squads; ++S)
    {
        const float At = X+S*187;
        const auto Tint = Color(Squad::Colors[S]);
        UI.Box(At,122,183,270,Color(0x22223a));
        UI.Box(At,122,183,3,Tint);
        UI.Text(At+6,126,100,26,SquadNames[S],17,Tint,HAlign_Left);
        UI.Text(At+84,126,93,26,Duty[S],12,Soft,HAlign_Right);
        int32 Row = 0, Count = 0;
        for (int32 K=0; K<N; ++K) Count += Draft.Picks[K].Squad==S;
        for (int32 K=0; K<N; ++K)
        {
            if (Draft.Picks[K].Squad!=S) continue;
            if (Row>=Listed || (Row==Listed-1 && Count>Listed)) break;
            const int32 I = Members::Slot(Draft.Picks[K].Id);
            const float Y = 156+Row++*29;
            UI.Box(At+4,Y,175,26,Color(0x2f2e4c));
            UI.Text(At+10,Y,98,25,Words(State.Name(I)),13,Paper,HAlign_Left);
            UI.Text(At+108,Y,42,25,FString::Printf(TEXT("Lv %d"),State.People[I].Level),12,RoleColor(State.People[I].Role));
            UI.Hit(At+4,Y,148,26,[this,K] { Draft.Picks[K].Squad = (Draft.Picks[K].Squad+1)%Squads; ShowGuildPanel(); },TEXT("Move to the next squad"));
            UI.Text(At+153,Y,24,25,TEXT("x"),14,Red);
            UI.Hit(At+153,Y,26,26,[this,K] { Draft.Picks.erase(Draft.Picks.begin()+K); ShowGuildPanel(); },TEXT("Leave them at home"));
        }
        if (Count>Listed) UI.Text(At+4,156+(Listed-1)*29,175,26,FString::Printf(TEXT("and %d more"),Count-Listed+1),13,Soft);
        if (!Count) UI.Text(At+4,230,175,40,TEXT("Nobody yet"),14,Color(0x7d7591));
    }
    TArray<int32> Free;
    for (int32 I=0; I<Slots; ++I)
        if (State.People[I].Free() && std::none_of(Draft.Picks.begin(),Draft.Picks.end(),[&](const FPick& P) { return Members::Slot(P.Id)==I; })) Free.Add(I);
    Free.StableSort([&](int32 A, int32 B) { return State.People[A].Level>State.People[B].Level; });
    constexpr int32 Hands = 16;
    HandPage = FMath::Clamp(HandPage,0,FMath::Max(0,(Free.Num()-1)/Hands));
    for (int32 K=0; K<Hands; ++K)
    {
        const int32 At = HandPage*Hands+K;
        if (!Free.IsValidIndex(At)) break;
        const int32 I = Free[At];
        const auto& P = State.People[I];
        const float XX = X+K%4*187, Y = 400+K/4*31;
        UI.Box(XX,Y,183,28,Color(0x2b2a45));
        UI.Box(XX,Y,3,28,RoleColor(P.Role));
        UI.Text(XX+9,Y,98,27,Words(State.Name(I)),13,P.Follows ? Green : Paper,HAlign_Left);
        UI.Text(XX+108,Y,71,27,FString::Printf(TEXT("%s %d"),UTF8_TO_TCHAR(RoleNames[P.Role]),P.Level),12,RoleColor(P.Role),HAlign_Right);
        UI.Hit(XX,Y,183,28,[this,I] {
            if (int32(Draft.Picks.size())<MostFighters) Draft.Picks.push_back({IdOf(I),Crew().SquadFor(I)});
            ShowGuildPanel();
        },{},FName(*FString::Printf(TEXT("Raider%d"),I)));
    }
    if (Free.IsEmpty()) UI.Text(X,440,744,40,N ? TEXT("Everyone who is free is coming.") : TEXT("Nobody is free to march."),15,Soft);
    Pages(UI,X,528,370,HandPage,Free.Num(),Hands,[this] { ShowGuildPanel(); });
    UI.Button(X+374,528,183,34,TEXT("Pick the strongest"),[this] { Crew().Fill(Draft); ShowGuildPanel(); });
    UI.Button(X+561,528,183,34,TEXT("Clear"),[this] { Draft.Picks.clear(); ShowGuildPanel(); },false,N>0);
    const int32 Match = State.Match(Draft,Look->Level);
    UI.Text(X,570,744,30,FString::Printf(TEXT("You and %d of %d    ·    %s"),N,MostFighters,UTF8_TO_TCHAR(FState::Verdict(Match))),17,Match>=120 ? Green : Match>=85 ? Gold : Red);
    UI.Box(X+60,602,624,9,Edge);
    UI.Box(X+61,603,622*FMath::Clamp(Match/200.f,0.f,1.f),7,Match>=120 ? Green : Match>=85 ? Gold : Red);
    UI.Text(X,614,744,22,TEXT("The fallen can be helped up for 40 seconds. After that they are gone for good."),13,Soft);
    UI.Button(X,640,744,44,TEXT("Lead the raid"),[this] {
        FRaidPlan Going;
        FVector Field1;
        if (!QuarryAt(Quarry,Going,Field1)) return;
        const FRaidPlan Plan = Draft;
        StartRaid(Plan,Field1);
        Draft.Picks.clear();
    },true,N>0);
}

void ACyradilController::ReportsTab(Guild::FLayout& UI)
{
    using namespace Guild;
    auto& Reports = Crew().Reports;
    if (Reports.empty())
    {
        UI.Text(200,360,800,50,TEXT("No party has come home yet. Their reports will be kept here."),18,Soft);
        return;
    }
    Told = FMath::Clamp(Told,0,int32(Reports.size())-1);
    Pages(UI,40,654,440,ReportPage,int32(Reports.size()),ReportRows,[this] { ShowGuildPanel(); });
    for (int32 Row=0; Row<ReportRows; ++Row)
    {
        const int32 K = ReportPage*ReportRows+Row;
        if (K>=int32(Reports.size())) break;
        const auto& R = Reports[K];
        const float Y = 126+Row*40;
        UI.Box(38,Y,444,37,K==Told ? Color(0x6b3a2a) : Color(0x22223a));
        UI.Box(38,Y,4,37,OutcomeColor(R.Outcome));
        UI.Text(52,Y,310,36,(R.Read ? TEXT("") : TEXT("New   "))+Words(R.Title),15,R.Read ? Soft : Paper,HAlign_Left);
        UI.Text(366,Y,108,36,FString::Printf(TEXT("Day %d"),R.Day),13,R.Lost ? Red : Soft,HAlign_Right);
        UI.Hit(38,Y,444,37,[this,K] { Told = K; ShowGuildPanel(); },{},FName(*FString::Printf(TEXT("Report%d"),K)));
    }
    auto& R = Reports[Told];
    R.Read = true;
    const float X = 510;
    UI.Box(X-14,122,1,562,Brass);
    UI.Text(X,130,650,42,Words(R.Title),24,Gold);
    UI.Text(X,172,650,30,FString::Printf(TEXT("%s    ·    Day %d"),*(R.Raid ? FString(R.Outcome==Failure ? TEXT("Defeat") : TEXT("Victory")) : FString(OutcomeNames[R.Outcome])),R.Day),18,OutcomeColor(R.Outcome));
    FString Text;
    for (const auto& Each : R.Lines) Text += Words(Each)+TEXT("\n\n");
    Paragraph(UI,X+20,222,610,390,Text,17,Paper);
    UI.Text(X,628,650,34,FString::Printf(TEXT("%d gold    ·    %+d reputation%s"),R.Gold,R.Fame,R.Lost ? *FString::Printf(TEXT("    ·    %d lost"),R.Lost) : TEXT("")),17,R.Lost ? Red : Gold);
}

void ACyradilController::MemorialTab(Guild::FLayout& UI)
{
    using namespace Guild;
    const auto& Graves = Crew().Graves;
    UI.Text(40,124,1120,40,Graves.empty() ? TEXT("The slate is bare") : TEXT("They were ours, and we remember them"),22,Gold);
    if (Graves.empty())
    {
        UI.Text(200,350,800,50,TEXT("Nobody has died in the guild’s service. May it stay so."),18,Soft);
        return;
    }
    Pages(UI,420,654,360,GravePage,int32(Graves.size()),GraveRows,[this] { ShowGuildPanel(); });
    for (int32 Row=0; Row<GraveRows; ++Row)
    {
        const int32 K = int32(Graves.size())-1-(GravePage*GraveRows+Row);
        if (K<0) break;
        const auto& G = Graves[K];
        const float X = 42+Row%2*562, Y = 172+Row/2*59;
        UI.Box(X,Y,554,55,Color(0x22223a));
        UI.Box(X,Y,4,55,G.Id>=0 ? Gold : Brass);
        UI.Text(X+14,Y+3,290,27,Words(G.Name),18,G.Id>=0 ? Gold : Paper,HAlign_Left);
        UI.Text(X+304,Y+3,242,27,FString::Printf(TEXT("%s, level %d    ·    Day %d"),UTF8_TO_TCHAR(ClassNames[FMath::Clamp(G.Class,0,4)]),G.Level,G.Day),14,Soft,HAlign_Right);
        UI.Text(X+14,Y+29,400,22,Words(G.Cause),14,Paper,HAlign_Left);
        UI.Text(X+416,Y+29,130,22,FString::Printf(TEXT("%d missions, %d raids"),G.Missions,G.Raids),12,Soft,HAlign_Right);
    }
}
