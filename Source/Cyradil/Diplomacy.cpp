#include "Cyradil.h"
#include "GuildLayout.h"
#include "RealmsLetters.h"
#include "Trade.h"
#include "GameFramework/CharacterMovementComponent.h"

/** The realms window on N: map, treaties, letters, holdings and the halls of the other guilds. */
namespace
{
using namespace Guild;
using Realms::You;
constexpr float Top=122, Bottom=690;

FString Text(const char* Value) { return UTF8_TO_TCHAR(Value); }
FString Text(const std::string& Value) { return UTF8_TO_TCHAR(Value.c_str()); }
FString Sentence(const std::string& Value)
{
    FString Out=Text(Value);
    if (!Out.IsEmpty()) Out[0]=FChar::ToUpper(Out[0]);
    return Out;
}
/** A faction as a heading rather than in a sentence. */
FString NameOf(int32 F) { return F==You ? FString(TEXT("Briarwell")) : F<0 ? FString(TEXT("Nobody")) : Text(Realms::Lands[F].Name); }
FString GuildOf(int32 F) { return F==You ? FString(TEXT("Your guild")) : F<0 ? FString(TEXT("Empty hall")) : Text(Realms::Lands[F].Guild); }
FString PlaceNamed(int32 Place) { return Text(Realms::PlaceNamed(Place)); }
FLinearColor Banner(int32 F) { return F==You ? Gold : F<0 ? Color(0x5d5a66) : Color(Realms::Lands[F].Color); }
FLinearColor Feeling(int32 Value) { return Value>=12 ? Green : Value<=-12 ? Red : Soft; }
FString Signed(int32 Value) { return FString::Printf(TEXT("%s%d"),Value>0 ? TEXT("+") : Value<0 ? TEXT("−") : TEXT(""),FMath::Abs(Value)); }
FString Day(int32 Time) { return FString::Printf(TEXT("Day %d"),1+Time/Realms::Day); }
FString Clock(int32 Seconds) { return FString::Printf(TEXT("%d:%02d"),FMath::Max(0,Seconds)/60,FMath::Max(0,Seconds)%60); }

void Prose(FLayout& UI,float X,float Y,float W,float H,const FString& Value,float Size=16,FLinearColor Tint=Paper)
{
    UI.Put(X,Y,W,H,SNew(SBox).Visibility(EVisibility::HitTestInvisible)
        [SNew(STextBlock).Text(FText::FromString(Value)).Font(Font(Size)).ColorAndOpacity(Tint).AutoWrapText(true).LineHeightPercentage(1.12f)]);
}

FString Stance(const Realms::FState& W,int32 A,int32 B)
{
    if (W.Power[B].Lord==A) return TEXT("Sworn to you");
    if (W.Power[A].Lord==B) return TEXT("Your overlord");
    if (W.AtWar(A,B)) return TEXT("At war");
    if (W.Has(A,B,Realms::Truce)) return TEXT("Truce");
    if (W.Has(A,B,Realms::Alliance)) return TEXT("Allied");
    if (W.Has(A,B,Realms::Peace)) return TEXT("Sworn peace");
    if (W.Has(A,B,Realms::Trade)) return TEXT("Trade");
    if (W.Has(A,B,Realms::Passage)) return TEXT("Passage");
    if (W.Has(A,B,Realms::Embargo)) return TEXT("Embargo");
    return TEXT("No treaty");
}
FLinearColor StanceTint(const Realms::FState& W,int32 A,int32 B)
{
    return W.AtWar(A,B) || W.Has(A,B,Realms::Embargo) ? Red : W.Pacts[A][B] || W.Power[A].Lord==B || W.Power[B].Lord==A ? Green : Soft;
}
/** Exact while a spy's report is fresh, rounded to hearsay otherwise. */
FString Might(const Realms::FState& W,int32 Realm)
{
    const int32 S=W.Strength(Realm);
    if (Realm==You || W.Known[Realm]>W.Today()) return FString::FromInt(S);
    return FString::Printf(TEXT("about %d"),(S+25)/50*50);
}
/** Whether a yes is in doubt. */
bool Asks(int32 Act) { return (Act>=Realms::OfferTrade && Act<=Realms::Sabotage); }
bool NeedsPlace(int32 Act) { return Act==Realms::DemandPlace || Act==Realms::BuyPlace; }

void Reasons(FLayout& UI,const Realms::FVerdict& V,float X,float Y,float W,float Row,int32 Most)
{
    TArray<Realms::FWhy> List(V.Why,V.Count);
    List.StableSort([](const Realms::FWhy& A,const Realms::FWhy& B){ return FMath::Abs(A.Value)>FMath::Abs(B.Value); });
    for (int32 I=0; I<FMath::Min(Most,List.Num()); ++I)
    {
        UI.Text(X,Y+I*Row,W-48,Row,Text(List[I].Text),14,Soft,HAlign_Left);
        UI.Text(X+W-46,Y+I*Row,44,Row,Signed(List[I].Value),14,List[I].Value>0 ? Green : Red,HAlign_Right);
    }
}

struct FGift { FString Name; int32 Kind=INDEX_NONE, Item=INDEX_NONE, Count=1, Worth=0; bool Wanted=false; };
TArray<FGift> Goods(const UHeirSave& Look,int32 Realm)
{
    TArray<FGift> List;
    const auto& G=Look.Village.State;
    for (int32 K=Briar::Farm; K<Briar::Market; ++K)
    {
        if (K==Briar::Builder || !G.Stock[K]) continue;
        const int32 N=FMath::Min(10,G.Stock[K]);
        const bool Wanted=Realms::Craves(Realm,K);
        List.Add({FString::Printf(TEXT("%d %s"),N,*Text(Briar::Goods[K]).ToLower()),K,INDEX_NONE,N,N*G.Price()*(Wanted ? 3 : 1),Wanted});
    }
    List.StableSort([](const FGift& A,const FGift& B){ return A.Worth>B.Worth; });
    return List;
}
TArray<FGift> Crafts(const UHeirSave& Look)
{
    TArray<FGift> List;
    for (int32 I=0; I<Look.Items.Num(); ++I)
        if (const auto& Item=Look.Items[I]; !Item.bWorn && Item.Kind==Loot::Gear) List.Add({Item.Name(),INDEX_NONE,I,1,Trade::Value(Item.Rule())});
    List.StableSort([](const FGift& A,const FGift& B){ return A.Worth>B.Worth; });
    return List;
}
TArray<int32> LandOf(const Realms::FState& W,int32 Realm)
{
    TArray<int32> List;
    for (int32 I=0; I<Realms::Places; ++I) if (W.Land[I].Owner==Realm && Realms::Sites[I].Held) List.Add(I);
    List.StableSort([](int32 A,int32 B){ return Realms::Worth(A)>Realms::Worth(B); });
    return List;
}
FString Tally(const Realms::FRaidOutcome& O,const FString& Who,const Realms::FDamage& D)
{
    if (O.Target==Realms::Post) return O.Won ? PlaceNamed(O.Place)+TEXT(" held against ")+Who : Who+TEXT(" took ")+PlaceNamed(O.Place);
    const FString What=O.Target==Realms::Caravan ? TEXT("your caravan") : TEXT("Briarwell");
    if (O.Won) return FString::Printf(TEXT("%s were driven off from %s    ·    +%d gold"),*Who,*What,O.Booty);
    return FString::Printf(TEXT("%s plundered %s    ·    %d gold and %d goods lost"),*Who,*What,D.Gold,D.Stock);
}
}

// What the rest of the game asks ----------------------------------------------------------------------------------------

int32 ACyradilController::RealmOwner(int32 Place) const { return Look ? Look->Realms.State.OwnerOf(Place) : INDEX_NONE; }
int32 ACyradilController::Standing(int32 Realm) const
{
    return Look && Realm>=0 && Realm<Realms::Factions ? Look->Realms.State.Standing(Realm,You) : 0;
}
bool ACyradilController::AtWarWith(int32 Realm) const
{
    return Look && Realm>=0 && Realm<Realms::Kingdoms && Look->Realms.State.AtWar(Realm,You);
}
int32 ACyradilController::Markup(int32 Place) const
{
    const int32 Owner=RealmOwner(Place);
    if (Owner<0) return 100;
    if (Owner==You) return 85;
    const auto& W=Look->Realms.State;
    return FMath::Clamp(100-Standing(Owner)/5-(W.Has(Owner,You,Realms::Trade) ? 8 : 0)+(W.Has(Owner,You,Realms::Embargo|Realms::War) ? 35 : 0),75,170);
}

Realms::FGuild ACyradilController::GuildNow() const
{
    const auto& G=Look->Village.State;
    Realms::FGuild Now;
    Now.Gold=Look->Gold;
    Now.Renown=G.Reputation;
    Now.Rank=G.Rank();
    Now.Members=G.Size;
    for (bool Joined : Look->Village.Band.Joined) Now.Members+=Joined;
    Now.Level=Now.Hero=Look->Level;
    const FVector Here=Hero->GetActorLocation()-Square;
    Now.HeroHome=RoomIndex!=INDEX_NONE ? !InOven() && RoomIndex<WideRoom : FMath::Abs(Here.X)<9000 && FMath::Abs(Here.Y)<16000;
    Now.Tower=G.Restored(Briar::Watchtower);
    return Now;
}

bool ACyradilController::WithGuild(TFunctionRef<bool(Realms::FGuild&)> Do)
{
    auto Now=GuildNow();
    const bool Done=Do(Now);
    Look->Gold=Now.Gold;
    return Done;
}

void ACyradilController::TakePlace(int32 Place,int32 Garrison)
{
    if (Place<0 || Place>=Realms::Places || RealmOwner(Place)==You) return;
    Look->Realms.State.Conquer(Place,Garrison);
    if (RealmOwner(Place)!=You) return;
    Notice=PlaceNamed(Place)+TEXT(" is yours    ·    N   Holdings");
    NoticeTime=6;
    Save();
}

void ACyradilController::CreditCity(int32 Place,int32 Fame) { Look->Realms.State.Credit(Place,Fame); }

void ACyradilController::TickRealms(float Delta)
{
    auto& W=Look->Realms.State;
    const auto& G=Look->Village.State;
    if (Town || !G.Funded) return;
    RealmClock+=Delta;
    while (RealmClock>=1)
    {
        RealmClock-=1;
        Realms::FPulse Pulse;
        WithGuild([&](Realms::FGuild& Now){ Pulse=W.Tick(Now); return true; });
        for (auto& L : W.Land) if (L.Owner==You && L.Governor>=G.Size) L.Governor=-1;
        for (const auto& Outcome : Pulse.Outcomes) EndSiege(Outcome,{});
        if (Pulse.NewLetters && !Pulse.Arrived && Pulse.Outcomes.empty())
        {
            const auto& L=W.Letters.back();
            Notice=TEXT("A letter    ·    ")+Text(Realms::Title(L))+TEXT("    ·    N");
            NoticeTime=5;
        }
        if (Pulse.NewLetters || Pulse.Arrived || !Pulse.Outcomes.empty()) Save();
        // Typing nothing, choosing nothing: only pages that show the change are drawn again.
        if (bCourt && Pulse.Changed) Diplomacy();
    }
    TickSiege(Delta);
    TickEnvoy(Delta);
}

// The window ------------------------------------------------------------------------------------------------------------

void ACyradilController::ToggleDiplomacy()
{
    if (bCourt) return ClosePanels();
    if (!Hero || Hero->bCreating || Town || Busy() || Dying>0) return;
    // A warning is what they came for.
    const auto& W=Look->Realms.State;
    for (const auto& L : W.Letters)
        if (L.Kind==Realms::RaidWarning && L.Waiting() && !L.Read)
        {
            Court.Page=FCourt::Letters;
            Court.Letter=L.Id;
        }
    bCourt=true;
    Court.Note.Reset();
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Diplomacy();
}

void ACyradilController::OpenDiplomacy(int32 Realm)
{
    if (!Hero || Hero->bCreating || Town || Dying>0) return;
    LeaveConversation();
    ClosePanels();
    bCourt=true;
    Court.Note.Reset();
    Court.Page=Realm>=0 && Realm<Realms::Kingdoms ? FCourt::Realm : FCourt::Overview;
    if (Court.Page==FCourt::Realm)
    {
        Court.Id=Realm;
        Court.Act=Look->Realms.State.Met[Realm] ? Realms::OfferTrade : Realms::Envoy;
    }
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Diplomacy();
}

void ACyradilController::OpenChapter(int32 Place)
{
    if (!Look->Realms.State.Chapter(Place)) return OpenDiplomacy(Place>=0 && Place<Realms::Places ? RealmOwner(Place) : INDEX_NONE);
    OpenDiplomacy();
    if (!bCourt) return;
    Court.Page=FCourt::Hall;
    Court.City=Place;
    Diplomacy();
}

void ACyradilController::Diplomacy()
{
    auto& W=Look->Realms.State;
    if (Court.Page==FCourt::Letters && !W.Letters.empty())
    {
        auto* Open=W.FindLetter(Court.Letter);
        (Open ? *Open : W.Letters.back()).Read=1;
    }
    FLayout UI;
    UI.Panel(0,0,1200,740,TEXT("THE REALMS"));
    UI.Icon(18,13,39,TEXT("book"));
    UI.Live(62,15,172,38,[this]{ return Day(Look->Realms.State.Time); },16,Gold);
    UI.Icon(925,17,32,TEXT("coins"));
    UI.Live(955,15,96,38,[this]{ return FString::FromInt(Look->Gold); },18,Gold);
    UI.Button(1060,14,119,39,TEXT("Close   Esc"),[this]{ClosePanels();});
    const int32 Unread=W.Unread();
    const FString Tabs[]={TEXT("Realms"),Unread ? FString::Printf(TEXT("Letters   (%d new)"),Unread) : FString(TEXT("Letters")),
        TEXT("Holdings"),TEXT("Guild halls")};
    constexpr int32 Pages[]={FCourt::Overview,FCourt::Letters,FCourt::Holdings,FCourt::Halls};
    for (int32 I=0; I<4; ++I)
    {
        const bool On=Court.Page==Pages[I] || (I==0 && Court.Page==FCourt::Realm) || (I==3 && Court.Page==FCourt::Hall);
        UI.Button(28+I*286,70,282,42,Tabs[I],[this,Page=Pages[I]]{ Court.Page=Page; Court.First=0; Court.Note.Reset(); Diplomacy(); },On);
    }
    UI.Box(28,Top,1143,Bottom-Top,Color(0x19192b));
    switch (Court.Page)
    {
    case FCourt::Realm: CourtRealm(UI); break;
    case FCourt::Letters: CourtLetters(UI); break;
    case FCourt::Holdings: CourtHoldings(UI); break;
    case FCourt::Halls: CourtHalls(UI); break;
    case FCourt::Hall: CourtHall(UI); break;
    default: CourtRealms(UI); break;
    }
    if (!Court.Note.IsEmpty()) UI.Text(37,693,1124,32,Court.Note,16,Gold);
    ShowPanel(UI.Fit(1200,740));
}

void ACyradilController::CourtRealms(FLayout& UI)
{
    const auto& W=Look->Realms.State;
    // The chart is drawn at 0.6 of the atlas grid.
    constexpr float X0=36, Y0=130, Broad=724, High=Broad*564/960, Scale=Broad/1600;
    UI.Box(X0-2,Y0-2,Broad+4,High+4,Brass);
    UI.Art(X0,Y0,Broad,High,GuildArt::Icon(TEXT("realmchart")));
    auto Dot=[&](int32 Place,double East,double South){
        const int32 Owner=W.OwnerOf(Place);
        const bool Capital=Place==Realms::Home || W.Seat(Place), City=Realms::City(Place);
        const float Side=Capital ? 15 : City ? 11 : 8, X=X0+East*Scale-Side/2, Y=Y0+South*Scale-Side/2;
        UI.Box(X-2,Y-2,Side+4,Side+4,Capital ? Paper : Edge);
        UI.Box(X,Y,Side,Side,Banner(Owner));
        const FString Tip=FString::Printf(TEXT("%s    ·    %s"),*PlaceNamed(Place),*NameOf(Owner));
        UI.Hit(X-4,Y-4,Side+8,Side+8,[this,Owner]{
            if (Owner>=0 && Owner<Realms::Kingdoms) OpenDiplomacy(Owner);
            else if (Owner==You) { Court.Page=FCourt::Holdings; Diplomacy(); }
        },Tip,FName(*PlaceNamed(Place)));
    };
    const auto& Map=Realms::Atlas();
    for (int32 Pass=0; Pass<2; ++Pass)
        for (int32 I=0; I<Realms::Places; ++I)
            if (Realms::Sites[I].Held && W.Seat(I)==(Pass==1)) Dot(I,Realms::Sites[I].X,Realms::Sites[I].Y);
    Dot(Realms::Home,Map.X[Realms::Home],Map.Y[Realms::Home]);
    float Y=Y0+High+8;
    UI.Text(X0,Y,Broad,22,TEXT("Seats of rule are ringed in white. Point at a place for its name, or click it to visit its rulers."),13,Soft,HAlign_Left);
    Y+=24;
    int32 Heard=0;
    for (int32 I=int32(W.News.size())-1; I>=0 && Heard<4; --I,++Heard)
    {
        UI.Text(X0,Y,70,23,Day(W.News[I].Time),14,Gold,HAlign_Left);
        UI.Text(X0+74,Y,Broad-74,23,Text(Realms::Line(W.News[I])),14,Paper,HAlign_Left);
        Y+=23;
    }
    if (!Heard) UI.Text(X0,Y,Broad,24,TEXT("No news on the road yet."),14,Soft,HAlign_Left);

    constexpr float L=776, Row=43;
    UI.Text(L+16,128,150,24,TEXT("Realm"),14,Gold,HAlign_Left);
    UI.Text(L+170,128,70,24,TEXT("Strength"),14,Gold);
    UI.Text(L+244,128,42,24,TEXT("Land"),14,Gold);
    UI.Text(L+290,128,96,24,TEXT("With you"),14,Gold);
    for (int32 F=0; F<Realms::Factions; ++F)
    {
        const float R=154+F*Row;
        const bool Alive=W.Power[F].Alive;
        UI.Box(L,R,388,Row-3,F==You ? Color(0x3b3328) : F%2 ? Color(0x252539) : Color(0x202034));
        UI.Box(L,R,5,Row-3,Banner(F));
        UI.Text(L+14,R+1,152,21,NameOf(F),16,Alive ? Paper : Soft,HAlign_Left);
        UI.Text(L+14,R+20,152,18,F==You ? FString(TEXT("Your guild")) : !Alive ? FString(TEXT("Fallen")) : GuildOf(F),13,Soft,HAlign_Left);
        if (!Alive) continue;
        UI.Text(L+170,R,70,Row-3,Might(W,F),14);
        UI.Text(L+244,R,42,Row-3,FString::FromInt(W.Holds(F)),15);
        if (F==You)
        {
            UI.Text(L+290,R,96,Row-3,W.Power[You].Lord>=0 ? TEXT("Sworn to ")+NameOf(W.Power[You].Lord) : FString(TEXT("Free")),14,Gold);
            continue;
        }
        if (W.Met[F])
        {
            const int32 S=W.Standing(F,You);
            UI.Text(L+290,R+1,96,21,Stance(W,You,F),14,StanceTint(W,You,F));
            UI.Text(L+290,R+20,96,18,FString::Printf(TEXT("%s  %s"),*Text(Realms::Mood(S)),*Signed(S)),13,Feeling(S));
        }
        else UI.Text(L+290,R,96,Row-3,TEXT("Not met"),14,Soft);
        UI.Hit(L,R,388,Row-3,[this,F]{ OpenDiplomacy(F); },{},FName(*NameOf(F)));
    }
}

void ACyradilController::CourtRealm(FLayout& UI)
{
    auto& W=Look->Realms.State;
    const int32 F=Court.Id;
    const auto& Realm=Realms::Lands[F];
    const auto& P=W.Power[F];
    const bool Met=W.Met[F], Known=W.Known[F]>W.Today();
    const int32 S=W.Standing(F,You);

    // Who they are.
    float X=40, Broad=372;
    UI.Box(X,130,Broad,5,Banner(F));
    UI.Text(X,138,Broad-92,38,NameOf(F),24,Gold,HAlign_Left);
    UI.Button(X+Broad-84,140,84,30,TEXT("Back"),[this]{ Court.Page=FCourt::Overview; Court.Note.Reset(); Diplomacy(); });
    UI.Text(X,174,Broad,22,FString::Printf(TEXT("%s    ·    seat at %s"),*Text(Realm.Guild),*PlaceNamed(P.Seat>=0 ? P.Seat : Realm.Capital)),14,Soft,HAlign_Left);
    auto Leader=[&](float Y,const Realms::FLeader& Who){
        UI.Text(X,Y,Broad-94,22,FString::Printf(TEXT("%s, %s"),*Text(Who.Name),*Text(Who.Title)),15,Paper,HAlign_Left);
        UI.Text(X+Broad-92,Y,92,22,Text(Realms::TemperNames[Who.Temper]),14,Gold,HAlign_Right);
    };
    Leader(200,Realm.Ruler);
    Leader(222,Realm.Master);
    if (!P.Alive)
    {
        Prose(UI,X,262,Broad,100,TEXT("This realm has fallen. Give their old seat back from your holdings and they will stand again."),17,Red);
        Prose(UI,X,360,Broad,90,Text(Realm.History),15,Soft);
        return;
    }
    UI.Box(X,254,Broad,16,Edge);
    UI.Box(X+Broad/2+(S<0 ? S*Broad/200. : 0),256,FMath::Abs(S)*Broad/200.,12,S<0 ? Color(0xc44a4a) : Color(0x3f9d5c));
    UI.Box(X+Broad/2-1,252,2,20,Paper);
    UI.Text(X,274,Broad,24,Met ? FString::Printf(TEXT("%s    %s"),*Text(Realms::Mood(S)),*Signed(S)) : FString(TEXT("You have never met")),17,Met ? Feeling(S) : Soft);
    Realms::FVerdict Why;
    W.Weights(F,You,[&](const char* Reason,int Value){ Why.Add(Reason,Value); });
    if (Why.Count) Reasons(UI,Why,X,302,Broad,21,8);
    else UI.Text(X,302,Broad,24,TEXT("They hold nothing for you, or against you."),14,Soft);
    UI.Box(X,480,Broad,2,Color(0x3a3550));
    UI.Text(X,486,Broad,24,TEXT("What they want"),15,Gold,HAlign_Left);
    for (int32 I=0; I<2; ++I) Prose(UI,X,511+I*40,Broad,40,Text(Realm.Aims[I].Text),14,Paper);
    Prose(UI,X,600,Broad,84,Text(Realm.History),14,Soft);

    // Where they stand.
    X=432; Broad=318;
    auto Fact=[&](float Y,const TCHAR* Name,const FString& Value,FLinearColor Tint=Paper){
        UI.Text(X,Y,120,23,Name,14,Soft,HAlign_Left);
        UI.Text(X+122,Y,Broad-122,23,Value,15,Tint,HAlign_Right);
    };
    UI.Text(X,134,Broad,28,TEXT("In the world"),18,Gold,HAlign_Left);
    Fact(166,TEXT("Strength"),Might(W,F)+FString::Printf(TEXT("   (yours %d)"),W.Strength(You)));
    Fact(190,TEXT("Land"),FString::Printf(TEXT("%d places"),W.Holds(F)));
    Fact(214,TEXT("Army"),Known ? FString::FromInt(P.Army) : FString(TEXT("send a spy")),Known ? Paper : Soft);
    Fact(238,TEXT("Treasury"),Known ? FString::Printf(TEXT("%d gold"),P.Gold) : FString(TEXT("send a spy")),Known ? Paper : Soft);
    Fact(262,TEXT("Order at home"),P.Stability>=70 ? TEXT("Calm") : P.Stability>=45 ? TEXT("Uneasy") : TEXT("Unravelling"),
        P.Stability>=70 ? Green : P.Stability>=45 ? Paper : Red);
    auto Wares=[](unsigned Bits){
        TArray<FString> List;
        for (int32 I=0; I<Realms::GoodCount; ++I) if (Bits&(1u<<I)) List.Add(Text(Realms::GoodNames[I]));
        return FString::Join(List,TEXT(", "));
    };
    Fact(286,TEXT("Sells"),Wares(Realm.Makes));
    Fact(310,TEXT("Short of"),Wares(Realm.Wants));
    UI.Text(X,344,Broad,26,TEXT("Between you"),18,Gold,HAlign_Left);
    float Y=374;
    auto Tie=[&](const FString& Value,FLinearColor Tint){ UI.Text(X,Y,Broad,23,Value,15,Tint,HAlign_Left); Y+=23; };
    if (P.Lord==You) Tie(TEXT("Sworn to you, and pays a share each day"),Green);
    if (W.Power[You].Lord==F) Tie(TEXT("You have sworn to them, and pay a share"),Red);
    if (W.AtWar(F,You)) Tie(TEXT("At war"),Red);
    if (W.Has(F,You,Realms::Truce)) Tie(FString::Printf(TEXT("Truce until day %d"),1+W.Until[F][You]),Paper);
    if (W.Has(F,You,Realms::Trade)) Tie(FString::Printf(TEXT("Trade, worth %d gold a day"),W.TradeGold(F,You)),Green);
    if (W.Has(F,You,Realms::Passage)) Tie(TEXT("Right of passage"),Green);
    if (W.Has(F,You,Realms::Alliance)) Tie(TEXT("Alliance: they fight beside you"),Green);
    else if (W.Has(F,You,Realms::Peace)) Tie(TEXT("Sworn peace"),Green);
    if (W.Has(F,You,Realms::Embargo)) Tie(TEXT("Markets closed to each other"),Red);
    for (const auto& R : W.Raids) if (R.Realm==F) Tie(TEXT("Their raiders are on the road"),Red);
    if (Y<375) Tie(TEXT("No treaty yet"),Soft);
    UI.Text(X,496,Broad,26,TEXT("With the others"),18,Gold,HAlign_Left);
    auto Others=[&](int32 Pact){
        TArray<FString> List;
        for (int32 O=0; O<Realms::Kingdoms; ++O) if (O!=F && W.Has(F,O,Pact)) List.Add(NameOf(O));
        return List.IsEmpty() ? FString(TEXT("nobody")) : FString::Join(List,TEXT(", "));
    };
    Prose(UI,X,526,Broad,44,TEXT("At war with ")+Others(Realms::War),14,W.Wars(F) ? Red : Soft);
    Prose(UI,X,570,Broad,44,TEXT("Allied to ")+Others(Realms::Alliance),14,W.Friends(F) ? Green : Soft);
    Prose(UI,X,614,Broad,66,TEXT("Trades with ")+Others(Realms::Trade),14,Soft);

    // What you can do about it.
    X=770; Broad=390;
    const auto Theirs=LandOf(W,F);
    TArray<int32> ForSale=Theirs.FilterByPredicate([&](int32 Place){ return !W.Seat(Place); });
    if (!ForSale.Contains(Court.Place)) Court.Place=ForSale.IsEmpty() ? 0 : ForSale.Last();
    for (int32 A=0; A<Realms::ActCount; ++A)
    {
        const auto V=W.Weigh(You,F,A,Court.Place);
        const bool Open=!V.Never && (Met || A==Realms::Envoy);
        const FString Label=Text(Realms::ActNames[A])+(Open && Asks(A) ? FString::Printf(TEXT("   %d%%"),V.Percent()) : FString());
        const float AX=X+A%2*197, AY=130+A/2*29;
        UI.Button(AX,AY,194,28,Label,[this,A]{ Court.Act=A; Court.Gift=0; Court.Note.Reset(); Diplomacy(); },Court.Act==A);
        if (!Open) UI.Box(AX,AY,194,28,FLinearColor(.01f,.01f,.03f,.5f));
    }
    const int32 A=Court.Act;
    const auto V=W.Weigh(You,F,A,Court.Place);
    float D=456;
    UI.Box(X,D-3,Broad,2,Brass);
    UI.Text(X,D+2,Broad-120,30,Text(Realms::ActNames[A]),20,Gold,HAlign_Left);
    if (Asks(A) && !V.Never && Met) UI.Text(X+Broad-120,D+2,120,30,FString::Printf(TEXT("%d%% likely"),V.Percent()),18,V.Percent()>=60 ? Green : V.Percent()>=30 ? Gold : Red,HAlign_Right);
    D+=34;
    int32 Param=INDEX_NONE, Price=Realms::FState::GoldFor(A);
    FString Block;
    TArray<FGift> Gifts=A==Realms::GiveGoods ? Goods(*Look,F) : A==Realms::GiveItem ? Crafts(*Look) : TArray<FGift>();
    auto Pick=[&](const FString& What,int32 Step,int32 Count,TFunction<void(int32)> Turn){
        UI.Button(X,D,36,29,TEXT("<"),[Turn,Step,Count]{ Turn((Step+Count-1)%Count); },false,Count>1);
        UI.Text(X+40,D,Broad-80,28,What,15);
        UI.Button(X+Broad-36,D,36,29,TEXT(">"),[Turn,Step,Count]{ Turn((Step+1)%Count); },false,Count>1);
        D+=33;
    };
    if (NeedsPlace(A))
    {
        if (ForSale.IsEmpty()) Block=TEXT("They have nothing left but their seat");
        else
        {
            Param=Court.Place;
            if (A==Realms::BuyPlace) Price=W.Price(Param);
            Pick(FString::Printf(TEXT("%s    ·    earns %d a day"),*PlaceNamed(Param),Realms::Worth(Param)),ForSale.Find(Param),ForSale.Num(),
                [this,ForSale](int32 I){ Court.Place=ForSale[I]; Diplomacy(); });
        }
    }
    if (A==Realms::GiveGoods || A==Realms::GiveItem)
    {
        if (Gifts.IsEmpty()) Block=A==Realms::GiveGoods ? TEXT("Your storehouse is empty") : TEXT("Your pack holds no spare gear");
        else
        {
            Court.Gift=FMath::Clamp(Court.Gift,0,Gifts.Num()-1);
            const auto& Gift=Gifts[Court.Gift];
            Param=Gift.Worth;
            Pick(FString::Printf(TEXT("%s    ·    worth %d%s"),*Gift.Name,Gift.Worth,Gift.Wanted ? TEXT(", and wanted") : TEXT("")),Court.Gift,Gifts.Num(),
                [this](int32 I){ Court.Gift=I; Diplomacy(); });
        }
    }
    if (V.Never) Block=Text(V.Never);
    else if (!Met && A!=Realms::Envoy) Block=TEXT("Send an envoy first");
    else if (W.Ready[F][A]>W.Today()) Block=FString::Printf(TEXT("They have your last word on this. Ask again on day %d"),1+W.Ready[F][A]);
    else if (Look->Gold<Price) Block=FString::Printf(TEXT("You need %d gold"),Price);
    if (Asks(A) && !V.Never && Met) Reasons(UI,V,X,D,Broad,20,NeedsPlace(A) ? 5 : 6);
    else if (!V.Never)
    {
        constexpr const TCHAR* Notes[]={TEXT("Introduces your guild, or reminds them you exist."),TEXT("Sixty gold in a plain chest."),
            TEXT("Goods they are short of count three times over."),TEXT("The better the piece, the longer they remember."),
            TEXT("Works a few times. Then they wonder why."),TEXT("Their enemies will enjoy it.")};
        const TCHAR* Note=A<UE_ARRAY_COUNT(Notes) ? Notes[A] : A==Realms::StartEmbargo ? TEXT("Ends trade between you. They will be offended.") :
            A==Realms::EndPacts ? TEXT("Tears up every promise you made them. Others will hear of it.") :
            TEXT("Their friends may join them. Their raiders will come, and you may march on their land.");
        Prose(UI,X,D+4,Broad,48,Note,15,Soft);
    }
    if (!Block.IsEmpty()) UI.Text(X,618,Broad,24,Block,15,Red);
    const FString Verb=A==Realms::DeclareWar ? TEXT("Declare war") : A==Realms::Spy || A==Realms::Sabotage ? TEXT("Send them") : TEXT("Send");
    UI.Button(X,644,Broad,42,Price ? FString::Printf(TEXT("%s   /   %d gold"),*Verb,Price) : Verb,[this,F,A,Param,Gifts]{
        auto& World=Look->Realms.State;
        Realms::FReply R;
        WithGuild([&](Realms::FGuild& Now){ R=World.Act(A,F,Param,Now); return R.Done; });
        if (!R.Done) Court.Note=TEXT("They would not hear it today.");
        else
        {
            if (Gifts.IsValidIndex(Court.Gift))
            {
                const auto& Gift=Gifts[Court.Gift];
                if (Gift.Kind>=0) Look->Village.State.Stock[Gift.Kind]-=Gift.Count;
                else Look->Remove(Gift.Item);
            }
            Court.Note=Sentence(Realms::Answered(A,F,R.Agreed));
            Save();
        }
        Diplomacy();
    },true,Block.IsEmpty());
}

void ACyradilController::CourtLetters(FLayout& UI)
{
    auto& W=Look->Realms.State;
    const int32 Count=W.Letters.size();
    if (!Count)
    {
        UI.Text(200,360,800,60,TEXT("No letters yet. Send an envoy to someone, and they will write."),18,Soft);
        return;
    }
    constexpr int32 Rows=11;
    Court.First=FMath::Clamp(Court.First,0,FMath::Max(0,(Count-1)/Rows*Rows));
    auto* Open=W.FindLetter(Court.Letter);
    if (!Open) Open=&W.Letters.back();
    Court.Letter=Open->Id;
    for (int32 I=0; I<Rows && Court.First+I<Count; ++I)
    {
        const auto& L=W.Letters[Count-1-Court.First-I];
        const float Y=132+I*46;
        const bool On=L.Id==Court.Letter;
        UI.Box(40,Y,404,43,On ? Color(0x5a3a2c) : Color(0x25253a));
        UI.Box(40,Y,5,43,Banner(L.Realm));
        UI.Text(54,Y+2,382,22,Text(Realms::Title(L)),16,On ? Gold : L.Read ? Paper : Green,HAlign_Left);
        UI.Text(54,Y+22,260,18,Day(L.Time)+TEXT("    ")+NameOf(L.Realm),13,Soft,HAlign_Left);
        if (L.Waiting()) UI.Text(316,Y+22,120,18,TEXT("wants an answer"),13,L.Kind==Realms::RaidWarning ? Red : Gold,HAlign_Right);
        UI.Hit(40,Y,404,43,[this,Id=L.Id]{ Court.Letter=Id; Court.Note.Reset(); Diplomacy(); });
    }
    if (Count>Rows)
    {
        UI.Button(40,645,130,36,TEXT("Newer"),[this]{ Court.First-=Rows; Diplomacy(); },false,Court.First>0);
        UI.Text(174,645,136,36,FString::Printf(TEXT("%d of %d"),Court.First/Rows+1,(Count-1)/Rows+1),14,Soft);
        UI.Button(314,645,130,36,TEXT("Older"),[this]{ Court.First+=Rows; Diplomacy(); },false,Court.First+Rows<Count);
    }
    const auto& L=*Open;
    constexpr float X=486, Broad=650;
    const auto Ink=Color(0x3a2a22);
    UI.Box(X-16,132,Broad+32,302,Color(0xb67848));
    UI.Box(X-13,135,Broad+26,296,Color(0xf0dfb8));
    UI.Box(X-13,135,Broad+26,6,Banner(L.Realm));
    UI.Text(X,150,Broad,36,Text(Realms::Title(L)),24,Ink,HAlign_Left);
    UI.Text(X,186,Broad,24,FString::Printf(TEXT("%s    ·    %s"),*NameOf(L.Realm),*Day(L.Time)),15,Color(0x7a5a42),HAlign_Left);
    Prose(UI,X,226,Broad,190,Text(Realms::Body(L)),20,Ink);
    const auto Now=GuildNow();
    const auto* March=L.Kind==Realms::RaidWarning ? W.FindRaid(L.Other) : nullptr;
    int32 Price=0;
    if (March)
    {
        Price=March->Price;
        const int32 Id=March->Id;
        UI.Live(X,446,Broad,34,[this,Id]{
            auto& World=Look->Realms.State;
            const auto* R=World.FindRaid(Id);
            return !R ? FString() : R->Here ? FString(TEXT("They are here")) : TEXT("They arrive in ")+Clock(R->Due-World.Time);
        },23,Red);
        const int32 Hope=W.Hope(*March,Now);
        UI.Text(X,484,Broad,24,FString::Printf(TEXT("%d fighters of level %d    ·    if you leave it to others, a %d%% chance to hold"),
            March->Troops,March->Level,Hope),16,Hope>=60 ? Green : Hope>=35 ? Gold : Red);
        TArray<FString> Friends;
        for (int32 F=0; F<Realms::Kingdoms; ++F) if (March->Help[F]) Friends.Add(FString::Printf(TEXT("%d from the %s"),March->Help[F],*GuildOf(F)));
        UI.Text(X,510,Broad,24,Friends.IsEmpty() ? FString(TEXT("Nobody has promised to come")) : TEXT("Coming to help: ")+FString::Join(Friends,TEXT(", ")),15,
            Friends.IsEmpty() ? Soft : Green);
        if (March->Target==Realms::Hall)
            UI.Text(X,536,Broad,24,TEXT("If they win they take gold and stock, burn buildings, and people die. The hall itself will stand."),14,Soft);
    }
    else if (L.Waiting())
        UI.Live(X,446,Broad,30,[this,Due=L.Due]{ return TEXT("They expect an answer within ")+Clock(Due-Look->Realms.State.Time); },16,Gold);
    if (L.Waiting())
    {
        const int32 N=Realms::FState::Choices(L.Kind);
        const float Each=(Broad-(N-1)*8)/N;
        for (int32 I=0; I<N; ++I)
            UI.Button(X+I*(Each+8),578,Each,46,Text(Realms::AnswerLabel(L,I,Price)),[this,I,Id=L.Id]{
                auto& World=Look->Realms.State;
                const auto Before=*World.FindLetter(Id);
                const auto* R=World.FindRaid(Before.Other);
                const int32 Help=R ? R->Helpers() : 0;
                if (!WithGuild([&](Realms::FGuild& G){ return World.Reply(Id,I,G); })) Court.Note=TEXT("That can't be done now.");
                else if (Before.Kind==Realms::RaidWarning)
                {
                    const auto* Left=World.FindRaid(Before.Other);
                    Court.Note=I==0 ? TEXT("Paid. They have turned back.") : I==2 ? TEXT("Then bar the doors and sharpen something.") :
                        Left && Left->Helpers()>Help ? TEXT("Your friends are coming.") : TEXT("Nobody could come. They were very sorry.");
                }
                else Court.Note=I==Realms::FState::Choices(Before.Kind)-1 ? TEXT("Refused. The courier has left.") : TEXT("Answered. The courier has left.");
                Save();
                Diplomacy();
            },I==0,W.CanAnswer(L,I,Now));
    }
    else if (L.Answer>=0) UI.Text(X,446,Broad,30,TEXT("You answered: ")+Text(Realms::AnswerLabel(L,L.Answer,Price)),16,Soft);
    if (L.Realm>=0) UI.Button(X,638,Broad,40,TEXT("Visit ")+NameOf(L.Realm),[this,F=L.Realm]{ OpenDiplomacy(F); });
}

void ACyradilController::CourtHoldings(FLayout& UI)
{
    auto& W=Look->Realms.State;
    const auto& G=Look->Village.State;
    const auto Mine=LandOf(W,You);
    TArray<int32> Goals;
    for (int32 I=0; I<Realms::Places; ++I) if (W.CanMarch(You,I)) Goals.Add(I);
    Goals.StableSort([&](int32 A,int32 B){ return W.Defence(A)<W.Defence(B); });
    int32 Income=0;
    for (int32 Place : Mine) Income+=W.Yield(Place);
    for (int32 F=0; F<Realms::Kingdoms; ++F) Income+=W.TradeGold(F,You);
    UI.Text(44,130,330,32,FString::Printf(TEXT("%d places    ·    %d gold a day with trade"),Mine.Num(),Income),17,Gold,HAlign_Left);
    UI.Text(396,130,250,32,FString::Printf(TEXT("%d soldiers in camp"),W.Power[You].Army),17,Paper);
    for (int32 I=0; I<3; ++I)
    {
        constexpr int32 Sizes[]={5,10,25};
        const int32 N=Sizes[I], Cost=N*Realms::FState::HirePrice;
        UI.Button(660+I*168,130,164,32,FString::Printf(TEXT("Hire %d   /   %d g"),N,Cost),[this,N]{
            if (WithGuild([&](Realms::FGuild& Now){ return Look->Realms.State.Hire(N,Now); }))
            {
                Court.Note=FString::Printf(TEXT("%d soldiers signed on"),N);
                Save();
            }
            Diplomacy();
        },false,Look->Gold>=Cost);
    }
    UI.Button(40,170,276,36,TEXT("Yours"),[this]{ Court.bAttack=false; Court.First=0; Diplomacy(); },!Court.bAttack);
    UI.Button(320,170,276,36,TEXT("In reach"),[this]{ Court.bAttack=true; Court.First=0; Diplomacy(); },Court.bAttack);
    const auto& List=Court.bAttack ? Goals : Mine;
    if (List.IsEmpty())
    {
        Prose(UI,60,300,520,130,Court.bAttack ? TEXT("Nothing to march on. Free places on your border are open to anyone. For the rest you must be at war with the owner, and have a road there.") :
            TEXT("You rule Briarwell and nothing else, so far. Buy a place, ask for one, or take one."),17,Soft);
        return;
    }
    constexpr int32 Rows=10;
    Court.First=FMath::Clamp(Court.First,0,(List.Num()-1)/Rows*Rows);
    if (!List.Contains(Court.Land)) Court.Land=List[0];
    for (int32 I=0; I<Rows && Court.First+I<List.Num(); ++I)
    {
        const int32 Place=List[Court.First+I];
        const auto& L=W.Land[Place];
        const float Y=212+I*42;
        UI.Box(40,Y,556,39,Place==Court.Land ? Color(0x5a3a2c) : Color(0x25253a));
        UI.Box(40,Y,5,39,Banner(L.Owner));
        UI.Text(54,Y,200,39,PlaceNamed(Place),16,Place==Court.Land ? Gold : Paper,HAlign_Left);
        if (Court.bAttack)
        {
            UI.Text(256,Y,170,39,NameOf(L.Owner),14,Soft);
            UI.Text(430,Y,160,39,FString::Printf(TEXT("%d defenders"),W.Defence(Place)),14);
        }
        else
        {
            UI.Text(256,Y,90,39,FString::Printf(TEXT("%d gold"),W.Yield(Place)),14,Gold);
            UI.Text(348,Y,110,39,FString::Printf(TEXT("%d soldiers"),L.Garrison),14);
            UI.Text(460,Y,130,39,L.Unrest>=70 ? TEXT("Close to revolt") : L.Unrest>=40 ? TEXT("Restless") : TEXT("Quiet"),14,L.Unrest>=70 ? Red : L.Unrest>=40 ? Gold : Green);
        }
        UI.Hit(40,Y,556,39,[this,Place]{ Court.Land=Place; Court.Note.Reset(); Diplomacy(); },{},FName(*PlaceNamed(Place)));
    }
    if (List.Num()>Rows)
    {
        UI.Button(40,644,150,36,TEXT("Back a page"),[this]{ Court.First-=Rows; Diplomacy(); },false,Court.First>0);
        UI.Text(194,644,248,36,FString::Printf(TEXT("%d of %d"),Court.First/Rows+1,(List.Num()-1)/Rows+1),14,Soft);
        UI.Button(446,644,150,36,TEXT("Next page"),[this]{ Court.First+=Rows; Diplomacy(); },false,Court.First+Rows<List.Num());
    }
    const int32 Place=Court.Land;
    const auto& L=W.Land[Place];
    constexpr float X=624, Broad=530;
    UI.Text(X,176,Broad,38,PlaceNamed(Place),25,Gold,HAlign_Left);
    constexpr const TCHAR* Kinds[]={TEXT("Village"),TEXT("City"),TEXT("Town"),TEXT("Port"),TEXT("Hamlet"),TEXT("Fort"),TEXT("Guild post")};
    const int32 Native=Realms::NativeOf(Place);
    UI.Text(X,214,Broad,24,FString::Printf(TEXT("%s    ·    %s    ·    walls %d"),Realms::Sites[Place].Kind<UE_ARRAY_COUNT(Kinds) ? Kinds[Realms::Sites[Place].Kind] : TEXT("Outpost"),
        *(Native<0 ? FString(TEXT("free land")) : TEXT("native to ")+NameOf(Native)),L.Fort),15,Soft,HAlign_Left);
    if (Court.bAttack)
    {
        const int32 Army=W.Power[You].Army, Troops=Army*Court.Share/100;
        UI.Text(X,262,Broad,28,FString::Printf(TEXT("Held by %s with %d defenders"),*NameOf(L.Owner),W.Defence(Place)),18,Paper,HAlign_Left);
        for (int32 I=0; I<4; ++I)
        {
            const int32 Share=(I+1)*25;
            UI.Button(X+I*133,310,130,40,FString::Printf(TEXT("%d%%   (%d)"),Share,Army*Share/100),[this,Share]{ Court.Share=Share; Diplomacy(); },Court.Share==Share);
        }
        const int32 Odds=Troops>0 ? W.AttackOdds(You,Place,Troops) : 0;
        UI.Text(X,364,Broad,38,FString::Printf(TEXT("%d soldiers    ·    %d%% chance to take it"),Troops,Odds),20,Odds>=60 ? Green : Odds>=35 ? Gold : Red);
        Prose(UI,X,412,Broad,64,TEXT("They need a day or two on the road. Or go yourself: a place you clear in person is yours without a march."),15,Soft);
        for (const auto& M : W.Marches) if (M.Realm==You && M.Place==Place)
            UI.Live(X,480,Broad,32,[this,Due=M.Due,N=M.Troops]{ return FString::Printf(TEXT("%d soldiers arrive in %s"),N,*Clock(Due-Look->Realms.State.Time)); },17,Gold);
        UI.Button(X,560,Broad,52,TEXT("March"),[this,Place,Troops]{
            if (Look->Realms.State.March(You,Place,Troops))
            {
                Court.Note=FString::Printf(TEXT("%d soldiers are on the road to %s"),Troops,*PlaceNamed(Place));
                Save();
            }
            Diplomacy();
        },true,Troops>0);
        return;
    }
    const int32 Drift=W.Grumbling(Place)-L.Unrest;
    UI.Text(X,250,150,26,TEXT("Unrest"),16,Soft,HAlign_Left);
    UI.Box(X+90,255,300,18,Edge);
    UI.Box(X+92,257,296*L.Unrest/100.,14,L.Unrest>=70 ? Color(0xc44a4a) : L.Unrest>=40 ? Brass : Color(0x3f9d5c));
    UI.Text(X+398,250,132,26,FString::Printf(TEXT("%d, %s"),L.Unrest,Drift>3 ? TEXT("rising") : Drift<-3 ? TEXT("falling") : TEXT("steady")),15,Drift>3 ? Red : Drift<-3 ? Green : Paper);
    UI.Text(X,290,86,38,TEXT("Tax"),16,Soft,HAlign_Left);
    constexpr const TCHAR* Taxes[]={TEXT("Light"),TEXT("Fair"),TEXT("Heavy")};
    for (int32 I=0; I<3; ++I)
        UI.Button(X+90+I*147,290,144,38,Taxes[I],[this,Place,I]{ Look->Realms.State.Land[Place].Tax=I; Save(); Diplomacy(); },L.Tax==I);
    UI.Text(X,338,86,38,TEXT("Garrison"),16,Soft,HAlign_Left);
    for (int32 I=0; I<4; ++I)
    {
        constexpr int32 Steps[]={-10,-5,5,10};
        const int32 N=Steps[I];
        const bool Can=N<0 ? L.Garrison>=-N : W.Power[You].Army>=N;
        UI.Button(X+90+I*110,338,107,38,Signed(N),[this,Place,N]{ if (Look->Realms.State.Station(Place,N)) Save(); Diplomacy(); },false,Can);
    }
    UI.Text(X,386,86,38,TEXT("Governor"),16,Soft,HAlign_Left);
    UI.Button(X+90,386,438,38,L.Governor>=0 ? WorkerName(L.Governor)+TEXT("   /   change") : FString(TEXT("Nobody   /   choose a member")),[this,Place]{
        auto& World=Look->Realms.State;
        auto Taken=[&](int32 Id){ for (int32 I=0; I<Realms::Places; ++I) if (I!=Place && World.Land[I].Owner==You && World.Land[I].Governor==Id) return true; return false; };
        int32& Who=World.Land[Place].Governor;
        do ++Who; while (Who<Look->Village.State.Size && Taken(Who));
        if (Who>=Look->Village.State.Size) Who=-1;
        Save();
        Diplomacy();
    },L.Governor>=0,G.Size>0);
    Prose(UI,X,440,Broad,64,TEXT("A governor calms a place and earns a quarter more. Soldiers calm it too. Heavy taxes do the opposite, and people who were conquered need years."),15,Soft);
    if (Realms::City(Place)) UI.Button(X,526,Broad,42,TEXT("Guild hall"),[this,Place]{ OpenChapter(Place); });
    if (Native>=0) UI.Button(X,582,Broad,42,W.Power[Native].Alive ? TEXT("Give it back to ")+NameOf(Native) : TEXT("Restore ")+NameOf(Native),[this,Place,Native]{
        if (Look->Realms.State.GiveBack(Place))
        {
            Court.Note=NameOf(Native)+TEXT(" will remember this");
            Save();
        }
        Diplomacy();
    });
}

void ACyradilController::CourtHalls(FLayout& UI)
{
    const auto& W=Look->Realms.State;
    UI.Text(44,130,480,30,TEXT("Guild league"),21,Gold,HAlign_Left);
    const auto Table=W.WorldLeague();
    for (int32 I=0; I<int32(Table.size()); ++I)
    {
        const auto& Row=Table[I];
        const float Y=166+I*42;
        int32 Halls=0;
        for (const auto& C : W.Chapters) Halls+=C.Guild==Row.Guild;
        UI.Box(40,Y,480,39,Row.Guild==You ? Color(0x5a3a2c) : Color(0x25253a));
        UI.Box(40,Y,5,39,Banner(Row.Guild));
        UI.Text(50,Y,36,39,FString::FromInt(I+1),17,Gold);
        UI.Text(92,Y,176,39,GuildOf(Row.Guild),16,Paper,HAlign_Left);
        UI.Text(270,Y,140,39,Halls ? FString::Printf(TEXT("%d %s"),Halls,Halls==1 ? TEXT("hall") : TEXT("halls")) : FString(TEXT("no city hall")),14,Soft);
        UI.Text(412,Y,104,39,FString::Printf(TEXT("%d renown"),Row.Score),15);
        if (Row.Guild!=You) UI.Hit(40,Y,480,39,[this,F=Row.Guild]{ OpenDiplomacy(F); });
    }
    UI.Text(548,130,600,30,TEXT("City halls"),21,Gold,HAlign_Left);
    const int32 Half=FMath::DivideAndRoundUp(int32(W.Chapters.size()),2);
    const float High=FMath::Min(42.f,512.f/Half);
    for (int32 I=0; I<int32(W.Chapters.size()); ++I)
    {
        const auto& C=W.Chapters[I];
        const float X=544+I/Half*310, Y=166+I%Half*High;
        UI.Box(X,Y,306,High-3,Color(0x25253a));
        UI.Box(X,Y,5,High-3,Banner(C.Guild));
        UI.Text(X+12,Y,122,High-3,PlaceNamed(C.Place),15,Paper,HAlign_Left);
        UI.Text(X+136,Y,118,High-3,GuildOf(C.Guild),13,Soft);
        UI.Text(X+256,Y,46,High-3,FString::Printf(TEXT("Lv %d"),C.Level),14,Gold);
        UI.Hit(X,Y,306,High-3,[this,Place=C.Place]{ Court.Page=FCourt::Hall; Court.City=Place; Court.Note.Reset(); Diplomacy(); },{},FName(*PlaceNamed(C.Place)));
    }
}

void ACyradilController::CourtHall(FLayout& UI)
{
    auto& W=Look->Realms.State;
    const auto* C=W.Chapter(Court.City);
    if (!C)
    {
        Court.Page=FCourt::Halls;
        return CourtHalls(UI);
    }
    UI.Box(40,130,540,5,Banner(C->Guild));
    UI.Text(40,140,440,40,TEXT("The hall in ")+PlaceNamed(C->Place),24,Gold,HAlign_Left);
    UI.Button(490,142,90,32,TEXT("Back"),[this]{ Court.Page=FCourt::Halls; Court.Note.Reset(); Diplomacy(); });
    UI.Text(40,180,540,24,FString::Printf(TEXT("%s    ·    rank %d    ·    %d members"),*GuildOf(C->Guild),C->Level,C->Members),16,Soft,HAlign_Left);
    if (C->Guild>=0 && C->Guild!=You)
    {
        UI.Text(40,214,540,28,FString::Printf(TEXT("%s runs it. %s, by all accounts."),*Text(Realms::MasterOf(*C)),*Text(Realms::TemperNames[C->Temper])),17,Paper,HAlign_Left);
        UI.Text(40,244,540,24,FString::Printf(TEXT("They %s you   %s"),C->Toward>=12 ? TEXT("like") : C->Toward<=-12 ? TEXT("don't like") : TEXT("hardly know"),*Signed(C->Toward)),15,Feeling(C->Toward),HAlign_Left);
    }
    else UI.Text(40,214,540,28,C->Guild==You ? TEXT("Your banner hangs here. Every job done in this city counts for you.") : TEXT("The fire is out and the door is locked."),17,Paper,HAlign_Left);
    if (C->BribedUntil>W.Today()) UI.Text(40,268,540,22,FString::Printf(TEXT("They are looking the other way until day %d"),1+C->BribedUntil),14,Gold,HAlign_Left);
    UI.Text(40,300,540,30,TEXT("Who gets the work here"),19,Gold,HAlign_Left);
    const auto Table=W.League(C->Place);
    int32 Most=1;
    for (const auto& Row : Table) Most=FMath::Max(Most,Row.Score);
    for (int32 I=0; I<int32(Table.size()); ++I)
    {
        const auto& Row=Table[I];
        const float Y=336+I*50;
        UI.Box(40,Y,540,46,Row.Guild==You ? Color(0x5a3a2c) : Color(0x25253a));
        UI.Text(46,Y,36,46,FString::FromInt(I+1),18,Gold);
        UI.Text(86,Y+3,360,22,GuildOf(Row.Guild),16,Paper,HAlign_Left);
        UI.Text(450,Y+3,122,22,FString::Printf(TEXT("%d renown"),Row.Score),14,Soft,HAlign_Right);
        UI.Box(86,Y+30,486,8,Edge);
        UI.Box(86,Y+30,486.*Row.Score/Most,8,Banner(Row.Guild));
    }
    Prose(UI,40,604,540,70,TEXT("Do work for this city to climb the table. The guild at the top gets the best contracts, and its rivals start to write."),15,Soft);

    constexpr float X=614, Broad=540;
    UI.Text(X,134,Broad,34,TEXT("While you are here"),21,Gold,HAlign_Left);
    struct FOffer { const TCHAR* Name; const TCHAR* Note; };
    constexpr FOffer Offers[]={
        {TEXT("Share a supper"),TEXT("They will like you a little more. So will their realm.")},
        {TEXT("Share a contract"),TEXT("Half the pay, half the fame, and two guilds that get along.")},
        {TEXT("Take one of their contracts"),TEXT("All of the pay. They will find out.")},
        {TEXT("Pay them to look away"),TEXT("Spies get in, and raiders from here come in smaller numbers.")}};
    for (int32 I=0; I<Realms::FState::FavourCount; ++I)
    {
        const auto V=W.WeighFavour(C->Place,I);
        const int32 Cost=Realms::FState::FavourGold(I);
        const float Y=178+I*124;
        UI.Box(X,Y,Broad,116,Color(0x25253a));
        const FString Label=FString(Offers[I].Name)+(Cost ? FString::Printf(TEXT("   /   %d gold"),Cost) : FString());
        UI.Button(X+8,Y+8,322,40,Label,[this,I]{
            auto& World=Look->Realms.State;
            Realms::FReply R;
            const int32 Before=Look->Gold;
            WithGuild([&](Realms::FGuild& Now){ R=World.Favour(Court.City,I,Now); return R.Done; });
            const int32 Paid=Look->Gold-Before;
            if (!R.Done) Court.Note=TEXT("Not today.");
            else if (I==Realms::FState::Supper) Court.Note=TEXT("The soup was thin and the talk was good.");
            else if (!R.Agreed) Court.Note=I==Realms::FState::Share ? TEXT("They would rather keep it.") : I==Realms::FState::Poach ? TEXT("The client stayed with them.") : TEXT("They kept their hands in their pockets, and will tell people.");
            else Court.Note=I==Realms::FState::Bribe ? FString(TEXT("The purse is gone and nobody saw it go.")) : FString::Printf(TEXT("Good work, and %d gold for it."),Paid);
            if (R.Done) Save();
            Diplomacy();
        },false,!V.Never && Look->Gold>=Cost);
        if (!V.Never) UI.Text(X+340,Y+8,190,40,I==Realms::FState::Supper ? FString(TEXT("Always welcome")) : FString::Printf(TEXT("%d%% likely"),V.Percent()),17,
            V.Percent()>=60 ? Green : V.Percent()>=30 ? Gold : Red);
        UI.Text(X+14,Y+52,Broad-28,22,V.Never ? Text(V.Never) : FString(Offers[I].Note),14,V.Never ? Red : Soft,HAlign_Left);
        TArray<FString> Why;
        for (int32 K=0; K<V.Count; ++K) Why.Add(Text(V.Why[K].Text)+TEXT(" ")+Signed(V.Why[K].Value));
        if (!V.Never) UI.Text(X+14,Y+80,Broad-28,22,FString::Join(Why,TEXT("     ")),13,Soft,HAlign_Left);
    }
}

// What a raid leaves behind ---------------------------------------------------------------------------------------------

void ACyradilController::EndSiege(const Realms::FRaidOutcome& O,TArray<int32> Burned)
{
    const std::vector<int> Fired(Burned.GetData(),Burned.GetData()+Burned.Num());
    auto& G=Look->Village.State;
    const auto Damage=Realms::Apply(O,G,Look->Gold,Look->Realms.State.Next(),Fired);
    for (int32 Id : Damage.Sites) UpdateSite(Id);
    const FString Who=TEXT("The ")+GuildOf(O.Realm);
    const int32 Dead=O.Lost>0 ? LoseFallen(O.Lost,TEXT("Killed when ")+Who.ToLower().Left(4)+GuildOf(O.Realm)+TEXT(" raided ")+PlaceNamed(O.Place)) : 0;
    FallenMembers.Reset();
    Notice=Tally(O,Who,Damage);
    TArray<FString> Lost;
    for (int32 Id : Damage.Sites) Lost.Add(SiteName(Id));
    if (Lost.Num()) Notice+=TEXT("    ·    Burned: ")+FString::Join(Lost,TEXT(", "));
    if (Dead) Notice+=FString::Printf(TEXT("    ·    %d dead"),Dead);
    NoticeTime=10;
    Save();
}
