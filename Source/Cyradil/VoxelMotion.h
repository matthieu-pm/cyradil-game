#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"

struct FVoxelMotion
{
    enum EClip { Idle, Run, Attack, Hit, Death, Count };
    int32 Fps = 0;
    int32 Start[Count] = {};
    int32 Frames[Count] = {};
    TArray<FString> Names;
    TArray<FTransform> Poses;

    bool Load(const FString& Name, int32 Clips = Count)
    {
        const FString Path = FPaths::ProjectContentDir()/TEXT("Voxels")/Name;
        if (!FFileHelper::LoadFileToStringArray(Names,*(Path+TEXT(".txt"))) || Names.Num()<2) return false;
        TArray<FString> Header;
        if (Clips < 1 || Clips > Count || Names[0].ParseIntoArrayWS(Header)!=Clips+1) return false;
        Names.RemoveAt(0);
        Fps = FCString::Atoi(*Header[0]);
        int32 Total = 0;
        for (int32 I=0; I<Clips; ++I)
        {
            Start[I] = Total;
            Frames[I] = FCString::Atoi(*Header[I+1]);
            if (Frames[I]<2 || Frames[I]>10000) return false;
            Total += Frames[I];
        }
        TArray<uint8> Bytes;
        if (Fps<=0 || !FFileHelper::LoadFileToArray(Bytes,*(Path+TEXT(".poses"))) ||
            Bytes.Num()!=int64(Total)*Names.Num()*10*sizeof(float)) return false;
        Poses.Reserve(Total*Names.Num());
        for (int32 I=0; I<Total*Names.Num(); ++I)
        {
            float P[10];
            FMemory::Memcpy(P,Bytes.GetData()+I*sizeof(P),sizeof(P));
            Poses.Emplace(FQuat(P[3],P[4],P[5],P[6]).GetNormalized(),
                FVector(P[0],P[1],P[2]),FVector(P[7],P[8],P[9]));
        }
        return true;
    }

    void Apply(const TArray<TObjectPtr<USceneComponent>>& Parts, int32 Clip, float Sample) const
    {
        const int32 First = FMath::Min(FMath::FloorToInt(Sample),Frames[Clip]-2);
        const int32 Offset = (Start[Clip]+First)*Parts.Num();
        for (int32 I=0; I<Parts.Num(); ++I)
        {
            FTransform Pose;
            Pose.Blend(Poses[Offset+I],Poses[Offset+Parts.Num()+I],Sample-First);
            Parts[I]->SetRelativeTransform(Pose);
        }
    }
};
