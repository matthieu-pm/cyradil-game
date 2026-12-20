#include "Cyradil.h"
#include "GuildLayout.h"
#include "Engine/Texture2D.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace WorldChart
{
struct FSite
{
    const TCHAR* Name;
    int32 North, East;
    const TCHAR* Levels;
    FVector2D At() const { return FVector2D(North,East); }
};

const FSite Sites[]={
    {TEXT("Briarwell"),0,0,TEXT("1-7")},
    {TEXT("Pipfold"),60,440,TEXT("3-9")},
    {TEXT("Hurdle Mill"),540,-355,TEXT("5-13")},
    {TEXT("Tallow Copse"),312,-190,TEXT("4-10")},
    {TEXT("Deepbell Mine"),430,710,TEXT("8-17")},
    {TEXT("Hollow Stile"),-325,535,TEXT("9-18")},
    {TEXT("Underorchard"),-730,740,TEXT("63-77")},
    {TEXT("Wickbarrow"),-850,-65,TEXT("8-23")},
    {TEXT("Pearmouth"),-2500,65,TEXT("10-26")},
    {TEXT("Stag Turn"),-290,-1930,TEXT("18-30")},
    {TEXT("Elder Ricks"),945,-1430,TEXT("24-39")},
    {TEXT("The Hook Stair"),2180,-840,TEXT("30-47")},
    {TEXT("House of Windfalls"),-3270,-1000,TEXT("44-59")},
    {TEXT("The Lost Acre"),2380,-3540,TEXT("80-94")},
    {TEXT("Alder Ford"),-245,1370,TEXT("12-24")},
    {TEXT("Bramble Kiln"),-265,-326,TEXT("2-5")},
    {TEXT("Swallow Pit"),-455,-582,TEXT("3-6")},
    {TEXT("Crock Meadow"),0,-675,TEXT("3-7")},
    {TEXT("The Buried Oven"),190,-470,TEXT("5-9")},
    {TEXT("Skein Fair"),-765,-2310,TEXT("14-23")},
    {TEXT("Burr Hollow"),-150,-2890,TEXT("16-25")},
    {TEXT("Spindle Lead"),590,-2530,TEXT("17-27")},
    {TEXT("Fold of Knots"),380,-2100,TEXT("20-31")}
};

const TArray<TArray<FVector2D>> Roads={
    {{0,0},{-211,-10},{-420,-90},{-645,-20},{-850,-65},{-1190,-110},{-1530,-30},{-1800,-95},{-2100,10},{-2310,-15},{-2500,65}},
    {{-2500,65},{-2575,-250},{-2950,-785},{-3270,-1000}},
    {{0,0},{-160,-205},{-265,-326},{-310,-470},{-455,-582},{-360,-707},{-110,-615},{0,-675},{86,-565},{190,-470},{225,-345},{312,-190},{540,-355}},
    {{-850,-65},{-670,-280},{-455,-582}},
    {{0,0},{0,-261},{60,-385},{190,-470}},
    {{0,0},{210,-95},{312,-190}},
    {{0,0},{0,261},{60,440},{273,530},{430,710}},
    {{60,440},{-135,390},{-325,535},{-470,665},{-730,740}},
    {{-850,-65},{-670,240},{-325,535},{-375,1045},{-245,1370}},
    {{0,-675},{-168,-960},{-120,-1400},{-290,-1930},{-576,-2090},{-765,-2310}},
    {{-765,-2310},{-310,-2610},{-150,-2890},{240,-2590},{590,-2530},{380,-2100},{-290,-1930}},
    {{380,-2100},{600,-1670},{945,-1430},{851,-1120},{540,-355}},
    {{945,-1430},{1370,-1045},{1880,-1125},{2180,-840}}
};

constexpr int32 Isle = 13;

FVector2D Project(FVector2D P)
{
    return {358+P.Y*.084,315-P.X*.071};
}

double Mere(double X)
{
    const double D=X>0 ? X-211 : X+211;
    return (X>0 ? 49 : 27)+.035*D+33*FMath::Sin(D*.006)+9*FMath::Sin(D*.017);
}

double Sea(FVector2D P)
{
    return FMath::Min(P.X+2550+FMath::Max(0.,-P.Y-30)*1.31+15*FMath::Sin(.028*P.Y),
        (P.Y+3250)+18*FMath::Cos(.02*P.X));
}

double Land(FVector2D P)
{
    return FMath::Max(Sea(P),75-FVector2D::Distance(P,Sites[Isle].At())+6*FMath::Sin(.12*P.X));
}
GuildArt::FImage Parchment()
{
    static TWeakPtr<FDeferredCleanupSlateBrush> Cached;
    if (auto Page=Cached.Pin()) return Page;
    constexpr int W=974,H=874;
    TArray<FColor> Ink;
    Ink.SetNumUninitialized(W*H);
    FRandomStream R(517);
    auto Shade=[](FColor Base,int Delta) {
        return FColor(FMath::Clamp(Base.R+Delta,0,255),FMath::Clamp(Base.G+Delta,0,255),FMath::Clamp(Base.B+Delta,0,255));
    };
    for (int Y=0; Y<H; ++Y)
    {
        const double N=(181-Y*.5)/.071;
        const double Bend=Mere(N);
        for (int X=0; X<W; ++X)
        {
            const double E=(X*.5-330)/.084;
            const double Coast=Land({N,E});
            const int Edge=FMath::Min(FMath::Min(X,W-X),FMath::Min(Y,H-Y));
            const float Cloud=FMath::PerlinNoise2D({X*.012,Y*.012});
            const float Paper=FMath::PerlinNoise2D({X*.003,Y*.003});
            FColor Color(228,202,144);
            if (Paper+.5*Cloud>.22) Color=FColor(196,187,125);
            if (N>1280+Paper*600) Color=FColor(207,181,137);
            if (FMath::Abs(E-Bend)<45) Color=FColor(174,184,114);
            if (Coast<0) Color=Coast>-47 ? FColor(158,191,169):FColor(102,154,158);
            if (FMath::Abs(Coast)<9 || FMath::Abs(E-Bend)<12) Color=FColor(52,106,114);
            if (Edge==12 || Edge==13 || Edge==7) Color=FColor(129,82,47);
            Ink[Y*W+X]=Shade(Color,R.RandRange(-8,8)+int(Cloud*14+Paper*17)-FMath::Max(0,35-Edge));
        }
    }
    auto Stroke=[&](FVector2D A,FVector2D B,FColor Tint,int Width=1) {
        A=(A-FVector2D(28,134))*2;
        B=(B-FVector2D(28,134))*2;
        const int Steps=FMath::Max(1,FMath::CeilToInt((B-A).Size()));
        for (int K=0; K<=Steps; ++K)
        {
            const auto P=A+(B-A)*(double(K)/Steps);
            for (int X=int(P.X)-Width+1; X<=int(P.X); ++X)
                for (int Y=int(P.Y)-Width+1; Y<=int(P.Y); ++Y)
                    if (X>=0 && Y>=0 && X<W && Y<H) Ink[Y*W+X]=Tint;
        }
    };
    const FColor Sepia(114,77,49),Pine(77,103,67);
    for (int K=0; K<980; ++K)
    {
        const FVector2D P(R.RandRange(-3200,2260),R.RandRange(-3720,1600));
        auto A=Project(P);
        if (Land(P)<-80)
        {
            Stroke(A,A+FVector2D(5,0),{155,195,181});
            continue;
        }
        if (FMath::Abs(P.Y-Mere(P.X))<120 || Land(P)<55) continue;
        if (P.X>1300 && P.Y<650 && K%2)
        {
            const double Ht=R.FRandRange(4,11);
            Stroke(A+FVector2D(-Ht,4),A+FVector2D(0,-Ht),Sepia,2);
            Stroke(A+FVector2D(0,-Ht),A+FVector2D(Ht,4),Sepia,2);
            for (int J=0; J<4; ++J)
                Stroke(A+FVector2D(J,-Ht+J*1.6),A+FVector2D(J-2,2),Sepia);
        }
        else if (FMath::PerlinNoise2D(P*.0017)>.14)
        {
            Stroke(A,A+FVector2D(0,5),Pine,2);
            for (int J=1; J<4; ++J)
                Stroke(A+FVector2D(-J,J),A+FVector2D(J,J),Pine,2);
        }
    }
    for (const auto& Line:Roads)
        for (int I=1; I<Line.Num(); ++I)
        {
            const auto A=Project(Line[I-1]),B=Project(Line[I]);
            Stroke(A,B,{237,215,159},6);
            Stroke(A,B,{137,70,43},3);
        }
    const FVector2D Center(461,203);
    for (int I=0; I<64; ++I)
    {
        const auto Direction=[](int A){return FVector2D(FMath::Sin(A*PI/32),FMath::Cos(A*PI/32));};
        Stroke(Center+Direction(I)*16,Center+Direction(I+1)*16,Sepia,2);
        if (I%8==0)
        {
            const auto Tip=Center+Direction(I)*(I%16==0 ? 24:12);
            Stroke(Center+Direction(I+16)*4,Tip,Sepia,2);
            Stroke(Center-Direction(I+16)*4,Tip,Sepia,2);
            Stroke(Center,Tip,{159,76,45},3);
        }
    }
    auto* Texture=UTexture2D::CreateTransient(W,H,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(Ink.GetData()),Ink.Num()*4));
    Texture->UpdateResource();
    const auto Result=FDeferredCleanupSlateBrush::CreateBrush(Texture);
    Cached=Result;
    return Result;
}
}

void ACyradilController::ToggleWorldMap()
{
    if (bWorldMap) { ClosePanels(); return; }
    if (Town || !Hero || Hero->bCreating || Dying>0 || Busy() || Target.Impact>0) return;
    bWorldMap=true;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    ShowWorldMap(0);
}

void ACyradilController::ShowWorldMap(int32 Selected)
{
    using namespace Guild;
    using namespace WorldChart;
    constexpr int32 Total=UE_ARRAY_COUNT(Sites);
    constexpr int32 PerPage=8;
    constexpr int32 Pages=(Total+PerPage-1)/PerPage;
    const int32 Page=Selected/PerPage;
    FLayout UI;
    UI.Panel(0,0,970,636,TEXT("World map    /    The Vale Moot"));
    UI.Button(910,14,42,38,TEXT("X"),[this]{ClosePanels();});
    UI.Text(25,70,494,46,TEXT("Briarwell    /    Guild cartography"),19,Gold);
    UI.Text(534,70,408,46,TEXT("Location index"),19,Gold);
    UI.Box(24,130,495,445,Brass);
    UI.Art(28,134,487,437,Parchment());
    UI.Text(436,142,50,35,TEXT("N"),16,Gold);
    UI.Text(42,525,175,29,TEXT("THE VALE MOOT"),17,Paper);
    for (int32 I=0; I<Total; ++I)
    {
        const auto P=Project(Sites[I].At());
        UI.Box(P.X-5,P.Y-5,10,10,Edge);
        UI.Box(P.X-3,P.Y-3,6,6,I==Selected ? Gold : Color(0x419070));
        UI.Hit(P.X-7,P.Y-7,14,14,[this,I]{ShowWorldMap(I);},Sites[I].Name);
    }
    const auto Cursor=Project(RoomIndex==INDEX_NONE ? FVector2D(Hero->GetActorLocation()-Square)*.01 : Sites[0].At());
    UI.Box(Cursor.X-7,Cursor.Y-1,14,3,Color(0xc53222));
    UI.Box(Cursor.X-1,Cursor.Y-7,3,14,Color(0xc53222));
    const auto Label=Project(Sites[Selected].At());
    const float Left=FMath::Clamp(float(Label.X)-86,33.f,338.f);
    const float Top=Label.Y<175 ? Label.Y+10 : Label.Y-37;
    UI.Box(Left,Top,172,26,Edge);
    UI.Text(Left+3,Top,166,26,Sites[Selected].Name,15,Gold);
    UI.Text(534,127,408,39,FString::Printf(TEXT("%d locations    /    Red cross marks you"),Total),15,Soft);
    for (int32 I=Page*PerPage; I<FMath::Min(Total,(Page+1)*PerPage); ++I)
    {
        const auto& Site=Sites[I];
        const int32 Y=170+(I%PerPage)*45;
        UI.Button(534,Y,290,40,Site.Name,[this,I]{ShowWorldMap(I);},Selected==I);
        UI.Text(828,Y,114,40,FString::Printf(TEXT("Lv. %s"),Site.Levels),16,Selected==I ? Gold : Paper);
    }
    UI.Button(534,533,122,40,TEXT("Previous"),[this,Page]{ShowWorldMap(((Page+Pages-1)%Pages)*PerPage);});
    UI.Text(657,533,153,39,FString::Printf(TEXT("Sheet %d / %d"),Page+1,Pages),16,Paper);
    UI.Button(812,533,130,40,TEXT("Next"),[this,Page]{ShowWorldMap(((Page+1)%Pages)*PerPage);});
    UI.Text(25,581,920,35,TEXT("Select a marker or location to highlight it.      M or Esc    Close map"),16,Soft);
    ShowPanel(UI.Fit(970,636));
}
