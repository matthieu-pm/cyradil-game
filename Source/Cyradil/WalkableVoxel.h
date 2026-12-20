#pragma once

#include "ProceduralMeshComponent.h"
#include "WalkableVoxel.generated.h"

UCLASS()
class UWalkableVoxel : public UProceduralMeshComponent
{
    GENERATED_BODY()

public:
    // UE caches large collision meshes across runs. Its default procedural ID omits the vertices.
    FString GeometryId;
    void GetMeshId(FString& OutMeshId) override { OutMeshId=GeometryId; }
};
