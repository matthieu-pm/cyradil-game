#include "GoblinShowcase.h"
#include "Voxel.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "ProceduralMeshComponent.h"

namespace
{
const TCHAR* const Goblins[] = {TEXT("Knuckle"), TEXT("Shard"), TEXT("Bog"), TEXT("Kettle"), TEXT("Thorn")};
const TCHAR* const Skeletons[] = {TEXT("Rattle"), TEXT("Skitter"), TEXT("Bastion"), TEXT("Veil"), TEXT("Regent")};
static_assert(UE_ARRAY_COUNT(Goblins) == UE_ARRAY_COUNT(Skeletons));
const TCHAR* const Motions[] = {TEXT("Idle"), TEXT("Walk"), TEXT("Attack"), TEXT("Hit"), TEXT("Death")};
constexpr float Spacing = 185.f;
}

void AGoblinShowcase::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    AActor* Room = GetWorld()->SpawnActor<AActor>();
    auto* Stage = NewObject<USceneComponent>(Room);
    Room->SetRootComponent(Stage);
    Stage->RegisterComponent();
    Voxel::Add(Stage, TEXT("Goblins/Studio"));
    auto Sun = [Room, Stage](FRotator Angle, float Intensity, FLinearColor Color, bool bShadow) {
        auto* Light = NewObject<UDirectionalLightComponent>(Room);
        Light->SetupAttachment(Stage);
        Light->SetRelativeRotation(Angle);
        Light->SetIntensity(Intensity);
        Light->SetLightColor(Color);
        Light->SetCastShadows(bShadow);
        Light->SetForwardShadingPriority(bShadow ? 1 : 0);
        Light->RegisterComponent();
    };
    Sun(FRotator(-48,32,0), 3.4, FLinearColor(1,.89,.76), true);
    Sun(FRotator(-18,-45,0), 1.2, FLinearColor(.72,.87,1), false);
    Sun(FRotator(-42,160,0), 2, FLinearColor(1,.94,.8), false);
    bSkeletons = FParse::Param(FCommandLine::Get(), TEXT("SkeletonShowcase"));
    const auto& Names = bSkeletons ? Skeletons : Goblins;
    const TCHAR* Group = bSkeletons ? TEXT("Skeletons") : TEXT("Goblins");
    for (const TCHAR* Name : Names)
    {
        auto& Model = Models.AddDefaulted_GetRef();
        if (!Model.Load(Name, Stage, Group) || (!Lengths.IsEmpty() && Lengths != Model.Lengths))
        {
            UE_LOG(LogTemp, Error, TEXT("Cannot load %s/%s"), Group, Name);
            return;
        }
        Lengths = Model.Lengths;
        Model.Pivot->SetRelativeRotation(FRotator(0,bSkeletons ? -12 : 14,0));
    }
    StudioCamera = GetWorld()->SpawnActor<ACameraActor>();
    auto* Lens = StudioCamera->GetCameraComponent();
    Lens->SetProjectionMode(ECameraProjectionMode::Orthographic);
    Lens->SetConstraintAspectRatio(false);
    Lens->bOverrideAspectRatioAxisConstraint = true;
    Lens->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
    Lens->SetAutoCalculateOrthoPlanes(false);
    Lens->SetOrthoNearClipPlane(1);
    Lens->SetOrthoFarClipPlane(6000);
    FrameLineup();
    SetViewTarget(StudioCamera);
    SetInputMode(FInputModeGameOnly());
}

float AGoblinShowcase::LineupWidth() const
{
    return bSkeletons ? 1050.f : 5*Spacing;
}

void AGoblinShowcase::FrameLineup()
{
    for (int32 I = 0; I < Models.Num(); ++I)
    {
        auto* Pivot = Models[I].Pivot;
        Pivot->SetVisibility(!Focus || Focus == I+1, true);
        Pivot->SetRelativeLocation(FVector(0, Focus ? 0 : (I-2)*Spacing, 0));
    }
    const FRotator Angle(-14,0,0);
    StudioCamera->SetActorLocationAndRotation(FVector(0,0,bSkeletons ? 107 : 74)-Angle.Vector()*1850, Angle);
    const float Width = Focus ? (bSkeletons ? 610.f : 550.f) : LineupWidth();
    StudioCamera->GetCameraComponent()->SetOrthoWidth(Width);
}

void AGoblinShowcase::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!StudioCamera) return;
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(), TEXT("CyradilSmoke"))) Smoke();
#endif
    const FKey Keys[] = {EKeys::Zero,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five};
    for (int32 I = 0; I < UE_ARRAY_COUNT(Keys); ++I)
        if (WasInputKeyJustPressed(Keys[I]))
        {
            Focus = I;
            FrameLineup();
        }
    if (WasInputKeyJustPressed(EKeys::SpaceBar)) bFrozen = !bFrozen;
    if (WasInputKeyJustPressed(EKeys::R)) bRepeat = !bRepeat;
    const int32 Step = int32(WasInputKeyJustPressed(EKeys::Right))-int32(WasInputKeyJustPressed(EKeys::Left));
    if (Step)
    {
        Clip = (Clip+Step+Lengths.Num())%Lengths.Num();
        Time = 0;
    }
    if (!bFrozen) Time += Delta*30;
    while (Time >= Lengths[Clip])
    {
        Time -= Lengths[Clip];
        if (!bRepeat) Clip = (Clip+1)%Lengths.Num();
    }
    for (const auto& Model : Models) Model.Pose(EGoblinMotion(Clip), Time);
}

#if !UE_BUILD_SHIPPING
void AGoblinShowcase::Smoke()
{
    auto Key = [this](const FKey& Button) {
        for (auto Event : {IE_Pressed, IE_Released})
            InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,
                FInputDeviceId::CreateFromInternalId(0), Button, Event, FPlatformTime::Cycles64()));
    };
    const TCHAR* Prefix = bSkeletons ? TEXT("Skeleton") : TEXT("Goblin");
    if (SmokeStep < 5 && Clip == SmokeStep && Time >= Lengths[Clip]*.47f)
    {
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s%s.png"), Prefix, Motions[Clip]), true, false);
        ++SmokeStep;
    }
    else if (SmokeStep == 5 && Clip == 0)
    {
        Key(EKeys::Three);
        Key(EKeys::Right);
        Key(EKeys::R);
        ++SmokeStep;
    }
    else if (SmokeStep == 6 && Time > 12)
    {
        check(Focus == 3 && Clip == 1 && bRepeat);
        Key(EKeys::SpaceBar);
        ++SmokeStep;
    }
    else if (SmokeStep == 7 && bFrozen)
    {
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%sFocus.png"), Prefix), true, false);
        Key(EKeys::Zero);
        Key(EKeys::Left);
        ++SmokeStep;
    }
    else if (SmokeStep == 8 && Focus == 0 && Clip == 0)
    {
        UE_LOG(LogTemp, Display, TEXT("CYRADIL %s PASS"), bSkeletons ? TEXT("SKELETONS") : TEXT("GOBLINS"));
        FPlatformMisc::RequestExit(false);
    }
}
#endif

void AGoblinHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Review = Cast<AGoblinShowcase>(PlayerOwner);
    if (!Review || !Canvas) return;
    const float W = Canvas->SizeX, H = Canvas->SizeY;
    auto Label = [this,W,H](const FString& Text, float X, float Y, float Size) {
        const float Scale = Size*W/1440.f;
        float Width, Height;
        GetTextSize(Text, Width, Height, nullptr, Scale);
        DrawText(Text, FLinearColor(.035,.025,.02), W*X-Width/2, H*Y-Height/2, nullptr, Scale);
    };
    FString Title = Motions[Review->Clip];
    if (Review->bRepeat) Title += TEXT("  /  Repeat");
    if (Review->bFrozen) Title += TEXT("  /  Paused");
    Label(Title, .5, .08, 2);
    const auto& Names = Review->bSkeletons ? Skeletons : Goblins;
    for (int32 I = 0; I < UE_ARRAY_COUNT(Names); ++I)
        if (!Review->Focus || Review->Focus == I+1)
            Label(FString::Printf(TEXT("%d   %s"), I+1, Names[I]), Review->Focus ? .5 : .5+(I-2)*Spacing/Review->LineupWidth(), Review->Focus ? .84 : .74, 1.45);
    Label(TEXT("1-5   Focus       0   Lineup       Left / Right   Motion       R   Repeat       Space   Pause"), .5, .92, 1.2);
}
