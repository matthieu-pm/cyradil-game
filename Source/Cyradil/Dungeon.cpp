#include "Dungeon.h"
#include "DungeonDress.h"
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

void ADungeonController::Build()
{
    Mechanisms.Reset();
    Occluders.Reset();
    if (Stage) Stage->Destroy();
    Stage = GetWorld()->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Stage);
    Stage->SetRootComponent(Root);
    Root->RegisterComponent();
    auto* Glow = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"));
    auto Add = [&](const FString& Name, FVector Pivot, float Yaw=0, float Scale=1, FName Action=TEXT("Static")) {
        auto* Mesh = Voxel::Add(Root,TEXT("Dungeon/")+Name,Pivot);
        Mesh->SetRelativeRotation(FRotator(0,Yaw,0));
        Mesh->SetRelativeScale3D(FVector(Scale));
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
                Barrier = NewObject<UBoxComponent>(Stage);
                Barrier->SetupAttachment(Root);
                Barrier->SetRelativeLocation(Handle);
                Barrier->SetBoxExtent(FVector(9,Mesh->Bounds.BoxExtent.Y,Mesh->Bounds.BoxExtent.Z));
                Barrier->SetCollisionProfileName(TEXT("BlockAll"));
                Barrier->RegisterComponent();
            }
            Mechanisms.Add(FMechanism{Mesh,Barrier,Action,Pivot,Handle,Yaw});
        }
    };
    auto Light = [&](FVector At, float Power, float Radius, const TCHAR* Color) {
        auto* Lamp = NewObject<UPointLightComponent>(Stage);
        Lamp->SetupAttachment(Root);
        Lamp->SetRelativeLocation(At);
        Lamp->SetLightColor(FLinearColor::FromSRGBColor(FColor::FromHex(Color)));
        Lamp->SetIntensity(Power*5);
        Lamp->SetAttenuationRadius(Radius);
        Lamp->SetCastShadows(false);
        Lamp->RegisterComponent();
    };
    auto* Moon = NewObject<UDirectionalLightComponent>(Stage);
    Moon->SetupAttachment(Root);
    Moon->SetRelativeRotation(FRotator(-62,38,0));
    Moon->SetIntensity(1.05f);
    Moon->SetLightColor(FLinearColor(.53f,.68f,1.f));
    Moon->RegisterComponent();
    if (ThemeIndex==INDEX_NONE)
    {
        Voxel::Barriers(Root,TEXT("Dungeon/collision.txt"));
        ReadDungeon(TEXT("layout.txt"),7,[&](const TArray<FString>& F) {
            Add(F[0],Position(F,1),FCString::Atof(*F[4]),FCString::Atof(*F[5]),FName(*F[6]));
        });
        ReadDungeon(TEXT("lights.txt"),6,[&](const TArray<FString>& F) {
            Light(Position(F,0),FCString::Atof(*F[3]),FCString::Atof(*F[4]),*F[5]);
        });
        return;
    }

    const auto& Style = Dungeon::Styles[ThemeIndex];
    const auto Theme = static_cast<Dungeon::ETheme>(ThemeIndex);
    Plan = Dungeon::Generate(Theme,Seed);
    Moon->SetLightColor(FLinearColor::FromSRGBColor(FColor::FromHex(Style.Sky)));
    Moon->SetIntensity(Theme==Dungeon::ETheme::Desert ? 2.4f : 1.35f);
    const FString Prefix = FString(TEXT("Themes/"))+Style.Name;
    auto Block = [&](FVector Bottom, double Depth, double Width, double Height, int D=0) {
        auto* Box = NewObject<UBoxComponent>(Stage);
        Box->SetupAttachment(Root);
        Box->SetRelativeLocation(Bottom+FVector(0,0,Height/2));
        Box->SetBoxExtent((D%2 ? FVector(Width,Depth,Height) : FVector(Depth,Width,Height))*.5);
        Box->SetCollisionProfileName(TEXT("BlockAll"));
        Box->RegisterComponent();
    };
    TreasureCount = Dungeon::Dress(Plan,Theme,Prefix,Style.Lamp,Style.Fill,Add,Block,Light);
    UE_LOG(LogTemp,Display,TEXT("Dungeon %s seed %d, %d chests"),Style.Name,Seed,TreasureCount);
}

void ADungeonController::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    FString ThemeName;
    if (FParse::Value(FCommandLine::Get(),TEXT("DungeonTheme="),ThemeName))
    {
        for (int I=0; I<UE_ARRAY_COUNT(Dungeon::Styles); ++I)
            if (ThemeName.Equals(Dungeon::Styles[I].Name,ESearchCase::IgnoreCase)) ThemeIndex = I;
        if (ThemeIndex==INDEX_NONE) UE_LOG(LogTemp,Warning,TEXT("Unknown dungeon theme %s, loading vault"),*ThemeName);
    }
    FParse::Value(FCommandLine::Get(),TEXT("DungeonSeed="),Seed);
    Build();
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
    ResetHero();
    SetInputMode(FInputModeGameOnly());
}

void ADungeonController::NextSeed()
{
    Seed = Seed==MAX_int32 ? 0 : Seed+1;
    bArmed = true;
    Build();
    ResetHero();
}

void ADungeonController::ResetHero()
{
    Hero->GetCharacterMovement()->StopMovementImmediately();
    bScenic = ThemeIndex==INDEX_NONE;
    Hero->SetActorLocationAndRotation(bScenic ? Arrival : FVector(0,0,103),FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    if (bScenic) SetViewTarget(Vista);
    else SetViewTarget(Hero);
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
    if (ThemeIndex!=INDEX_NONE && WasInputKeyJustPressed(EKeys::N)) NextSeed();
    if (WasInputKeyJustPressed(EKeys::R) || Hero->GetActorLocation().Z < (ThemeIndex==INDEX_NONE ? -250 : -700)) ResetHero();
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
    Hero->ZoomBy(Zoom,6900.f);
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
    if (Controller->ThemeIndex!=INDEX_NONE && Controller->Hero)
    {
        constexpr float Gap = 31, X0 = 53, Y0 = 198;
        const FLinearColor Gold(1,.72f,.24f), Ink(.014f,.012f,.026f,.86f);
        DrawRect(Ink,20,20,190,232);
        DrawText(FString::Printf(TEXT("%s    /    %d"),Dungeon::Styles[Controller->ThemeIndex].Name,Controller->Seed),
                 FLinearColor::White,34,32,nullptr,1.25f);
        int Opened = 0;
        for (int C=0; C<Dungeon::Count; ++C)
        {
            const auto& Room = Controller->Plan[C];
            if (!Room.Mask) continue;
            const float X = X0+C%Dungeon::Width*Gap, Y = Y0-C/Dungeon::Width*Gap;
            const FLinearColor Stone(.42f,.42f,.48f);
            if (Room.Open(0)) DrawRect(Stone,X-2,Y-Gap,4,Gap);
            if (Room.Open(1)) DrawRect(Stone,X,Y-2,Gap,4);
            DrawRect(Stone,X-8,Y-8,16,16);
            if (Room.Treasure)
            {
                const auto* Lid = Controller->Mechanisms.FindByPredicate([&](const auto& Item) {
                    return Item.Action==TEXT("Lid") && FVector::Dist2D(Item.Pivot,Dungeon::RoomCenter(C,0))<450;
                });
                if (Lid && Lid->Open) ++Opened;
                else DrawRect(Gold,X-5,Y-5,10,10);
            }
        }
        const FVector At = Controller->Hero->GetActorLocation()*(Gap/Dungeon::Pitch);
        DrawRect(FLinearColor::White,X0+Dungeon::Start*Gap+At.Y-4,Y0-At.X-4,8,8);
        const FString Progress = Opened==Controller->TreasureCount ? TEXT("Cleared    N   Next seed") :
            FString::Printf(TEXT("Chests   %d / %d"),Opened,Controller->TreasureCount);
        DrawText(Progress,Gold,34,221,nullptr,1.15f);
    }
    const FString Text = Controller->Prompt.IsEmpty() ?
        (Controller->ThemeIndex==INDEX_NONE ? TEXT("WASD   Move      Shift   Run      Wheel   Zoom      R   Return") :
         TEXT("WASD   Move      Shift   Run      Wheel   Zoom      R   Return      N   Next seed")) : Controller->Prompt;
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
    if (ThemeIndex!=INDEX_NONE)
    {
        if (Step==0)
        {
            check(Prompt.Contains(TEXT("Disarm")));
            Interact(0,true);
            check(!bArmed);
            FScreenshotRequest::RequestScreenshot(FString(Dungeon::Styles[ThemeIndex].Name)+TEXT(".png"),true,false);
            ++Step;
            Next = Elapsed+.6f;
            return;
        }
        if (Step==1 && Hero->GetActorLocation().X<Dungeon::Pitch-10)
        {
            if (Elapsed>16)
            {
                UE_LOG(LogTemp,Error,TEXT("Dungeon crossing blocked at %s"),*Hero->GetActorLocation().ToString());
                FPlatformMisc::RequestExit(false);
            }
            Hero->AddMovementInput(FVector::ForwardVector);
            return;
        }
        if (Step==1)
        {
            check(FMath::Abs(Hero->GetActorLocation().Z-Plan[Dungeon::First].Height-102)<6);
            ++Step;
        }
        if (Step==2 && !Prompt.Contains(TEXT("Open")))
        {
            if (Elapsed>18)
            {
                UE_LOG(LogTemp,Error,TEXT("Chest out of reach at %s"),*Hero->GetActorLocation().ToString());
                FPlatformMisc::RequestExit(false);
            }
            Hero->AddMovementInput(FVector::RightVector);
            return;
        }
        if (Step==2)
        {
            Interact(0,true);
            ++Step;
            Next = Elapsed+.8f;
            return;
        }
        if (Step==3)
        {
            check(Prompt.Contains(TEXT("Close")));
            FScreenshotRequest::RequestScreenshot(FString(Dungeon::Styles[ThemeIndex].Name)+TEXT("Chest.png"),true,false);
            ++Step;
            Next = Elapsed+.6f;
            return;
        }
        if (Step==4)
        {
            for (int C=0; C<Dungeon::Count; ++C)
                if (Plan[C].Pit)
                {
                    Hero->GetCharacterMovement()->StopMovementImmediately();
                    Hero->SetActorLocation(Dungeon::RoomCenter(C,Plan[C].Height+105));
                    break;
                }
            ++Step;
            Next = Elapsed+2;
            return;
        }
        if (Step==5)
        {
            check(Prompt.Contains(TEXT("Arm")));
            NextSeed();
            ++Step;
            Next = Elapsed+.6f;
            return;
        }
        check(Prompt.Contains(TEXT("Disarm")));
        UE_LOG(LogTemp,Display,TEXT("CYRADIL DUNGEON PASS %s"),Dungeon::Styles[ThemeIndex].Name);
        FPlatformMisc::RequestExit(false);
        return;
    }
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
