#include "WideWorld.h"
#include "Cyradil.h"
#include "GuildLayout.h"
#include "Monster.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InputComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

// Roads, tunnels, ships and the map: everything that carries the heir from one end of the world to the other.

namespace
{
constexpr float Fade = .45f;
/** Metres a second on horseback and under sail. */
constexpr double Ride = 14.5, Sail = 24;

FString Span(double Seconds)
{
    const int32 Minutes = FMath::Max(1,FMath::RoundToInt(Seconds/Contract::FState::DayLength*24*60));
    return Minutes<60 ? FString::Printf(TEXT("%d minutes"),Minutes) : FString::Printf(TEXT("%d h %02d"),Minutes/60,Minutes%60/15*15);
}
FLinearColor Flag(int32 Realm) { return Realm==Realms::You ? Guild::Gold : Realm<0 ? Guild::Color(0x5d5a66) : Guild::Color(Realms::Lands[Realm].Color); }
}

/** Reads the links and digs a mouth for each end of a tunnel, off the roads and clear of the buildings. */
void FWideWorld::Dig()
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("World/links.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> W;
        if (Row.ParseIntoArrayWS(W)<4) continue;
        FLink Link{W[0]==TEXT("sea"),{FCString::Atoi(*W[1]),FCString::Atoi(*W[2])},W[3]};
        for (int32 I=4; I<W.Num(); ++I) Link.Name += TEXT(" ")+W[I];
        if (Link.End[0]<Plans.Num() && Link.End[1]<Plans.Num()) Links.Add(Link);
    }
    const auto& Mouth = Burg::Find(Sites,"MineMouth");
    for (int32 L=0; L<Links.Num(); ++L)
        for (int32 End=0; End<2 && !Links[L].bSea; ++End)
        {
            const int32 Id = Links[L].End[End];
            const auto& P = Land.Places[Id];
            auto& Plan = Plans[Id];
            double Best = -1e9, X = 0, Y = 0;
            for (int32 K=0; K<120; ++K)
            {
                const double A = K*UE_TWO_PI/24, R = P.Radius*(.62+.17*(K/24));
                const double E = P.X+R*FMath::Cos(A), N = P.Y+R*FMath::Sin(A);
                const auto S = Land.At(E,N,false);
                if (S.Height<Terra::Water+1.4 || S.Bank<9 || S.Gap<4 || Terra::InVale(E,N)) continue;
                double Room = 30, Rough = 0;
                for (const auto& B : Plan.Pieces)
                {
                    const auto& Part = Burg::Find(B.Sites ? Sites : Kits[P.Realm],B.Name);
                    Room = FMath::Min(Room,std::hypot(B.X-E,B.Y-N)-FMath::Max(Part.Wide,Part.Deep)*.6-6);
                }
                for (const auto& M : Plan.Marks) Room = FMath::Min(Room,std::hypot(M.X-E,M.Y-N)-7);
                for (int32 Q=0; Q<4; ++Q) Rough = FMath::Max(Rough,FMath::Abs(Land.At(E+6*FMath::Cos(Q*PI/2),N+6*FMath::Sin(Q*PI/2),false).Height-S.Height));
                const double Worth = FMath::Min(Room,3.)*4-Rough*3-R/P.Radius;
                if (Worth>Best) Best = Worth, X = E, Y = N;
            }
            if (Best<-100) continue;
            Plan.Pieces.push_back({"MineMouth",X,Y,0,true});
            Plan.Marks.push_back({"under",X,Y-Mouth.Deep/2-1.6,180,L});
        }
}

FString FWideWorld::TunnelTo(int32 Place, int32 Link) const
{
    return Links[Link].Name+TEXT(" to ")+Title(Links[Link].End[Links[Link].End[0]==Place]);
}

void FWideWorld::Crawl(int32 Place, int32 Link)
{
    const int32 To = Links[Link].End[Links[Link].End[0]==Place];
    for (const auto& Mark : Plans[To].Marks)
        if (Mark.Kind=="under" && Mark.Tag==Link)
            return Depart(To,FVector2D(Mark.X,Mark.Y-1.5),std::hypot(Land.Places[To].X-Land.Places[Place].X,Land.Places[To].Y-Land.Places[Place].Y)/1.8,
                TEXT("Out of the ")+Links[Link].Name+TEXT("    ·    ")+Title(To));
}

// Journeys ------------------------------------------------------------------------------------------------------------

FString FWideWorld::Stuck() const
{
    if (!Owner.Hero || Owner.Town || Owner.Dying>0) return TEXT("Not from here");
    if (Owner.Raiding()) return TEXT("The band is waiting for you");
    if (Owner.Besieged()) return TEXT("Briarwell is under attack");
    if (!Owner.Escorted.IsEmpty()) return TEXT("Somebody is following you home on foot");
    if (Owner.RoomIndex==ACyradilController::DelveRoom || Owner.InOven()) return TEXT("Climb out first");
    if (bSwimming) return TEXT("Get out of the water first");
    if (Hunted()) return TEXT("Not with an enemy so close");
    return {};
}

bool FWideWorld::Hunted() const
{
    for (const auto& Beast : Owner.Pack)
        if (Beast && Beast->Combat.Health && Beast->Combat.Engaged && FVector::Dist2D(Beast->GetActorLocation(),Owner.Hero->GetActorLocation())<2200) return true;
    return false;
}

void FWideWorld::Depart(int32 Place, FVector2D At, double Seconds, const FString& Text)
{
    if (Owner.bAway) return;
    Owner.ClosePanels();
    Owner.ClearCombat();
    Owner.Hero->Mount({});
    Owner.bAway = true;
    Trip = {Fade,Place,At,Seconds,Text};
    if (Owner.PlayerCameraManager) Owner.PlayerCameraManager->StartCameraFade(0,1,Fade,FLinearColor::Black,false,true);
}

void FWideWorld::TickTrip(float Delta)
{
    if (!Owner.bAway || (Trip.Clock-=Delta)>0) return;
    Owner.bAway = false;
    const FTrip To = Trip;
    PassTime(To.Seconds);
    SetDown(To.Place,To.At);
    Say(To.Text,5);
    Owner.Save();
    if (Owner.PlayerCameraManager) Owner.PlayerCameraManager->StartCameraFade(1,0,Fade*1.6f,FLinearColor::Black,false,false);
}

/** Puts the heir down at a spot out in the world, on a pier or a floor if there is one. */
void FWideWorld::SetDown(int32 Place, FVector2D At)
{
    StepOutside(false);
    if (Owner.RoomIndex==ACyradilController::DelveRoom) Surface();
    if (Place!=INDEX_NONE && Land.Places[Place].Kind==Terra::Home)
    {
        Owner.RoomIndex = 0;
        return Owner.Travel(INDEX_NONE);
    }
    if (Owner.Buildings.IsEmpty()) Owner.BuildVillage();
    Owner.RoomIndex = INDEX_NONE;
    Owner.Hero->bOutside = true;
    const FVector Want = Spot(At.X,At.Y,FMath::Max(Land.At(At.X,At.Y).Height,Terra::Water));
    Settle(Want);
    FHitResult Hit;
    FCollisionQueryParams Query(NAME_None,true,Owner.Hero);
    const FVector Free = Open(Want,42);
    const bool Floor = Owner.GetWorld()->LineTraceSingleByChannel(Hit,Free+FVector(0,0,320),Free-FVector(0,0,200),ECC_Pawn,Query) && !Hit.bStartPenetrating;
    Arrive((Floor ? Hit.ImpactPoint : Free)+FVector(0,0,103),0);
}

/** Where travellers come into a place: its square, or the end of the road for anywhere with teeth. */
FVector2D FWideWorld::Way(int32 Place) const
{
    const auto& P = Land.Places[Place];
    if (Terra::Settled(P.Kind)) return {P.X,P.Y-FMath::Max(4.,Plans[Place].Plaza*.5)};
    FVector2D Best(P.X,P.Y-P.Radius*1.15);
    double Dry = -1e9;
    for (const auto& G : Land.Gates)
        if (G.Place==Place) return FVector2D(G.X,G.Y);
    for (int32 K=0; K<16; ++K)
    {
        const FVector2D At(P.X+P.Radius*1.1*FMath::Cos(K*PI/8),P.Y+P.Radius*1.1*FMath::Sin(K*PI/8));
        const auto S = Land.At(At.X,At.Y,false);
        const double Worth = FMath::Min(S.Height-Terra::Water,3.)+FMath::Min(S.Bank,6.)-(K==12 ? 0 : 1)-FMath::Abs(S.Height-P.Z)*.4;
        if (Worth>Dry) Dry = Worth, Best = At;
    }
    return Best;
}

double FWideWorld::Trek(int32 Place) const
{
    const auto M = Whereabouts();
    return std::hypot(Land.Places[Place].X-M.X,Land.Places[Place].Y-M.Y)*1.25/Ride;
}

FVector2D FWideWorld::Whereabouts() const
{
    const int32 Room = Owner.RoomIndex;
    if (Room==ACyradilController::WideRoom) return Meters(Visit.Outside);
    if (Room==ACyradilController::DelveRoom) return Meters(Down.Outside);
    return Room==INDEX_NONE ? Meters(Owner.Hero->GetActorLocation()) : FVector2D::ZeroVector;
}

/** Everything that runs on the clock lives through the hours of a journey. */
void FWideWorld::PassTime(double Seconds)
{
    Look().Clock += Seconds;
    if (Owner.Town) return;
    Owner.VillageClock += Seconds;
    Owner.BoardClock += Seconds;
    Owner.RealmClock += Seconds;
    Owner.Look->Craft.State.Pass(Seconds);
    Owner.AdvanceMembers(Seconds,false);
}

/** Puts the heir back where the last evening ended. */
void FWideWorld::Return()
{
    if (!Look().Out || Terra::InVale(Look().X,Look().Y)) return;
    SetDown(INDEX_NONE,FVector2D(Look().X,Look().Y));
}

// Ships ---------------------------------------------------------------------------------------------------------------

TArray<FWideWorld::FPassage> FWideWorld::Sailings(int32 Port) const
{
    TArray<FPassage> List;
    auto Pier=[&](int32 Id) -> const Burg::FMark* {
        for (const auto& Mark : Plans[Id].Marks)
            if (Mark.Kind=="dock") return &Mark;
        return nullptr;
    };
    auto Add=[&](int32 To, const FString& Ship) {
        if (To==Port || !Pier(To) || List.ContainsByPredicate([To](const FPassage& Known) { return Known.To==To; })) return;
        const double Far = std::hypot(Land.Places[To].X-Land.Places[Port].X,Land.Places[To].Y-Land.Places[Port].Y);
        const int32 Toll = To<Realms::Places ? Owner.Markup(To) : 100;
        List.Add({To,FMath::RoundToInt((8+Far*.006)*Toll/100),Far*1.3/Sail,FVector2D(Pier(To)->X,Pier(To)->Y),Ship});
    };
    for (const auto& Link : Links)
        if (Link.bSea && (Link.End[0]==Port || Link.End[1]==Port)) Add(Link.End[Link.End[0]==Port],Link.Name);
    TArray<TPair<double,int32>> Near;
    for (int32 I=0; I<Plans.Num(); ++I)
        if (I!=Port && Pier(I)) Near.Emplace(std::hypot(Land.Places[I].X-Land.Places[Port].X,Land.Places[I].Y-Land.Places[Port].Y),I);
    Near.Sort([](const auto& A, const auto& B) { return A.Key<B.Key; });
    static const TCHAR* const Coasters[] = {TEXT("Coasting lugger"),TEXT("Salt barge"),TEXT("Fish carrier"),TEXT("Wool boat")};
    for (int32 I=0; I<Near.Num() && I<4; ++I) Add(Near[I].Value,Coasters[(Port+Near[I].Value)%4]);
    return List;
}

void FWideWorld::OpenPassage(int32 Port)
{
    using namespace Guild;
    const auto List = Sailings(Port);
    const float W = 860, H = 178+76*FMath::Max(1,List.Num());
    FLayout UI;
    UI.Panel(0,0,W,H,Title(Port)+TEXT("    ·    Ships leaving today"));
    UI.Text(30,66,500,30,TEXT("Time passes at sea. The village and the realms carry on."),15,Soft,HAlign_Left);
    UI.Text(W-230,66,200,30,FString::Printf(TEXT("%d gold"),Owner.Look->Gold),18,Gold,HAlign_Right);
    const FString Held = Stuck();
    for (int32 I=0; I<List.Num(); ++I)
    {
        const auto& Boat = List[I];
        const auto& P = Land.Places[Boat.To];
        const float Y = 104+76*I;
        UI.Box(26,Y,W-52,68,Edge);
        UI.Box(26,Y,5,68,Flag(Boat.To<Realms::Places ? Owner.RealmOwner(Boat.To) : P.Realm));
        UI.Text(46,Y+6,440,30,Title(Boat.To),19,Paper,HAlign_Left);
        UI.Text(46,Y+37,560,24,FString::Printf(TEXT("%s    ·    %s    ·    Level %d-%d    ·    %s"),*Boat.Ship,RealmName(P.Realm),P.Low,P.High,*Span(Boat.Seconds)),14,Soft,HAlign_Left);
        const bool War = Foes(Boat.To);
        UI.Button(W-216,Y+11,176,46,War ? FString(TEXT("Closed to you")) : FString::Printf(TEXT("Sail    %d gold"),Boat.Fare),[this,Boat] {
            Owner.Look->Gold -= Boat.Fare;
            Depart(Boat.To,Boat.Pier,Boat.Seconds,TEXT("Ashore at ")+Title(Boat.To));
        },false,!War && Held.IsEmpty() && Owner.Look->Gold>=Boat.Fare);
    }
    if (List.IsEmpty()) UI.Text(30,112,W-60,50,TEXT("Nothing is sailing from here."),17,Soft);
    UI.Text(30,H-60,560,34,Held,15,Red,HAlign_Left);
    UI.Button(W-200,H-68,170,48,TEXT("Esc   Leave"),[this] { Owner.ClosePanels(); });
    Owner.bBoard = true;
    Owner.ShowPanel(SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(16)[UI.Fit(W,H)]);
}

// The horse -----------------------------------------------------------------------------------------------------------

void ACyradilController::ToggleHorse()
{
    if (!Hero || Hero->bCreating || Busy() || bAway || Dying>0 || Target.Impact>0) return;
    if (Hero->IsRiding()) return Hero->Mount({});
    FString No;
    if (Town || RoomIndex!=INDEX_NONE) No = TEXT("The horse waits outside");
    else if (Raiding() || Besieged()) No = TEXT("Fight on your own feet");
    else if (Wide->bSwimming) No = TEXT("Get out of the water first");
    else if (Wide->Hunted()) No = TEXT("Not with an enemy so close");
    if (!No.IsEmpty())
    {
        Notice = No;
        NoticeTime = 2;
        return;
    }
    StopGathering();
    const int32 Tack = Look->Craft.State.Horse();
    Hero->Mount(Tack>=20 ? TEXT("Black") : Tack>=10 ? TEXT("Grey") : TEXT("Bay"));
}

/** Gets the heir down when riding makes no sense, and sets how the horse handles. */
void ACyradilController::TickHorse()
{
    if (!Hero->IsRiding()) return;
    if (Town || RoomIndex!=INDEX_NONE || Dying>0 || Speaker!=INDEX_NONE || Wide->bSwimming || Wide->Talking() || Target.Recovery>0 || Casting!=INDEX_NONE)
        return Hero->Mount({});
    const bool Streets = Wide->Around!=INDEX_NONE && Terra::Settled(Wide->Land.Places[Wide->Around].Kind);
    const float Pace = IsInputKeyDown(EKeys::LeftShift) ? 1455 : 940;
    Hero->GetCharacterMovement()->MaxWalkSpeed = (Streets ? FMath::Min(Pace,820.f) : Pace)*(100+Look->Craft.State.Horse())/100;
}

// The map -------------------------------------------------------------------------------------------------------------

/** Paints the land on parchment, one pixel to a cell. */
void FWideWorld::Draw()
{
    using namespace Terra;
    const int32 W = Land.Width, H = Land.Depth;
    Sheet.SetNumUninitialized(W*H);
    static const FColor Inks[BiomeCount] = {
        {204,198,132},{196,196,120},{158,178,112},{214,196,128},{160,178,142},{236,234,222},{222,234,236},{198,184,112},{146,170,118},{212,160,106},
        {232,206,142},{188,196,124},{148,176,120},{222,192,112},{170,196,176},{164,180,116},{150,132,120},{190,168,142},{196,212,176}};
    auto Mix=[](FColor A, FColor B, double T) { return FColor(A.R+(B.R-A.R)*T,A.G+(B.G-A.G)*T,A.B+(B.B-A.B)*T); };
    for (int32 J=0; J<H; ++J)
        for (int32 I=0; I<W; ++I)
        {
            const double Up = Land.Raw(I,J), Grain = Noise(I/5.,J/5.,81)*7+Noise(I/37.,J/37.,82)*9;
            FColor Ink;
            if (Up<Water)
            {
                Ink = Mix(FColor(158,196,184),FColor(92,142,152),FMath::Clamp((Water-Up)/14,0.,1.));
                if ((J+int32(3*FMath::Sin(I*.16)))%11==0 && Chance(I/9,J,83)>.62) Ink = Mix(Ink,FColor(190,218,206),.5);
            }
            else
            {
                const double Light = (Land.Raw(I+1,J)-Land.Raw(I-1,J))+(Land.Raw(I,J-1)-Land.Raw(I,J+1));
                Ink = Mix(FColor(232,212,164),Inks[Land.Biomes[J*W+I]],.72);
                Ink = Mix(Ink,Light>0 ? FColor(255,246,214) : FColor(96,70,56),FMath::Min(FMath::Abs(Light)*.035,.5));
                bool Coast = false;
                for (const auto& Side : {FIntPoint(1,0),FIntPoint(-1,0),FIntPoint(0,1),FIntPoint(0,-1)}) Coast |= Land.Raw(I+Side.X,J+Side.Y)<Water;
                if (Coast) Ink = FColor(74,92,92);
            }
            auto Tone=[&](uint8 C) { return uint8(FMath::Clamp(C+Grain,0.,255.)); };
            Sheet[(H-1-J)*W+I] = FColor(Tone(Ink.R),Tone(Ink.G),Tone(Ink.B));
        }
    for (int32 Pass=0; Pass<2; ++Pass)
        for (const auto& Line : Land.Ways)
        {
            const bool Stream = Line.Kind==River;
            if (Line.Kind==Alley || Line.Kind==Bridge || Line.Kind==Canal || Stream!=(Pass==0)) continue;
            const FColor Tint = Stream ? FColor(98,150,158) : Line.Kind==Trail ? FColor(170,126,84) : FColor(132,76,46);
            for (int32 K=0; K+1<int32(Line.Line.size()); ++K)
            {
                const auto &A = Line.Line[K], &B = Line.Line[K+1];
                const int32 Steps = FMath::Max(1,FMath::CeilToInt(std::hypot(B.X-A.X,B.Y-A.Y)/8));
                for (int32 S=0; S<=Steps; ++S)
                {
                    const double E = A.X+(B.X-A.X)*S/Steps, N = A.Y+(B.Y-A.Y)*S/Steps;
                    if (Line.Kind==Trail && int32(E+N)/48%2) continue;
                    const int32 I = (E-Land.X0)/Land.Cell, J = H-1-int32((N-Land.Y0)/Land.Cell);
                    if (I>=0 && J>=0 && I<W && J<H) Sheet[J*W+I] = Tint;
                    if (Stream && Line.Half>4 && I>=0 && J>=0 && I+1<W && J<H) Sheet[J*W+I+1] = Tint;
                }
            }
        }
}

class SWorldChart : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SWorldChart) {}
    SLATE_END_ARGS()
    void Construct(const FArguments&, FWideWorld* InWide, TSharedPtr<FDeferredCleanupSlateBrush> InSheet)
    {
        Wide = InWide;
        Sheet = InSheet;
        SetClipping(EWidgetClipping::ClipToBounds);
        SetCursor(EMouseCursor::GrabHand);
        ForceVolatile(true);
    }
    FVector2D ComputeDesiredSize(float) const override { return FVector2D(900,700); }
    FVector2D Pin(double E, double N, FVector2D Size) const
    {
        const auto& C = Wide->Chart;
        return Size/2+FVector2D(E-C.Center.X,C.Center.Y-N)*C.Zoom;
    }
    void Bound(FVector2D Size)
    {
        auto& C = Wide->Chart;
        const auto& L = Wide->Land;
        const double Least = FMath::Max(Size.X/(L.Width*L.Cell),Size.Y/(L.Depth*L.Cell));
        C.Zoom = FMath::Clamp(C.Zoom,Least,.55);
        const FVector2D Half = Size/2/C.Zoom;
        C.Center.X = FMath::Clamp(C.Center.X,L.X0+Half.X,L.X0+L.Width*L.Cell-Half.X);
        C.Center.Y = FMath::Clamp(C.Center.Y,L.Y0+Half.Y,L.Y0+L.Depth*L.Cell-Half.Y);
    }
    int32 OnPaint(const FPaintArgs&, const FGeometry& Bounds, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
    {
        using namespace Guild;
        const FVector2D Size = Bounds.GetLocalSize();
        const_cast<SWorldChart*>(this)->Bound(Size);
        const auto& C = Wide->Chart;
        const auto& L = Wide->Land;
        const auto* White = FCoreStyle::Get().GetBrush("WhiteBrush");
        auto Box=[&](FVector2D At, FVector2D Span, FLinearColor Tint) {
            FSlateDrawElement::MakeBox(Out,Layer,Bounds.ToPaintGeometry(FVector2f(Span),FSlateLayoutTransform(FVector2f(At))),White,ESlateDrawEffect::None,Tint);
        };
        if (Sheet)
            FSlateDrawElement::MakeBox(Out,Layer,Bounds.ToPaintGeometry(FVector2f(L.Width*L.Cell*C.Zoom,L.Depth*L.Cell*C.Zoom),
                FSlateLayoutTransform(FVector2f(Pin(L.X0,L.Y0+L.Depth*L.Cell,Size)))),Sheet->GetSlateBrush(),ESlateDrawEffect::None,FLinearColor::White);
        ++Layer;
        for (const auto& Link : Wide->Links)
        {
            const auto &A = L.Places[Link.End[0]], &B = L.Places[Link.End[1]];
            const FVector2D From = Pin(A.X,A.Y,Size), To = Pin(B.X,B.Y,Size);
            const int32 Dashes = FMath::Max(2,int32(FVector2D::Distance(From,To)/9));
            for (int32 K=0; K<Dashes; K+=2)
                FSlateDrawElement::MakeLines(Out,Layer,Bounds.ToPaintGeometry(),TArray<FVector2f>{FVector2f(FMath::Lerp(From,To,double(K)/Dashes)),FVector2f(FMath::Lerp(From,To,double(K+1)/Dashes))},
                    ESlateDrawEffect::None,Link.bSea ? Color(0x3b6470) : Color(0x6b4634),true,1.6f);
        }
        ++Layer;
        TArray<int32> Order;
        for (int32 I=0; I<int32(L.Places.size()); ++I) if (Wide->OnChart(I)) Order.Add(I);
        auto Weight=[&](int32 I) { return I==C.Picked ? -1 : L.Places[I].Kind==Terra::Home || L.Places[I].Kind==Terra::Capital ? 0 : L.Places[I].Kind==Terra::Port || L.Places[I].Kind==Terra::Town ? 1 : L.Places[I].Kind==Terra::Village ? 2 : 3; };
        Order.StableSort([&](int32 A, int32 B) { return Weight(A)<Weight(B); });
        TArray<FBox2D> Used;
        const auto Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
        for (int32 I : Order)
        {
            const auto& P = L.Places[I];
            const FVector2D At = Pin(P.X,P.Y,Size);
            if (At.X<-60 || At.Y<-30 || At.X>Size.X+60 || At.Y>Size.Y+30) continue;
            const int32 Rank = Weight(I)<0 ? 0 : Weight(I);
            const double Side = Rank==0 ? 11 : Rank==1 ? 9 : 7;
            const bool Known = Wide->Look().Knows(I) || P.Kind==Terra::Home;
            Box(At-FVector2D(Side/2+2),FVector2D(Side+4),I==C.Picked ? Gold : Edge);
            Box(At-FVector2D(Side/2),FVector2D(Side),Flag(Wide->Holder(I)));
            if (!Known) Box(At-FVector2D(Side/2-2),FVector2D(Side-4),Edge);
            if (Rank>0 && Weight(I)>=0 && C.Zoom<(Rank==1 ? .06 : Rank==2 ? .1 : .13)) continue;
            const auto Letters = Font(Rank==0 ? 17 : 14);
            const FString Name = Wide->Title(I);
            const FVector2D Text = Measure->Measure(Name,Letters);
            const FVector2D Corner(FMath::Clamp(At.X-Text.X/2,2.,FMath::Max(2.,Size.X-Text.X-2)),At.Y+Side/2+2);
            const FBox2D Spot(Corner,Corner+Text);
            if (Weight(I)>=0 && Used.ContainsByPredicate([&](const FBox2D& Other) { return Other.Intersect(Spot); })) continue;
            Used.Add(Spot);
            Box(Corner-FVector2D(3,0),Text+FVector2D(6,1),FLinearColor(.02f,.012f,.03f,.72f));
            FSlateDrawElement::MakeText(Out,Layer+1,Bounds.ToPaintGeometry(FVector2f(Text),FSlateLayoutTransform(FVector2f(Corner))),Name,Letters,ESlateDrawEffect::None,
                I==C.Picked ? Gold : Known ? Paper : Soft);
        }
        Layer += 2;
        int32 Number = 0;
        for (const auto& J : Wide->Look().Held)
        {
            if (!J.Kind) continue;
            ++Number;
            const auto& P = L.Places[Wide->Errand(J)];
            const FVector2D At = Pin(P.X,P.Y,Size)-FVector2D(0,18);
            Box(At-FVector2D(9),FVector2D(18),Gold);
            Box(At-FVector2D(7),FVector2D(14),Color(0x894627));
            const FString Digit = FString::FromInt(Number);
            const FVector2D Text = Measure->Measure(Digit,Font(13));
            FSlateDrawElement::MakeText(Out,Layer+1,Bounds.ToPaintGeometry(FVector2f(Text),FSlateLayoutTransform(FVector2f(At-Text/2))),Digit,Font(13),ESlateDrawEffect::None,Gold);
        }
        if (C.Goal!=INDEX_NONE)
        {
            const FVector2D At = Pin(L.Places[C.Goal].X,L.Places[C.Goal].Y,Size);
            for (int32 K=0; K<4; ++K) Box(At+FVector2D(K<2 ? -12 : 9,K%2 ? -12 : 9),FVector2D(3),Gold);
        }
        const auto Me = Wide->Whereabouts();
        const FVector2D Here = Pin(Me.X,Me.Y,Size);
        Box(Here-FVector2D(11,3),FVector2D(22,6),Edge);
        Box(Here-FVector2D(3,11),FVector2D(6,22),Edge);
        Box(Here-FVector2D(9,1.5),FVector2D(18,3),Color(0xff3b22));
        Box(Here-FVector2D(1.5,9),FVector2D(3,18),Color(0xff3b22));
        return Layer+2;
    }
    FReply OnMouseWheel(const FGeometry& Bounds, const FPointerEvent& Event) override
    {
        const FVector2D Size = Bounds.GetLocalSize(), Off = (FVector2D(Bounds.AbsoluteToLocal(Event.GetScreenSpacePosition()))-Size/2)*FVector2D(1,-1);
        auto& C = Wide->Chart;
        const FVector2D Under = C.Center+Off/C.Zoom;
        C.Zoom *= FMath::Pow(1.22,double(Event.GetWheelDelta()));
        Bound(Size);
        C.Center = Under-Off/C.Zoom;
        return FReply::Handled();
    }
    FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent& Event) override
    {
        Moved = 0;
        return FReply::Handled().CaptureMouse(AsShared());
    }
    FReply OnMouseMove(const FGeometry& Bounds, const FPointerEvent& Event) override
    {
        if (!HasMouseCapture()) return FReply::Unhandled();
        const FVector2D Step = FVector2D(Event.GetCursorDelta())/Bounds.Scale;
        Moved += Step.Size();
        Wide->Chart.Center += FVector2D(-Step.X,Step.Y)/Wide->Chart.Zoom;
        return FReply::Handled();
    }
    FReply OnMouseButtonUp(const FGeometry& Bounds, const FPointerEvent& Event) override
    {
        if (!HasMouseCapture()) return FReply::Unhandled();
        if (Moved<5)
        {
            const FVector2D At = Bounds.AbsoluteToLocal(Event.GetScreenSpacePosition()), Size = Bounds.GetLocalSize();
            int32 Best = INDEX_NONE;
            double Gap = 20;
            for (int32 I=0; I<int32(Wide->Land.Places.size()); ++I)
                if (const double D = FVector2D::Distance(At,Pin(Wide->Land.Places[I].X,Wide->Land.Places[I].Y,Size)); D<Gap && Wide->OnChart(I)) Gap = D, Best = I;
            if (Best!=INDEX_NONE)
            {
                Wide->Chart.Picked = Best;
                Wide->ShowChart();
            }
        }
        return FReply::Handled().ReleaseMouseCapture();
    }

private:
    FWideWorld* Wide = nullptr;
    TSharedPtr<FDeferredCleanupSlateBrush> Sheet;
    double Moved = 0;
};

int32 FWideWorld::Holder(int32 Place) const { return Place<Realms::Places ? Owner.RealmOwner(Place) : Land.Places[Place].Kind==Terra::Home ? int32(Realms::You) : Land.Places[Place].Realm; }

/** Where a contract next wants the heir. */
int32 FWideWorld::Errand(const Contract::FJob& J) const
{
    return J.Kind==Contract::Gather || J.Done() ? J.From : J.To;
}

/** Towns and strongholds are common knowledge. The wilds are drawn in as the heir gets near or is sent there. */
bool FWideWorld::OnChart(int32 Place) const
{
    const auto& P = Land.Places[Place];
    if (Terra::Settled(P.Kind) || P.Kind==Terra::Home || P.Kind==Terra::Fort || P.Kind==Terra::Guild || P.Kind==Terra::Pass || Look().Knows(Place)) return true;
    for (const auto& J : Look().Held) if (J.Kind && J.To==Place) return true;
    if (P.Kind==Terra::Secret) return false;
    for (int32 I=0; I<int32(Land.Places.size()); ++I)
        if ((Look().Knows(I) || Land.Places[I].Kind==Terra::Home) && std::hypot(Land.Places[I].X-P.X,Land.Places[I].Y-P.Y)<1300) return true;
    return false;
}

void FWideWorld::ShowChart()
{
    using namespace Guild;
    if (Sketch.IsValid()) Sketch.Wait();
    static TWeakPtr<FDeferredCleanupSlateBrush> Cached;
    auto Page = Cached.Pin();
    if (!Page)
    {
        auto* Texture = UTexture2D::CreateTransient(Land.Width,Land.Depth,PF_B8G8R8A8,NAME_None,
            TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(Sheet.GetData()),int64(Sheet.Num())*4));
        Texture->UpdateResource();
        Page = FDeferredCleanupSlateBrush::CreateBrush(Texture);
        Cached = Page;
    }
    const auto Me = Whereabouts();
    if (Chart.Zoom<=0)
    {
        Chart.Zoom = .11;
        Chart.Center = Me;
    }
    FLayout UI;
    constexpr float W = 1360, H = 812, X = 1014, Broad = 322;
    UI.Panel(0,0,W,H,TEXT("The known world"));
    UI.Button(18,14,150,38,TEXT("The vale"),[this] { Owner.ShowValeMap(0); });
    UI.Button(176,14,150,38,TEXT("Find me"),[this] { Chart.Center = Whereabouts(); });
    UI.Button(W-60,14,42,38,TEXT("X"),[this] { Owner.ClosePanels(); });
    UI.Box(20,72,980,690,Brass);
    UI.Put(23,75,974,684,SNew(SWorldChart,this,Page));
    UI.Text(24,766,980,30,TEXT("Drag to move    ·    Wheel to zoom    ·    Dashes   Ships and tunnels    ·    Hollow squares   Not visited yet"),14,Soft,HAlign_Left);
    if (Chart.Picked==INDEX_NONE)
    {
        UI.Text(X,90,Broad,34,TEXT("Pick a place"),20,Gold,HAlign_Left);
        UI.Text(X,124,Broad,30,TEXT("Visited places can be reached from here."),15,Soft,HAlign_Left);
        for (int32 R=0; R<=Realms::You; ++R)
        {
            UI.Box(X,182+R*34,20,20,Edge);
            UI.Box(X+2,184+R*34,16,16,Flag(R));
            UI.Text(X+32,177+R*34,Broad-32,30,RealmName(R),16,Paper,HAlign_Left);
        }
    }
    else
    {
        const int32 Id = Chart.Picked;
        const auto& P = Land.Places[Id];
        const int32 Realm = Holder(Id);
        const bool Home = P.Kind==Terra::Home, Known = Home || Look().Knows(Id);
        static const TCHAR* const Kinds[Terra::KindCount] = {TEXT("Your village"),TEXT("Capital"),TEXT("Town"),TEXT("Port"),TEXT("Village"),TEXT("Fort"),TEXT("Guild post"),
            TEXT("Camp"),TEXT("Mine"),TEXT("Dungeon"),TEXT("Lair"),TEXT("Great beast"),TEXT("Ruin"),TEXT("Shrine"),TEXT("Secret place"),TEXT("Pass"),TEXT("Wilds")};
        UI.Text(X,84,Broad,38,Title(Id),23,Gold,HAlign_Left);
        UI.Text(X,122,Broad,28,FString::Printf(TEXT("%s    ·    Level %d-%d"),Kinds[P.Kind],P.Low,P.High),16,Paper,HAlign_Left);
        UI.Box(X,158,Broad,2,Brass);
        UI.Box(X,174,18,18,Flag(Realm));
        UI.Text(X+28,168,Broad-28,30,Realm<0 ? FString(TEXT("Nobody holds it")) : Realm==Realms::You ? FString(TEXT("Held by your guild")) : TEXT("Held by the ")+FString(RealmName(Realm)),16,Paper,HAlign_Left);
        if (Realm>=0 && Realm<Realms::Kingdoms)
        {
            const int32 S = Owner.Standing(Realm);
            UI.Text(X+28,196,Broad-28,26,Owner.AtWarWith(Realm) ? FString(TEXT("At war with you")) : FString::Printf(TEXT("Standing %+d"),S),15,Owner.AtWarWith(Realm) || S<-20 ? Red : S>20 ? Green : Soft,HAlign_Left);
        }
        const double Far = std::hypot(P.X-Me.X,P.Y-Me.Y);
        UI.Text(X,232,Broad,28,FString::Printf(TEXT("%.1f km away"),Far*.001),16,Paper,HAlign_Left);
        const FString Note = Notes[Id].IsEmpty() ? FString() : Notes[Id][0];
        UI.Put(X,268,Broad,150,SNew(STextBlock).Text(FText::FromString(Known ? Note : FString(TEXT("You have only heard the name.")))).Font(Font(16)).ColorAndOpacity(Soft).AutoWrapText(true));
        float Y = 430;
        int32 Number = 0;
        for (const auto& J : Look().Held)
        {
            if (!J.Kind) continue;
            ++Number;
            if (Errand(J)!=Id || Y>540) continue;
            UI.Text(X,Y,Broad,28,FString::Printf(TEXT("%d    %s"),Number,*JobTitle(J)),15,Gold,HAlign_Left);
            Y += 30;
        }
        const FString Held = Stuck();
        const bool War = Foes(Id), Near = Far<P.Radius+20, Go = Known && Held.IsEmpty() && !War && !Near;
        UI.Text(X,620,Broad,28,!Known ? FString(TEXT("Go there once to travel back at will.")) : Near ? FString(TEXT("You are here.")) : War ? FString(TEXT("They are at war with you.")) :
            Held.IsEmpty() ? TEXT("The ride takes ")+Span(Trek(Id)) : Held,15,Go || Near ? Soft : Red,HAlign_Left);
        UI.Button(X,652,Broad,50,TEXT("Travel here"),[this,Id] { Depart(Id,Way(Id),Trek(Id),TEXT("You reach ")+Title(Id)); },true,Go);
        UI.Button(X,710,Broad,44,Chart.Goal==Id ? TEXT("Clear the marker") : TEXT("Mark on the way"),[this,Id] {
            Chart.Goal = Chart.Goal==Id ? INDEX_NONE : Id;
            ShowChart();
        },Chart.Goal==Id,!Home || Chart.Goal==Id);
    }
    Owner.ShowPanel(SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(16)[UI.Fit(W,H)]);
}
