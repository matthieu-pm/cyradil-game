#pragma once

#include "CoreMinimal.h"
#include "Training.h"

namespace Combat
{
// Hand positions are in the character model's frame, where forward is -X.
struct FPose
{
    FVector Grip;
    FRotator Weapon;
    FRotator Body;
    FVector FreeHand;
    float Crouch;
};

struct FMotion
{
    FPose Windup;
    FPose Contact;
    FPose Follow;
};

inline FPose Blend(const FPose& A, const FPose& B, float T)
{
    const float W = FMath::SmoothStep(0.f,1.f,T);
    return {FMath::Lerp(A.Grip,B.Grip,W),FMath::Lerp(A.Weapon,B.Weapon,W),
            FMath::Lerp(A.Body,B.Body,W),FMath::Lerp(A.FreeHand,B.FreeHand,W),
            FMath::Lerp(A.Crouch,B.Crouch,W)};
}

/** Bow draws, keyed by hand. The library has no archery, so these stay hand-made. */
inline FPose BowSample(int Variant, float Phase)
{
    static const FPose Guard = {{-37,34,113},{0,0,34},{1,12,0},{-23,-17,116},2};
    static const FMotion Moves[Training::AttackCount] =
    { // Upright, canted, low crouch, high arc, cross-body snap
        {{{-40,19,142},{0,0,12},{2,22,0},{-24,4,144},3},
         {{-62,7,146},{0,0,0},{0,47,0},{-14,5,147},3},
         {{-54,14,139},{-5,0,12},{-4,40,0},{19,-28,147},2}},
        {{{-34,34,124},{6,0,27},{7,12,-4},{-22,5,124},5},
         {{-64,9,131},{0,0,62},{8,38,-12},{-15,5,135},8},
         {{-48,32,130},{-8,0,80},{3,21,-10},{15,-37,136},5}},
        {{{-29,29,106},{8,0,51},{16,11,-7},{-19,4,111},10},
         {{-64,10,119},{5,0,87},{17,33,-7},{-16,5,124},17},
         {{-54,16,108},{9,0,75},{19,38,-6},{17,-34,125},14}},
        {{{-24,37,148},{-4,0,31},{-4,11,-6},{-17,6,142},4},
         {{-58,11,162},{-16,0,7},{-5,42,3},{-16,5,149},1},
         {{-42,24,164},{-25,0,26},{-10,29,5},{20,-31,142},1}},
        {{{-29,35,110},{7,0,4},{12,3,7},{-23,-7,117},9},
         {{-61,8,137},{1,0,-47},{5,46,11},{-14,4,141},5},
         {{-45,4,144},{-7,0,-72},{-3,51,13},{16,-38,144},3}}
    };
    const auto& Move = Moves[Variant];
    if (Phase < .52f) return Blend(Guard,Move.Windup,Phase/.52f);
    if (Phase < 1.f) return Blend(Move.Windup,Move.Contact,(Phase-.52f)/.48f);
    if (Phase < 1.32f) return Blend(Move.Contact,Move.Follow,(Phase-1.f)/.32f);
    return Blend(Move.Follow,Guard,(Phase-1.32f)/.68f);
}
}
