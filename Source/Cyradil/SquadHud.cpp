#include "Cyradil.h"
#include "GuildLayout.h"
#include "Monster.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

/** The four squads across the top of the screen, and health over the heads of whoever fights beside the hero. */
class SSquadBar : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SSquadBar) {}
    SLATE_END_ARGS()
    void Construct(const FArguments&, ACyradilController* Owner)
    {
        Player = Owner;
        SetVisibility(EVisibility::HitTestInvisible);
        ForceVolatile(true);
    }
    FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
    int32 OnPaint(const FPaintArgs&, const FGeometry& Bounds, const FSlateRect&, FSlateWindowElementList& Out,
        int32 Layer, const FWidgetStyle&, bool) const override
    {
        using namespace Guild;
        const auto* P = Player.Get();
        if (!P || !P->Hero || !P->Look || P->Hero->bCreating || P->Town || P->Speaker!=INDEX_NONE || P->Busy()) return Layer;
        const float Scale = FMath::Clamp(Bounds.GetLocalSize().Y/750.f,.8f,1.25f);
        const auto Geo = Bounds.MakeChild(Bounds.GetLocalSize()/Scale,FSlateLayoutTransform(Scale));
        const float W = Geo.GetLocalSize().X, H = Geo.GetLocalSize().Y;
        const auto Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
        const auto* White = FCoreStyle::Get().GetBrush("WhiteBrush");
        auto Box = [&](float X, float Y, float Width, float Height, FLinearColor Tint) {
            if (Width>0 && Height>0) FSlateDrawElement::MakeBox(Out,Layer,
                Geo.ToPaintGeometry(FVector2f(Width,Height),FSlateLayoutTransform(FVector2f(FMath::RoundToFloat(X),FMath::RoundToFloat(Y)))),White,ESlateDrawEffect::None,Tint);
        };
        auto Label = [&](const FString& Text, float X, float Y, float Pixels, FLinearColor Tint, float Limit = 0) {
            auto Style = Font(Pixels);
            auto Extent = Measure->Measure(Text,Style);
            if (Limit>0 && Extent.X>Limit)
            {
                Style = Font(Pixels*Limit/Extent.X);
                Extent = Measure->Measure(Text,Style);
            }
            for (const auto& Shift : {FVector2f(0,2),FVector2f(1,0),FVector2f(-1,0),FVector2f(0,0)})
                FSlateDrawElement::MakeText(Out,Layer,Geo.ToPaintGeometry(FVector2f(Extent),
                    FSlateLayoutTransform(FVector2f(FMath::RoundToFloat(X-Extent.X*.5f)+Shift.X,FMath::RoundToFloat(Y-Extent.Y*.5f)+Shift.Y))),
                    Text,Style,ESlateDrawEffect::None,Shift.IsZero() ? Tint : Edge);
        };
        int32 ScreenX, ScreenY;
        P->GetViewportSize(ScreenX,ScreenY);
        auto Project = [&](const FVector& World, FVector2D& At) {
            if (!ScreenX || !ScreenY || !P->ProjectWorldLocationToScreen(World,At,true)) return false;
            At.X *= W/ScreenX;
            At.Y *= H/ScreenY;
            return At.X>0 && At.Y>0 && At.X<W && At.Y<H;
        };
        const bool Raiding = P->Raiding();
        ++Layer;
        for (int32 I=0; I<P->WalkerIds.Num(); ++I)
        {
            const auto* F = P->Fighter(P->WalkerIds[I]);
            FVector2D At;
            if (!F || (F->Up() && F->Health>=F->Most && !Raiding) || !Project(P->Walkers[I]->GetActorLocation()+FVector(0,0,F->Up() ? 122 : 30),At)) continue;
            if (FMath::Abs(At.X-W/2)<355 && ((Raiding && At.Y<124) || At.Y>H-84)) continue;
            const auto Tint = F->Up() ? (Raiding ? Color(Squad::Colors[F->Squad]) : Green) : Red;
            const float Wide = 44;
            Box(At.X-Wide/2-1,At.Y-1,Wide+2,7,Edge);
            Box(At.X-Wide/2,At.Y,Wide*(F->Up() ? F->Health/F->Most : F->Down/Members::DownSeconds),5,Tint);
        }
        ++Layer;
        for (int32 I=0; I<P->WalkerIds.Num(); ++I)
            if (const auto* F = P->Fighter(P->WalkerIds[I]); F && F->Down>0)
            {
                FVector2D At;
                if (Project(P->Walkers[I]->GetActorLocation()+FVector(0,0,30),At))
                    Label(FString::Printf(TEXT("Down    %d s"),FMath::CeilToInt(F->Down)),At.X,At.Y-11,13,Red);
            }
        if (P->Yard && P->RoomIndex==INDEX_NONE)
            for (int32 I=0; I<P->Headstones.Num(); ++I)
            {
                FVector2D At;
                const FVector Stone = P->Headstones[I]->GetComponentLocation();
                const int32 Id = P->ShownGraves-P->Headstones.Num()+I;
                if (FVector::Dist2D(Stone,P->Hero->GetActorLocation())<420 && P->Crew().Graves.size()>size_t(Id) && Project(Stone+FVector(0,0,150),At))
                    Label(UTF8_TO_TCHAR(P->Crew().Graves[Id].Name.c_str()),At.X,At.Y,12,Soft,112);
            }
        if (!Raiding) return Layer;

        // The field: where it is while marching, what is left of it while fighting.
        const auto& Raid = P->Raid;
        constexpr float Card = 158, Gap = 6, Tall = 76;
        const float Left = FMath::Max(268.f,W*.5f-(Card*4+Gap*3)*.5f), Top = 18;
        const int32 Metres = FMath::RoundToInt(FVector::Dist2D(P->Battlefield,P->Hero->GetActorLocation())*.01);
        int32 Foes = P->Arrivals.Num();
        for (const auto& Beast : P->Host) Foes += Beast && Beast->Combat.Health;
        FString Line = UTF8_TO_TCHAR(Raid.Plan.Where.c_str());
        Line += FString(TEXT("    ·    "))+Members::StageNames[Raid.Stage];
        if (Raid.Stage==Members::Fight) Line += FString::Printf(TEXT("    ·    %d %s left"),Foes,Foes==1 ? TEXT("foe") : TEXT("foes"));
        else if (Raid.Running()) Line += FString::Printf(TEXT("    ·    %d m"),Metres);
        ++Layer;
        for (int32 S=0; S<Members::Squads; ++S)
        {
            const float X = Left+S*(Card+Gap);
            const auto Tint = Color(Squad::Colors[S]);
            const bool Picked = P->Commanded==S || P->Commanded==INDEX_NONE;
            int32 Count = 0, Standing = 0;
            for (const auto& F : Raid.Band) if (F.Squad==S) { ++Count; Standing += F.Up(); }
            Box(X,Top,Card,Tall,Edge);
            Box(X+2,Top+2,Card-4,Tall-4,Picked && Count ? Gold : Brass);
            Box(X+4,Top+4,Card-8,Tall-8,Count ? Face : Color(0x17162a));
            Box(X+4,Top+4,Card-8,20,FMath::Lerp(Face,Tint,Count ? .32f : .08f));
        }
        ++Layer;
        for (int32 S=0; S<Members::Squads; ++S)
        {
            const float X = Left+S*(Card+Gap);
            const auto Tint = Color(Squad::Colors[S]);
            TArray<const Members::FFighter*,TInlineAllocator<16>> Band;
            for (const auto& F : Raid.Band) if (F.Squad==S) Band.Add(&F);
            int32 Standing = 0;
            for (const auto* F : Band) Standing += F->Up();
            Label(UTF8_TO_TCHAR(Members::SquadNames[S]),X+46,Top+14,14,Band.Num() ? Tint : Soft,70);
            Label(Band.Num() ? FString::Printf(TEXT("%d / %d"),Standing,Band.Num()) : FString(TEXT("Empty")),X+Card-34,Top+14,12,Band.Num() ? Paper : Soft,54);
            if (!Band.Num()) continue;
            Label(Squad::OrderNames[P->Ranks[S].Order],X+Card/2,Top+61,13,Gold);
            const float Step = FMath::Min(17.f,(Card-20)/Band.Num()), Wide = Step-4;
            const float Start = X+Card/2-Step*Band.Num()/2+2;
            for (int32 I=0; I<Band.Num(); ++I)
            {
                const auto& F = *Band[I];
                const float At = Start+I*Step;
                Box(At,Top+28,Wide,24,Edge);
                if (F.Dead) Box(At+1,Top+29,Wide-2,22,Color(0x3a3548));
                else if (F.Down>0) Box(At+1,Top+29,Wide-2,22,FMath::Fmod(F.Down,.8f)>.4f ? Red : Color(0x7a2f3a));
                else
                {
                    const float Fill = 22*F.Health/F.Most;
                    Box(At+1,Top+51-Fill,Wide-2,Fill,F.Health<F.Most*.35f ? Red : F.Health<F.Most*.65f ? Gold : Green);
                }
            }
        }
        Label(Line,W*.5f>Left+320 ? W*.5f : Left+325,Top+Tall+14,15,Gold,620);
        if (Raid.Running() && Metres>12)
        {
            FVector2D At;
            const FVector Toward = P->Battlefield-P->Hero->GetActorLocation();
            if (!Project(P->Battlefield+FVector(0,0,190),At) || At.Y<135 || At.Y>H-110 || At.X<30 || At.X>W-30)
            {
                // The camera always looks north, so east is right and north is up.
                const FVector2D Way = FVector2D(Toward.Y,-Toward.X).GetSafeNormal();
                const float Across = (W/2-60)/FMath::Max(FMath::Abs(Way.X),.001), Down = (H/2-(Way.Y<0 ? 150 : 130))/FMath::Max(FMath::Abs(Way.Y),.001);
                At = FVector2D(W/2,H/2)+Way*FMath::Min(Across,Down);
            }
            ++Layer;
            Box(At.X-17,At.Y-15,34,30,Edge);
            Box(At.X-15,At.Y-13,30,26,Gold);
            Box(At.X-12,At.Y-10,24,20,Color(0x8a2f36));
            ++Layer;
            Label(TEXT("!"),At.X,At.Y-1,18,Paper);
            Label(FString::Printf(TEXT("%d m"),Metres),At.X,At.Y+24,12,Gold);
        }
        return Layer;
    }
private:
    TWeakObjectPtr<ACyradilController> Player;
};

TSharedRef<SWidget> ACyradilController::SquadBar()
{
    return SNew(SSquadBar,this);
}
