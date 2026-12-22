#include "Voxel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "MeshDescriptionBuilder.h"
#include "StaticMeshAttributes.h"
#include "WalkableVoxel.h"
#include "Hash/xxhash.h"
#include "Components/BoxComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PostProcessComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace
{
FString ArtFile(const FString& Name)
{
    return FPaths::ProjectContentDir() / TEXT("Voxels") / Name;
}
}

TArray<uint8> Voxel::LoadFaces(const FString& Name)
{
    TArray<uint8> Data;
    if (!FFileHelper::LoadFileToArray(Data, *ArtFile(Name + TEXT(".vxm"))) ||
        Data.Num() < 44 || FMemory::Memcmp(Data.GetData(), "VXM2", 4) || (Data.Num()-4)%40)
    {
        UE_LOG(LogTemp, Error, TEXT("Invalid voxel mesh %s"), *Name);
        return {};
    }
    return Data;
}

namespace
{
template<class T>
T* Attach(USceneComponent* Parent, FVector Offset)
{
    T* Part = NewObject<T>(Parent->GetOwner());
    Part->SetupAttachment(Parent);
    Part->SetRelativeLocation(Offset);
    Part->RegisterComponent();
    return Part;
}
}

UProceduralMeshComponent* Voxel::Add(USceneComponent* Parent, const FString& Name,
    FVector Offset, FColor Tint, bool bWalkable, const FLand* Land)
{
    const auto Data = LoadFaces(Name);
    auto* Terrain = bWalkable ? NewObject<UWalkableVoxel>(Parent->GetOwner()) : nullptr;
    auto* Part = Terrain ? Terrain : NewObject<UProceduralMeshComponent>(Parent->GetOwner());
    Part->SetupAttachment(Parent);
    Part->SetRelativeLocation(Offset);
    if (Terrain)
    {
        Terrain->GeometryId=LexToString(FXxHash64::HashBuffer(Data.GetData(),Data.Num()).Hash);
        Part->bUseComplexAsSimpleCollision = true;
        Part->SetCollisionProfileName(TEXT("BlockAll"));
    }
    else Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->RegisterComponent();
    if (Data.IsEmpty()) return Part;
    TArray<FVector> Vertices, Normals;
    TArray<int32> Indices;
    TArray<FLinearColor> Colors;
    const int32 Count = (Data.Num()-4)/sizeof(FMeshFaceRecord)*3;
    Vertices.Reserve(Count);
    Normals.Reserve(Count);
    Colors.Reserve(Count);
    Indices.Reserve(Count);
    const auto Dye = FLinearColor::FromSRGBColor(Tint);
    for (int32 Byte = 4; Byte < Data.Num(); Byte += sizeof(FMeshFaceRecord))
    {
        FMeshFaceRecord Face;
        FMemory::Memcpy(&Face, Data.GetData()+Byte, sizeof(FMeshFaceRecord));
        const int32 V = Vertices.Num();
        for (int32 J = 0; J < 9; J += 3)
            Vertices.Emplace(Face.Coordinates[J], Face.Coordinates[J+1], Face.Coordinates[J+2]);
        // Export swaps Blender X and Y, reversing the cross product.
        const FVector Normal = FVector::CrossProduct(Vertices[V+2]-Vertices[V], Vertices[V+1]-Vertices[V]).GetSafeNormal();
        for (int32 K = 0; K < 3; ++K)
        {
            Normals.Add(Normal);
            Colors.Add(FLinearColor(Face.Color[0]/255.f, Face.Color[1]/255.f, Face.Color[2]/255.f) * Dye);
        }
        Indices.Append({V,V+1,V+2});
    }
    TArray<FVector2D> Meters, Kind, Base;
    if (Land) Land->Dress(Vertices,Colors,Meters,Kind,Base);
    Part->CreateMeshSection_LinearColor(0, Vertices, Indices, Normals, Meters, Kind, Base, {}, Colors, {}, bWalkable, false);
    Part->SetMaterial(0, Material(Land ? TEXT("M_Ground") : TEXT("M_Voxel")));
    return Part;
}

UMaterialInterface* Voxel::Material(const TCHAR* Name)
{
    return LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/Art/%s.%s"),Name,Name));
}

void Voxel::Barriers(USceneComponent* Parent, const FString& File, TFunctionRef<bool(const FVector&)> Keep)
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows, *ArtFile(File));
    for (const FString& Row : Rows)
    {
        TArray<FString> Values;
        if (Row.ParseIntoArrayWS(Values) != 6) continue;
        auto Triple = [&](int32 I) {
            return FVector(FCString::Atod(*Values[I]), FCString::Atod(*Values[I+1]), FCString::Atod(*Values[I+2]));
        };
        if (!Keep(Triple(0))) continue;
        auto* Box = Attach<UBoxComponent>(Parent, Triple(0));
        Box->SetBoxExtent(Triple(3));
        Box->SetCollisionProfileName(TEXT("BlockAll"));
    }
}

namespace
{
TWeakObjectPtr<UDirectionalLightComponent> Daylight;
}

void Voxel::FitSun(double Distance)
{
    // Steps of a quarter, so shadows hold still between them.
    const double Step = FMath::Pow(1.25,FMath::CeilToDouble(FMath::Loge(FMath::Max(Distance,300.))/FMath::Loge(1.25)));
    const float Reach = Step*1.75+2200;
    if (auto* Sun = Daylight.Get(); Sun && Sun->DynamicShadowDistanceMovableLight!=Reach) Sun->SetDynamicShadowDistanceMovableLight(Reach);
}

void Voxel::BuildRoom(USceneComponent* Parent)
{
    Add(Parent,TEXT("Village/HallDoor"),FVector(685,0,0));
    auto* Door = Attach<UBoxComponent>(Parent,FVector(671,0,145));
    Door->SetBoxExtent(FVector(40,222,145));
    Door->SetCollisionProfileName(TEXT("BlockAll"));
    auto* Sun = Attach<UDirectionalLightComponent>(Parent, FVector(0,0,800));
    Sun->SetRelativeRotation(FRotator(-58, 34, 0));
    Sun->SetIntensity(3.85f);
    Sun->SetLightColor(FLinearColor(1.f,.89f,.76f));
    Sun->SetLightSourceAngle(1.6f);
    Sun->SetDynamicShadowCascades(2);
    Sun->SetCascadeDistributionExponent(1.2f);
    Sun->SetCascadeTransitionFraction(.15f);
    Daylight = Sun;
    FitSun(1800);
    auto* Clouds = UMaterialInstanceDynamic::Create(Material(TEXT("M_Clouds")),Parent);
    Clouds->SetScalarParameterValue(TEXT("Edge"),CloudEdge);
    Sun->SetLightFunctionMaterial(Clouds);
    Sun->SetLightFunctionFadeDistance(400000);
    Sun->SetLightFunctionDisabledBrightness(1);
    auto* Grade = Attach<UPostProcessComponent>(Parent,FVector::ZeroVector);
    Grade->bUnbound = true;
    auto& Look = Grade->Settings;
    Look.bOverride_ColorContrast = Look.bOverride_VignetteIntensity = true;
    Look.ColorContrast = FVector4(1.03,1.03,1.03,1);
    Look.VignetteIntensity = .22f;
    Look.bOverride_BloomIntensity = Look.bOverride_BloomThreshold = true;
    Look.BloomIntensity = .5f;
    Look.BloomThreshold = .9f;
    auto Glow = [Parent](FVector Position, FColor Color, float Radius) {
        auto* Light = Attach<UPointLightComponent>(Parent, Position);
        Light->SetLightColor(FLinearColor::FromSRGBColor(Color));
        Light->SetIntensity(1700);
        Light->SetAttenuationRadius(Radius);
        Light->SetCastShadows(false);
    };
    for (int32 S : {-1,1})
    {
        Glow(FVector(-389,727*S,221), FColor(255,154,58), 325);
        for (int32 Y : {450,750}) Glow(FVector(670,Y*S,365), FColor(90,183,255), 450);
    }
    Glow(FVector(301,-837,161), FColor(255,154,58), 310);
    Glow(FVector(326,814,161), FColor(255,154,58), 310);
}

bool Voxel::Sways(const FString& Name)
{
    static const TSet<FString> Still = [] {
        TSet<FString> Names = {TEXT("Trunk"),TEXT("Shingle"),TEXT("Shards"),TEXT("Scree"),TEXT("FallenLog"),TEXT("Windfalls"),
            TEXT("Toadstools"),TEXT("FrozenTree"),TEXT("IceShards"),TEXT("MapleLeaves"),TEXT("MossPad"),TEXT("MossMound"),
            TEXT("Saguaro"),TEXT("BarrelCactus"),TEXT("RootKnees"),TEXT("Shells"),TEXT("FanCoral"),TEXT("Shoal")};
        TArray<FString> Rows;
        FFileHelper::LoadFileToStringArray(Rows,*ArtFile(TEXT("World/Nature/nature.txt")));
        for (const FString& Row : Rows)
        {
            TArray<FString> Words;
            if (Row.ParseIntoArrayWS(Words) == 5 && Words[2] == TEXT("rock")) Names.Add(Words[1]);
        }
        return Names;
    }();
    const FString Plant = FPaths::GetCleanFilename(Name);
    if (Still.Contains(Plant) || Plant.StartsWith(TEXT("Ore")) || Plant.StartsWith(TEXT("Log"))) return false;
    // Glowing parts stand still, so the plant that carries them has to as well.
    return !FPaths::FileExists(ArtFile(TEXT("World/Nature")/Plant+TEXT("Glow.vxm")));
}

UStaticMesh* Voxel::Asset(UObject* Owner, const FString& Name, UMaterialInterface* Material, bool SimpleCollision)
{
    static TMap<FString,TWeakObjectPtr<UStaticMesh>> Made;
    auto& Known = Made.FindOrAdd(Name+(SimpleCollision ? TEXT("+") : TEXT("-"))+GetPathNameSafe(Material));
    if (Known.IsValid()) return Known.Get();
    // Few models have a glowing part, so asking for one that isn't there is no mistake.
    if (Name.EndsWith(TEXT("Glow")) && !FPaths::FileExists(ArtFile(Name+TEXT(".vxm")))) return nullptr;
    const auto Data = LoadFaces(Name);
    if (Data.IsEmpty()) return nullptr;
    FMeshDescription Mesh;
    FStaticMeshAttributes(Mesh).Register();
    FMeshDescriptionBuilder Builder;
    Builder.SetMeshDescription(&Mesh);
    Builder.SetNumUVLayers(1);
    FStaticMaterial Paint(Material);
    Paint.UVChannelData = FMeshUVChannelInfo(1.f);
    const auto Slot = Builder.AppendPolygonGroup(Paint.MaterialSlotName);
    for (int32 Byte=4; Byte<Data.Num(); Byte+=sizeof(FMeshFaceRecord))
    {
        FMeshFaceRecord Face;
        FMemory::Memcpy(&Face,Data.GetData()+Byte,sizeof(Face));
        const auto* P = Face.Coordinates;
        FVector Points[] = {{P[0],P[1],P[2]}, {P[3],P[4],P[5]}, {P[6],P[7],P[8]}};
        const auto Tangent = (Points[1]-Points[0]).GetSafeNormal();
        const auto Normal = FVector::CrossProduct(Points[2]-Points[0],Tangent).GetSafeNormal();
        const auto* C = Face.Color;
        const auto Color = FLinearColor::FromSRGBColor(FColor(C[0],C[1],C[2]));
        FVertexInstanceID Corners[3];
        for (int32 I=0; I<3; ++I)
        {
            Corners[I] = Builder.AppendInstance(Builder.AppendVertex(Points[I]));
            Builder.SetInstanceTangentSpace(Corners[I],Normal,Tangent,1.f);
            Builder.SetInstanceColor(Corners[I],FVector4f(Color.R,Color.G,Color.B,1));
        }
        Builder.AppendTriangle(Corners[0],Corners[1],Corners[2],Slot);
    }
    auto* Asset = NewObject<UStaticMesh>(Owner);
    Asset->bAllowCPUAccess = SimpleCollision;
    Asset->GetStaticMaterials().Add(Paint);
    UStaticMesh::FBuildMeshDescriptionsParams Params;
    Params.bFastBuild = true;
    Params.bCommitMeshDescription = false;
    Params.bMarkPackageDirty = false;
    Params.bBuildSimpleCollision = SimpleCollision;
    Asset->BuildFromMeshDescriptions({&Mesh},Params);
    Known = Asset;
    return Asset;
}

void Voxel::Groves(USceneComponent* Parent, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Crowns,
    const FString& Folder)
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*ArtFile(Folder/TEXT("groves.txt")));
    TMap<FString,TArray<FTransform>> Groups;
    for (const FString& Row : Rows)
    {
        TArray<FString> Words;
        const int32 Count = Row.ParseIntoArrayWS(Words);
        if (Count != 4 && Count != 6) continue;
        const FVector Position(FCString::Atod(*Words[1]),FCString::Atod(*Words[2]),FCString::Atod(*Words[3]));
        if (Count == 4) Groups.FindOrAdd(Words[0]).Emplace(Position);
        else Groups.FindOrAdd(Words[0]).Emplace(FRotator(0,FCString::Atod(*Words[4]),0),Position,
            FVector(FCString::Atod(*Words[5])));
    }
    for (const auto& Group : Groups)
    {
        const bool Solid = Group.Key == TEXT("Trunk");
        auto* Asset = Voxel::Asset(Parent,Folder/Group.Key,Material(Sways(Group.Key) ? TEXT("M_Leaf") : TEXT("M_Voxel")),Solid);
        if (!Asset) continue;
        auto* Batch = NewObject<UInstancedStaticMeshComponent>(Parent->GetOwner());
        Batch->SetupAttachment(Parent);
        Batch->SetStaticMesh(Asset);
        Batch->SetCollisionProfileName(Solid ? TEXT("BlockAll") : TEXT("NoCollision"));
        const bool Canopy = Group.Key.StartsWith(TEXT("Crown")) || Group.Key.StartsWith(TEXT("Pine"));
        if (Solid || Canopy || Group.Key == TEXT("Alder")) Batch->SetCullDistances(24000,26000);
        else Batch->SetCullDistances(4800,5500);
        Batch->AddInstances(Group.Value,false,false,false);
        Batch->RegisterComponent();
        if (Canopy) Crowns.Add(Batch);
    }
}
