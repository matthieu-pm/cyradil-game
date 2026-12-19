#include "Mine.h"
#include "Cyradil.h"
#include "Voxel.h"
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
const TCHAR* Minerals[] = {TEXT("Coal"),TEXT("Silver"),TEXT("Gold"),TEXT("Diamond")};
const TCHAR* Keys[] = {TEXT("W"),TEXT("D"),TEXT("S"),TEXT("A")};

FVector MineCenter(int Cell)
{
    auto P = Mine::Center(Cell);
    return FVector(P.X,P.Y,0);
}

FVector Along(int D)
{
    return FVector(Mine::North[D],Mine::East[D],0);
}
}

void AMineController::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    FParse::Value(FCommandLine::Get(),TEXT("MineSeed="),Seed);
    Hero = GetWorld()->SpawnActor<AHeir>();
    if (!ensure(Hero)) return;
    auto* Kit = NewObject<UHeirSave>(this);
    Kit->StartKit();
    Kit->Validate();
    Hero->Dress(*Kit,TEXT("Mines/Pickaxe"));
    Hero->bCreating = false;
    Hero->Distance = 1320;
    Hero->GetCharacterMovement()->bOrientRotationToMovement = true;
    Possess(Hero);
    SetViewTarget(Hero);
    SetInputMode(FInputModeGameOnly());
    Build();
}

void AMineController::Build()
{
    Shard = nullptr;
    Tall.Reset();
    Veins.Reset();
    if (Stage) Stage->Destroy();
    Stage = GetWorld()->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Stage);
    Stage->SetRootComponent(Root);
    Root->RegisterComponent();
    auto* Glow = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"));
    auto Add = [&](const FString& Name, FVector At, int Turn=0) {
        auto* Mesh = Voxel::Add(Root,TEXT("Mines/")+Name,At);
        Mesh->SetRelativeRotation(FRotator(0,90*Turn,0));
        if (Mesh->Bounds.BoxExtent.Z>100) Tall.Add(Mesh);
        return Mesh;
    };
    auto Block = [&](FVector At, double W, double D, double H, int Turn=0) {
        auto* Box = NewObject<UBoxComponent>(Stage);
        Box->SetupAttachment(Root);
        Box->SetRelativeLocation(At+FVector(0,0,H/2));
        Box->SetBoxExtent((Turn%2 ? FVector(W,D,H) : FVector(D,W,H))*.5);
        Box->SetCollisionProfileName(TEXT("BlockAll"));
        Box->RegisterComponent();
        return Box;
    };
    auto Light = [&](FVector At, FColor Color, float Power) {
        auto* Lamp = NewObject<UPointLightComponent>(Stage);
        Lamp->SetupAttachment(Root);
        Lamp->SetRelativeLocation(At);
        Lamp->SetLightColor(FLinearColor::FromSRGBColor(Color));
        Lamp->SetIntensity(Power);
        Lamp->SetAttenuationRadius(480);
        Lamp->SetCastShadows(false);
        Lamp->RegisterComponent();
    };
    auto Lantern = [&](FVector At, USceneComponent* Parent=nullptr) {
        auto* Frame = Add(TEXT("Lantern"),At);
        auto* Flame = Add(TEXT("Flame"),At);
        Flame->SetMaterial(0,Glow);
        if (Parent)
        {
            Frame->AttachToComponent(Parent,FAttachmentTransformRules::KeepWorldTransform);
            Flame->AttachToComponent(Parent,FAttachmentTransformRules::KeepWorldTransform);
        }
        Light(At+FVector(0,0,26),FColor(255,152,64),2200);
    };
    const TCHAR* Floors[] = {TEXT("FloorDust"),TEXT("FloorGravel"),TEXT("FloorChalk")};
    const TCHAR* Walls[] = {TEXT("WallBasalt"),TEXT("WallBanded"),TEXT("WallSlate")};
    Plan = Mine::Generate(Seed);
    for (int C=0; C<Mine::Count; ++C)
    {
        const auto& Tile = Plan[C];
        if (!Tile.Mask) continue;
        const FVector P = MineCenter(C);
        const auto Rail = Mine::Track(Tile.Mask);
        Add(Floors[Tile.Floor],P);
        Block(P-FVector(0,0,80),600,600,80);
        Add(UTF8_TO_TCHAR(Rail.Name),P,Rail.Turn);
        bool Furnished = false;
        for (int D=0; D<4; ++D)
        {
            const FVector N = Along(D), E = Along((D+1)%4);
            if (!Tile.Open(D) || !Tile.Open((D+1)%4))
            {
                const FVector Corner = P+(N+E)*260;
                Add(TEXT("Pier"),Corner);
                Block(Corner,80,80,324);
            }
            if (Tile.Open(D))
            {
                if (D<2 && (C==Mine::Start || (C+D)%3==0))
                {
                    const FVector Beam = P+N*280;
                    auto* Arch = Add(TEXT("Gantry"),Beam,D);
                    for (int Side : {-1,1}) Block(Beam+E*(188*Side),42,42,278);
                    Lantern(Beam-E*136+FVector(0,0,213),Arch);
                }
                continue;
            }
            Add(Walls[Tile.Wall[D]],P+N*260,D);
            Block(P+N*260,440,80,340,D);
            if (D==Tile.Deposit)
            {
                const FVector Base = C==Mine::Start ? P+E*115 : P;
                auto* Ore = Add(FString(Minerals[Tile.Ore])+TEXT("Vein"),Base+N*220,D);
                auto* Solid = Block(Base+N*185,172,70,150,D);
                Veins.Add(FVein{Ore,Solid,Tile.Ore,Base+N*157});
                Light(Base+N*100+FVector(0,0,151),Tile.Ore==3 ? FColor(48,204,255) : FColor(255,185,109),880);
            }
            else if (!Furnished && D!=2)
            {
                Furnished = true;
                const FVector At = P+N*178;
                const int Prop = C==Mine::Start ? 0 : Tile.Prop;
                if (Prop==0)
                {
                    Add(TEXT("AssayBench"),At,D);
                    Block(At,185,80,91,D);
                    Lantern(At+E*69+FVector(0,0,91));
                }
                else if (Prop==1)
                {
                    for (int K : {-1,1}) Add(TEXT("Crate"),At+E*(K*36),D);
                    Add(TEXT("Crate"),At-E*36+FVector(0,0,65),D);
                    Block(At,144,70,130,D);
                    Lantern(At+E*36+FVector(0,0,65));
                }
                else if (Prop==2)
                {
                    Add(TEXT("Glowcaps"),At,D);
                    Light(At+FVector(0,0,90),FColor(45,235,215),1200);
                }
                else if (Prop==3)
                {
                    Add(TEXT("Fence"),At,D);
                    Block(At,220,42,122,D);
                }
                else
                {
                    struct FDressing { const TCHAR* Name; int Width,Depth,Height; };
                    constexpr FDressing Props[] = {
                        {TEXT("Rockfall"),154,68,76},{TEXT("Scree"),0,0,0},
                        {TEXT("Hoist"),208,76,201},{TEXT("Barricade"),252,76,196},
                        {TEXT("Kegs"),142,68,88},{TEXT("Crystals"),154,68,148}
                    };
                    const auto& Item = Props[Prop-4];
                    Add(Item.Name,At,D);
                    if (Item.Height) Block(At,Item.Width,Item.Depth,Item.Height,D);
                    if (Prop==9) Light(At-N*55+FVector(0,0,150),FColor(91,188,255),1600);
                }
            }
        }
    }
    auto* Sun = NewObject<UDirectionalLightComponent>(Stage);
    Sun->SetupAttachment(Root);
    Sun->SetRelativeRotation(FRotator(-61,36,0));
    Sun->SetLightColor(FLinearColor(.51f,.64f,1.f));
    Sun->SetIntensity(1.35f);
    Sun->RegisterComponent();
    Cart = Add(TEXT("Cart"),FVector::ZeroVector);
    Bumper = Block(FVector::ZeroVector,128,168,123);
    Collected = 0;
    Total = Veins.Num();
    ResetTrip();
}

void AMineController::Park()
{
    Riding = false;
    Hero->SetActorEnableCollision(true);
    Hero->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Bumper->SetRelativeLocationAndRotation(Cart->GetRelativeLocation()+FVector(0,0,47),Cart->GetRelativeRotation());
    Bumper->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

void AMineController::ResetTrip()
{
    if (Shard)
    {
        Shard->DestroyComponent();
        Shard = nullptr;
    }
    Working = INDEX_NONE;
    Hero->Work = NAME_None;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Station = Mine::Start;
    Route.clear();
    Cart->SetRelativeLocationAndRotation(FVector(0,0,15),FRotator::ZeroRotator);
    Hero->SetActorLocationAndRotation(FVector(115,-102,103),FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    Park();
}

void AMineController::Walk(float Delta, FVector Move, bool Use)
{
    const FVector Here = Hero->GetActorLocation();
    if (Working!=INDEX_NONE)
    {
        Swing -= Delta;
        if (Swing<=0)
        {
            auto& Vein = Veins[Working];
            Vein.Mesh->SetVisibility(false);
            Vein.Solid->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Shard = Voxel::Add(Stage->GetRootComponent(),FString(TEXT("Mines/"))+Minerals[Vein.Ore]+TEXT("Shard"),Vein.Target);
            Pickup = .65f;
            ++Collected;
            Hero->Work = NAME_None;
            Working = INDEX_NONE;
        }
        return;
    }
    Hero->GetCharacterMovement()->MaxWalkSpeed = IsInputKeyDown(EKeys::LeftShift) ? 485 : 285;
    Hero->AddMovementInput(Move.GetSafeNormal());
    Prompt = TEXT("WASD   Move     Shift   Run     Wheel   Zoom");
    double Best = FVector::Dist2D(Here,Cart->GetComponentLocation());
    bool Board = Best<192;
    Best = FMath::Min(Best,148.);
    int Closest = INDEX_NONE;
    for (int I=0; I<Veins.Num(); ++I)
    {
        const auto& Vein = Veins[I];
        const double Distance = FVector::Dist2D(Here,Vein.Target);
        if (Vein.Mesh->IsVisible() && Distance<Best)
        {
            Closest = I;
            Best = Distance;
        }
    }
    if (Closest!=INDEX_NONE)
    {
        auto& Vein = Veins[Closest];
        Prompt = FString::Printf(TEXT("E   Mine %s"),Minerals[Vein.Ore]);
        if (Use)
        {
            Hero->GetCharacterMovement()->StopMovementImmediately();
            Hero->SetActorRotation((Vein.Target-Here).GetSafeNormal2D().Rotation());
            Hero->Work = TEXT("Hammer");
            Working = Closest;
            Swing = .92f;
            Prompt = FString::Printf(TEXT("Mining %s..."),Minerals[Vein.Ore]);
        }
    }
    else if (Board)
    {
        Prompt = TEXT("E   Board minecart");
        if (Use)
        {
            Hero->GetCharacterMovement()->StopMovementImmediately();
            Hero->GetCharacterMovement()->DisableMovement();
            Hero->SetActorEnableCollision(false);
            Bumper->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Riding = true;
            Ride(0,-1,false);
        }
    }
}

void AMineController::Ride(float Delta, int Direction, bool Use)
{
    if (Route.empty())
    {
        Prompt = TEXT("Ride  ");
        int Exit = -1;
        for (int D=0; D<4; ++D)
            if (Plan[Station].Open(D))
            {
                if (Exit<0) Exit = D;
                Prompt += FString(Keys[D])+TEXT("   ");
            }
        Prompt += TEXT("    E   Get out");
        if (Use)
        {
            Hero->SetActorLocation(MineCenter(Station)+Along(Exit)*155+FVector(0,0,103));
            Park();
            return;
        }
        if (Direction>=0)
        {
            Route = Mine::Ride(Plan,Station,Direction);
            Leg = 0;
            Travel = 0;
            Speed = 0;
        }
    }
    if (!Route.empty())
    {
        Prompt = TEXT("Riding to next station");
        const float Heading = Route.front().Out*90.f;
        const float Yaw = Cart->GetRelativeRotation().Yaw;
        if (Leg==0 && Travel==0 && FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw,Heading))>1)
        {
            const FRotator Turn(0,FMath::FixedTurn(Yaw,Heading,Delta*360.f),0);
            Cart->SetRelativeRotation(Turn);
            Hero->SetActorRotation(Turn);
            return;
        }
        Speed = FMath::Min(Speed+Delta*1450.,690.);
        if (Leg+1==int(Route.size()))
            Speed = FMath::Min(Speed,FMath::Max(65.,FMath::Sqrt(2850.*(Route[Leg].Length()-Travel))));
        Travel += Delta*Speed;
        while (Travel>=Route[Leg].Length() && Leg+1<int(Route.size()))
            Travel -= Route[Leg++].Length();
        const auto& Segment = Route[Leg];
        const auto P = Segment.Sample(FMath::Min(Travel,Segment.Length()));
        Cart->SetRelativeLocationAndRotation(FVector(P.X,P.Y,15),FRotator(0,P.Yaw,0));
        if (Travel>=Segment.Length())
        {
            Station = Segment.Cell;
            Route.clear();
        }
    }
    Hero->SetActorLocationAndRotation(Cart->GetComponentLocation()+FVector(0,0,140),Cart->GetComponentRotation());
}

void AMineController::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!Hero) return;
    if (WasInputKeyJustPressed(EKeys::N))
    {
        Seed = Seed==MAX_int32 ? 0 : Seed+1;
        Build();
    }
    if (WasInputKeyJustPressed(EKeys::R) || Hero->GetActorLocation().Z < -250) ResetTrip();
    const int Zoom = int(WasInputKeyJustPressed(EKeys::MouseScrollUp))-int(WasInputKeyJustPressed(EKeys::MouseScrollDown));
    Hero->Distance = FMath::Clamp(Hero->Distance-100*Zoom,690.f,2300.f);
    const FKey Directions[] = {EKeys::W,EKeys::D,EKeys::S,EKeys::A};
    const FKey Arrows[] = {EKeys::Up,EKeys::Right,EKeys::Down,EKeys::Left};
    FVector Move = FVector::ZeroVector;
    int Direction = -1;
    for (int D=0; D<4; ++D)
    {
        if (IsInputKeyDown(Directions[D]) || IsInputKeyDown(Arrows[D])) Move += Along(D);
        if (WasInputKeyJustPressed(Directions[D]) || WasInputKeyJustPressed(Arrows[D])) Direction = D;
    }
    const bool Use = WasInputKeyJustPressed(EKeys::E);
    if (Riding) Ride(Delta,Direction,Use);
    else Walk(Delta,Move,Use);
    Hero->Animate(Delta,2);
    if (Shard)
    {
        Pickup -= Delta;
        if (Pickup<=0)
        {
            Shard->DestroyComponent();
            Shard = nullptr;
        }
        else
        {
            const float T = 1-Pickup/.65f;
            const FVector Target = Hero->GetActorLocation();
            Shard->SetWorldLocation(FMath::Lerp(Shard->GetComponentLocation(),Target,FMath::Min(1.f,Delta/Pickup))
                +FVector(0,0,Delta*(820-1320*T)));
            Shard->SetWorldRotation(FRotator(0,T*360,0));
            Shard->SetWorldScale3D(FVector(1.7f*(1-T)));
        }
    }
    const FVector Start = Hero->GetActorLocation()-FVector(0,0,55);
    const FVector End = Start+FVector(-1100,0,1265);
    for (auto* Mesh : Tall)
        Mesh->SetVisibility(!FMath::LineBoxIntersection(Mesh->Bounds.GetBox().ExpandBy(35),Start,End,End-Start),true);
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke")))
    {
        Elapsed += Delta;
        Smoke();
    }
#endif
}

void AMineHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Player = Cast<AMineController>(PlayerOwner);
    if (!Player || !Canvas || !Player->Hero || !Player->Cart) return;
    auto Label = [&](const FString& Text, float Y) {
        float W,H;
        GetTextSize(Text,W,H,nullptr,1.3f);
        const float X = (Canvas->SizeX-W)/2;
        DrawRect(FLinearColor(.012f,.008f,.016f,.85f),X-17,Y-9,W+34,H+18);
        DrawText(Text,FLinearColor(1,.87f,.62f),X,Y,nullptr,1.3f);
    };
    Label(FString::Printf(TEXT("Deepbell   %d      %s   %d / %d      R   Return      N   New mine"),
        Player->Seed,Player->Collected==Player->Total ? TEXT("Cleared") : TEXT("Ore"),Player->Collected,Player->Total),28);
    Label(Player->Prompt,Canvas->SizeY-52);

    const float Unit = FMath::Clamp(Canvas->SizeY/55.f,11.f,19.f);
    const float Left = Canvas->SizeX-22-Unit*Mine::Width;
    const float Top = Canvas->SizeX<960 ? 78 : 24;
    DrawRect(FLinearColor(.012f,.008f,.016f,.8f),Left-6,Top-6,Unit*Mine::Width+12,Unit*(Mine::Width+1)+12);
    auto Mark = [&](FVector P, float Size, FLinearColor Color) {
        const float X = Left+Unit*(Mine::Start+.5+P.Y/Mine::Size);
        const float Y = Top+Unit*(Mine::Width+.5-P.X/Mine::Size);
        DrawRect(Color,X-Size/2,Y-Size/2,Size,Size);
    };
    for (int C=0; C<Mine::Count; ++C)
        if (Player->Plan[C].Mask) Mark(MineCenter(C),Unit-1,FLinearColor(.14f,.15f,.21f));
    for (const auto& Vein : Player->Veins)
        if (Vein.Mesh->IsVisible()) Mark(Vein.Target,5,FLinearColor(1,.54f,.12f));
    if (!Player->Riding) Mark(Player->Cart->GetComponentLocation(),8,FLinearColor(.15f,.86f,1));
    Mark(Player->Hero->GetActorLocation(),7,FLinearColor::White);
}

#if !UE_BUILD_SHIPPING
void AMineController::Smoke()
{
    if (Elapsed<Next) return;
    Next = Elapsed+.6f;
    switch (Step++)
    {
    case 0:
        check(Prompt.Contains(TEXT("Mine Coal")));
        FScreenshotRequest::RequestScreenshot(TEXT("MineStart.png"),true,false);
        Walk(0,FVector::ZeroVector,true);
        Next += .8f;
        break;
    case 1:
        check(Collected==1 && Prompt.Contains(TEXT("Board")));
        Walk(0,FVector::ZeroVector,true);
        check(Riding);
        break;
    case 2:
        Ride(0,0,false);
        check(!Route.empty());
        break;
    case 3:
        if (!Route.empty()) { --Step; break; }
        check(Station!=Mine::Start);
        FScreenshotRequest::RequestScreenshot(TEXT("MineRide.png"),true,false);
        break;
    case 4:
        for (int D : {1,3,0,2})
            if (Plan[Station].Open(D))
            {
                Ride(0,D,false);
                check(!Route.empty());
                break;
            }
        break;
    case 5:
        if (!Route.empty()) { --Step; break; }
        Ride(0,-1,true);
        check(!Riding && Hero->GetActorEnableCollision());
        break;
    case 6:
        check(FMath::Abs(Hero->GetActorLocation().Z-102)<5);
        Seed = Seed==MAX_int32 ? 0 : Seed+1;
        Build();
        break;
    case 7:
        check(Collected==0 && Total>=4 && Station==Mine::Start && Prompt.Contains(TEXT("Mine Coal")));
        UE_LOG(LogTemp,Display,TEXT("CYRADIL MINE PASS"));
        FPlatformMisc::RequestExit(false);
    }
}
#endif
