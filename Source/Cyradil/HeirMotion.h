#pragma once

#include "CoreMinimal.h"

/** Parts driven by the baked Universal Animation Library clips, in file order. Side 1 holds the weapon. */
enum class EHeirPart : uint8
{
    Hips, Torso, Head,
    Arm0, Forearm0, Hand0, Arm1, Forearm1, Hand1,
    Thigh0, Shin0, Foot0, Thigh1, Shin1, Foot1,
    Count
};

constexpr int32 HeirParts = int32(EHeirPart::Count);

struct FHeirPose
{
    /** Relative rotation of each part. Children of the mirrored left sleeve and thigh are stored mirrored. */
    FQuat Rotation[HeirParts];
    /** Pelvis offset from its rest position, in centimetres. */
    FVector Shift = FVector::ZeroVector;

    /** Blends toward Other by Weight, limited to the parts in Mask (bit per EHeirPart). Hips also moves Shift. */
    void Blend(const FHeirPose& Other, float Weight, uint32 Mask = ~0u);
};

/** Part masks for layering an upper-body clip over locomotion. */
namespace HeirMask
{
constexpr uint32 Bit(EHeirPart Part) { return 1u << uint32(Part); }
constexpr uint32 Legs = Bit(EHeirPart::Hips)|Bit(EHeirPart::Thigh0)|Bit(EHeirPart::Shin0)|Bit(EHeirPart::Foot0)|
                        Bit(EHeirPart::Thigh1)|Bit(EHeirPart::Shin1)|Bit(EHeirPart::Foot1);
constexpr uint32 Upper = ~Legs;
}

/** Clips baked by Art/Heir/motion.py into Content/Voxels/Heir/motion.bin. */
class FHeirMotion
{
public:
    struct FClip
    {
        FName Name;
        int32 First = 0;
        int32 Frames = 0;
        /** Ground speed at normal rate for locomotion loops, in cm/s. */
        float Speed = 0;
        /** Seconds from the start to the attack's contact, or negative. */
        float Contact = -1;
        bool bLoop = false;
        float Duration(float Rate) const { return (Frames-1)/Rate; }
    };

    /** Loads the clips once. Returns nullptr if the file is missing or malformed. */
    static const FHeirMotion* Get();
    /** The clips of a rider, baked beside the horse. */
    static const FHeirMotion* Riding();

    int32 Find(FName Name) const;
    const FClip& Clip(int32 Id) const { return Clips[Id]; }
    float Duration(int32 Id) const { return Clips[Id].Duration(Fps); }
    /** Samples a clip at Time seconds. Loops wrap, other clips hold their last frame. */
    void Sample(int32 Id, float Time, FHeirPose& Out) const;

    /** Rotation from the weapon hand's frame to a held weapon, whose blade runs along +Z. */
    FQuat Grip = FQuat::Identity;
    float Fps = 30;

private:
    bool Load(const FString& Path);
    TArray<FClip> Clips;
    TArray<FHeirPose> Frames;
};
