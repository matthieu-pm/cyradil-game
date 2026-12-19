#include "GoblinShowcase.h"
#include "Voxel.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/Canvas.h"
#include "Components/SkeletalMeshComponent.h"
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
    bRigged = FParse::Param(FCommandLine::Get(), TEXT("ModelShowcase"));
    if (bRigged)
    {
        if (!FShowcasePage::LoadAll(Stage, Pages))
        {
            UE_LOG(LogTemp, Error, TEXT("Cannot load showcase page %d"), Pages.Num());
            return;
        }
    }
    else
    {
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

int32 AGoblinShowcase::Count() const
{
    return bRigged ? Pages[Page].Rigs.Num() : Models.Num();
}

const FShowcaseRig* AGoblinShowcase::ActiveRig() const
{
    return bRigged && (Page || Focus) ? &Pages[Page].Rigs[Focus ? Focus-1 : 0] : nullptr;
}

FString AGoblinShowcase::ClipName() const
{
    if (const auto* Rig = ActiveRig()) return Rig->Clips[Clip];
    return Motions[Clip];
}

float AGoblinShowcase::ModelSpacing() const
{
    return Page ? 132.f : bRigged ? 210.f : 185.f;
}

float AGoblinShowcase::LineupWidth() const
{
    return bSkeletons ? 1050.f : Count()*ModelSpacing();
}

void AGoblinShowcase::Select(int32 NewPage, int32 NewFocus)
{
    const float Phase = Time/Lengths[Clip];
    const auto* Previous = ActiveRig();
    if (Page != NewPage)
    {
        for (const auto& Rig : Pages[Page].Rigs) Rig.Mesh->SetVisibility(false, true);
        Page = NewPage;
    }
    Focus = NewFocus <= Count() ? NewFocus : 0;
    const auto* Next = ActiveRig();
    const int32 Shared = Previous ? Previous->Lineup.IndexOfByKey(Clip) : Clip;
    if (Shared != INDEX_NONE) Clip = Next ? Next->Lineup[Shared] : Shared;
    else if (!Next || Next->Clips != Previous->Clips) Clip = 0;
    FrameLineup();
    Time = Phase*Lengths[Clip];
}

void AGoblinShowcase::FrameLineup()
{
    if (bRigged)
    {
        const auto& Rigs = Pages[Page].Rigs;
        if (const auto* Rig = ActiveRig()) Lengths = Rig->Lengths;
        else
        {
            Lengths.Reset();
            for (int32 Index : Rigs.Last().Lineup) Lengths.Add(Rigs.Last().Lengths[Index]);
        }
        for (int32 I = 0; I < Rigs.Num(); ++I)
        {
            auto* Mesh = Rigs[I].Mesh;
            Mesh->SetVisibility(!Focus || Focus == I+1, true);
            Mesh->SetRelativeLocation(FVector(0, Focus ? 0 : (I-(Count()-1)*.5)*ModelSpacing(), 0));
            Mesh->SetRelativeRotation(FRotator(0, Page >= 3 ? 77 : Page ? 87 : I == 2 ? 102 : 80, 0));
        }
    }
    for (int32 I = 0; I < Models.Num(); ++I)
    {
        auto* Pivot = Models[I].Pivot;
        Pivot->SetVisibility(!Focus || Focus == I+1, true);
        Pivot->SetRelativeLocation(FVector(0, Focus ? 0 : (I-2)*ModelSpacing(), 0));
    }
    const FRotator Angle(Page || (bRigged && Focus && Focus <= 2) ? -5 : -14,0,0);
    StudioCamera->SetActorLocationAndRotation(FVector(0,0,bRigged ? 96 : bSkeletons ? 107 : 74)-Angle.Vector()*1850, Angle);
    const float Width = Focus ? (bRigged && !Page && Focus == 4 ? 680.f : bSkeletons ? 610.f : 550.f) : LineupWidth();
    StudioCamera->GetCameraComponent()->SetOrthoWidth(Width);
}

void AGoblinShowcase::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!StudioCamera) return;
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(), TEXT("CyradilSmoke"))) Smoke();
#endif
    if (bRigged)
    {
        const int32 Turn = int32(WasInputKeyJustPressed(EKeys::Down))-int32(WasInputKeyJustPressed(EKeys::Up));
        if (Turn) Select((Page+Turn+Pages.Num())%Pages.Num(), Focus);
    }
    const FKey Keys[] = {EKeys::Zero,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five};
    for (int32 I = 0; I <= Count(); ++I)
        if (WasInputKeyJustPressed(Keys[I])) Select(Page, I);
    if (bRigged && Focus)
    {
        const float Spin = float(IsInputKeyDown(EKeys::D))-float(IsInputKeyDown(EKeys::A));
        ActiveRig()->Mesh->AddLocalRotation(FRotator(0, Spin*Delta*90, 0));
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
    if (bRigged)
    {
        const auto& Rigs = Pages[Page].Rigs;
        for (int32 I = 0; I < Rigs.Num(); ++I)
            if (!Focus || Focus == I+1)
                Rigs[I].Pose(ActiveRig() ? Clip : Rigs[I].Lineup[Clip], Time/Lengths[Clip]);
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
    const TCHAR* Prefix = bRigged ? TEXT("Model") : bSkeletons ? TEXT("Skeleton") : TEXT("Goblin");
    const float Capture = bRigged && Clip == 2 ? .56f : .47f;
    if (SmokeStep < 5 && Clip == SmokeStep && Time >= Lengths[Clip]*Capture)
    {
        if (bRigged && Clip == 0)
        {
            for (const auto& Rig : Pages[Page].Rigs)
            {
                const FName Head = Rig.Mesh->GetBoneIndex(TEXT("Head")) == INDEX_NONE ? TEXT("Head1") : TEXT("Head");
                const FVector Position = Rig.Mesh->GetBoneLocation(Head, EBoneSpaces::ComponentSpace);
                checkf(Position.Z > 95 && Position.Z < 185, TEXT("Incorrect head height %s"), *Position.ToString());
            }
        }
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
    else if (bRigged && SmokeStep == 8 && Focus == 0 && Clip == 0)
    {
        Key(EKeys::One);
        Key(EKeys::Left);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 9 && Focus == 1)
    {
        check(ClipName() == TEXT("Spell4"));
        Key(EKeys::Two);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 10 && Focus == 2)
    {
        check(ClipName() == TEXT("Spell4"));
        Key(EKeys::Four);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 11 && Focus == 4)
    {
        check(ClipName() == TEXT("Idle"));
        FScreenshotRequest::RequestScreenshot(TEXT("ModelHydra.png"), true, false);
        Key(EKeys::Zero);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 12 && !Focus)
    {
        Key(EKeys::Down);
        Key(EKeys::SpaceBar);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep >= 13 && SmokeStep <= 16 && Time >= 35)
    {
        check(Page == SmokeStep-12 && Count() == 5 && !Focus && Lengths.Num() == 33);
        for (const auto& Rig : Pages[Page].Rigs)
            check(Rig.Mesh->IsVisible() && Rig.Clips == ActiveRig()->Clips);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Travelers%d.png"), Page), true, false);
        Time = 0;
        if (Page == 4) Key(EKeys::Five);
        else Key(EKeys::Down);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 17 && Focus == 5 && Time >= 15)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("TravelerFocus.png"), true, false);
        Key(EKeys::Up);
        Key(EKeys::Right);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 18 && Page == 3 && Time >= 12)
    {
        check(Focus == 5 && ClipName() == TEXT("Walk"));
        Key(EKeys::Down);
        ++SmokeStep;
    }
    else if (bRigged && SmokeStep == 19 && Page == 4)
    {
        check(Focus == 5 && ClipName() == TEXT("Walk"));
        Key(EKeys::Down);
        Key(EKeys::Left);
        ++SmokeStep;
    }
    else if (SmokeStep == (bRigged ? 20 : 8) && !Page && !Focus && Clip == 0)
    {
        UE_LOG(LogTemp, Display, TEXT("CYRADIL %s PASS"), bRigged ? TEXT("MODELS") : bSkeletons ? TEXT("SKELETONS") : TEXT("GOBLINS"));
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
    if (!Review->StudioCamera) return;
    FString Title = Review->ClipName();
    if (Review->bRigged) Title = Review->Pages[Review->Page].Title + TEXT("    /    ") + Title;
    if (Review->bRepeat) Title += TEXT("  /  Repeat");
    if (Review->bFrozen) Title += TEXT("  /  Paused");
    Label(Title, .5, .08, 2);
    const auto& Names = Review->bSkeletons ? Skeletons : Goblins;
    for (int32 I = 0; I < Review->Count(); ++I)
        if (!Review->Focus || Review->Focus == I+1)
        {
            const TCHAR* Name = Review->bRigged ? *Review->Pages[Review->Page].Rigs[I].Label : Names[I];
            const float X = .5f+(I-(Review->Count()-1)*.5f)*Review->ModelSpacing()/Review->LineupWidth();
            Label(FString::Printf(TEXT("%d   %s"), I+1, Name), Review->Focus ? .5 : X, Review->Focus ? .84 : Review->Page ? .81 : .74, Review->Page ? 1.28 : 1.45);
        }
    FString Help = FString::Printf(TEXT("1-%d   Focus       0   Lineup       Left / Right   Motion       R   Repeat       Space   Pause"), Review->Count());
    if (Review->bRigged) Help = TEXT("Up / Down   Page       ") + Help;
    if (Review->bRigged && Review->Focus) Help += TEXT("       A / D   Rotate");
    Label(Help, .5, .92, 1.2);
}
