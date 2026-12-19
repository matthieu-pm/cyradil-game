#pragma once

#include "CoreMinimal.h"

class UProceduralMeshComponent;
class USceneComponent;
class UInstancedStaticMeshComponent;

namespace Voxel
{
    UProceduralMeshComponent* Add(USceneComponent* Parent, const FString& Name,
        FVector Offset = FVector::ZeroVector, FColor Tint = FColor::White, bool bWalkable = false);
    void Barriers(USceneComponent* Parent, const FString& File);
    void Groves(USceneComponent* Parent, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Crowns);
    void BuildRoom(USceneComponent* Parent);
}
