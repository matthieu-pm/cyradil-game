#include "HeirMotion.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

void FHeirPose::Blend(const FHeirPose& Other, float Weight, uint32 Mask)
{
    if (Weight <= 0) return;
    Weight = FMath::Min(Weight,1.f);
    for (int32 I = 0; I < HeirParts; ++I)
        if (Mask & (1u << I)) Rotation[I] = FQuat::Slerp(Rotation[I],Other.Rotation[I],Weight);
    if (Mask & HeirMask::Bit(EHeirPart::Hips)) Shift = FMath::Lerp(Shift,Other.Shift,Weight);
}

const FHeirMotion* FHeirMotion::Get()
{
    static FHeirMotion Motion;
    static const bool bLoaded = Motion.Load(FPaths::ProjectContentDir() / TEXT("Voxels/Heir/motion.bin"));
    return bLoaded ? &Motion : nullptr;
}

const FHeirMotion* FHeirMotion::Riding()
{
    static FHeirMotion Motion;
    static const bool bLoaded = Motion.Load(FPaths::ProjectContentDir() / TEXT("Voxels/Heir/riding.bin"));
    return bLoaded ? &Motion : nullptr;
}

bool FHeirMotion::Load(const FString& Path)
{
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes,*Path) || Bytes.Num() < 32 || FMemory::Memcmp(Bytes.GetData(),"HMO1",4))
    {
        UE_LOG(LogTemp,Error,TEXT("Missing or invalid heir motion %s"),*Path);
        return false;
    }
    int32 Offset = 4;
    auto Read = [&](void* Out, int32 Size) {
        if (Offset+Size > Bytes.Num()) return false;
        FMemory::Memcpy(Out,Bytes.GetData()+Offset,Size);
        Offset += Size;
        return true;
    };
    int32 Count = 0, Parts = 0, Rate = 0;
    float G[4];
    if (!Read(&Count,4) || !Read(&Parts,4) || !Read(&Rate,4) || !Read(G,16) ||
        Parts != HeirParts || Count <= 0 || Count > 256 || Rate <= 0) return false;
    Fps = Rate;
    Grip = FQuat(G[0],G[1],G[2],G[3]).GetNormalized();
    for (int32 C = 0; C < Count; ++C)
    {
        ANSICHAR Name[33] = {};
        int32 Samples = 0, Loop = 0;
        FClip Clip;
        if (!Read(Name,32) || !Read(&Samples,4) || !Read(&Clip.Speed,4) || !Read(&Clip.Contact,4) || !Read(&Loop,4) ||
            Samples < 1 || Samples > 2000) return false;
        Clip.Name = FName(ANSI_TO_TCHAR(Name));
        Clip.First = Frames.Num();
        Clip.Frames = Samples;
        Clip.bLoop = Loop != 0;
        for (int32 F = 0; F < Samples; ++F)
        {
            float V[HeirParts*4+3];
            if (!Read(V,sizeof(V))) return false;
            FHeirPose& Pose = Frames.AddDefaulted_GetRef();
            for (int32 P = 0; P < HeirParts; ++P)
                Pose.Rotation[P] = FQuat(V[P*4],V[P*4+1],V[P*4+2],V[P*4+3]).GetNormalized();
            Pose.Shift = FVector(V[HeirParts*4],V[HeirParts*4+1],V[HeirParts*4+2]);
        }
        Clips.Add(Clip);
    }
    return Offset == Bytes.Num();
}

int32 FHeirMotion::Find(FName Name) const
{
    return Clips.IndexOfByPredicate([Name](const FClip& Clip) { return Clip.Name == Name; });
}

void FHeirMotion::Sample(int32 Id, float Time, FHeirPose& Out) const
{
    const FClip& Clip = Clips[Id];
    const float Last = Clip.Frames-1;
    float Frame = Time*Fps;
    Frame = Clip.bLoop && Last > 0 ? FMath::Fmod(FMath::Fmod(Frame,Last)+Last,Last) : FMath::Clamp(Frame,0.f,Last);
    const int32 Index = FMath::Min(FMath::FloorToInt(Frame),FMath::Max(0,Clip.Frames-2));
    const FHeirPose& A = Frames[Clip.First+Index];
    Out = A;
    if (Clip.Frames > 1) Out.Blend(Frames[Clip.First+Index+1],Frame-Index);
}
