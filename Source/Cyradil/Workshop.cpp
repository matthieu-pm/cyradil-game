#include "Cyradil.h"
#include "GuildLayout.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

using namespace Trades;

namespace
{
constexpr int32 Rows=9;
constexpr const TCHAR* Priorities[]={TEXT("Low"),TEXT("Normal"),TEXT("High")};

FString Text(const char* Value) { return UTF8_TO_TCHAR(Value); }

/** How each bench is worked: the clip, and what the heir holds. */
struct FBearing { const TCHAR* Clip; const TCHAR* Tool; };
constexpr FBearing Bearings[]={
    {TEXT("Hammer"),TEXT("Village/Tool2")}, {TEXT("Water"),TEXT("Props/Ladle")}, {TEXT("Plant"),TEXT("")},
    {TEXT("Harvest"),TEXT("Props/Knife0")}, {TEXT("Plant"),TEXT("")}
};

FHeirItem Sample(const FRecipe& R, FPattern P)
{
    if (R.Kind==Loot::Gear) return FHeirItem::From(Loot::FItem::Make(P.Slot,P.Base,R.Base));
    auto Item=Loot::FItem::Stack(R.Kind,P.Slot,R.Yield);
    if (R.Kind==Loot::Tool) Item.Base=R.Base;
    return FHeirItem::From(Item);
}

FHeirItem Good(int32 Id) { return FHeirItem::From(Loot::FItem::Stack(Loot::Material,Id,1)); }

GuildArt::FImage Picture(int32 Id)
{
    return IsGood(Id) ? GuildArt::Good(Id-Goods) : GuildArt::Item(Good(Id),0);
}

int32 Percent(int32 PerMille) { return FMath::RoundToInt(PerMille*.1f); }

/** What a trade opens up next after a level, soonest first. */
TArray<FString> Ahead(int32 Trade, int32 Level, int32 Most)
{
    TArray<TPair<int32,FString>> List;
    for (const auto& R : Resources)
        if (R.Trade==Trade && R.Level>Level) List.Emplace(R.Level,Text(NameOf(R.Id)));
    for (const auto& R : Recipes)
        if (R.Trade==Trade && R.Level>Level) List.Emplace(R.Level,Text(R.Name));
    List.StableSort([](const auto& A,const auto& B) { return A.Key<B.Key; });
    TArray<FString> Lines;
    for (int32 I=0; I<FMath::Min(Most,List.Num()); ++I) Lines.Add(FString::Printf(TEXT("%d   %s"),List[I].Key,*List[I].Value));
    return Lines;
}
}

/** The bar the timing step is played on. */
class SStrikeBar : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SStrikeBar) {}
    SLATE_END_ARGS()
    void Construct(const FArguments&, ACyradilController* Owner)
    {
        Player=Owner;
        SetVisibility(EVisibility::HitTestInvisible);
        ForceVolatile(true);
    }
    FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
    int32 OnPaint(const FPaintArgs&, const FGeometry& Bounds, const FSlateRect&, FSlateWindowElementList& Out,
        int32 Layer, const FWidgetStyle&, bool) const override
    {
        using namespace Guild;
        const auto* P=Player.Get();
        if (!P || !P->bTiming) return Layer;
        const auto& T=P->Timing;
        const auto Size=Bounds.GetLocalSize();
        const float W=Size.X, H=Size.Y;
        const auto* White=FCoreStyle::Get().GetBrush("WhiteBrush");
        auto Box=[&](float X, float Y, float Wide, float High, FLinearColor Tint) {
            if (Wide<=0) return;
            FSlateDrawElement::MakeBox(Out,++Layer,Bounds.ToPaintGeometry(FVector2f(Wide,High),FSlateLayoutTransform(FVector2f(X,Y))),
                White,ESlateDrawEffect::None,Tint);
        };
        const float Top=16, Tall=H-32;
        Box(0,Top-3,W,Tall+6,Edge);
        Box(3,Top,W-6,Tall,Color(0x4a2d3f));
        for (int32 I=1; I<20; ++I) Box(I*W/20,Top+Tall-7,1,7,FLinearColor(1,1,1,.13f));
        const float Room=W-12;
        // The stirring spoon comes round again, so a sweet spot near an end wraps to the other.
        auto Zone=[&](float Half, FLinearColor Tint) {
            for (float Shift : {-1.f,0.f,1.f})
            {
                if (Shift && T.Rhythm!=Stir) continue;
                const float From=FMath::Clamp(T.Sweet+Shift-Half,0.f,1.f), To=FMath::Clamp(T.Sweet+Shift+Half,0.f,1.f);
                Box(6+Room*From,Top+2,Room*(To-From),Tall-4,Tint);
            }
        };
        if (!T.Finished())
        {
            Zone(T.Width/2,Color(0x2f7a4d));
            Zone(T.Width*.225f,Green);
            const float X=6+Room*T.Position();
            const bool Struck=P->SinceStrike<.16f;
            Box(X-5,Top-10,10,Tall+20,Edge);
            Box(X-3,Top-8,6,Tall+16,Struck ? Gold : Paper);
        }
        for (int32 I=0; I<T.Strikes; ++I)
        {
            const float X=W/2+(I-(T.Strikes-1)*.5f)*22;
            Box(X-7,H-9,14,9,Edge);
            Box(X-5,H-7,10,5,I<T.Done ? Gold : Color(0x4a4560));
        }
        return Layer;
    }
private:
    TWeakObjectPtr<ACyradilController> Player;
};

bool ACyradilController::AtHome() const
{
    if (Town || !Hero || InOven() || RoomIndex>=WideRoom) return false;
    return RoomIndex!=INDEX_NONE || PlaceAt(Hero->GetActorLocation()-Square)==0;
}

int32 ACyradilController::RoomBench() const
{
    if (Town || InOven() || RoomIndex==INDEX_NONE || RoomIndex>=WideRoom) return INDEX_NONE;
    // Oren's anvil and the pantry hearth are open to anybody from the first day.
    if (RoomIndex<6) return RoomIndex==3 ? 0 : RoomIndex==4 ? Cooking-FirstCraft : INDEX_NONE;
    if (Upstairs()) return INDEX_NONE;
    const auto& S=Look->Village.State.Site[RoomIndex-6];
    const int32 Trade=S.Level ? MakesAt(S.Kind) : -1;
    return Trade<0 ? INDEX_NONE : Trade-FirstCraft;
}

void ACyradilController::OpenBench(int32 Bench, bool Home)
{
    if (!Hero || Hero->bCreating || Bench<0 || Bench>=StationCount || Dying>0) return;
    StopGathering();
    ClosePanels();
    Station=Bench;
    bHomeBench=Home;
    BenchFilter=BenchPage=Pattern=0;
    Recipe=INDEX_NONE;
    BatchSize=5;
    BenchNote.Reset();
    LastMade=FHeirItem();
    LastMade.Count=0;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    if (Home && RoomIndex>=6)
    {
        // The nearest bench along the walls, worked from the middle of the room.
        const auto& S=Look->Village.State.Site[RoomIndex-6];
        const int32 Level=FMath::Max(1,S.Level);
        FVector Best=FVector::ZeroVector;
        double Closest=1e9;
        for (int32 I=0; I<Level; ++I)
        {
            const FVector At=Inside(6)+FVector(I/2==2 ? -853 : -182-292*(I/2),(490+105*Level-160.)*(I%2 ? 1 : -1),0);
            const double Gap=FVector::Dist2D(At,Hero->GetActorLocation());
            if (Gap<Closest) { Closest=Gap; Best=At; }
        }
        const FVector Out(0,Best.Y>Inside(6).Y ? -1 : 1,0);
        Hero->SetActorLocationAndRotation(FVector(Best.X,Best.Y,103)+Out*118,(-Out).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
    }
    // Oren's anvil and the pantry hearth stand where the old rooms were built with them.
    else if (Home) Hero->SetActorLocationAndRotation(Inside(RoomIndex)+(RoomIndex==3 ? FVector(-566,-226,103) : FVector(-213,446,103)),
        FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    ShowBench();
}

int32 ACyradilController::Holding(int32 Id) const
{
    const auto& S=Look->Craft.State;
    if (IsGood(Id)) return bHomeBench ? Look->Village.State.Stock[Id-Goods] : 0;
    return Look->Count(Loot::Material,Id)+(bHomeBench ? S.Store[Id] : 0);
}

bool ACyradilController::Affordable(const FRecipe& R, int32 Times) const
{
    for (const auto& Need : R.Needs) if (Need.Count && Holding(Need.Id)<Need.Count*Times) return false;
    return true;
}

bool ACyradilController::TakeMaterials(const FRecipe& R)
{
    if (!Affordable(R)) return false;
    for (const auto& Need : R.Needs)
    {
        if (!Need.Count) continue;
        const int32 Mine=IsGood(Need.Id) ? 0 : FMath::Min(Need.Count,Look->Count(Loot::Material,Need.Id));
        if (Mine) SpendMaterial(Need.Id,Mine);
        if (Need.Count>Mine) Look->Craft.State.Put(Look->Village.State,Need.Id,Mine-Need.Count);
    }
    return true;
}

FHeirItem ACyradilController::FinishCraft(double Score)
{
    const auto& R=Recipes[Recipe];
    const auto List=Patterns(R);
    const int32 Level=Look->Skill(R.Trade);
    Loot::FRandom Random(FMath::Rand32());
    LastMade=FHeirItem::From(Make(R,List[FMath::Clamp(Pattern,0,int32(List.size())-1)],Score,Level,
        Look->Effective().Value[Training::Luck],Random));
    Look->Add(LastMade);
    const int32 Xp=Learned(R.Xp(),Level,R.Level);
    const FString Made=LastMade.Count>1 ? FString::Printf(TEXT("%s x%d"),*LastMade.Name(),LastMade.Count) : LastMade.Name();
    Notice=FString::Printf(TEXT("%s    ·    %s    ·    +%d %s"),*Text(Praise(Score)),*Made,Xp,*Text(Names[R.Trade]));
    NoticeTime=4;
    Learn(R.Trade,Xp);
    BenchNote=Notice;
    Save();
    return LastMade;
}

void ACyradilController::BeginCraft()
{
    if (Recipe==INDEX_NONE || bTiming) return;
    const auto& R=Recipes[Recipe];
    if (Look->Skill(R.Trade)<R.Level || !TakeMaterials(R)) return;
    Timing.Begin(R,Look->Skill(R.Trade),FMath::Rand32());
    bTiming=true;
    Settle=.8f;
    SinceStrike=1;
    const auto& How=Bearings[Timing.Rhythm];
    Hero->Work=How.Clip;
    Hero->Hold(How.Tool);
    TimingPanel();
}

void ACyradilController::CraftMany(int32 Times)
{
    if (Recipe==INDEX_NONE || bTiming) return;
    const auto& R=Recipes[Recipe];
    if (Look->Skill(R.Trade)<R.Level) return;
    const int32 Before=Look->Skill(R.Trade);
    int32 Made=0, Xp=0;
    Loot::FRandom Random(FMath::Rand32());
    const auto List=Patterns(R);
    while (Made<Times && TakeMaterials(R))
    {
        const int32 Level=Look->Skill(R.Trade), Gain=Learned(R.Xp(),Level,R.Level);
        LastMade=FHeirItem::From(Make(R,List[FMath::Clamp(Pattern,0,int32(List.size())-1)],Plain,Level,
            Look->Effective().Value[Training::Luck],Random));
        Look->Add(LastMade);
        Look->Craft.State.Hero[R.Trade].Gain(Gain);
        Xp+=Gain;
        ++Made;
    }
    if (!Made) return;
    BenchNote=FString::Printf(TEXT("Made %d plain    ·    %s    ·    +%d %s"),Made,*Sample(R,List[Pattern]).Name(),Xp,*Text(Names[R.Trade]));
    if (Look->Skill(R.Trade)>Before) BenchNote+=FString::Printf(TEXT("    ·    Level %d"),Look->Skill(R.Trade));
    Save();
    ShowBench();
}

void ACyradilController::TimingPanel()
{
    using namespace Guild;
    FLayout UI;
    const auto& R=Recipes[Recipe];
    const auto Item=Sample(R,Patterns(R)[Pattern]);
    UI.Panel(0,0,700,196,Item.Name());
    UI.Icon(24,16,32,TEXT("wing"));
    UI.Icon(644,16,32,TEXT("wingR"));
    UI.Put(104,66,492,66,SNew(SStrikeBar,this));
    UI.Box(26,70,62,62,Edge);
    UI.Art(29,73,56,56,GuildArt::Item(Item,Look->Body));
    UI.Live(606,76,76,48,[this] { return Timing.Done ? FString::Printf(TEXT("%d%%"),FMath::RoundToInt(Timing.Score()*100)) : FString(); },21,Gold);
    UI.Live(40,144,400,34,[this] {
        if (Timing.Finished()) return Text(Praise(Timing.Score()));
        if (!Timing.Done) return Text(Verbs[Timing.Rhythm])+TEXT(" when the marker crosses the bright band");
        return FString(Timing.Last>=.95f ? TEXT("Perfect!") : Timing.Last>=.7f ? TEXT("Good") : Timing.Last>=.3f ? TEXT("A little off") : TEXT("Missed"));
    },17,Paper);
    UI.Button(460,143,214,40,TEXT("E   ")+Text(Verbs[Timing.Rhythm]),[this] { StrikeWork(); },true);
    ShowPanel(SNew(SScaleBox).Stretch(EStretch::ScaleToFit).Visibility(EVisibility::SelfHitTestInvisible)
        [SNew(SBox).WidthOverride(1440).HeightOverride(900).HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,56)
            .Visibility(EVisibility::SelfHitTestInvisible)
            [SNew(SBox).WidthOverride(700).HeightOverride(196)[UI.Canvas]]]);
}

void ACyradilController::ShowBench()
{
    using namespace Guild;
    const int32 Trade=FirstCraft+Station;
    auto& S=Look->Craft.State;
    const auto& G=Look->Village.State;
    const auto& Skill=S.Hero[Trade];
    FLayout UI;
    UI.Panel(0,0,1200,740,Text(Stations[Station]));
    UI.Text(24,14,330,40,FString::Printf(TEXT("%s   %d"),*Text(Names[Trade]),Skill.Level),20,Gold,HAlign_Left);
    const float Share=Skill.Level>=MaxLevel ? 1.f : float(Skill.Xp)/XpToNext(Skill.Level);
    UI.Box(222,26,154,16,Edge);
    UI.Box(224,28,150*Share,12,Gold);
    UI.Text(222,22,154,22,Skill.Level>=MaxLevel ? TEXT("Mastered") : FString::Printf(TEXT("%d / %d"),Skill.Xp,XpToNext(Skill.Level)),12,Skill.Level>=MaxLevel ? Color(0x2b1d24) : Paper);
    UI.Button(1060,14,119,39,TEXT("Close   Esc"),[this]{ClosePanels();});
    if (bHomeBench && RoomIndex>=6)
    {
        const int32 Kind=G.Site[RoomIndex-6].Kind;
        const bool Tonic=Kind==Briar::Apothecary;
        if (Tonic || Kind==Briar::Tavern || Kind==Briar::Bakery)
            UI.Button(822,14,226,39,FString::Printf(TEXT("%s   (%d)"),Tonic ? TEXT("Take a tonic") : TEXT("Share a meal"),G.Stock[Kind]),[this] {
                UseService(true);
                BenchNote=Notice;
                ShowBench();
            },false,G.Stock[Kind]>0 && G.Staff(Kind)>0);
    }

    constexpr const TCHAR* Filters[]={TEXT("All"),TEXT("Can make"),TEXT("Materials"),TEXT("Gear"),TEXT("Goods")};
    for (int32 I=0; I<5; ++I)
        UI.Button(24+101*I,72,99,40,Filters[I],[this,I] { BenchFilter=I; BenchPage=0; Recipe=INDEX_NONE; Pattern=0; ShowBench(); },BenchFilter==I);
    TArray<int32> List;
    for (int32 I=0; I<RecipeCount; ++I)
    {
        const auto& R=Recipes[I];
        if (R.Trade!=Trade) continue;
        const bool Fits=BenchFilter==0 || (BenchFilter==1 ? Skill.Level>=R.Level && Affordable(R) : BenchFilter==2 ? R.Kind==Loot::Material :
            BenchFilter==3 ? R.Kind==Loot::Gear : R.Kind!=Loot::Gear && R.Kind!=Loot::Material);
        if (Fits) List.Add(I);
    }
    // The best the heir can make first, then what comes next.
    List.StableSort([Level=Skill.Level](int32 A,int32 B) {
        const int32 X=Recipes[A].Level, Y=Recipes[B].Level;
        const bool Open=X<=Level, Other=Y<=Level;
        return Open!=Other ? Open : Open ? X>Y : X<Y;
    });
    const int32 Pages=FMath::Max(1,FMath::DivideAndRoundUp(List.Num(),Rows));
    BenchPage=FMath::Clamp(BenchPage,0,Pages-1);
    const auto Suited=[this](int32 Id) {
        const auto Designs=Patterns(Recipes[Id]);
        for (int32 I=0; Recipes[Id].Kind==Loot::Gear && I<int32(Designs.size()); ++I)
            if (Designs[I].Slot!=Loot::Weapon || Loot::Usable(Look->Job,Designs[I].Base)) return I;
        return 0;
    };
    if (Recipe==INDEX_NONE && !List.IsEmpty())
    {
        Recipe=List[BenchPage*Rows];
        Pattern=Suited(Recipe);
    }
    UI.Box(24,120,505,526,Color(0x19192b));
    for (int32 I=0; I<Rows && BenchPage*Rows+I<List.Num(); ++I)
    {
        const int32 Id=List[BenchPage*Rows+I];
        const auto& R=Recipes[Id];
        const float Y=124+58*I;
        const bool Open=Skill.Level>=R.Level, Ready=Open && Affordable(R);
        UI.Box(28,Y,497,54,Id==Recipe ? Color(0x64393b) : Color(0x29263c));
        if (Id==Recipe) UI.Box(28,Y,4,54,Gold);
        UI.Art(38,Y+5,44,44,GuildArt::Item(Sample(R,Patterns(R)[0]),Look->Body),Open ? FLinearColor::White : FLinearColor(.3f,.3f,.35f));
        UI.Text(94,Y+2,300,50,Text(R.Name),18,!Open ? Soft*.7f : R.Kind==Loot::Gear ? RarityColor(R.Base) : Paper,HAlign_Left);
        UI.Text(396,Y+2,120,50,Open ? Ready ? FString(TEXT("Ready")) : FString::Printf(TEXT("Level %d"),R.Level) :
            FString::Printf(TEXT("Needs %d"),R.Level),15,!Open ? Red : Ready ? Green : Soft,HAlign_Right);
        UI.Hit(28,Y,497,54,[this,Id,Suited] { if (Recipe!=Id) Pattern=Suited(Id); Recipe=Id; BenchNote.Reset(); ShowBench(); },{},FName(*Text(R.Name)));
    }
    if (List.IsEmpty()) UI.Text(40,330,470,60,TEXT("Nothing here yet. Gather materials or try another list."),17,Soft);
    if (Pages>1)
    {
        UI.Button(24,654,60,36,TEXT("<"),[this] { --BenchPage; Recipe=INDEX_NONE; Pattern=0; ShowBench(); },false,BenchPage>0);
        UI.Text(94,654,365,36,FString::Printf(TEXT("%d / %d"),BenchPage+1,Pages),15,Soft);
        UI.Button(469,654,60,36,TEXT(">"),[this] { ++BenchPage; Recipe=INDEX_NONE; Pattern=0; ShowBench(); },false,BenchPage+1<Pages);
    }

    UI.Box(545,72,631,618,Color(0x19192b));
    if (Recipe!=INDEX_NONE)
    {
        const auto& R=Recipes[Recipe];
        const auto All=Patterns(R);
        const int32 Kinds=int32(All.size());
        Pattern=FMath::Clamp(Pattern,0,Kinds-1);
        const auto Item=Sample(R,All[Pattern]);
        const bool Open=Skill.Level>=R.Level;
        UI.Box(561,86,112,112,Edge);
        UI.Box(564,89,106,106,Color(0x29263c));
        UI.Art(569,94,96,96,GuildArt::Item(Item,Look->Body));
        UI.Text(690,84,470,38,Item.Count>1 ? FString::Printf(TEXT("%s x%d"),*Item.Name(),Item.Count) : Item.Name(),22,
            R.Kind==Loot::Gear ? RarityColor(R.Base) : Gold,HAlign_Left);
        UI.Text(690,122,470,28,R.Kind==Loot::Material ? FString::Printf(TEXT("Crafting material   ·   worth %d gold"),ValueOf(R.Type)) : Item.Details(),16,Paper,HAlign_Left);
        if (Kinds>1)
        {
            UI.Button(690,158,46,36,TEXT("<"),[this,Kinds] { Pattern=(Pattern+Kinds-1)%Kinds; ShowBench(); });
            UI.Text(742,158,250,36,FString::Printf(TEXT("Design %d of %d%s"),Pattern+1,Kinds,
                R.Kind==Loot::Gear ? *(TEXT("   ·   ")+Text(Loot::SlotNames[All[Pattern].Slot])) : TEXT("")),15,Soft);
            UI.Button(998,158,46,36,TEXT(">"),[this,Kinds] { Pattern=(Pattern+1)%Kinds; ShowBench(); });
        }
        if (R.Kind==Loot::Gear && All[Pattern].Slot==Loot::Weapon && !Loot::Usable(Look->Job,All[Pattern].Base))
            UI.Text(1050,158,112,36,TEXT("Other class"),14,Red,HAlign_Right);

        UI.Text(561,208,300,28,TEXT("Materials"),17,Gold,HAlign_Left);
        UI.Text(861,208,300,28,bHomeBench ? TEXT("From your pack and the stores") : TEXT("From your pack"),14,Soft,HAlign_Right);
        int32 Row=0;
        for (const auto& Need : R.Needs)
        {
            if (!Need.Count) continue;
            const float Y=240+48*Row++;
            const int32 Have=Holding(Need.Id);
            UI.Box(561,Y,599,44,Color(0x29263c));
            UI.Art(567,Y+3,38,38,Picture(Need.Id));
            UI.Text(616,Y,330,44,Text(NameOf(Need.Id)),17,Paper,HAlign_Left);
            const FString Where=IsGood(Need.Id) ? bHomeBench ? TEXT("village stores   ") : TEXT("only at Briarwell   ") : TEXT("");
            UI.Text(900,Y,250,44,FString::Printf(TEXT("%s%d / %d"),*Where,Have,Need.Count),18,Have>=Need.Count ? Green : Red,HAlign_Right);
        }

        const int32 Over=Skill.Level-R.Level, Luck=Look->Effective().Value[Training::Luck];
        FString Outcome, Second;
        if (!Open) Outcome=FString::Printf(TEXT("Takes %s level %d"),*Text(Names[Trade]),R.Level);
        else if (R.Kind==Loot::Gear)
        {
            if (R.Base>=Loot::Epic) Outcome=TEXT("Good timing raises every bonus it comes with");
            else Outcome=FString::Printf(TEXT("Chance of %s:   plain work %d%%   ·   fine timing %d%%"),*Text(Loot::RarityNames[R.Base+1]),
                Percent(LiftChance(Plain,Over,Luck)),Percent(LiftChance(1,Over,Luck)));
            Second=R.Base ? TEXT("Good timing also raises the bonuses it comes with") : TEXT("Better pieces come with bonuses");
        }
        else if (Cuts(R)) Outcome=TEXT("Fine timing cuts a flawless stone, twice as strong");
        else Outcome=FString::Printf(TEXT("Chance of one extra:   plain work %d%%   ·   fine timing %d%%"),
            Percent(SpareChance(Plain,Over)),Percent(SpareChance(1,Over)));
        UI.Text(561,436,599,28,Outcome,16,Open ? Paper : Red,HAlign_Left);
        UI.Text(561,464,599,26,Second,15,Soft,HAlign_Left);
        if (Open) UI.Text(561,490,599,26,FString::Printf(TEXT("+%d %s"),Learned(R.Xp(),Skill.Level,R.Level),*Text(Names[Trade])),15,Soft,HAlign_Left);

        const bool Ready=Open && Affordable(R);
        UI.Button(561,526,296,50,TEXT("Make one"),[this] { BeginCraft(); },true,Ready);
        UI.Button(864,526,48,50,TEXT("-"),[this] { BatchSize=FMath::Max(1,BatchSize>5 ? BatchSize-5 : BatchSize-1); ShowBench(); },false,BatchSize>1);
        UI.Text(914,526,52,50,FString::FromInt(BatchSize),20,Gold);
        UI.Button(968,526,48,50,TEXT("+"),[this] { BatchSize=FMath::Min(50,BatchSize<5 ? BatchSize+1 : BatchSize+5); ShowBench(); },false,BatchSize<50);
        UI.Button(1022,526,138,50,TEXT("Make many"),[this] { CraftMany(BatchSize); },false,Ready);
        UI.Text(561,578,599,24,TEXT("Make one has a timing step. Make many skips it, at plain quality."),14,Soft);
        if (bHomeBench)
        {
            UI.Button(561,610,430,44,FString::Printf(TEXT("Order %d from the guild"),BatchSize),[this] {
                const int32 Id=Look->Craft.State.Order(Recipe,Pattern,BatchSize,false,1);
                BenchNote=Id ? TEXT("Ordered. Members with this trade will make it from the village stores.") : TEXT("The order book is full");
                Save();
                ShowBench();
            },false,int32(S.Orders.size())<MaxOrders);
            UI.Button(999,610,161,44,TEXT("Order book"),[this] { ClosePanels(); TradesTab=2; ToggleTrades(); });
            int32 Best=0;
            for (int32 I=0; I<Hands; ++I)
                if (MakesAt(S.JobOf(G,I))==Trade) Best=FMath::Max(Best,S.Hand[I].Skill[Trade].Level);
            const FString Who=!Best ? FString::Printf(TEXT("No %s in the guild yet"),*Text(Workers[Trade])) :
                Best<R.Level ? FString::Printf(TEXT("Your best %s is level %d, this takes %d"),*Text(Workers[Trade]),Best,R.Level) :
                FString::Printf(TEXT("Your best %s is level %d"),*Text(Workers[Trade]),Best);
            UI.Text(561,657,599,26,Who,14,Best>=R.Level ? Green : Soft);
        }
    }
    UI.Text(30,694,1140,32,BenchNote,16,Gold);
    ShowPanel(UI.Fit(1200,740));
}

void ACyradilController::ToggleTrades()
{
    if (!Hero || Hero->bCreating || Speaker!=INDEX_NONE || Dying>0 || bTiming) return;
    if (Busy())
    {
        const bool Mine=bTrades;
        ClosePanels();
        if (Mine) return;
    }
    StopGathering();
    bTrades=true;
    TradesPage=0;
    BenchNote.Reset();
    Hero->GetCharacterMovement()->StopMovementImmediately();
    TradesWindow();
}

void ACyradilController::WorkOrders()
{
    auto& S=Look->Craft.State;
    const auto Before=S.Orders.size();
    const int32 Raised=S.Cycle(Look->Village.State,[this](int32 Id) { return AwayFromWork(Id); });
    if (S.Orders.size()<Before && NoticeTime<=0)
    {
        Notice=TEXT("The guild has finished an order    ·    B to collect it");
        NoticeTime=4;
    }
    else if (Raised && NoticeTime<=0 && bTrades)
    {
        Notice=TEXT("Somebody got better at their trade");
        NoticeTime=3;
    }
    if (bTrades) TradesWindow();
}

void ACyradilController::TradesWindow()
{
    using namespace Guild;
    auto& S=Look->Craft.State;
    auto& G=Look->Village.State;
    const bool Home=AtHome();
    FLayout UI;
    UI.Panel(0,0,1200,740,TEXT("Trades"));
    UI.Icon(20,14,38,TEXT("book"));
    UI.Button(1060,14,119,39,TEXT("Close   Esc"),[this]{ClosePanels();});
    constexpr const TCHAR* Tabs[]={TEXT("Your trades"),TEXT("Members"),TEXT("Order book"),TEXT("Stores")};
    for (int32 I=0; I<4; ++I)
        UI.Button(28+I*286,68,282,43,Tabs[I],[this,I] { TradesTab=I; TradesPage=0; BenchNote.Reset(); TradesWindow(); },TradesTab==I);
    UI.Box(28,120,1143,560,Color(0x19192b));
    auto Pager=[&](int32 Pages, float X, float Y, float W) {
        if (Pages<2) return;
        UI.Button(X,Y,54,34,TEXT("<"),[this] { --TradesPage; TradesWindow(); },false,TradesPage>0);
        UI.Text(X+60,Y,W-120,34,FString::Printf(TEXT("%d / %d"),TradesPage+1,Pages),15,Soft);
        UI.Button(X+W-54,Y,54,34,TEXT(">"),[this] { ++TradesPage; TradesWindow(); },false,TradesPage+1<Pages);
    };
    auto Meter=[&](float X, float Y, float W, const FSkill& K) {
        UI.Box(X,Y,W,12,Edge);
        UI.Box(X+2,Y+2,(W-4)*(K.Level>=MaxLevel ? 1.f : float(K.Xp)/XpToNext(K.Level)),8,Gold);
    };
    if (TradesTab==0)
    {
        for (int32 T=0; T<TradeCount; ++T)
        {
            const float X=T<FirstCraft ? 40 : 606, Y=T<FirstCraft ? 160+86*T : 160+73*(T-FirstCraft);
            const float Tall=T<FirstCraft ? 80 : 68;
            const auto& K=S.Hero[T];
            UI.Box(X,Y,554,Tall,Color(0x29263c));
            UI.Art(X+8,Y+Tall/2-24,48,48,T<FirstCraft ? GuildArt::Item(FHeirItem::From([T,this] {
                auto Tool=Loot::FItem::Stack(Loot::Tool,ToolFor(T),1);
                Tool.Base=FMath::Max(0,Look->ToolGrade(ToolFor(T)));
                return Tool;
            }()),0) : GuildArt::Prop(FString(TEXT("Trade"))+Text(Names[T])));
            UI.Text(X+68,Y+4,156,30,Text(Names[T]),18,Gold,HAlign_Left);
            UI.Text(X+68,Y+32,50,30,FString::FromInt(K.Level),21,Paper,HAlign_Left);
            Meter(X+112,Y+41,112,K);
            const auto Next=Ahead(T,K.Level,2);
            UI.Text(X+240,Y+6,304,28,Next.Num() ? TEXT("At level ")+Next[0] : FString(K.Level<MaxLevel ? TEXT("More and rarer finds each level") : TEXT("Mastered")),15,Paper,HAlign_Left);
            if (Next.Num()>1) UI.Text(X+240,Y+34,304,28,TEXT("At level ")+Next[1],15,Soft,HAlign_Left);
        }
        UI.Text(40,126,554,30,TEXT("Gathering   ·   press E at a patch, and again in the notch for more"),15,Soft);
        UI.Text(606,126,554,30,TEXT("Making   ·   at a workshop bench"),15,Soft);
    }
    else if (TradesTab==1)
    {
        TArray<int32> People;
        for (int32 I=0; I<Hands; ++I)
            if (I<Briar::Members ? I<G.Size : Look->Village.Band.Joined[I-Briar::Members]) People.Add(I);
        if (!People.Contains(Apprentice)) Apprentice=People.IsEmpty() ? 0 : People[0];
        constexpr int32 Tall=10;
        const int32 Pages=FMath::Max(1,FMath::DivideAndRoundUp(People.Num(),Tall));
        TradesPage=FMath::Clamp(TradesPage,0,Pages-1);
        for (int32 N=TradesPage*Tall; N<FMath::Min(People.Num(),(TradesPage+1)*Tall); ++N)
        {
            const int32 I=People[N], Job=S.JobOf(G,I);
            const float Y=128+50*(N%Tall);
            const bool Off=AwayFromWork(IdOf(I));
            UI.Box(40,Y,540,46,I==Apprentice ? Color(0x64393b) : Color(0x29263c));
            UI.Text(52,Y,200,46,WorkerName(IdOf(I)),17,Paper,HAlign_Left);
            UI.Text(256,Y,120,46,Off ? TEXT("With you") : Text(Briar::Roles[Job]),15,Off ? Green : Soft,HAlign_Left);
            FString Best;
            for (int32 T : {GathersAt(Job),MakesAt(Job)})
                if (T>=0) Best+=FString::Printf(TEXT("%s%s %d"),Best.IsEmpty() ? TEXT("") : TEXT("   "),*Text(Names[T]),S.Hand[I].Skill[T].Level);
            UI.Text(380,Y,192,46,Best,15,Gold,HAlign_Right);
            UI.Hit(40,Y,540,46,[this,I] { Apprentice=I; TradesWindow(); });
        }
        Pager(Pages,40,634,540);
        if (People.IsEmpty()) UI.Text(200,360,800,60,TEXT("Build a guild house and recruit your first member at the planning table."),18,Soft);
        else
        {
            const int32 I=Apprentice, Job=S.JobOf(G,I);
            const bool Named=I>=Briar::Members;
            const auto& H=S.Hand[I];
            UI.Text(606,128,554,38,WorkerName(IdOf(I)),22,Gold);
            FString Doing=!Job ? TEXT("On patrol. Give them a workplace to learn a trade.") : MakesAt(Job)<0 && GathersAt(Job)<0 ? TEXT("This work teaches no trade") :
                H.Recipe>=0 ? FString::Printf(TEXT("Making %s   ·   %d more cycles"),*Text(Recipes[H.Recipe].Name).ToLower(),H.Left) :
                GathersAt(Job)>=0 ? TEXT("Gathering for the village stores") : TEXT("Waiting for an order they can fill");
            UI.Text(606,166,554,30,AwayFromWork(IdOf(I)) ? TEXT("Travelling with you") : Doing,16,Soft);
            for (int32 T=0; T<TradeCount; ++T)
            {
                const float X=606+278*(T/7), Y=206+34*(T%7);
                const auto& K=H.Skill[T];
                const bool Known=K.Level>1 || K.Xp;
                UI.Text(X,Y,120,30,Text(Names[T]),15,Known ? Paper : Soft*.7f,HAlign_Left);
                UI.Text(X+122,Y,34,30,FString::FromInt(K.Level),16,Known ? Gold : Soft*.7f,HAlign_Right);
                Meter(X+164,Y+10,96,K);
            }
            UI.Text(606,450,554,28,TEXT("Workplace"),17,Gold,HAlign_Left);
            auto Assign=[this,I,Named](int32 Kind) {
                auto& Village=Look->Village.State;
                const bool Ok=Named ? Look->Craft.State.Assign(Village,I-Briar::Members,Kind) : Village.Assign(I,Kind);
                if (Ok && Kind) Look->Party.Remove(IdOf(I));
                BenchNote=Ok ? WorkerName(IdOf(I))+(Kind ? TEXT(" starts as ")+Text(Briar::Roles[Kind]).ToLower() : FString(TEXT(" goes on patrol"))) : TEXT("Build that workplace first");
                Save();
                TradesWindow();
            };
            int32 N=0;
            for (int32 K=Briar::Empty; K<Briar::Market; ++K)
            {
                if (K==Briar::House) continue;
                UI.Button(606+139*(N%4),482+44*(N/4),136,40,Text(Briar::Roles[K]),[Assign,K] { Assign(K); },Job==K,!K || G.Level(K)>0);
                ++N;
            }
        }
    }
    else if (TradesTab==2)
    {
        constexpr int32 Tall=8;
        const int32 Count=int32(S.Orders.size()), Pages=FMath::Max(1,FMath::DivideAndRoundUp(Count,Tall));
        TradesPage=FMath::Clamp(TradesPage,0,Pages-1);
        for (int32 N=TradesPage*Tall; N<FMath::Min(Count,(TradesPage+1)*Tall); ++N)
        {
            const auto& O=S.Orders[N];
            const auto& R=Recipes[O.Recipe];
            const auto Item=Sample(R,Patterns(R)[O.Pattern]);
            const float Y=128+62*(N%Tall);
            UI.Box(40,Y,1120,58,Color(0x29263c));
            UI.Art(48,Y+6,46,46,GuildArt::Item(Item,Look->Body));
            UI.Text(106,Y+2,290,30,Item.Name(),17,R.Kind==Loot::Gear ? RarityColor(R.Base) : Paper,HAlign_Left);
            UI.Text(106,Y+29,290,26,FString::Printf(TEXT("%s %d"),*Text(Names[R.Trade]),R.Level),14,Soft,HAlign_Left);
            UI.Text(400,Y,90,58,FString::Printf(TEXT("%d / %d"),O.Made,O.Count),19,Gold);
            const auto Why=S.Status(G,O,[this](int32 Id) { return AwayFromWork(Id); });
            FString Lacking;
            if (Why==Short)
                for (const auto& Need : R.Needs)
                    if (Need.Count && S.Stored(G,Need.Id)<Need.Count)
                        Lacking=FString::Printf(TEXT("Stores lack %d %s"),Need.Count-S.Stored(G,Need.Id),*Text(NameOf(Need.Id)).ToLower());
            const FString Reasons[]={TEXT("On the bench"),TEXT("Next in line"),FString::Printf(TEXT("No %s at work"),*Text(Workers[R.Trade])),
                FString::Printf(TEXT("No %s of level %d"),*Text(Workers[R.Trade]),R.Level),TEXT("The workshop needs a higher level"),Lacking};
            UI.Text(496,Y,270,58,Reasons[Why],16,Why<=Ready ? Green : Red);
            const int32 Id=O.Id;
            auto Change=[this,Id](TFunction<void(FOrder&)> Do) {
                if (auto* Found=Look->Craft.State.Find(Id)) Do(*Found);
                Save();
                TradesWindow();
            };
            UI.Button(772,Y+9,128,40,FString(TEXT("Priority "))+Priorities[O.Priority],[Change] { Change([](FOrder& E) { E.Priority=(E.Priority+1)%3; }); });
            UI.Button(906,Y+9,124,40,O.Repeat ? TEXT("Repeating") : TEXT("Once"),[Change] { Change([](FOrder& E) { E.Repeat=!E.Repeat; }); },O.Repeat);
            UI.Button(1036,Y+9,116,40,TEXT("Cancel"),[this,Id] { Look->Craft.State.Cancel(Look->Village.State,Id); Save(); TradesWindow(); });
        }
        Pager(Pages,400,634,400);
        if (!Count) UI.Text(140,330,920,60,TEXT("No orders. Choose a recipe at any workshop bench in Briarwell and order it from the guild."),18,Soft);
    }
    else
    {
        UI.Text(40,124,560,34,TEXT("Materials in the village stores"),18,Gold,HAlign_Left);
        TArray<int32> Kept;
        for (int32 I=0; I<Loot::MaterialCount; ++I) if (S.Store[I]) Kept.Add(I);
        constexpr int32 Across=10, Full=60;
        const int32 Pages=FMath::Max(1,FMath::DivideAndRoundUp(Kept.Num(),Full));
        TradesPage=FMath::Clamp(TradesPage,0,Pages-1);
        for (int32 N=TradesPage*Full; N<FMath::Min(Kept.Num(),(TradesPage+1)*Full); ++N)
        {
            const int32 I=Kept[N], Cell=N%Full;
            const float X=40+70*(Cell%Across), Y=162+70*(Cell/Across);
            UI.Box(X,Y,66,66,Brass);
            UI.Box(X+2,Y+2,62,62,Color(0x29263c));
            UI.Art(X+8,Y+5,50,50,GuildArt::Item(Good(I),0));
            UI.Text(X+10,Y+42,52,22,FString::FromInt(S.Store[I]),15,Paper,HAlign_Right);
            UI.Hit(X,Y,66,66,[this,I,Home] {
                if (!Home) return;
                int& Left=Look->Craft.State.Store[I];
                const int32 Some=FMath::Min(Left,5);
                if (Some<=0) return;
                Left-=Some;
                Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,I,Some)));
                BenchNote=FString::Printf(TEXT("Took %d %s"),Some,*Text(Loot::MaterialNames[I]).ToLower());
                Save();
                TradesWindow();
            },FString::Printf(TEXT("%s   ·   click to take 5"),*Text(Loot::MaterialNames[I])));
        }
        if (Kept.IsEmpty()) UI.Text(60,320,660,60,TEXT("The stores hold no materials yet. Members who gather fill them."),17,Soft);
        Pager(Pages,40,590,696);
        UI.Button(40,630,340,42,TEXT("Store my materials"),[this] {
            int32 Moved=0;
            for (int32 I=Look->Items.Num()-1; I>=0; --I)
            {
                const auto Item=Look->Items[I].Rule();
                if (Item.Kind!=Loot::Material) continue;
                Look->Craft.State.Store[Item.Type]+=Item.Count;
                Moved+=Item.Count;
                Look->Items.RemoveAt(I);
            }
            BenchNote=FString::Printf(TEXT("Stored %d materials"),Moved);
            Save();
            TradesWindow();
        },false,Home && Look->Items.ContainsByPredicate([](const FHeirItem& Item) { return Item.Kind==Loot::Material; }));
        if (!Home) UI.Text(390,630,350,42,TEXT("Go home to Briarwell to use the stores"),15,Red);
        UI.Text(764,124,396,34,TEXT("Finished orders"),18,Gold,HAlign_Left);
        const int32 Shelf=int32(S.Shelf.size());
        for (int32 I=0; I<FMath::Min(Shelf,8); ++I)
        {
            const auto Item=FHeirItem::From(S.Shelf[I]);
            const float Y=162+56*I;
            UI.Box(764,Y,396,52,Color(0x29263c));
            UI.Art(770,Y+5,42,42,GuildArt::Item(Item,Look->Body));
            UI.Text(822,Y+1,328,27,Item.Count>1 ? FString::Printf(TEXT("%s x%d"),*Item.Name(),Item.Count) : Item.Name(),16,
                Item.Kind==Loot::Gear ? RarityColor(Item.Rarity) : Paper,HAlign_Left);
            UI.Text(822,Y+25,328,25,Item.Details(),13,Soft,HAlign_Left);
        }
        if (!Shelf) UI.Text(764,320,396,60,TEXT("Nothing waiting"),17,Soft);
        if (Shelf>8) UI.Text(764,608,396,22,FString::Printf(TEXT("and %d more"),Shelf-8),14,Soft);
        UI.Button(764,630,396,42,TEXT("Collect all"),[this] {
            auto& Things=Look->Craft.State.Shelf;
            for (const auto& Item : Things) Look->Add(FHeirItem::From(Item));
            BenchNote=FString::Printf(TEXT("Collected %d finished pieces"),int32(Things.size()));
            Things.clear();
            Save();
            TradesWindow();
        },true,Home && Shelf>0);
    }
    UI.Text(37,684,1124,38,BenchNote.IsEmpty() ? TEXT("Members work on their own, once every 30 seconds, from the village stores.") : BenchNote,16,Gold);
    ShowPanel(UI.Fit(1200,740));
}
