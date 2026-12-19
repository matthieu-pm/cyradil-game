#pragma once

#include "CoreMinimal.h"

enum class EGoblinMotion { Idle, Walk, Attack, Hit, Death };

struct FGoblinModel
{
    USceneComponent* Pivot = nullptr;
    TArray<int32> Lengths;

    bool Load(const FString& Name, USceneComponent* Stage, const TCHAR* Group = TEXT("Goblins"));
    void Pose(EGoblinMotion Motion, float Frame) const;

private:
    TArray<USceneComponent*> Parts;
    TArray<FTransform> Frames;
};
