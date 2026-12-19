#include "ShowcaseRig.h"
#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Misc/FileHelper.h"

bool FShowcaseRig::Load(USceneComponent* Stage, const FString& Name, const FString& Animation)
{
    const bool bHeir = Animation.StartsWith(TEXT("Adventurer"));
    Label = Name;
    auto* Skin = LoadObject<USkeletalMesh>(nullptr, *(TEXT("/Game/Art/Showcase/SK_")+Name));
    auto* Motion = LoadObject<UAnimSequence>(nullptr, *(TEXT("/Game/Art/Showcase/A_")+Animation));
    if (!Skin || !Motion || Skin->GetSkeleton() != Motion->GetSkeleton()) return false;
    TArray<FString> Lines;
    const auto File = FPaths::ProjectContentDir() / TEXT("Voxels/Showcase") / (Animation+TEXT(".txt"));
    if (!FFileHelper::LoadFileToStringArray(Lines, *File) || Lines.IsEmpty()) return false;
    const int32 Last = FMath::RoundToInt(Motion->GetPlayLength()*30);
    for (const auto& Line : Lines)
    {
        FString Title, Number;
        int32 Frame;
        if (!Line.Split(TEXT(" "), &Title, &Number) || !LexTryParseString(Frame, *Number) ||
            Frame >= Last || (Starts.IsEmpty() ? Frame != 0 : Frame <= Starts.Last()+1)) return false;
        if (!Starts.IsEmpty()) Lengths.Add(Frame-1-Starts.Last());
        Clips.Add(Title);
        Starts.Add(Frame);
    }
    Lengths.Add(Last-Starts.Last());
    for (const TCHAR* Title : {TEXT("Idle"), TEXT("Walk"), bHeir ? TEXT("Sword2") : TEXT("Attack"),
                               bHeir ? TEXT("HitChest") : TEXT("Hit"), TEXT("Death")})
    {
        int32 Index = Clips.IndexOfByKey(Title);
        if (Index == INDEX_NONE) return false;
        Lineup.Add(Index);
    }
    Mesh = NewObject<USkeletalMeshComponent>(Stage->GetOwner());
    Mesh->SetupAttachment(Stage);
    Mesh->SetSkeletalMesh(Skin);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->RegisterComponent();
    // The distant orthographic camera otherwise streams out the facial details.
    Mesh->SetTextureForceResidentFlag(true);
    Mesh->PlayAnimation(Motion, false);
    Mesh->Stop();
    Mesh->SetVisibility(false, true);
    return true;
}

void FShowcaseRig::Pose(int32 Clip, float Phase) const
{
    Mesh->SetPosition((Starts[Clip]+Lengths[Clip]*Phase)/30.f, false);
}

bool FShowcasePage::LoadAll(USceneComponent* Stage, TArray<FShowcasePage>& Pages)
{
    auto& Originals = Pages.AddDefaulted_GetRef();
    Originals.Title = TEXT("Originals");
    for (const TCHAR* Name : {TEXT("Adventurer"), TEXT("AdventurerFemale"), TEXT("Rimeclaw"), TEXT("Hydra")})
        if (!Originals.Rigs.AddDefaulted_GetRef().Load(Stage, Name, Name)) return false;
    Originals.Rigs[1].Label = TEXT("Female Adventurer");
    Originals.Rigs[2].Label = TEXT("Rimeclaw Bear");
    Originals.Rigs[3].Label = TEXT("Volcanic Hydra");

    TArray<FString> Rows;
    const auto File = FPaths::ProjectContentDir() / TEXT("Voxels/Showcase/Travelers.txt");
    if (!FFileHelper::LoadFileToStringArray(Rows, *File) || Rows.Num() != 10) return false;
    constexpr int32 PageSize = 5;
    for (int32 Body = 0; Body < 2; ++Body)
    {
        const TCHAR* Source = Body ? TEXT("AdventurerFemale") : TEXT("Adventurer");
        for (int32 Start = 0; Start < Rows.Num(); Start += PageSize)
        {
            auto& Page = Pages.AddDefaulted_GetRef();
            Page.Title = FString::Printf(TEXT("%s travelers  %d-%d"), Body ? TEXT("Female") : TEXT("Male"),
                                         Start+1, Start+PageSize);
            for (int32 I = Start; I < Start+PageSize; ++I)
            {
                TArray<FString> Fields;
                if (Rows[I].ParseIntoArrayWS(Fields) != 3) return false;
                auto& Rig = Page.Rigs.AddDefaulted_GetRef();
                if (!Rig.Load(Stage, Fields[Body+1], Source)) return false;
                Rig.Label += TEXT("  /  ") + Fields[0];
            }
        }
    }
    return true;
}
