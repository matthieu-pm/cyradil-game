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

namespace
{
struct FDungeonStyle
{
    const TCHAR* Name;
    const TCHAR* Lamp;
    const TCHAR* Sky;
    const TCHAR* Fill;
};
constexpr FDungeonStyle Styles[] = {
    {TEXT("Desert"),TEXT("ffb64d"),TEXT("ffdda3"),TEXT("67e8ed")},
    {TEXT("Forest"),TEXT("b7ff68"),TEXT("83bca6"),TEXT("ffe282")},
    {TEXT("Mountain"),TEXT("ff9839"),TEXT("aecbff"),TEXT("78dfff")},
    {TEXT("Mine"),TEXT("ff8638"),TEXT("80739e"),TEXT("55cfff")},
    {TEXT("Tomb"),TEXT("43ffe1"),TEXT("876fa9"),TEXT("cb75ff")}
};

FVector RoomCenter(int C, int Height)
{
    return FVector(C/Dungeon::Width*Dungeon::Pitch,(C%Dungeon::Width-Dungeon::Start)*Dungeon::Pitch,Height);
}

FVector Axis(int D)
{
    return FVector(Dungeon::North[D],Dungeon::East[D],0);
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

    const auto& Style = Styles[ThemeIndex];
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
    auto Beacon = [&](FVector P) {
        Add(Prefix+TEXT("Beacon"),P);
        Add(Prefix+TEXT("Glow"),P,0,1,TEXT("Glow"));
        Block(P,60,60,150);
        Light(P+FVector(0,0,180),490,535,Style.Lamp);
    };

    Add(TEXT("Pit"),FVector(3000,0,0));
    TreasureCount = 0;
    for (int C=0; C<Dungeon::Count; ++C)
    {
        const auto& Room = Plan[C];
        if (!Room.Mask) continue;
        const FVector P = RoomCenter(C,Room.Height);
        const int Variant = Room.Style;
        Light(P+FVector(0,0,380),980,830,Style.Fill);
        if (Room.Pit)
        {
            for (int S : {-1,1})
            {
                Block(P+FVector(300*S,0,-38),300,900,38);
                Block(P+FVector(0,300*S,-38),300,300,38);
            }
            Add(Prefix+TEXT("PitRim"),P);
            Light(P-FVector(0,0,105),740,430,Style.Lamp);
        }
        else Block(P-FVector(0,0,38),Dungeon::RoomSize,Dungeon::RoomSize,38);
        for (int X=-375; X<=375; X+=150)
            for (int Y=-375; Y<=375; Y+=150)
            {
                if (Room.Pit && FMath::Abs(X)<150 && FMath::Abs(Y)<150) continue;
                const bool Border = FMath::Abs(X)==375 || FMath::Abs(Y)==375;
                const int Tile = Border || (X+2*Y+Variant)%7==0 ? 1 : 0;
                Add(Prefix+TEXT("Floor")+FString::FromInt(Tile),P+FVector(X,Y,0),90*((X-Y)/150%4));
            }
        for (int X=-300; X<=300; X+=300)
            for (int Y=-300; Y<=300; Y+=300)
                if (X || Y) Add(Prefix+TEXT("Foundation"),P+FVector(X,Y,-38));
        if (!Room.Pit && !Room.Trap) Add(Prefix+TEXT("Floor2"),P+FVector(0,0,3));
        for (int D=0; D<4; ++D)
        {
            const FVector N = Axis(D), E = Axis((D+1)%4);
            const FVector Edge = P+N*450;
            const FVector Corner = P+(N+E)*420;
            Add(Prefix+TEXT("Pier"),Corner);
            Block(Corner,65,65,330);
            for (int J=-1; J<=1; ++J)
            {
                if (J==0 && Room.Open(D)) continue;
                const FVector Wall = Edge+E*(300*J);
                if ((Theme==Dungeon::ETheme::Mountain && (D==2 || (D+Variant)%3==0)) ||
                    (Theme==Dungeon::ETheme::Forest && (D==2 || (Variant+D+J)%4==0)))
                {
                    Add(Prefix+TEXT("Rail"),Wall,90*D);
                    Block(Wall,30,300,100,D);
                    continue;
                }
                const int Type = J==0 ? 1 : (Variant+D+J+1)%3;
                Add(Prefix+TEXT("Wall")+FString::FromInt(Type),Wall,90*D);
                Block(Wall,Type==2 ? 110 : 62,300,330,D);
            }
            if (!Room.Open(D)) continue;
            Add(Prefix+TEXT("Arch"),Edge,90*D);
            for (int S : {-1,1}) Block(Edge+E*(125*S),65,50,300,D);
            if (D>=2) continue;
            const auto& Other = Plan[Dungeon::Neighbor(C,D)];
            const int Delta = Other.Height-Room.Height;
            const int Up = Delta<0 ? D+2 : D;
            const FVector Along = Axis(Up);
            const FVector Low = Delta<0 ? Edge+N*600+FVector(0,0,Delta) : Edge;
            if (Delta)
            {
                Add(Prefix+TEXT("Stairs"),Low+Along*150,90*Up);
                for (int I=0; I<10; ++I)
                    Block(Low+Along*(15+30*I)-FVector(0,0,42),30,300,42+12*(I+1),Up);
            }
            const bool Tunnel = (Variant+D)%3==0 || Theme==Dungeon::ETheme::Mine;
            for (int I=Delta ? 1 : 0; I<2; ++I)
            {
                const FVector Mid = Low+Along*(150+300*I)+FVector(0,0,FMath::Abs(Delta));
                Add(Prefix+TEXT("Bridge"),Mid,90*Up);
                Block(Mid-FVector(0,0,42),300,300,42,Up);
                for (int S : {-1,1})
                    Add(Prefix+(Tunnel ? TEXT("Wall0") : TEXT("Rail")),Mid+E*(S*140),90*(D+S));
            }
            for (int S : {-1,1}) Block(Low+Along*300+E*(S*144),600,22,450,D);
            Light(Low+Along*300+FVector(0,0,320),520,590,Style.Lamp);
        }
        for (int S : {-1,1})
        {
            if (Room.Pit)
            {
                Beacon(P+FVector(310*S,310,0));
                Add(Prefix+TEXT("Pier"),P+FVector(310*S,-310,0));
                Block(P+FVector(310*S,-310,0),70,70,330);
                continue;
            }
            const int Turn = C==Dungeon::Start || Room.Treasure ? 0 : Variant%4;
            const FVector Side = Axis((Turn+1)%4)*S;
            Beacon(P+Axis(Turn)*287+Side*148);
            const int Prop = S<0 || Theme==Dungeon::ETheme::Tomb ? 0 : 1+Variant%2;
            const FVector At = P+Axis(Turn)*275+Side*290;
            Add(Prefix+TEXT("Prop")+FString::FromInt(Prop),At,90*Turn);
            Block(At,130,110,175,Turn);
            if (Theme==Dungeon::ETheme::Mine || Theme==Dungeon::ETheme::Tomb)
                Light(At+FVector(0,0,165),210,330,Style.Fill);
            const FVector Back = P-Axis(Turn)*280+Side*285;
            if (Theme==Dungeon::ETheme::Mine && S<0)
            {
                Add(TEXT("Rails1"),Back,90*Turn);
                Add(TEXT("Cart1"),Back+FVector(0,0,16),90*Turn);
            }
            else if (Room.Trap)
            {
                Add(Prefix+TEXT("Pier"),Back);
            }
            else
            {
                const int Detail = S<0 ? 1+Variant%2 : 2-Variant%2;
                Add(Prefix+TEXT("Prop")+FString::FromInt(Detail),Back,90*Turn);
            }
            Block(Back,130,110,135,Turn);
        }
        if (Room.Treasure)
        {
            const FVector At = P+FVector(0,220,0);
            Add(TEXT("Chest90"),At);
            Add(TEXT("Lid90"),At+FVector(36,0,72*.59),0,1,TEXT("Lid"));
            Block(At,72,90,72);
            ++TreasureCount;
        }
        if (Room.Trap)
        {
            Add(TEXT("Plate"),P+FVector(0,0,5));
            Add(TEXT("Spikes"),P+FVector(0,0,11),0,1,TEXT("Trap"));
        }
        if (C==Dungeon::Start)
        {
            const FVector At = P+FVector(70,-156,0);
            Add(TEXT("Rubble60"),At);
            Add(TEXT("Switch"),At+FVector(0,0,63),0,1,TEXT("Lever"));
            Block(At,65,65,60);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Dungeon %s seed %d, %d chests"),Style.Name,Seed,TreasureCount);
}

void ADungeonController::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    FString ThemeName;
    if (FParse::Value(FCommandLine::Get(),TEXT("DungeonTheme="),ThemeName))
    {
        for (int I=0; I<UE_ARRAY_COUNT(Styles); ++I)
            if (ThemeName.Equals(Styles[I].Name,ESearchCase::IgnoreCase)) ThemeIndex = I;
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
    if (Controller->ThemeIndex!=INDEX_NONE && Controller->Hero)
    {
        constexpr float Gap = 31, X0 = 53, Y0 = 198;
        const FLinearColor Gold(1,.72f,.24f), Ink(.014f,.012f,.026f,.86f);
        DrawRect(Ink,20,20,190,232);
        DrawText(FString::Printf(TEXT("%s    /    %d"),Styles[Controller->ThemeIndex].Name,Controller->Seed),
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
                    return Item.Action==TEXT("Lid") && FVector::Dist2D(Item.Pivot,RoomCenter(C,0))<450;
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
            FScreenshotRequest::RequestScreenshot(FString(Styles[ThemeIndex].Name)+TEXT(".png"),true,false);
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
            FScreenshotRequest::RequestScreenshot(FString(Styles[ThemeIndex].Name)+TEXT("Chest.png"),true,false);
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
                    Hero->SetActorLocation(RoomCenter(C,Plan[C].Height+105));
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
        UE_LOG(LogTemp,Display,TEXT("CYRADIL DUNGEON PASS %s"),Styles[ThemeIndex].Name);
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
