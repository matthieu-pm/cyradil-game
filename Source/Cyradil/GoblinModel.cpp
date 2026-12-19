#include "GoblinModel.h"
#include "Voxel.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/MemoryReader.h"

bool FGoblinModel::Load(const FString& Name, USceneComponent* Stage, const TCHAR* Group)
{
    const FString Folder = FString(Group) / Name;
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes, *(FPaths::ProjectContentDir() / TEXT("Voxels") / Folder / TEXT("motion.bin")))
        || Bytes.Num() < 28 || FMemory::Memcmp(Bytes.GetData(), "GOB1", 4)) return false;
    FMemoryReader Reader(Bytes);
    Reader.Seek(4);
    int32 Count;
    Reader << Count;
    if (Count < 1 || Count > 64) return false;
    TArray<int32> Durations;
    int32 Total = 0;
    for (int32 I = 0; I < 5; ++I)
    {
        int32 Samples;
        Reader << Samples;
        if (Samples <= 0 || Samples > 900) return false;
        Durations.Add(Samples);
        Total += Samples + 1;
    }
    if (Bytes.Num() != Reader.Tell() + Total*Count*7*sizeof(float)) return false;
    Lengths = Durations;
    Pivot = NewObject<USceneComponent>(Stage->GetOwner());
    Pivot->SetupAttachment(Stage);
    Pivot->RegisterComponent();
    for (int32 I = 0; I < Count; ++I)
    {
        auto* Part = Voxel::Add(Pivot, Folder / FString::Printf(TEXT("%s_%02d"), *Name, I));
        if (!Part->GetNumSections()) return false;
        Parts.Add(Part);
    }
    Frames.Reserve(Total*Count);
    for (int32 I = 0; I < Total*Count; ++I)
    {
        float V[7];
        Reader.Serialize(V, sizeof(V));
        Frames.Emplace(FQuat(V[3], V[4], V[5], V[6]).GetNormalized(), FVector(V[0], V[1], V[2]));
    }
    return true;
}

void FGoblinModel::Pose(EGoblinMotion Motion, float Frame) const
{
    const int32 Clip = int32(Motion);
    Frame = FMath::Clamp(Frame, 0.f, float(Lengths[Clip]));
    const int32 Index = FMath::Min(FMath::FloorToInt(Frame), Lengths[Clip]-1);
    int32 Offset = Index;
    for (int32 I = 0; I < Clip; ++I) Offset += Lengths[I]+1;
    const int32 Count = Parts.Num();
    for (int32 I = 0; I < Count; ++I)
    {
        FTransform Transform;
        Transform.Blend(Frames[Offset*Count+I], Frames[(Offset+1)*Count+I], Frame-Index);
        Parts[I]->SetRelativeTransform(Transform);
    }
}
