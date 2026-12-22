#pragma once

#include "CoreMinimal.h"

class USceneComponent;
class UStaticMeshComponent;

namespace Voxel
{
/** Like Add, but everyone using the same file shares one mesh on the graphics card. */
UStaticMeshComponent* AddShared(USceneComponent* Parent, const FString& Name, FVector Offset = FVector::ZeroVector);
}
