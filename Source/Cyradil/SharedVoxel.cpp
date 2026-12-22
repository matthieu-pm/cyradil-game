#include "SharedVoxel.h"
#include "Voxel.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescriptionBuilder.h"
#include "StaticMeshAttributes.h"

namespace
{
UStaticMesh* Build(const FString& Name)
{
    const auto Data = Voxel::LoadFaces(Name);
    if (Data.IsEmpty()) return nullptr;
    FMeshDescription Mesh;
    FStaticMeshAttributes(Mesh).Register();
    FMeshDescriptionBuilder Builder;
    Builder.SetMeshDescription(&Mesh);
    Builder.SetNumUVLayers(1);
    FStaticMaterial Paint(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Voxel.M_Voxel")));
    Paint.UVChannelData = FMeshUVChannelInfo(1.f);
    const auto Slot = Builder.AppendPolygonGroup(Paint.MaterialSlotName);
    for (int32 Byte=4; Byte<Data.Num(); Byte+=sizeof(Voxel::FMeshFaceRecord))
    {
        Voxel::FMeshFaceRecord Face;
        FMemory::Memcpy(&Face,Data.GetData()+Byte,sizeof(Face));
        const auto* P = Face.Coordinates;
        const FVector Points[] = {{P[0],P[1],P[2]},{P[3],P[4],P[5]},{P[6],P[7],P[8]}};
        const auto Tangent = (Points[1]-Points[0]).GetSafeNormal();
        const auto Normal = FVector::CrossProduct(Points[2]-Points[0],Tangent).GetSafeNormal();
        const auto Color = FLinearColor::FromSRGBColor(FColor(Face.Color[0],Face.Color[1],Face.Color[2]));
        FVertexInstanceID Corners[3];
        for (int32 I=0; I<3; ++I)
        {
            Corners[I] = Builder.AppendInstance(Builder.AppendVertex(Points[I]));
            Builder.SetInstanceTangentSpace(Corners[I],Normal,Tangent,1.f);
            Builder.SetInstanceColor(Corners[I],FVector4f(Color.R,Color.G,Color.B,1));
        }
        Builder.AppendTriangle(Corners[0],Corners[1],Corners[2],Slot);
    }
    auto* Asset = NewObject<UStaticMesh>();
    Asset->GetStaticMaterials().Add(Paint);
    UStaticMesh::FBuildMeshDescriptionsParams Params;
    Params.bFastBuild = true;
    Params.bCommitMeshDescription = false;
    Params.bMarkPackageDirty = false;
    Asset->BuildFromMeshDescriptions({&Mesh},Params);
    return Asset;
}
}

UStaticMeshComponent* Voxel::AddShared(USceneComponent* Parent, const FString& Name, FVector Offset)
{
    // Rooted, so the raw pointers stay good for the whole run.
    static TMap<FString,UStaticMesh*> Meshes;
    auto& Mesh = Meshes.FindOrAdd(Name);
    if (!Mesh && (Mesh = Build(Name))) Mesh->AddToRoot();
    auto* Part = NewObject<UStaticMeshComponent>(Parent->GetOwner());
    Part->SetupAttachment(Parent);
    Part->SetRelativeLocation(Offset);
    Part->SetStaticMesh(Mesh);
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->SetGenerateOverlapEvents(false);
    Part->RegisterComponent();
    return Part;
}
