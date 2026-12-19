#include "Dungeon.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "UnrealClient.h"

namespace
{
const FVector Arrival(-920,0,103);

template<typename Callback>
void ReadDungeon(const TCHAR* File, int32 Count, Callback Apply)
{
    TArray<FString> Rows;
    const auto Path = FPaths::ProjectContentDir() / TEXT("Voxels/Dungeon") / File;
    if (!FFileHelper::LoadFileToStringArray(Rows,*Path))
    {
        UE_LOG(LogTemp,Error,TEXT("Missing dungeon data %s"),*Path);
        return;
    }
    for (const FString& Row : Rows)
    {
        TArray<FString> Fields;
        if (Row.ParseIntoArrayWS(Fields) == Count) Apply(Fields);
        else UE_LOG(LogTemp,Error,TEXT("Invalid dungeon record %s"),*Row);
    }
}

FVector Position(const TArray<FString>& Fields, int I)
{
    return FVector(FCString::Atod(*Fields[I]),FCString::Atod(*Fields[I+1]),FCString::Atod(*Fields[I+2]));
}
}

void ADungeonController::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    auto* Room = GetWorld()->SpawnActor<AActor>();
    auto* Stage = NewObject<USceneComponent>(Room);
    Room->SetRootComponent(Stage);
    Stage->RegisterComponent();
    Voxel::Barriers(Stage,TEXT("Dungeon/collision.txt"));
    auto* Glow = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"));
    ReadDungeon(TEXT("layout.txt"),7,[&](const TArray<FString>& F) {
        const FVector Pivot = Position(F,1);
        const float Yaw = FCString::Atof(*F[4]);
        auto* Mesh = Voxel::Add(Stage,TEXT("Dungeon/")+F[0],Pivot);
        Mesh->SetRelativeRotation(FRotator(0,Yaw,0));
        Mesh->SetRelativeScale3D(FVector(FCString::Atof(*F[5])));
        const FName Action(*F[6]);
        if (Action == TEXT("Glow")) Mesh->SetMaterial(0,Glow);
        else if (Action == TEXT("Static"))
        {
            if (Mesh->Bounds.BoxExtent.Z > 80) Occluders.Add(Mesh);
        }
        else
        {
            const bool Door = Action == TEXT("Left") || Action == TEXT("Right");
            UBoxComponent* Barrier = nullptr;
            FVector Handle = Mesh->Bounds.Origin;
            if (Door)
            {
                Barrier = NewObject<UBoxComponent>(Room);
                Barrier->SetupAttachment(Stage);
                Barrier->SetRelativeLocation(Handle);
                Barrier->SetBoxExtent(FVector(9,Mesh->Bounds.BoxExtent.Y,Mesh->Bounds.BoxExtent.Z));
                Barrier->SetCollisionProfileName(TEXT("BlockAll"));
                Barrier->RegisterComponent();
            }
            Mechanisms.Add(FMechanism{Mesh,Barrier,Action,Pivot,Handle,Yaw});
        }
    });
    ReadDungeon(TEXT("lights.txt"),6,[&](const TArray<FString>& F) {
        auto* Lamp = NewObject<UPointLightComponent>(Room);
        Lamp->SetupAttachment(Stage);
        Lamp->SetRelativeLocation(Position(F,0));
        Lamp->SetLightColor(FLinearColor::FromSRGBColor(FColor::FromHex(F[5])));
        Lamp->SetIntensity(FCString::Atof(*F[3])*5);
        Lamp->SetAttenuationRadius(FCString::Atof(*F[4]));
        Lamp->SetCastShadows(false);
        Lamp->RegisterComponent();
    });
    auto* Moon = NewObject<UDirectionalLightComponent>(Room);
    Moon->SetupAttachment(Stage);
    Moon->SetRelativeRotation(FRotator(-62,38,0));
    Moon->SetIntensity(1.05f);
    Moon->SetLightColor(FLinearColor(.53f,.68f,1.f));
    Moon->RegisterComponent();
    Hero = GetWorld()->SpawnActor<AHeir>(Arrival,FRotator::ZeroRotator);
    if (!ensure(Hero)) return;
    auto* Kit = NewObject<UHeirSave>(this);
    Kit->StartKit();
    Kit->Validate();
    Hero->Dress(*Kit);
    Hero->bCreating = false;
    Hero->Distance = 1500;
    Hero->GetCharacterMovement()->bOrientRotationToMovement = true;
    Possess(Hero);
    Vista = GetWorld()->SpawnActor<ACameraActor>();
    Vista->SetActorLocationAndRotation(FVector(-2230,0,980),FRotator(-18.5,0,0));
    Vista->GetCameraComponent()->SetConstraintAspectRatio(false);
    Vista->GetCameraComponent()->SetFieldOfView(67);
    SetViewTarget(Vista);
    SetInputMode(FInputModeGameOnly());
}

void ADungeonController::ResetHero()
{
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorLocationAndRotation(Arrival,FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    bScenic = true;
    SetViewTarget(Vista);
}

void ADungeonController::Interact(float Delta, bool Use)
{
    const FVector Here = Hero->GetActorLocation();
    Prompt.Reset();
    FMechanism* Nearest = nullptr;
    double Best = 205;
    for (auto& Item : Mechanisms)
    {
        if (Item.Action == TEXT("Trap")) continue;
        const double Distance = FVector::Dist2D(Here,Item.Handle);
        if (Distance < Best)
        {
            Best = Distance;
            Nearest = &Item;
        }
    }
    if (Nearest)
    {
        if (Nearest->Action == TEXT("Lever"))
        {
            if (Use) bArmed = !bArmed;
            Nearest->Open = !bArmed;
            Prompt = bArmed ? TEXT("E   Disarm spikes") : TEXT("E   Arm spikes");
        }
        else
        {
            if (Use)
            {
                const bool Opening = !Nearest->Open;
                for (auto& Item : Mechanisms)
                {
                    if (&Item != Nearest && !(Nearest->Barrier && Item.Barrier &&
                        Item.Pivot.X == Nearest->Pivot.X && Item.Action != Nearest->Action &&
                        FMath::Abs(Item.Handle.Y-Nearest->Handle.Y)<170)) continue;
                    Item.Open = Opening;
                }
            }
            Prompt = Nearest->Open ? TEXT("E   Close") : TEXT("E   Open");
        }
    }
    for (auto& Item : Mechanisms)
    {
        if (Item.Action == TEXT("Trap"))
        {
            Item.Open = bArmed && FMath::Sin(Elapsed*2.7f)>-.2f;
            Item.Amount = FMath::FInterpConstantTo(Item.Amount,Item.Open?1.f:0.f,Delta,6);
            Item.Mesh->SetRelativeScale3D(FVector(1,1,FMath::Max(.001f,Item.Amount)));
            if (Recovery<=0 && Item.Amount>.6f && FVector::Dist2D(Here,Item.Pivot)<68)
            {
                Hero->Flinch();
                Recovery = 1.2f;
                Hero->LaunchCharacter((Here-Item.Pivot).GetSafeNormal2D()*345,true,false);
            }
            continue;
        }
        if (Item.Barrier && !Item.Open && FMath::Abs(Here.X-Item.Handle.X)<55 &&
            FMath::Abs(Here.Y-Item.Handle.Y)<Item.Barrier->GetUnscaledBoxExtent().Y+40) Item.Open = true;
        Item.Amount = FMath::FInterpConstantTo(Item.Amount,Item.Open?1.f:0.f,Delta,2.4f);
        const float T = FMath::SmoothStep(0.f,1.f,Item.Amount);
        if (Item.Barrier)
        {
            Item.Barrier->SetCollisionEnabled(T>.85f ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
            Item.Mesh->SetRelativeRotation(FRotator(0,Item.Yaw+(Item.Action==TEXT("Left")?90:-90)*T,0));
            Item.Mesh->SetVisibility(!(Here.X>Item.Pivot.X && Here.X-Item.Pivot.X<200 && T>.85f));
        }
        else Item.Mesh->SetRelativeRotation(FRotator(Item.Action==TEXT("Lid")?-103*T:75*T,0,0));
    }
}

void ADungeonController::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!Hero) return;
    Elapsed += Delta;
    Recovery -= Delta;
    if (WasInputKeyJustPressed(EKeys::R) || Hero->GetActorLocation().Z < -250) ResetHero();
    FVector Move(IsInputKeyDown(EKeys::W) || IsInputKeyDown(EKeys::Up),
                 IsInputKeyDown(EKeys::D) || IsInputKeyDown(EKeys::Right),0);
    Move.X -= IsInputKeyDown(EKeys::S) || IsInputKeyDown(EKeys::Down);
    Move.Y -= IsInputKeyDown(EKeys::A) || IsInputKeyDown(EKeys::Left);
    const int Zoom = int(WasInputKeyJustPressed(EKeys::MouseScrollUp))-int(WasInputKeyJustPressed(EKeys::MouseScrollDown));
    if (bScenic && (!Move.IsZero() || Zoom))
    {
        bScenic = false;
        SetViewTargetWithBlend(Hero,.75f,VTBlend_Cubic);
    }
    Hero->Distance = FMath::Clamp(Hero->Distance-100*Zoom,690.f,2300.f);
    Hero->GetCharacterMovement()->MaxWalkSpeed = IsInputKeyDown(EKeys::LeftShift)?485:285;
    Hero->AddMovementInput(Move.GetSafeNormal());
    Hero->Animate(Delta,2);
    Interact(Delta,WasInputKeyJustPressed(EKeys::E));
    for (auto* Mesh : Occluders)
    {
        const auto Box = Mesh->Bounds.GetBox().ExpandBy(27);
        const FVector Start = Hero->GetActorLocation();
        const FVector End = Start + FVector(-1100,0,1265);
        Mesh->SetVisibility(bScenic || !FMath::LineBoxIntersection(Box,Start,End,End-Start));
    }
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke"))) Smoke();
#endif
}

void ADungeonHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Controller = Cast<ADungeonController>(PlayerOwner);
    if (!Controller || !Canvas) return;
    const FString Text = Controller->Prompt.IsEmpty() ?
        TEXT("WASD   Move      Shift   Run      Wheel   Zoom      R   Return") : Controller->Prompt;
    float W,H;
    GetTextSize(Text,W,H,nullptr,1.3f);
    const float X = (Canvas->SizeX-W)/2, Y = Canvas->SizeY-H-34;
    DrawRect(FLinearColor(.012f,.008f,.016f,.82f),X-17,Y-9,W+34,H+18);
    DrawText(Text,FLinearColor(1,.87f,.62f),X,Y,nullptr,1.3f);
}

#if !UE_BUILD_SHIPPING
void ADungeonController::Smoke()
{
    if (Elapsed < Next) return;
    if (Step==1 && Hero->GetActorLocation().X < 595)
    {
        if (Elapsed>14)
        {
            UE_LOG(LogTemp,Error,TEXT("Dungeon path blocked at %s"),*Hero->GetActorLocation().ToString());
            FPlatformMisc::RequestExit(false);
        }
        Hero->AddMovementInput(FVector::ForwardVector);
        return;
    }
    Next = Elapsed+.8f;
    auto Visit = [this](FVector Point) {
        Hero->GetCharacterMovement()->StopMovementImmediately();
        Hero->SetActorLocation(Point);
    };
    switch (Step++)
    {
    case 0:
        FScreenshotRequest::RequestScreenshot(TEXT("DungeonBridge.png"),true,false);
        bScenic = false;
        SetViewTargetWithBlend(Hero,.75f,VTBlend_Cubic);
        break;
    case 1:
        UE_LOG(LogTemp,Display,TEXT("Dungeon altar %s, prompt %s"),*Hero->GetActorLocation().ToString(),*Prompt);
        if (Hero->GetActorLocation().Z<=125 || !Prompt.Contains(TEXT("Open")))
        {
            UE_LOG(LogTemp,Error,TEXT("Cannot reach altar chest"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        Interact(0,true);
        break;
    case 2:
        check(Prompt.Contains(TEXT("Close")));
        FScreenshotRequest::RequestScreenshot(TEXT("DungeonChest.png"),true,false);
        break;
    case 3: Visit(FVector(784,-1955,103)); break;
    case 4:
        check(Prompt.Contains(TEXT("Disarm")));
        Interact(0,true);
        break;
    case 5:
        check(!bArmed);
        Visit(FVector(930,-2170,103));
        break;
    case 6:
        check(Prompt.Contains(TEXT("Open")));
        Interact(0,true);
        break;
    case 7:
        check(Prompt.Contains(TEXT("Close")));
        FScreenshotRequest::RequestScreenshot(TEXT("DungeonGate.png"),true,false);
        break;
    case 8:
        ResetHero();
        UE_LOG(LogTemp,Display,TEXT("CYRADIL DUNGEON PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}
#endif
