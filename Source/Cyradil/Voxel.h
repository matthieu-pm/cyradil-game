#pragma once

#include "CoreMinimal.h"

class UProceduralMeshComponent;
class USceneComponent;
class UInstancedStaticMeshComponent;

namespace Voxel
{
    struct FMeshFaceRecord
    {
        float Coordinates[9];
        uint8 Color[4];
    };
    static_assert(sizeof(FMeshFaceRecord) == 40);

    TArray<uint8> LoadFaces(const FString& Name);
    UProceduralMeshComponent* Add(USceneComponent* Parent, const FString& Name,
        FVector Offset = FVector::ZeroVector, FColor Tint = FColor::White, bool bWalkable = false);
    void Barriers(USceneComponent* Parent, const FString& File);
    /** Instances the trees listed in Folder/groves.txt: name, position, then optionally yaw and scale. */
    void Groves(USceneComponent* Parent, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Crowns,
        const FString& Folder = TEXT("Village"));
    void BuildRoom(USceneComponent* Parent);
}
