#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Monster.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "EngineUtils.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "ProceduralMeshComponent.h"
#include "Voxel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Misc/FileHelper.h"
#include "RHI.h"
#include "UnrealClient.h"

namespace
{
/** Swaps the painted ground, swaying leaves, clouds and colour for plain blocks under a plain sun, and back. */
void Plainly(UWorld* World, bool Plain)
{
    static TMap<TWeakObjectPtr<UPrimitiveComponent>,UMaterialInterface*> Dressed;
    static UMaterialInterface* Clouds = nullptr;
    auto* Blocks = Voxel::Material(TEXT("M_Voxel"));
    GEngine->Exec(World,Plain ? TEXT("r.Shadow.FilterMethod 0") : TEXT("r.Shadow.FilterMethod 1"));
    for (TActorIterator<AActor> It(World); It; ++It)
    {
        It->ForEachComponent<UPrimitiveComponent>(false,[&](UPrimitiveComponent* Part) {
            auto* Now = Part->GetMaterial(0);
            if (Plain && Now && (Now==Voxel::Material(TEXT("M_Stand")) || Now==Voxel::Material(TEXT("M_Leaf")) || Now==Voxel::Material(TEXT("M_Ground"))))
            {
                Dressed.Add(Part,Now);
                Part->SetMaterial(0,Blocks);
            }
            else if (!Plain && Dressed.Contains(Part)) Part->SetMaterial(0,Dressed[Part]);
        });
        It->ForEachComponent<UDirectionalLightComponent>(false,[&](UDirectionalLightComponent* Sun) {
            if (Plain && Sun->LightFunctionMaterial) Clouds = Sun->LightFunctionMaterial;
            if (!Clouds) return;
            Sun->SetLightFunctionMaterial(Plain ? nullptr : Clouds);
            Sun->SetDynamicShadowCascades(Plain ? 3 : 2);
        });
        It->ForEachComponent<UPostProcessComponent>(false,[&](UPostProcessComponent* Grade) { Grade->bEnabled = !Plain; });
    }
}

/** Lets the hero show through houses and trees, as the wide world does. */
void Open(UWorld* World, const APawn* Hero)
{
    if (!Hero) return;
    auto* State=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/Art/WorldState.WorldState"));
    const FVector At=Hero->GetActorLocation();
    UKismetMaterialLibrary::SetVectorParameterValue(World,State,TEXT("Hero"),FLinearColor(At.X,At.Y,At.Z,1));
    auto* Blocks=Voxel::Material(TEXT("M_Voxel"));
    auto* Stand=Voxel::Material(TEXT("M_Stand"));
    for (TActorIterator<AActor> It(World); It; ++It)
        if (!It->IsA<APawn>())
            It->ForEachComponent<UPrimitiveComponent>(false,[&](UPrimitiveComponent* Part) {
                if (Part->GetMaterial(0)==Blocks) Part->SetMaterial(0,Stand);
            });
}

/** Sets the world's new plants, or its gathering models, out in rows around a spot. */
void SetOut(AActor* Owner, const FVector& Middle, bool Nodes, TFunctionRef<void(FVector&)> Settle)
{
    TArray<FString> Rows, Names;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/World/Nature/nature.txt")));
    for (const FString& Row : Rows)
    {
        TArray<FString> Words;
        if (Row.ParseIntoArrayWS(Words)==5 && Words[0]==TEXT("plant") && (Words[2]==TEXT("node"))==Nodes) Names.Add(Words[1]);
    }
    const int32 Wide=Nodes ? 8 : 15;
    const double Gap=Nodes ? 330 : 480;
    for (int32 I=0; I<Names.Num(); ++I)
    {
        FVector At=Middle+FVector(((Names.Num()-1)/Wide/2.-I/Wide)*Gap*1.2,(I%Wide-(Wide-1)/2.)*Gap,0);
        Settle(At);
        for (const bool Glow : {false,true})
        {
            auto* Mesh=Voxel::Asset(Owner,TEXT("World/Nature")/Names[I]+(Glow ? TEXT("Glow") : TEXT("")),
                Voxel::Material(Glow ? TEXT("M_VoxelGlow") : Voxel::Sways(Names[I]) ? TEXT("M_Leaf") : TEXT("M_Voxel")),false);
            if (!Mesh)
            {
                if (!Glow) UE_LOG(LogTemp,Error,TEXT("Missing %s"),*Names[I]);
                continue;
            }
            auto* Part=NewObject<UInstancedStaticMeshComponent>(Owner);
            Part->SetStaticMesh(Mesh);
            Part->SetCollisionProfileName(TEXT("NoCollision"));
            Part->RegisterComponent();
            Part->AddInstance(FTransform(At),true);
        }
    }
}

/** Lays every kind of ground side by side three times: at the middle of the world, 38 km out, and where the fine patterns start over. */
void Pave(AActor* Owner, const FVector& Middle)
{
    auto* Part=NewObject<UProceduralMeshComponent>(Owner);
    Part->RegisterComponent();
    Part->SetWorldLocation(Middle+FVector(0,0,90));
    TArray<FVector> Points, Normals;
    TArray<FVector2D> Meters, Kind, Base;
    TArray<FLinearColor> Colors;
    TArray<int32> Order;
    const FLinearColor Grass(.27f,.4f,.08f), Pigments[]={Grass,Grass,Grass,Grass,Grass,{.72f,.55f,.3f},{.8f,.85f,.9f},{.235f,.125f,.055f}};
    const int32 Far[]={0,37888,2050};
    for (int32 Row=0; Row<3; ++Row)
        for (int32 N=0; N<7; ++N)
            for (int32 E=0; E<32; ++E)
            {
                const int32 First=Points.Num(), Surface=E/4;
                const FVector2D Tile((Far[Row]+E)/16*16,(Far[Row]+N)/16*16);
                for (const FIntPoint Corner : {FIntPoint(0,0),FIntPoint(0,1),FIntPoint(1,1),FIntPoint(1,0)})
                {
                    const int32 North=N+Corner.X, East=E+Corner.Y;
                    Points.Emplace((North+(1-Row)*8-3.5)*100,(East-16)*100,0);
                    Normals.Add(FVector::UpVector);
                    Colors.Add(Pigments[Surface]);
                    Meters.Emplace(Far[Row]+East-Tile.X,Far[Row]+North-Tile.Y);
                    Base.Add(Tile);
                    Kind.Emplace(Surface,FMath::Abs(East-Surface*4-2)-1.5);
                }
                Order.Append({First,First+1,First+2,First,First+2,First+3});
            }
    Part->CreateMeshSection_LinearColor(0,Points,Order,Normals,Meters,Kind,Base,{},Colors,{},false,false);
    Part->SetMaterial(0,Voxel::Material(TEXT("M_Ground")));
}

/** Puts a house, or a stand of trees, between the camera and the hero. */
void Block(AActor* Owner, const FVector& Hero, bool Trees, TFunctionRef<void(FVector&)> Settle)
{
    struct FThing { const TCHAR* Name; double North, East; };
    static const FThing House[] = {{TEXT("Vellmoor/House5"),-620,60}, {TEXT("World/Nature/CrystalTree"),-560,760}};
    static const FThing Wood[] = {{TEXT("World/Nature/ElderOak"),-430,30}, {TEXT("World/Nature/Fir"),-560,-420}, {TEXT("World/Nature/Oak"),-520,470},
        {TEXT("World/Nature/RedMaple"),-960,-100}, {TEXT("World/Nature/Oak"),160,560}, {TEXT("World/Nature/CrystalTree"),-400,190}};
    for (const auto& Thing : Trees ? TConstArrayView<FThing>(Wood) : TConstArrayView<FThing>(House))
    {
        FVector At=Hero+FVector(Thing.North,Thing.East,0);
        Settle(At);
        const FString Name=Thing.Name;
        const TCHAR* Skin=Name.StartsWith(TEXT("World")) && Voxel::Sways(Name) ? TEXT("M_Leaf") : TEXT("M_Stand");
        for (const bool Glow : {false,true})
        {
            auto* Mesh=Voxel::Asset(Owner,Glow ? Name+TEXT("Glow") : Name,Voxel::Material(Glow ? TEXT("M_StandGlow") : Skin),false);
            if (!Mesh) continue;
            auto* Part=NewObject<UInstancedStaticMeshComponent>(Owner);
            Part->SetStaticMesh(Mesh);
            Part->SetCollisionProfileName(TEXT("NoCollision"));
            Part->RegisterComponent();
            Part->AddInstance(FTransform(At),true);
        }
    }
}
}

/** Photographs the same spots every time, so two builds can be compared, and times each view. -LightOnly=Mere+Room2 takes some of them.
 *  -LightOpening clears the view to the hero through houses and trees.
 *  -LightCompare times each view with and without the new look, taking turns so other programs slow both alike. */
void ACyradilController::SmokeLight(float Delta)
{
    struct FView { const TCHAR* Name; FVector At; float Distance; };
    static const FView Views[] = {
        {TEXT("Square"),{-700,0,0},980}, {TEXT("Cobbles"),{-700,-6000,0},500}, {TEXT("Street"),{-900,-9500,0},1500},
        {TEXT("Village"),{0,-3000,0},4500}, {TEXT("Vale"),{0,-9000,0},9300}, {TEXT("DirtRoad"),{-3500,-20300,0},980},
        {TEXT("RoadClose"),{-3500,-20300,0},420}, {TEXT("Fork"),{-3200,-19200,0},2600}, {TEXT("Trail"),{-600,-20100,0},900},
        {TEXT("CrockMeadow"),{-1400,-33600,0},1500}, {TEXT("Mere"),{2600,-22200,0},1700}, {TEXT("Copse"),{14800,-13800,0},1300},
        {TEXT("SwallowPit"),{-13800,-31800,0},1500}, {TEXT("Grass"),{6000,-9500,0},700}, {TEXT("Woods"),{8800,-15000,0},2600},
        {TEXT("Field"),{-8000,-11800,0},1100}, {TEXT("River"),{2500,-5400,0},1200},
        {TEXT("Nodes"),{-1400,-33600,0},2500}, {TEXT("Plants"),{-1400,-33600,0},6000},
        {TEXT("Behind"),{6650,-9500,0},900}, {TEXT("BehindFar"),{6650,-9500,0},4500}, {TEXT("Canopy"),{6650,-9500,0},1100},
        {TEXT("Surfaces"),{6650,-9500,0},1700}, {TEXT("SurfacesFar"),{6650,-9500,0},480}, {TEXT("SurfacesNear"),{6650,-9500,0},480}
    };
    constexpr int32 Calm=3, Halls=6, Sights=UE_ARRAY_COUNT(Views);
    static TArray<FString> Only;
    static double Spent=0, Drawn=1000;
    static int32 Frames=0;
    static const bool Opening = FParse::Param(FCommandLine::Get(),TEXT("LightOpening"));
    if (Opening && SmokeStep>Calm) Open(GetWorld(),Hero);
    static const bool Compare = FParse::Param(FCommandLine::Get(),TEXT("LightCompare"));
    if (Compare && SmokeStep>Calm && (SmokeStep-Calm)%2 && SmokeStep<Calm+2*Sights &&
        (Only.IsEmpty() || Only.Contains(FString(Views[(SmokeStep-Calm)/2].Name))))
    {
        static int32 Turn = 0;
        static TArray<double> Times[2];
        constexpr int32 Block=24, Blocks=12;
        const int32 Side=Turn/Block%2;
        if (Turn%Block==0) Plainly(GetWorld(),Side);
        if (Side)
            for (TObjectIterator<UDirectionalLightComponent> Sun; Sun; ++Sun) Sun->SetDynamicShadowDistanceMovableLight(20000);
        if (Turn%Block>7) Times[Side].Add(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
        if (++Turn<Block*Blocks) return;
        for (auto& List : Times) List.Sort();
        auto At=[](const TArray<double>& List, double Part) { return List[int32(List.Num()*Part)]; };
        UE_LOG(LogTemp,Display,TEXT("LIGHT PASS %s new %.1f plain %.1f, typically %.1f and %.1f"),Views[(SmokeStep-Calm)/2].Name,
            At(Times[0],.1),At(Times[1],.1),At(Times[0],.5),At(Times[1],.5));
        Plainly(GetWorld(),false);
        GEngine->Exec(GetWorld(),TEXT("ProfileGPU"));
        Turn=0;
        for (auto& List : Times) List.Reset();
        SmokeTime=1;
        ++SmokeStep;
        return;
    }
    SmokeTime+=Delta;
    Spent+=Delta;
    // Other programs share the graphics card, so the quickest frame is the honest one.
    if (Frames>8) Drawn=FMath::Min(Drawn,double(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles())));
    ++Frames;
    if (SmokeTime<(SmokeStep<Calm ? 2.f : .9f)) return;
    auto Shot=[this](const FString& Name) {
        FScreenshotRequest::RequestScreenshot(TEXT("Light")+Name+TEXT(".png"),true,false);
        UE_LOG(LogTemp,Display,TEXT("LIGHT PASS %s %.1f ms a frame, %.1f ms drawing"),*Name,1000*Spent/Frames,Drawn);
    };
    SmokeTime=0;
    Health=Look->Effective().MaxHealth();
    const int32 Step=SmokeStep++;
    const int32 Id=(Step-Calm)/2;
    if (Step>=Calm && Id<Sights+Halls-1 && !Only.IsEmpty() &&
        !Only.Contains(Id<Sights ? FString(Views[Id].Name) : FString::Printf(TEXT("Room%d"),Id-Sights+1)))
    {
        SmokeTime=1;
        return;
    }
    if (Step==0)
    {
        FString List;
        if (FParse::Value(FCommandLine::Get(),TEXT("LightOnly="),List)) List.ParseIntoArray(Only,TEXT("+"));
        GEngine->Exec(GetWorld(),TEXT("t.MaxFPS 0"));
        GEngine->Exec(GetWorld(),TEXT("r.VSync 0"));
        StartHeir();
    }
    else if (Step==1)
    {
        Shot(TEXT("Creator"));
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=9;
        Look->Validate();
    }
    else if (Step==2)
    {
        Shot(TEXT("Hall"));
        Travel(INDEX_NONE);
        for (int32 I=0; I<Briar::Sites-Briar::Works; ++I)
        {
            Look->Village.State.Site[Briar::Works+I].Level=1;
            UpdateSite(Briar::Works+I);
        }
    }
    else if (Step<Calm+2*Sights)
    {
        const auto& View=Views[(Step-Calm)/2];
        if ((Step-Calm)%2)
        {
            Shot(View.Name);
            return;
        }
        FVector At=Square+View.At;
        Ground(At,4000);
        const FString Name=View.Name;
        static AActor* Shelf=nullptr;
        if (Shelf) Shelf->Destroy();
        Shelf=GetWorld()->SpawnActor<AActor>();
        auto Settling=[this](FVector& Spot) { Ground(Spot,4000); };
        if (Name==TEXT("Nodes") || Name==TEXT("Plants")) SetOut(Shelf,At,Name==TEXT("Nodes"),Settling);
        else if (Name.StartsWith(TEXT("Surfaces"))) Pave(Shelf,At-FVector(Name==TEXT("SurfacesNear") ? 800 : 0,0,0));
        else if (Name.StartsWith(TEXT("Behind")) || Name==TEXT("Canopy")) Block(Shelf,At,Name==TEXT("Canopy"),Settling);
        Hero->SetActorLocation(At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
        Hero->Distance=View.Distance;
    }
    else if (Step<Calm+2*Sights+2*(Halls-1))
    {
        const int32 Room=1+(Step-Calm-2*Sights)/2;
        if ((Step-Calm)%2) Shot(FString::Printf(TEXT("Room%d"),Room));
        else
        {
            RoomIndex=INDEX_NONE;
            Hero->Distance=1000;
            Travel(Room);
        }
    }
    else
    {
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL LIGHT PASS"));
        FPlatformMisc::RequestExit(false);
    }
    Spent=Frames=0;
    Drawn=1000;
}
#endif
