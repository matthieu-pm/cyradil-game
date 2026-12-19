#include "KingdomGallery.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"
#include "UnrealClient.h"

namespace
{
constexpr int32 Columns = 12;
constexpr int32 Across = 490;
constexpr int32 Depth = 760;
const TCHAR* const ClipNames[] = {TEXT("Idle"), TEXT("Run"), TEXT("Attack"), TEXT("Hit"), TEXT("Death")};

void Barrier(USceneComponent* Stage, FVector Point, FVector Extent)
{
    auto* Box = NewObject<UBoxComponent>(Stage->GetOwner());
    Box->SetupAttachment(Stage);
    Box->SetRelativeLocation(Point);
    Box->SetBoxExtent(Extent);
    Box->SetCollisionProfileName(TEXT("BlockAll"));
    Box->RegisterComponent();
}
}

bool AKingdomGallery::Populate(USceneComponent* Stage)
{
    TArray<FString> Lines;
    if (!FFileHelper::LoadFileToStringArray(Lines,*(FPaths::ProjectContentDir()/TEXT("Voxels/Kingdom/catalog.txt"))))
        return false;
    int32 Row = -1;
    int32 Column = Columns;
    for (const FString& Name : Lines)
    {
        if (Name.IsEmpty()) continue;
        if (Name.StartsWith(TEXT("[")))
        {
            Categories.Add(Name.Mid(1,Name.Len()-2));
            First.Add(Exhibits.Num());
            Column = Columns;
            continue;
        }
        if (Column == Columns)
        {
            ++Row;
            Column = 0;
        }
        if (Categories.IsEmpty()) return false;
        auto& Item = Exhibits.AddDefaulted_GetRef();
        Item.Category = Categories.Num()-1;
        FString Label = Name;
        Label.RemoveFromStart(TEXT("Char"));
        Label.RemoveFromStart(TEXT("Npc"));
        Item.Title = FName::NameToDisplayString(Label,false);
        const FVector Point(Row*Depth, (Column++-5.5)*Across, 0);
        auto* Stand = Voxel::Add(Stage,TEXT("Kingdom/FloorRoyalTile"),Point,FColor(98,120,128));
        Stand->SetRelativeScale3D(FVector(1.42,1.42,1.5));
        Barrier(Stage,Point,FVector(147,147,90));
        Item.Pivot = NewObject<USceneComponent>(Stage->GetOwner());
        Item.Pivot->SetupAttachment(Stage);
        Item.Pivot->SetRelativeLocation(Point+FVector(0,0,36));
        Item.Pivot->RegisterComponent();
        const FString Path = TEXT("Kingdom/")+Name;
        if (Name.StartsWith(TEXT("Char")) || Name.StartsWith(TEXT("Npc")))
        {
            if (!Item.Motion.Load(Path)) return false;
            for (const FString& PartName : Item.Motion.Names)
            {
                auto* Part = Voxel::Add(Item.Pivot,TEXT("Kingdom/")+PartName);
                if (!Part->GetNumSections()) return false;
                Item.Parts.Add(Part);
            }
            Item.Motion.Apply(Item.Parts,0,0);
        }
        else
        {
            auto* Part = Voxel::Add(Item.Pivot,Path);
            if (!Part->GetNumSections()) return false;
            Item.Parts.Add(Part);
        }
        FBox Bounds(ForceInit);
        for (const auto& Part : Item.Parts)
            Bounds += Part->CalcBounds(Part->GetRelativeTransform()).GetBox();
        Item.Center = Bounds.GetCenter();
        Item.Radius = FMath::Max(30.f,float(Bounds.GetExtent().Size()));
        if (Categories.Last().StartsWith(TEXT("Lighting")) && !Name.EndsWith(TEXT("BurntOut")))
        {
            auto* Light = NewObject<UPointLightComponent>(Stage->GetOwner());
            Light->SetupAttachment(Item.Pivot);
            Light->SetRelativeLocation(FVector(Bounds.Min.X-9,0,Bounds.Max.Z*.8));
            Light->SetLightColor(FLinearColor(1,.53,.17));
            Light->SetIntensity(460);
            Light->SetAttenuationRadius(176);
            Light->SetCastShadows(false);
            Light->RegisterComponent();
        }
    }
    const float Mid = Row*Depth*.5f;
    const float Length = Mid+Depth;
    const float Width = Across*7;
    Barrier(Stage,FVector(Mid,0,-12),FVector(Length,Width,12));
    for (int32 S : {-1,1})
    {
        Barrier(Stage,FVector(Mid+Length*S,0,0),FVector(20,Width,260));
        Barrier(Stage,FVector(Mid,Width*S,0),FVector(Length,20,260));
    }
    for (int32 I=-1; I<=Row+1; ++I)
        for (int32 J=-7; J<7; ++J)
        {
            auto* Tile = Voxel::Add(Stage,TEXT("Kingdom/FloorFlagstone"),FVector(I*Depth,(J+.5)*Across,-21),
                J == -7 || J == 6 ? FColor(85,124,138) : FColor(99,100,119));
            Tile->SetRelativeScale3D(FVector(Depth/200.,Across/200.,1));
        }
    return Exhibits.Num()==283 && Categories.Num()==15;
}

void AKingdomGallery::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    auto* Room = GetWorld()->SpawnActor<AActor>();
    auto* Stage = NewObject<USceneComponent>(Room);
    Room->SetRootComponent(Stage);
    Stage->RegisterComponent();
    if (!Populate(Stage))
    {
        UE_LOG(LogTemp,Error,TEXT("Kingdom gallery failed at exhibit %d"), Exhibits.Num());
        return;
    }
    for (int32 I : {0,1})
    {
        auto* Sun = NewObject<UDirectionalLightComponent>(Room);
        Sun->SetupAttachment(Stage);
        Sun->SetRelativeRotation(I ? FRotator(-27,142,0) : FRotator(-51,34,0));
        Sun->SetIntensity(I ? 1.8f : 4.f);
        Sun->SetLightColor(I ? FLinearColor(.72,.86,1) : FLinearColor(1,.9,.78));
        Sun->SetCastShadows(!I);
        Sun->SetForwardShadingPriority(I ? 0 : 1);
        Sun->RegisterComponent();
    }
    GalleryCamera = GetWorld()->SpawnActor<ACameraActor>();
    GalleryCamera->GetCameraComponent()->SetFieldOfView(42);
    GalleryCamera->GetCameraComponent()->SetConstraintAspectRatio(false);
    Visitor = GetWorld()->SpawnActor<AHeir>(FVector(-320,0,103),FRotator::ZeroRotator);
    Possess(Visitor);
    auto* Kit = NewObject<UHeirSave>(this);
    Kit->StartKit();
    Visitor->Dress(*Kit);
    Visitor->bCreating = false;
    Visitor->Distance = 1450;
    Visitor->GetCharacterMovement()->bOrientRotationToMovement = true;
    SetViewTarget(Visitor);
    SetInputMode(FInputModeGameOnly());
    Visit(First.Last());
    UE_LOG(LogTemp,Display,TEXT("Kingdom gallery loaded %d exhibits"),Exhibits.Num());
}

void AKingdomGallery::Visit(int32 Index)
{
    Exhibits[Focus].Pivot->SetRelativeRotation(FRotator::ZeroRotator);
    Focus = (Index+Exhibits.Num())%Exhibits.Num();
    Visitor->GetCharacterMovement()->StopMovementImmediately();
    Visitor->SetActorLocation(Exhibits[Focus].Pivot->GetComponentLocation()+FVector(-294,0,67));
    Yaw = 0;
    Zoom = 1;
}

void AKingdomGallery::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!Visitor) return;
    const int32 Step = int32(WasInputKeyJustPressed(EKeys::E))-int32(WasInputKeyJustPressed(EKeys::Q));
    if (Step) Visit(First[(Exhibits[Focus].Category+Step+First.Num())%First.Num()]);
    if (WasInputKeyJustPressed(EKeys::F))
    {
        bInspect = !bInspect;
        Visitor->SetActorHiddenInGame(bInspect);
        SetViewTarget(bInspect ? static_cast<AActor*>(GalleryCamera.Get()) : Visitor.Get());
        Visit(Focus);
    }
    auto Axis = [this](FKey Positive,FKey Negative) {
        return float(IsInputKeyDown(Positive))-float(IsInputKeyDown(Negative));
    };
    const float Forward = Axis(EKeys::W,EKeys::S);
    const float Right = Axis(EKeys::D,EKeys::A);
    const float Wheel = GetInputAnalogKeyState(EKeys::MouseWheelAxis);
    if (bInspect)
    {
        const int32 Next = int32(WasInputKeyJustPressed(EKeys::Right))-int32(WasInputKeyJustPressed(EKeys::Left));
        if (Next) Visit(Focus+Next);
        Yaw += Right*Delta*95;
        Zoom = FMath::Clamp(Zoom-Wheel*.1f,.52f,1.8f);
        Elevation = FMath::Clamp(Elevation+Forward*Delta*55,4.f,80.f);
        auto& Item = Exhibits[Focus];
        Item.Pivot->SetRelativeRotation(FRotator(0,Yaw,0));
        const FVector Target = Item.Pivot->GetComponentTransform().TransformPosition(Item.Center);
        const FRotator Angle(-Elevation,-24,0);
        int32 Width, Height;
        GetViewportSize(Width,Height);
        const double Aspect = double(Width)/FMath::Max(1,Height);
        const double HalfFOV = FMath::DegreesToRadians(GalleryCamera->GetCameraComponent()->FieldOfView*.5);
        const double Coverage = Item.Motion.Fps ? .61 : .74;
        const double Distance = Item.Radius*FMath::Max(1.,Aspect)/(FMath::Tan(HalfFOV)*Coverage);
        GalleryCamera->SetActorLocationAndRotation(Target-Angle.Vector()*Distance*Zoom,Angle);
    }
    else
    {
        Visitor->Distance = FMath::Clamp(Visitor->Distance-Wheel*110,810.f,2400.f);
        Visitor->GetCharacterMovement()->MaxWalkSpeed = IsInputKeyDown(EKeys::LeftShift) ? 920 : 435;
        Visitor->AddMovementInput(FVector(Forward+Axis(EKeys::Up,EKeys::Down),Right+Axis(EKeys::Right,EKeys::Left),0).GetSafeNormal());
        const FVector Probe = Visitor->GetActorLocation()+FVector(260,0,0);
        double Best = MAX_dbl;
        for (int32 I=0; I<Exhibits.Num(); ++I)
        {
            const double Distance = FVector::DistSquared2D(Probe,Exhibits[I].Pivot->GetComponentLocation());
            if (Distance<Best)
            {
                Best = Distance;
                Focus = I;
            }
        }
    }
    Visitor->Animate(Delta,0);
    if (WasInputKeyJustPressed(EKeys::SpaceBar)) bPaused = !bPaused;
    if (WasInputKeyJustPressed(EKeys::R)) bRepeat = !bRepeat;
    const FKey Keys[] = {EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five};
    for (int32 I=0; I<UE_ARRAY_COUNT(Keys); ++I)
        if (WasInputKeyJustPressed(Keys[I]))
        {
            Clip = I;
            Seconds = 0;
        }
    if (!bPaused) Seconds += Delta;
    const auto& Sequence = Exhibits.Last().Motion;
    const float Duration = float(Sequence.Frames[Clip]-1)/Sequence.Fps;
    if (Seconds >= Duration)
    {
        Seconds = FMath::Fmod(Seconds,Duration);
        if (!bRepeat) Clip = (Clip+1)%FVoxelMotion::Count;
    }
    for (auto& Item : Exhibits)
    {
        const auto& Motion = Item.Motion;
        if (Motion.Fps==0) continue;
        Motion.Apply(Item.Parts,Clip,Seconds*Motion.Fps);
    }
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke"))) Smoke();
#endif
}

#if !UE_BUILD_SHIPPING
void AKingdomGallery::Smoke()
{
    auto Key = [this](const FKey& Button,EInputEvent Event) {
        InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,
            FInputDeviceId::CreateFromInternalId(0),Button,Event,FPlatformTime::Cycles64()));
    };
    auto Tap = [&](const FKey& Button) {
        Key(Button,IE_Pressed);
        Key(Button,IE_Released);
    };
    if (SmokeStep==0 && Seconds>.45f)
    {
        Key(EKeys::D,IE_Pressed);
        ++SmokeStep;
    }
    else if (SmokeStep==1 && Focus>First.Last())
    {
        Key(EKeys::D,IE_Released);
        FScreenshotRequest::RequestScreenshot(TEXT("KingdomWalk.png"),true,false);
        ++SmokeStep;
    }
    else if (SmokeStep==2 && Clip==1)
    {
        Tap(EKeys::F);
        ++SmokeStep;
    }
    else if (SmokeStep==3 && bInspect && Clip==2 && Seconds>.44f)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("KingdomAttack.png"),true,false);
        Tap(EKeys::Q);
        ++SmokeStep;
    }
    else if (SmokeStep==4 && Focus==First[First.Num()-2] && Clip==3)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("KingdomBanner.png"),true,false);
        Tap(EKeys::F);
        ++SmokeStep;
    }
    else if (SmokeStep==5 && !bInspect && Clip==4)
    {
        Visit(First.Last()+1);
        Tap(EKeys::Two);
        Tap(EKeys::R);
        ++SmokeStep;
    }
    else if (SmokeStep==6 && Clip==1 && bRepeat && Seconds>.27f)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("KingdomRun.png"),true,false);
        Tap(EKeys::SpaceBar);
        ++SmokeStep;
    }
    else if (SmokeStep==7 && bPaused)
    {
        Visit(First[3]);
        Tap(EKeys::F);
        ++SmokeStep;
    }
    else if (SmokeStep==8 && bInspect)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("KingdomLight.png"),true,false);
        ++SmokeStep;
    }
    else if (SmokeStep==9)
    {
        check(Visitor->GetActorLocation().Z>95 && Visitor->GetActorLocation().Z<110);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL KINGDOM PASS"));
        FPlatformMisc::RequestExit(false);
    }
}
#endif

void AKingdomHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Gallery = Cast<AKingdomGallery>(PlayerOwner);
    if (!Gallery || !Canvas || !Gallery->Exhibits.IsValidIndex(Gallery->Focus)) return;
    const auto& Item = Gallery->Exhibits[Gallery->Focus];
    const float W = Canvas->SizeX, H = Canvas->SizeY;
    const float Scale = FMath::Min(W/1440.f,H/900.f);
    const FLinearColor Ink(.009,.015,.025,.94), Gold(1,.63,.24), Paper(.91,.93,.92);
    auto Label = [this,Scale](const FString& Text,float X,float Y,float Size,FLinearColor Color) {
        DrawText(Text, Color, X*Scale,Y*Scale,nullptr,Scale*Size);
    };
    DrawRect(Ink,0,0,W,94*Scale);
    DrawRect(Gold,30*Scale,19*Scale,3*Scale,56*Scale);
    Label(FString::Printf(TEXT("%03d / %03d     %s"),Gallery->Focus+1,Gallery->Exhibits.Num(),*Gallery->Categories[Item.Category].ToUpper()),50,17,1.14,Gold);
    Label(Item.Title,49,42,1.85,Paper);
    FString State = ClipNames[Gallery->Clip];
    if (Gallery->bRepeat) State += TEXT("   /   Repeat");
    if (Gallery->bPaused) State += TEXT("   /   Paused");
    Label(TEXT("CAST MOTION"),W/Scale-244,17,1.14,Gold);
    Label(State,W/Scale-244,46,1.35,Paper);
    DrawRect(Ink,0,H-56*Scale,W,56*Scale);
    const FString Guide = Gallery->bInspect ?
        TEXT("F   Walk      Left / Right   Exhibit      A D   Rotate      W S   Tilt") :
        TEXT("W A S D   Walk      Shift   Sprint      F   Inspect");
    Label(Guide+TEXT("      Q E   Category      Wheel   Zoom      1-5   Motion      R   Repeat      Space   Pause"),
        31,H/Scale-38,1.18,Paper);
}
