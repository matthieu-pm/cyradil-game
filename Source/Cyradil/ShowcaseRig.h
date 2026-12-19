#pragma once

#include "CoreMinimal.h"

struct FShowcaseRig
{
    USkeletalMeshComponent* Mesh = nullptr;
    FString Label;
    TArray<FString> Clips;
    TArray<int32> Starts;
    TArray<int32> Lengths;
    TArray<int32> Lineup;

    bool Load(USceneComponent* Stage, const FString& Name, const FString& Animation);
    void Pose(int32 Clip, float Phase) const;
};

struct FShowcasePage
{
    FString Title;
    TArray<FShowcaseRig> Rigs;

    static bool LoadAll(USceneComponent* Stage, TArray<FShowcasePage>& Pages);
};
