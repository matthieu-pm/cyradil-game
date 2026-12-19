#include "MedievalMap.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputKeyEventArgs.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "UnrealClient.h"

void AMedievalMap::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    auto* Town = GetWorld()->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Town);
    Town->SetRootComponent(Root);
    Root->RegisterComponent();
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Medieval/map.txt")));
    auto* Glow = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"));
    for (const auto& Row : Rows)
    {
        TArray<FString> Fields;
        if (Row.ParseIntoArrayWS(Fields)!=5) continue;
        const FString Name = TEXT("Medieval/")+Fields[0];
        const FVector Position(FCString::Atod(*Fields[1]),FCString::Atod(*Fields[2]),0);
        auto* Mesh = Voxel::Add(Root,Name,Position);
        Mesh->SetRelativeRotation(FRotator(0,FCString::Atod(*Fields[3]),0));
        if (Mesh->Bounds.GetBox().Max.Z > 175 && Fields[0]!=TEXT("StoneBridge"))
        {
            Scenery.Add(Mesh);
            if (Fields[0].StartsWith(TEXT("Forest")))
                Voxel::Add(Mesh,TEXT("Medieval/GrassGround"))->SetVisibility(false);
        }
        if (Fields[4]==TEXT("1"))
        {
            auto* Pane = Voxel::Add(Mesh,Name+TEXT("Glow"));
            Pane->SetMaterial(0,Glow);
            Lights.Add(Pane);
        }
        if (Fields[0]==TEXT("LampPost"))
        {
            auto* Light = NewObject<UPointLightComponent>(Town);
            Light->SetupAttachment(Mesh);
            Light->SetRelativeLocation(FVector(-58,0,168));
            Light->SetLightColor(FLinearColor(1,.52,.15));
            Light->SetIntensity(2600);
            Light->SetAttenuationRadius(480);
            Light->SetCastShadows(false);
            Light->RegisterComponent();
            Lights.Add(Light);
        }
    }
    LoadRooms(Root,Glow);
    Voxel::Barriers(Root,TEXT("Medieval/collision.txt"));
    Sun = NewObject<UDirectionalLightComponent>(Town);
    Sun->SetupAttachment(Root);
    Sun->SetRelativeRotation(FRotator(-52,33,0));
    Sun->RegisterComponent();
    Sky = NewObject<UExponentialHeightFogComponent>(Town);
    Sky->SetupAttachment(Root);
    Sky->SetStartDistance(14500);
    Sky->SetFogHeightFalloff(.001f);
    Sky->RegisterComponent();

    bAutoManageActiveCameraTarget = false;
    Walker = GetWorld()->SpawnActor<AHeir>(FVector(0,0,103),FRotator::ZeroRotator);
    check(Walker);
    Walker->bCreating = false;
    auto* Look = NewObject<UHeirSave>(Walker);
    Look->StartKit();
    Walker->Dress(*Look);
    Walker->InitAttackEffects(Root);
    Skill = Look->Gear().Skill;
    Walker->GetCharacterMovement()->MaxStepHeight = 30;
    Walker->GetCharacterMovement()->bOrientRotationToMovement = true;
    Possess(Walker);
    MapCamera = GetWorld()->SpawnActor<ACameraActor>();
    MapCamera->GetCameraComponent()->SetConstraintAspectRatio(false);
    MapCamera->GetCameraComponent()->SetFieldOfView(57);
    SetNight(false);
    UpdateView(0);
    SetViewTarget(MapCamera);
    SetInputMode(FInputModeGameOnly());
}

void AMedievalMap::LoadRooms(USceneComponent* Root, UMaterialInterface* Glow)
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Medieval/rooms.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> Fields;
        if (Row.ParseIntoArrayWS(Fields)<13) continue;
        const int32 FireStart = 13+2*FCString::Atoi(*Fields[12]);
        if (FireStart<13 || FireStart>Fields.Num() || (Fields.Num()-FireStart)%4) continue;
        auto Point = [&](int32 I) { return FVector(FCString::Atod(*Fields[I]),FCString::Atod(*Fields[I+1]),0); };
        auto& Room = Rooms.AddDefaulted_GetRef();
        Room.Name = Fields[0];
        Room.Door = Point(1);
        Room.Facing = FRotator(0,FCString::Atod(*Fields[3]),0);
        Room.Center = Point(4);
        Room.Level = FCString::Atoi(*Fields[11]);
        Room.Station = Room.Center+Point(6);
        for (int32 I=13; I<FireStart; I+=2) Room.Beds.Add(Room.Center+Point(I));
        Room.Title = Fields[8].Replace(TEXT("_"),TEXT(" "));
        Room.Action = Fields[9].Replace(TEXT("_"),TEXT(" "));
        Room.Undo = Fields[10].Replace(TEXT("_"),TEXT(" "));
        const FString Path = TEXT("Medieval/")+Room.Name;
        Room.Mesh = Voxel::Add(Root,Path+TEXT("Room"),Room.Center);
        Room.Glow = Voxel::Add(Room.Mesh,Path+TEXT("RoomGlow"));
        Room.Glow->SetMaterial(0,Glow);
        if (Room.Name!=TEXT("Cottage"))
            Room.Result = Voxel::Add(Room.Mesh,Path+TEXT("Result"));
        auto Light = [&](FVector Offset, FLinearColor Color, float Intensity, float Radius) {
            auto* Lamp = NewObject<UPointLightComponent>(Root->GetOwner());
            Lamp->SetupAttachment(Room.Mesh);
            Lamp->SetRelativeLocation(Offset);
            Lamp->SetLightColor(Color);
            Lamp->SetIntensity(Intensity);
            Lamp->SetAttenuationRadius(Radius);
            Lamp->SetCastShadows(false);
            Lamp->RegisterComponent();
            return Lamp;
        };
        Room.Lantern = Light(FVector(205,0,263),FLinearColor(1,.56,.27),18500,850);
        Room.bSwitchableFire = Room.Name==TEXT("Blacksmith") || Room.Name==TEXT("RoundTower");
        if (Room.bSwitchableFire) Room.Result->SetMaterial(0,Glow);
        for (int32 I=FireStart; I<Fields.Num(); I+=4)
        {
            const FVector Base = Point(I)+FVector(0,0,FCString::Atod(*Fields[I+2]));
            const double Scale = FCString::Atod(*Fields[I+3]);
            auto* Flame = Voxel::Add(Room.Mesh,TEXT("Medieval/HearthFlame"),Base);
            Flame->SetRelativeScale3D(FVector(Scale,1,Scale));
            Flame->SetMaterial(0,Glow);
            Flame->SetCastShadow(false);
            if (FlameSource.IsEmpty() && Flame->GetNumSections())
                for (const auto& Vertex : Flame->GetProcMeshSection(0)->ProcVertexBuffer)
                    FlameSource.Add(Vertex.Position);
            Room.Flames.Add(Flame);
            Room.Firelights.Add(Light(Base+FVector(-77,0,55),FLinearColor(1,.27,.055),9500,505));
        }
        Room.Mesh->SetVisibility(false,true);
    }
}

void AMedievalMap::ShowRoom()
{
    for (int32 I=0; I<Rooms.Num(); ++I)
    {
        auto& Room = Rooms[I];
        const bool bHere = Indoors() && I==RoomIndex;
        Room.Mesh->SetVisibility(bHere);
        Room.Glow->SetVisibility(bHere && bNight);
        Room.Lantern->SetVisibility(bHere && bNight);
        if (Room.Result) Room.Result->SetVisibility(bHere && Room.bActive);
        const bool bBurning = bHere && (!Room.bSwitchableFire || Room.bActive);
        for (auto& Flame : Room.Flames) Flame->SetVisibility(bBurning);
        for (auto& Light : Room.Firelights) Light->SetVisibility(bBurning);
    }
}

void AMedievalMap::AnimateFire()
{
    if (!Indoors() || FlameSource.IsEmpty()) return;
    auto& Room = Rooms[RoomIndex];
    if (Room.Flames.IsEmpty() || !Room.Flames[0]->IsVisible()) return;
    FlameFrame.SetNumUninitialized(FlameSource.Num());
    for (int32 I=0; I<Room.Flames.Num(); ++I)
    {
        const double T = GetWorld()->GetTimeSeconds()+I*3.71;
        const double Flicker = .13*FMath::Sin(T*11)+.09*FMath::Sin(T*19.7);
        Room.Firelights[I]->SetIntensity(9500*(1+Flicker));
        // VXM boxes are twelve triangles. Move all corners together to keep the voxel edges crisp.
        for (int32 V=0; V+35<FlameSource.Num(); V+=36)
        {
            const FVector P = FlameSource[V];
            FVector Offset;
            if (P.Z>154)
            {
                const double Age = FMath::Frac(T*(.79+.18*FMath::Cos(double(V)))+V*.043);
                Offset = FVector(FMath::Sin(T*5+V)*11,Age*26*FMath::Sin(T*3+V),28+Age*174-P.Z);
            }
            else
            {
                const double H = FMath::Max(0.,P.Z/140.);
                Offset = H*FVector(6*FMath::Sin(T*7+H*5),17*FMath::Sin(T*5-H*6),
                                   68*Flicker+9*FMath::Sin(T*9+.09*P.Y));
            }
            for (int32 J=0; J<36; ++J)
                FlameFrame[V+J] = FlameSource[V+J]+Offset;
        }
        Room.Flames[I]->UpdateMeshSection(0,FlameFrame,{},{},{},{});
    }
}

int32 AMedievalMap::NearbyDoor() const
{
    if (bFlight) return INDEX_NONE;
    const auto Here = Walker->GetActorLocation();
    if (Indoors())
    {
        const auto& Room = Rooms[RoomIndex];
        const auto Offset = Here-Room.Center;
        if (Room.Level>1) return INDEX_NONE;
        return Offset.X>=(Room.Level ? 637 : 187) && FMath::Abs(Offset.Y)<124 ? RoomIndex : INDEX_NONE;
    }
    for (int32 I=0; I<Rooms.Num(); ++I)
    {
        if (Rooms[I].Level>1) continue;
        const auto Offset = Rooms[I].Facing.UnrotateVector(Here-Rooms[I].Door);
        if (Offset.X<=0 && Offset.X>=-218 && FMath::Abs(Offset.Y)<130) return I;
    }
    return INDEX_NONE;
}

void AMedievalMap::CheckStairs()
{
    if (!Indoors()) return;
    const auto& Room = Rooms[RoomIndex];
    if (!Room.Level) return;
    const auto Local = Walker->GetActorLocation()-Room.Center;
    if (Local.X<430 || Local.X>760 || FMath::Abs(FMath::Abs(Local.Y)-1040)>112) return;
    const int32 Direction = Local.Y>0 ? 1 : -1;
    const int32 Next = RoomIndex+Direction;
    if (!Rooms.IsValidIndex(Next) || Rooms[Next].Level!=Room.Level+Direction || Rooms[Next].Level==0) return;
    RoomIndex = Next;
    Travel(Rooms[Next].Center+FVector(0,-Direction*814,0),FRotator(0,180,0));
    ShowRoom();
}

bool AMedievalMap::AtStation() const
{
    if (!Indoors()) return false;
    const auto& Room = Rooms[RoomIndex];
    return Room.Result ? FVector::Dist2D(Walker->GetActorLocation(),Room.Station)<221 : AtBed();
}

bool AMedievalMap::AtBed() const
{
    return Indoors() && Rooms[RoomIndex].Beds.ContainsByPredicate([this](FVector Bed) {
        return FVector::Dist2D(Walker->GetActorLocation(),Bed)<216;
    });
}

FString AMedievalMap::Prompt() const
{
    const int32 Door = NearbyDoor();
    if (Door!=INDEX_NONE)
        return Indoors() ? TEXT("E   Go outside") : TEXT("E   Enter ")+(Rooms[Door].Level ? FString(TEXT("the keep")) : Rooms[Door].Title);
    if (!Indoors()) return FString();
    if (AtBed()) return bNight ? TEXT("E   Rest until dawn") : TEXT("E   Rest until dusk");
    const auto& Room = Rooms[RoomIndex];
    const bool bActive = Room.Result ? Room.bActive : !bNight;
    const FString Action = bActive ? Room.Undo : Room.Action;
    if (AtStation()) return TEXT("E   ")+Action;
    if (Room.Level)
    {
        const auto Local = Walker->GetActorLocation()-Room.Center;
        const FString Floor = FString::Printf(TEXT("Keep   %d / 4    %s"),Room.Level,*Room.Title);
        if (Local.Y>860 && Room.Level<4) return Floor+TEXT("    |    Walk up to ")+Rooms[RoomIndex+1].Title;
        if (Local.Y<-860 && Room.Level>1) return Floor+TEXT("    |    Walk down to ")+Rooms[RoomIndex-1].Title;
        return Floor+TEXT("    |    ")+Action+(Room.Station.Y<Room.Center.Y ? TEXT(" on the left") : TEXT(" on the right"));
    }
    return Room.Title+TEXT("    |    ")+Action+(Room.Station.Y<Room.Center.Y ? TEXT(" on the left") : TEXT(" on the right"));
}

void AMedievalMap::Travel(FVector Position, FRotator Facing)
{
    Attack = {};
    Walker->GetCharacterMovement()->StopMovementImmediately();
    Walker->ConsumeMovementInputVector();
    Walker->SetActorLocationAndRotation(Position+FVector(0,0,103),Facing,false,nullptr,ETeleportType::TeleportPhysics);
}

void AMedievalMap::Use()
{
    const int32 Door = NearbyDoor();
    if (Door!=INDEX_NONE)
    {
        const auto& Room = Rooms[Door];
        if (Indoors())
        {
            RoomIndex = INDEX_NONE;
            Travel(Room.Door-Room.Facing.Vector()*154,Room.Facing+FRotator(0,180,0));
        }
        else
        {
            RoomIndex = Door;
            RoomZoom = 1;
            Travel(Room.Center+FVector(Room.Level ? 510 : 140,0,0),FRotator(0,180,0));
        }
        ShowRoom();
    }
    else if (AtBed()) SetNight(!bNight);
    else if (AtStation())
    {
        auto& Room = Rooms[RoomIndex];
        Room.bActive = !Room.bActive;
        ShowRoom();
    }
}

void AMedievalMap::SetNight(bool bDark)
{
    bNight = bDark;
    auto& Settings = MapCamera->GetCameraComponent()->PostProcessSettings;
    Settings.bOverride_AutoExposureBias = true;
    Settings.AutoExposureBias = bDark ? -.65f : -.15f;
    Sun->SetIntensity(bDark ? 1.1f : 4.f);
    Sun->SetLightColor(bDark ? FLinearColor(.32,.44,1) : FLinearColor(1,.95,.86));
    Sky->SetFogInscatteringColor(bDark ? FLinearColor(.017,.026,.072) : FLinearColor(.48,.68,.94));
    for (const auto& Light : Lights) Light->SetVisibility(bDark);
    ShowRoom();
}

void AMedievalMap::UpdateView(float Delta)
{
    float X,Y;
    GetInputMouseDelta(X,Y);
    const auto Key = [this](FKey K) { return IsInputKeyDown(K) ? 1.f : 0.f; };
    const float Forward = FMath::Clamp(Key(EKeys::W)+Key(EKeys::Up)-Key(EKeys::S)-Key(EKeys::Down),-1.f,1.f);
    const float Right = FMath::Clamp(Key(EKeys::D)+Key(EKeys::Right)-Key(EKeys::A)-Key(EKeys::Left),-1.f,1.f);
    const float Vertical = Key(bFlight ? EKeys::E : EKeys::T)-Key(EKeys::Q);
    const bool bFast = IsInputKeyDown(EKeys::LeftShift);
    const float Scroll = GetInputAnalogKeyState(EKeys::MouseWheelAxis);
    FRotator Angle = bFlight ? MapCamera->GetActorRotation() : Orbit;
    if (bFlight || IsInputKeyDown(EKeys::RightMouseButton))
    {
        Angle.Yaw += X*.22f;
        Angle.Pitch = FMath::Clamp(Angle.Pitch+Y*.22,-87.,bFlight ? 87. : -10.);
    }
    if (bFlight)
    {
        const FVector Motion = Angle.RotateVector(FVector(Forward,Right,0))+FVector(0,0,Vertical);
        FVector Location = MapCamera->GetActorLocation()+Motion.GetClampedToMaxSize(1)*Delta*(bFast ? 2300 : 810);
        Location += Angle.Vector()*Scroll*120;
        Location.Z = FMath::Clamp(Location.Z,35.,13000.);
        MapCamera->SetActorLocationAndRotation(Location,Angle);
    }
    else
    {
        if (Indoors())
        {
            const auto& Room = Rooms[RoomIndex];
            Angle = FRotator(-47,0,0);
            RoomZoom = FMath::Clamp(RoomZoom-Scroll*.08f,.52f,1.f);
            int32 Width, Height;
            GetViewportSize(Width,Height);
            const double Range = FMath::Max(1790.,1140.*Width/FMath::Max(1,Height))*(Room.Level ? 1.99 : 1.);
            const FVector Focus = FMath::Lerp(Walker->GetActorLocation(),Rooms[RoomIndex].Center+FVector(10,0,88),
                                              (RoomZoom-.52f)/.48f);
            MapCamera->SetActorLocationAndRotation(Focus-Angle.Vector()*Range*RoomZoom,Angle);
        }
        else
        {
            Angle.Yaw += Vertical*Delta*95;
            Orbit = Angle;
            Distance = FMath::Clamp(Distance-Scroll*130,400.f,4800.f);
            MapCamera->SetActorLocationAndRotation(Walker->GetActorLocation()-Angle.Vector()*Distance,Angle);
        }
        Walker->GetCharacterMovement()->MaxWalkSpeed = bFast ? 555 : 300;
        Walker->AddMovementInput(FRotator(0,Angle.Yaw,0).RotateVector(FVector(Forward,Right,0)).GetClampedToMaxSize(1));
    }
    for (const auto& Part : Scenery)
    {
        const FVector Start = Walker->GetActorLocation(), End = MapCamera->GetActorLocation();
        const FVector ToBuilding = Part->GetComponentLocation()-Start;
        const bool bBetween = ToBuilding.X*(End.X-Start.X)+ToBuilding.Y*(End.Y-Start.Y)>0;
        const bool bBlocked = !bFlight && bBetween && FMath::LineBoxIntersection(Part->Bounds.GetBox(),Start,End,End-Start);
        Part->SetVisibility(!bBlocked);
        for (const auto& Child : Part->GetAttachChildren())
            Child->SetVisibility(Part->Bounds.GetBox().Min.Z<0 ? bBlocked : !bBlocked && bNight);
    }
}

void AMedievalMap::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!MapCamera) return;
    if (WasInputKeyJustPressed(EKeys::F))
    {
        if (Indoors())
            MapCamera->SetActorLocationAndRotation(Rooms[RoomIndex].Door-Orbit.Vector()*Distance,Orbit);
        bFlight = !bFlight;
        ShowRoom();
    }
    if (WasInputKeyJustPressed(EKeys::M))
    {
        bFlight = true;
        ShowRoom();
        const FRotator Overview(-35,-45,0);
        int32 Width, Height;
        GetViewportSize(Width,Height);
        const double Range = FMath::Max(11700.,7320.*Width/FMath::Max(1,Height));
        MapCamera->SetActorLocationAndRotation(FVector(800,1200,-660)-Overview.Vector()*Range,Overview);
    }
    CheckStairs();
    if (!bFlight && WasInputKeyJustPressed(EKeys::E)) Use();
    if (WasInputKeyJustPressed(EKeys::N)) SetNight(!bNight);
    if (WasInputKeyJustPressed(EKeys::H)) bHelp = !bHelp;
    AnimateFire();
    if (!bFlight)
    {
        if (WasInputKeyJustPressed(EKeys::R) && Attack.Impact<=0) Walker->ToggleWeapon();
        if ((WasInputKeyJustPressed(EKeys::SpaceBar) || WasInputKeyJustPressed(EKeys::LeftMouseButton)) &&
            Attack.Attack(Skill))
            Walker->StartAttack(Skill);
    }
    Attack.Advance(Delta);
    Walker->GetCharacterMovement()->bOrientRotationToMovement = Attack.Impact<=0;
    Walker->AnimateAttack(Delta,Attack,Skill);
    UpdateView(Delta);
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke"))) Smoke();
#endif
}

void AMedievalHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Map = Cast<AMedievalMap>(PlayerOwner);
    if (!Map || !Map->bHelp || !Canvas) return;
    const float Scale = Canvas->SizeX/1440.f;
    const FString Help = Map->bFlight ?
        TEXT("Flight     WASD   Move     Mouse   Look     Q / E   Down / up     Shift   Fast     F   Walk     M   Map     N   Day / night     H   Hide") :
        Map->Indoors() ? TEXT("WASD  Walk    Click / Space  Attack    R  Draw / stow    E  Use / exit    Scroll  Zoom    F  Fly outside    M  Map    N  Day / night    H  Hide") :
        TEXT("WASD  Walk    Shift  Run    Click / Space  Attack    R  Draw / stow    E  Enter    Q / T  Orbit    Right drag  Look    Scroll  Zoom    F  Fly    M  Map    N  Day / night    H  Hide");
    float W,H;
    const FString Prompt = Map->Prompt();
    if (!Prompt.IsEmpty())
    {
        GetTextSize(Prompt,W,H,nullptr,Scale*1.55f);
        DrawRect(FLinearColor(.025,.018,.012,.90),(Canvas->SizeX-W)/2-19*Scale,28*Scale,W+38*Scale,H+22*Scale);
        DrawText(Prompt,FLinearColor(1,.81,.45),(Canvas->SizeX-W)/2,39*Scale,nullptr,Scale*1.55f);
    }
    GetTextSize(Help,W,H,nullptr,Scale*1.25f);
    DrawRect(FLinearColor(.008,.01,.02,.78),(Canvas->SizeX-W)/2-18*Scale,Canvas->SizeY-63*Scale,W+36*Scale,H+22*Scale);
    DrawText(Help,FLinearColor::White,(Canvas->SizeX-W)/2,Canvas->SizeY-52*Scale,nullptr,Scale*1.25f);
}

#if !UE_BUILD_SHIPPING
void AMedievalMap::Smoke()
{
    auto Key = [this](const FKey& Button, EInputEvent Event) {
        InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,
            FInputDeviceId::CreateFromInternalId(0),Button,Event,FPlatformTime::Cycles64()));
    };
    auto Tap = [&](const FKey& Button) { Key(Button,IE_Pressed); Key(Button,IE_Released); };
    const FVector Here = Walker->GetActorLocation();
    const float Time = GetWorld()->GetTimeSeconds();
    const int32 Tour = 8+Rooms.Num()*11;
    if (Time>120)
    {
        UE_LOG(LogTemp,Error,TEXT("Medieval step %d stalled at %s"),Step,*Here.ToString());
        FPlatformMisc::RequestExitWithStatus(false,1);
        return;
    }
    if (Step==0 && Time>2)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("MedievalWalk.png"),true,false);
        Tap(EKeys::R);
        Key(EKeys::LeftShift,IE_Pressed);
        Key(EKeys::W,IE_Pressed);
        Step++;
    }
    else if (Step==1 && Here.X>1910)
    {
        check(!Walker->IsWeaponStowed() && Attack.Recovery==0 && Orbit.Yaw==0);
        Tap(EKeys::SpaceBar);
        Key(EKeys::W,IE_Released);
        Walker->GetCharacterMovement()->StopMovementImmediately();
        Walker->SetActorLocation(FVector(0,1600,103));
        Key(EKeys::D,IE_Pressed);
        Step++;
    }
    else if (Step==2 && Attack.Impact>0)
    {
        check(!Attack.HasTarget);
        Step++;
    }
    else if (Step==3 && Here.Y>2330 && Here.Z>193)
    {
        Tap(EKeys::R);
        FScreenshotRequest::RequestScreenshot(TEXT("MedievalBridge.png"),true,false);
        Step++;
    }
    else if (Step==4 && Here.Y>3150 && Here.Z<110)
    {
        check(Walker->IsWeaponStowed());
        Key(EKeys::D,IE_Released);
        Tap(EKeys::F);
        Tap(EKeys::N);
        Key(EKeys::E,IE_Pressed);
        Step++;
    }
    else if (Step==5 && bFlight && bNight && MapCamera->GetActorLocation().Z>2300)
    {
        Key(EKeys::E,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        FScreenshotRequest::RequestScreenshot(TEXT("MedievalFly.png"),true,false);
        Tap(EKeys::M);
        Tap(EKeys::N);
        Step++;
    }
    else if (Step==6 && bFlight && !bNight && MapCamera->GetActorLocation().Z>5500)
    {
        FScreenshotRequest::RequestScreenshot(TEXT("MedievalOverview.png"),true,false);
        Tap(EKeys::F);
        Step++;
    }
    else if (Step==7 && !bFlight && Rooms.Num()==15)
    {
        Key(EKeys::LeftShift,IE_Pressed);
        Step++;
    }
    else if (Step>=8 && Step<Tour)
    {
        const int32 Index = (Step-8)/11;
        const int32 Phase = (Step-8)%11;
        const auto& Room = Rooms[Index];
        if (Room.Level>1)
        {
            Step+=11;
            return;
        }
        const bool bActive = Room.Result ? Room.Result->IsVisible() : bNight;
        const bool bLeft = Room.Station.Y<Room.Center.Y;
        const bool bBack = Room.Station.X<Room.Center.X+(Room.Level ? 510 : 140);
        const FKey Longitudinal = bBack ? EKeys::S : EKeys::W;
        const FKey AcrossKey = bLeft ? EKeys::A : EKeys::D;
        const FKey Return = bLeft ? EKeys::D : EKeys::A;
        auto Stop = [&](FKey K) {
            Key(K,IE_Released);
            Walker->GetCharacterMovement()->StopMovementImmediately();
            Walker->ConsumeMovementInputVector();
        };
        if (Phase==0 && RoomIndex==INDEX_NONE && (!Index || NearbyDoor()==Index-1 || Rooms[Index-1].Level==4))
            Travel(Room.Door-Room.Facing.Vector()*154,Room.Facing);
        else if (Phase==1 && NearbyDoor()==Index && Here.Z>95)
            Tap(EKeys::E);
        else if (Phase==2 && RoomIndex==Index && Room.Mesh->IsVisible())
            Key(Longitudinal,IE_Pressed);
        else if (Phase==3 && FMath::Abs(Here.X-Room.Station.X)<28)
        {
            Stop(Longitudinal);
            Key(AcrossKey,IE_Pressed);
        }
        else if (Phase==4 && AtStation() && NearbyDoor()==INDEX_NONE)
        {
            Stop(AcrossKey);
            Tap(EKeys::E);
        }
        else if (Phase==5 && bActive)
        {
            FScreenshotRequest::RequestScreenshot(TEXT("Inside")+Room.Name+TEXT(".png"),true,false);
            Tap(EKeys::M);
        }
        else if (Phase==6 && bFlight && !Room.Mesh->IsVisible())
            Tap(EKeys::F);
        else if (Phase==7 && Indoors() && bActive)
            Tap(EKeys::E);
        else if (Phase==8 && !bActive && AtStation())
            Key(Return,IE_Pressed);
        else if (Phase==9 && FMath::Abs(Here.Y-Room.Center.Y)<28)
        {
            Stop(Return);
            Key(EKeys::W,IE_Pressed);
        }
        else if (Phase==10 && NearbyDoor()==Index)
        {
            Stop(EKeys::W);
            Tap(EKeys::E);
        }
        else return;
        if (Phase==10) UE_LOG(LogTemp,Display,TEXT("Explored %s"),*Room.Name);
        Step++;
    }
    else if (Step>=Tour)
    {
        const int32 Hall = Rooms.IndexOfByPredicate([](const auto& R){ return R.Level==1; });
        if (Hall==INDEX_NONE) return;
        const int32 Stage = Step-Tour;
        if (Stage==0 && NearbyDoor()==Rooms.Num()-1)
            Travel(Rooms[Hall].Door-FVector(154,0,0),FRotator::ZeroRotator);
        else if (Stage==1 && NearbyDoor()==Hall) Tap(EKeys::E);
        else if (Stage>=2 && Stage<26)
        {
            const int32 Leg = (Stage-2)/4;
            const int32 Direction = Leg<3 ? 1 : -1;
            const int32 From = Hall+(Leg<3 ? Leg : 6-Leg);
            const auto& To = Rooms[From+Direction];
            const int32 Phase = (Stage-2)%4;
            if (Phase==0 && RoomIndex==From)
            {
                Travel(Rooms[From].Center+FVector(0,1040*Direction,0),FRotator::ZeroRotator);
                Key(EKeys::W,IE_Pressed);
            }
            else if (Phase==1 && RoomIndex==From+Direction && To.Mesh->IsVisible())
            {
                Key(EKeys::W,IE_Released);
                Travel(To.Station-FVector(183,0,0),FRotator::ZeroRotator);
                UE_LOG(LogTemp,Display,TEXT("Stairs reached %s"),*To.Name);
            }
            else if (Phase==2 && AtStation() && FMath::Abs(Here.Z-To.Center.Z-103)<5)
                Tap(EKeys::E);
            else if (Phase==3 && To.Result->IsVisible())
            {
                FScreenshotRequest::RequestScreenshot(TEXT("Inside")+To.Name+TEXT(".png"),true,false);
                Tap(EKeys::E);
            }
            else return;
        }
        else if (Stage==26 && RoomIndex==Hall)
            Travel(Rooms[Hall].Center+FVector(700,0,0),FRotator::ZeroRotator);
        else if (Stage==27 && NearbyDoor()==Hall) Tap(EKeys::E);
        else if (Stage>=28 && Stage<=39)
        {
            const auto* Tavern = Rooms.FindByPredicate([](const auto& R){ return R.Name==TEXT("Tavern"); });
            if (!Tavern || RoomIndex!=INDEX_NONE || (Stage==28 && NearbyDoor()!=Hall)) return;
            const bool bFront = Stage<34;
            if (Stage==28 || Stage==34)
                Travel(Tavern->Door+FVector(bFront ? -60 : 725,0,0),FRotator::ZeroRotator);
            if (Stage==33 || Stage==39)
            {
                const auto* Building = Scenery.FindByPredicate([&](const auto& Part) {
                    return Part->GetComponentLocation().Equals(Tavern->Door+FVector(300,0,0),1.);
                });
                if (!Building || (*Building)->IsVisible()!=bFront) return;
                FScreenshotRequest::RequestScreenshot(bFront ? TEXT("TavernFront.png") : TEXT("TavernBehind.png"),true,false);
            }
        }
        else if (Stage==40)
        {
            UE_LOG(LogTemp,Display,TEXT("CYRADIL MEDIEVAL PASS"));
            FPlatformMisc::RequestExit(false);
        }
        else return;
        Step++;
    }
}
#endif
