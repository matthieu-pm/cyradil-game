#include "Cyradil.h"
#include "GuildLayout.h"
#include "Voxel.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/RotatingMovementComponent.h"
#include "ProceduralMeshComponent.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

namespace
{
constexpr float Grace = .35f;
constexpr float BiteSeconds = .95f;
constexpr int32 Chances = 3;

const TCHAR* const ToolModels[Loot::ToolCount] = {TEXT("Pick"),TEXT("Axe"),TEXT("Sickle"),TEXT("Rod"),TEXT("Knife")};

FString Small(const char* Value) { return FString(UTF8_TO_TCHAR(Value)).ToLower(); }

FName ClipFor(const Trades::FResource& R)
{
    if (R.Id==Loot::BlueClay || R.Id==Loot::Wax) return TEXT("Kneel");
    switch (R.Trade)
    {
    case Trades::Mining: case Trades::Woodcutting: return TEXT("Hammer");
    case Trades::Fishing: return TEXT("Water");
    default: return TEXT("Harvest");
    }
}
}

/** The ring round the heir while they gather, with the notch a second press should land in. */
class SWorkRing : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SWorkRing) {}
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
        if (!P || !P->Hero || !P->AtWork()) return Layer;
        const auto& G=P->Gathering;
        int32 ScreenX, ScreenY;
        P->GetViewportSize(ScreenX,ScreenY);
        FVector2D At;
        if (!ScreenX || !ScreenY || !P->ProjectWorldLocationToScreen(P->Hero->GetActorLocation()+FVector(0,0,150),At,true)) return Layer;
        const auto Size=Bounds.GetLocalSize();
        const FVector2f Middle(At.X*Size.X/ScreenX,At.Y*Size.Y/ScreenY-34);
        const float Scale=FMath::Clamp(Size.Y/750.f,.8f,1.25f), Radius=27*Scale;
        auto Arc=[&](float From, float To, float Thick, FLinearColor Tint) {
            TArray<FVector2f> Points;
            const int32 Steps=FMath::Max(2,FMath::CeilToInt((To-From)*40));
            for (int32 I=0; I<=Steps; ++I)
            {
                const float A=2*PI*FMath::Lerp(From,To,float(I)/Steps)-PI/2;
                Points.Add(Middle+FVector2f(FMath::Cos(A),FMath::Sin(A))*Radius);
            }
            FSlateDrawElement::MakeLines(Out,++Layer,Bounds.ToPaintGeometry(),MoveTemp(Points),ESlateDrawEffect::None,Tint,true,Thick*Scale);
        };
        const auto Measure=FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
        auto Label=[&](const FString& Value, FVector2f Where, float Pixels, FLinearColor Tint) {
            const auto Style=Font(Pixels*Scale);
            const auto Extent=Measure->Measure(Value,Style);
            Where-=FVector2f(Extent.X,Extent.Y)*.5f;
            for (const auto& Shift : {FVector2f(-1,0),FVector2f(1,0),FVector2f(0,-1),FVector2f(0,2),FVector2f(0,0)})
                FSlateDrawElement::MakeText(Out,++Layer,Bounds.ToPaintGeometry(FVector2f(Extent.X,Extent.Y),FSlateLayoutTransform(Where+Shift)),
                    Value,Style,ESlateDrawEffect::None,Shift.IsZero() ? Tint : Edge);
        };
        using EPhase=ACyradilController::FGathering::EPhase;
        Arc(0,1,11,Edge);
        Arc(0,1,7,Color(0x4a2d3f));
        const float Through=FMath::Clamp(G.Clock/FMath::Max(G.Length,.01f),0.f,1.f);
        const FVector2f Below=Middle+FVector2f(0,Radius+17*Scale);
        switch (G.Phase)
        {
        case EPhase::Work:
        {
            if (Through>.005f) Arc(0,Through,7,Gold);
            const float Half=ACyradilController::NotchHalf;
            const auto Tint=G.Swing>0 ? Green : G.Swing<0 ? Red : Paper;
            if (G.Notch>0) Arc(G.Notch-Half,G.Notch+Half,G.Swing ? 7 : 10,Tint);
            if (G.Swing) Label(G.Swing>0 ? TEXT("Clean!") : TEXT("Glanced off"),Below,14,Tint);
            else if (G.Notch>0 && FMath::Abs(Through-G.Notch)<=Half) Label(TEXT("E"),Middle,20,Gold);
            break;
        }
        case EPhase::Wait:
        {
            const float Turn=FMath::Fmod(G.Clock*.45f,1.f);
            for (int32 I=0; I<3; ++I) Arc(Turn+I/3.f,Turn+I/3.f+.12f,6,Color(0x6fbcff));
            Label(TEXT("Waiting for a bite"),Below,14,Paper);
            break;
        }
        case EPhase::Bite:
            Arc(0,1-Through,8,Gold);
            Label(TEXT("E"),Middle,24,Gold);
            Label(TEXT("A bite!"),Below,17,Gold);
            break;
        case EPhase::Reel:
        {
            const float Half=G.Line.Width/2, Hand=G.Line.Position();
            Arc(G.Line.Sweet-Half,G.Line.Sweet+Half,9,Green);
            Arc(FMath::Max(0.f,Hand-.014f),Hand+.014f,14,Paper);
            Label(FString::Printf(TEXT("Reel in   %d / %d"),G.Line.Done+1,G.Line.Strikes),Below,14,Gold);
            break;
        }
        }
        return Layer;
    }
private:
    TWeakObjectPtr<ACyradilController> Player;
};

TSharedRef<SWidget> ACyradilController::WorkRing() { return SNew(SWorkRing,this); }

bool ACyradilController::RollGlint() { return FMath::RandHelper(1000)<Trades::GlintChance; }

USceneComponent* ACyradilController::AddGlint(USceneComponent* Root, FVector At)
{
    auto* Spark=Voxel::Add(Root,TEXT("Props/Glint"),At+FVector(0,0,105));
    if (auto* Bright=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"))) Spark->SetMaterial(0,Bright);
    Spark->SetCastShadow(false);
    Spark->SetCullDistance(6000);
    auto* Light=NewObject<UPointLightComponent>(Root->GetOwner());
    Light->SetupAttachment(Spark);
    Light->SetLightColor(FLinearColor(1.f,.78f,.35f));
    Light->SetIntensity(1300);
    Light->SetAttenuationRadius(260);
    Light->SetCastShadows(false);
    Light->SetRelativeLocation(FVector(0,0,-30));
    Light->RegisterComponent();
    auto* Spin=NewObject<URotatingMovementComponent>(Root->GetOwner());
    Spin->SetUpdatedComponent(Spark);
    Spin->RotationRate=FRotator(0,95,0);
    Spin->RegisterComponent();
    return Spark;
}

FString ACyradilController::GatherPrompt(const FString& Name, bool Glint) const
{
    const int32 Id=Trades::FindResource(TCHAR_TO_UTF8(*Name));
    if (Id<0) return {};
    const auto& R=Trades::Resources[Id];
    const FString What=Small(Trades::NameOf(R.Id));
    if (Look->Skill(R.Trade)<R.Level)
        return FString::Printf(TEXT("%s   ·   Needs %s %d"),*FString(UTF8_TO_TCHAR(Trades::NameOf(R.Id))),UTF8_TO_TCHAR(Trades::Names[R.Trade]),R.Level);
    constexpr const TCHAR* Verbs[]={TEXT("Mine"),TEXT("Chop"),TEXT("Pick"),TEXT("Fish here"),TEXT(""),TEXT("Gather")};
    const FString Rich=Glint ? TEXT("   ·   Rich") : TEXT("");
    if (R.Trade==Trades::Fishing) return TEXT("E   Fish here")+Rich;
    return FString(TEXT("E   "))+(R.Id==Loot::BlueClay ? TEXT("Dig") : Verbs[R.Trade])+TEXT(" ")+What+Rich;
}

bool ACyradilController::GatherResource(const FString& Name, int32 Level, FVector At, bool Glint, TFunction<void()> Done)
{
    const int32 Id=Trades::FindResource(TCHAR_TO_UTF8(*Name));
    if (!ensureMsgf(Id>=0,TEXT("No such resource as %s"),*Name) || !Hero || Hero->bCreating || Busy() || Dying>0 || AtWork() || Target.Recovery>0)
        return false;
    const auto& R=Trades::Resources[Id];
    if (Look->Skill(R.Trade)<R.Level)
    {
        Notice=FString::Printf(TEXT("%s asks for %s level %d    ·    Yours is %d"),*FString(UTF8_TO_TCHAR(Trades::NameOf(R.Id))),
            UTF8_TO_TCHAR(Trades::Names[R.Trade]),R.Level,Look->Skill(R.Trade));
        NoticeTime=3;
        return false;
    }
    const int32 Tool=Trades::ToolFor(R.Trade), Grade=Look->ToolGrade(Tool);
    const float Seconds=Trades::GatherSeconds(R.Trade,Look->Skill(R.Trade)-R.Level,Grade);
    Gathering={};
    Gathering.Resource=Id;
    Gathering.Level=Level;
    Gathering.At=At;
    Gathering.bGlint=Glint;
    Gathering.Done=MoveTemp(Done);
    const bool Fish=R.Trade==Trades::Fishing;
    Gathering.Phase=Fish ? FGathering::Wait : FGathering::Work;
    Gathering.Length=Fish ? Seconds*FMath::FRandRange(.55f,1.2f) : Seconds;
    Gathering.Notch=Fish ? 0.f : FMath::FRandRange(.5f,.85f);
    Hero->GetCharacterMovement()->StopMovementImmediately();
    const FVector Way=(At-Hero->GetActorLocation()).GetSafeNormal2D();
    if (!Way.IsNearlyZero()) Hero->SetActorRotation(Way.Rotation());
    Hero->Work=ClipFor(R);
    // Clay, berries and the like come away by hand.
    const bool Handy=R.Id==Loot::BlueClay || (R.Trade==Trades::Farming && R.Id<Loot::OreCopper);
    if (!Handy) Hero->Hold(FString::Printf(TEXT("Props/%s%d"),ToolModels[Tool],FMath::Max(0,Grade)),Fish);
    return true;
}

void ACyradilController::StopGathering()
{
    if (!AtWork()) return;
    Gathering={};
    if (!Hero) return;
    Hero->Work=NAME_None;
    Hero->Hold({});
}

void ACyradilController::Learn(int32 Trade, int32 Xp)
{
    auto& Skill=Look->Craft.State.Hero[Trade];
    if (!Skill.Gain(Xp)) return;
    Notice+=FString::Printf(TEXT("%s%s level %d"),NoticeTime>0 && !Notice.IsEmpty() ? TEXT("    ·    ") : TEXT(""),UTF8_TO_TCHAR(Trades::Names[Trade]),Skill.Level);
    NoticeTime=4;
}

void ACyradilController::FinishGathering(bool Clean)
{
    if (!AtWork()) return;
    const auto& R=Trades::Resources[Gathering.Resource];
    Loot::FRandom Random(FMath::Rand32());
    const auto Haul=Trades::Gather(R,Look->Skill(R.Trade),Look->ToolGrade(Trades::ToolFor(R.Trade)),
        Look->Effective().Value[Training::Luck],Gathering.Level,Gathering.bGlint,Clean,Random);
    const bool Stores=Trades::IsGood(R.Id);
    if (Stores) Look->Village.State.Gather(R.Id-Trades::Goods,Haul.Count);
    else Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,R.Id,Haul.Count)));
    Notice=FString::Printf(TEXT("+%d %s"),Haul.Count,*Small(Trades::NameOf(R.Id)));
    if (Stores) Notice+=TEXT(" for the village stores");
    if (Haul.Rare>=0)
    {
        Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Haul.Rare,1)));
        Notice+=FString::Printf(TEXT("    ·    +1 %s"),*Small(Loot::MaterialNames[Haul.Rare]));
    }
    Notice+=FString::Printf(TEXT("    ·    +%d %s"),Haul.Xp,UTF8_TO_TCHAR(Trades::Names[R.Trade]));
    NoticeTime=2.5f;
    Learn(R.Trade,Haul.Xp);
    if (Look->Burdened()) Notice+=TEXT("    ·    Over-encumbered");
    const auto Done=MoveTemp(Gathering.Done);
    StopGathering();
    if (Done) Done();
    Save();
}

bool ACyradilController::StrikeWork()
{
    if (bTiming)
    {
        if (!Timing.Finished() && SinceStrike>.12f)
        {
            Timing.Strike();
            SinceStrike=0;
        }
        return true;
    }
    if (!AtWork()) return false;
    auto& G=Gathering;
    switch (G.Phase)
    {
    case FGathering::Work:
        // The press that began the work shouldn't count as a swing.
        if (!G.Swing && G.Clock>Grace) G.Swing=FMath::Abs(G.Clock/G.Length-G.Notch)<=NotchHalf ? 1 : -1;
        break;
    case FGathering::Bite:
        G.Phase=FGathering::Reel;
        G.Clock=0;
        G.Line={};
        G.Line.Random=Loot::FRandom(FMath::Rand32());
        G.Line.Strikes=2;
        G.Line.Period=1.5f;
        G.Line.Width=.24f;
        G.Line.Place();
        Hero->Work=TEXT("Draw");
        break;
    case FGathering::Reel:
        G.Line.Strike();
        break;
    default: break;
    }
    return true;
}

void ACyradilController::TickGathering(float Delta)
{
    if (!AtWork()) return;
    auto& G=Gathering;
    G.Clock+=Delta;
    const bool Walking=!Hero->GetPendingMovementInputVector().IsNearlyZero();
    if (Walking && G.Phase!=FGathering::Reel && (G.Phase!=FGathering::Work || G.Clock>Grace)) return StopGathering();
    if (Busy() || Dying>0 || Target.Recovery>0 || FVector::Dist2D(Hero->GetActorLocation(),G.At)>420) return StopGathering();
    // Turning back on the spot still counts as standing at it.
    Hero->ConsumeMovementInputVector();
    auto Again=[&](const TCHAR* Why) {
        if (++G.Escapes>=Chances)
        {
            Notice=TEXT("The fish have gone quiet. Try again.");
            NoticeTime=2.5f;
            return StopGathering();
        }
        Notice=Why;
        NoticeTime=1.5f;
        G.Phase=FGathering::Wait;
        G.Clock=0;
        G.Length=FMath::FRandRange(1.3f,2.8f);
        Hero->Work=TEXT("Water");
    };
    switch (G.Phase)
    {
    case FGathering::Work:
        if (G.Clock>=G.Length) FinishGathering(G.Swing>0);
        break;
    case FGathering::Wait:
        if (G.Clock<G.Length) break;
        G.Phase=FGathering::Bite;
        G.Clock=0;
        G.Length=BiteSeconds;
        break;
    case FGathering::Bite:
        if (G.Clock>=G.Length) Again(TEXT("It took the bait and went"));
        break;
    case FGathering::Reel:
        G.Line.Tick(Delta);
        if (!G.Line.Finished()) break;
        if (G.Line.Score()<.22f) Again(TEXT("It slipped the hook"));
        else FinishGathering(G.Line.Score()>=.7f);
        break;
    }
}

void ACyradilController::Skin(Loot::ESource Source, int32 Level, FLootBag& Bag)
{
    const int32 Left=Loot::Remains(Source);
    if (!Trades::Hide(Left)) return;
    Loot::FRandom Random(FMath::Rand32());
    const auto Cut=Trades::Skin(Level,Loot::Elite(Source),Look->Skill(Trades::Hunting),Look->ToolGrade(Loot::Knife),
        Look->Effective().Value[Training::Luck],Random);
    auto Put=[&Bag](int32 Material, int32 Count) {
        if (!Count) return;
        const auto Item=FHeirItem::From(Loot::FItem::Stack(Loot::Material,Material,Count));
        auto* Stack=Bag.Items.FindByPredicate([&Item](const FHeirItem& Other) { return Other.Rule().Stacks(Item.Rule()); });
        if (Stack) Stack->Count+=Count;
        else Bag.Items.Add(Item);
    };
    Put(Left,Cut.More);
    Put(Loot::GreatSinew,Cut.Sinew);
    Learn(Trades::Hunting,Cut.Xp);
}

void ACyradilController::TickTrades(float Delta)
{
    SinceStrike+=Delta;
    if (Hero->bCreating) return;
    Look->Craft.State.Pass(Delta);
    TickGathering(Delta);
    if (bTiming)
    {
        if (!Timing.Finished()) Timing.Tick(Delta);
        else if ((Settle-=Delta)<=0)
        {
            bTiming=false;
            FinishCraft(Timing.Score());
            Hero->Work=NAME_None;
            Hero->Hold({});
            ShowBench();
        }
    }
    if (Town || !VillageRoot) return;
    Glints.SetNum(Nodes.Num());
    for (int32 I=0; I<Nodes.Num(); ++I)
    {
        auto& G=Glints[I];
        const bool Full=Nodes[I].Empty<=0;
        if (Full==G.bRolled) continue;
        G.bRolled=Full;
        G.bRich=Full && RollGlint();
        if (G.bRich && !G.Spark) G.Spark=AddGlint(VillageRoot,Nodes[I].At-Square);
        if (G.Spark) G.Spark->SetVisibility(G.bRich,true);
    }
}
