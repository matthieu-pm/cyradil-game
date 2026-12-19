#pragma once

#include "CombatPose.h"
#include "HeirMotion.h"
#include "Spells.h"

namespace SpellMotion
{
enum EGesture { Cast, Sweep, Raise, Slam, Guard, DrawIn, Open, Rush, Throw, Aim, Volley, Cut, Thrust, Spin };

struct FMove
{
    int32 Clip;
    EGesture Gesture;
    float Turn;
    float Lean;
    float Bank;
    float Height;
};

// Columns follow the permanent spell IDs. Each row accents a weapon clip with a keyed gesture.
inline constexpr FMove Moves[Spells::Classes][Spells::Count] = {
    {
        {0,Cast,18,8,-8,12}, {3,Sweep,-37,13,9,-14}, {2,Thrust,9,4,0,9}, {4,Open,0,-13,0,30},
        {1,Slam,-9,18,-6,-24}, {3,Spin,50,-6,9,10}, {4,Guard,21,6,0,-4}, {1,Open,17,-6,-10,5},
        {0,Raise,-16,-21,6,40}, {1,Slam,17,25,11,-29}, {3,Open,-23,-10,12,17}, {4,DrawIn,28,-6,-8,4},
        {3,Sweep,42,3,-8,23}, {2,DrawIn,-21,16,6,-18}, {0,Throw,23,20,-11,29}, {1,Guard,-12,16,7,2},
        {4,Cut,-41,12,-9,3}, {2,Guard,0,-9,0,20}, {2,Cast,-7,-13,8,31}, {0,Open,0,-19,0,44}
    },{
        {0,Cut,31,9,-15,6}, {1,Sweep,-33,21,12,-28}, {4,Thrust,12,8,0,17}, {2,Thrust,-14,19,-7,4},
        {3,Cut,-28,16,12,-9}, {1,Spin,53,4,-8,16}, {4,Slam,-12,12,7,-11}, {0,Spin,-70,8,10,-8},
        {2,Slam,6,24,0,-25}, {3,Cut,42,2,14,25}, {1,Cast,21,-4,4,8}, {4,Guard,9,20,-8,-14},
        {0,Throw,-32,7,16,8}, {2,Rush,-23,18,-11,-17}, {3,Open,3,-19,1,7}, {4,DrawIn,0,-7,0,12},
        {2,Rush,16,22,10,-8}, {1,Guard,-27,11,11,10}, {0,Sweep,46,16,-7,3}, {3,Raise,-8,-14,-8,38}
    },{
        {2,Cast,-17,2,0,17}, {4,DrawIn,0,15,0,6}, {3,Open,0,-10,0,14}, {0,Throw,24,6,8,20},
        {2,Thrust,-9,9,-5,15}, {1,Sweep,34,11,6,-12}, {4,DrawIn,-30,-7,5,21}, {0,Raise,9,-14,0,35},
        {3,Cut,-46,17,14,-16}, {0,Open,0,-22,0,43}, {1,Guard,16,8,9,3}, {2,Cast,8,11,-12,-12},
        {3,Sweep,-27,-8,-4,21}, {1,Open,12,-6,-8,26}, {4,Guard,-24,14,0,-11}, {2,DrawIn,31,9,-5,-7},
        {0,Raise,25,-4,16,20}, {3,Spin,42,7,4,-4}, {1,Slam,4,22,0,-31}, {0,Slam,-23,14,-15,-9}
    },{
        {0,Thrust,11,6,-7,10}, {2,Throw,-42,10,9,3}, {3,Cut,24,25,-15,-32}, {1,Thrust,-26,19,4,-21},
        {4,Rush,23,17,14,-8}, {3,Cut,-29,2,12,17}, {1,Guard,33,11,7,9}, {0,Spin,-38,15,17,-6},
        {2,Raise,21,-11,4,42}, {0,Thrust,-6,9,11,14}, {4,Throw,18,3,-6,8}, {0,Cast,-12,6,10,11},
        {3,Sweep,-37,22,17,-26}, {1,Rush,-18,23,-12,-23}, {2,Sweep,30,7,-4,19}, {4,Guard,-22,-9,-11,-12},
        {1,Slam,18,13,9,-7}, {4,Spin,60,10,-14,0}, {2,Throw,-12,21,12,-11}, {0,Throw,38,19,-8,28}
    },{
        {4,Aim,6,4,-8,5}, {2,Volley,-17,12,7,-16}, {1,Aim,17,13,11,-11}, {0,Aim,-5,-8,2,12},
        {1,Aim,-16,-4,-12,10}, {3,Volley,21,-9,0,19}, {0,Guard,21,2,-5,9}, {2,Aim,4,15,20,-8},
        {4,Aim,-15,1,-17,9}, {3,Volley,-6,-16,11,30}, {1,Aim,7,6,24,8}, {2,Rush,-26,20,6,-18},
        {4,Sweep,-43,12,15,-9}, {3,Volley,9,-3,-9,8}, {1,DrawIn,7,16,5,-11}, {4,Volley,24,6,-20,1},
        {2,Slam,14,24,3,-30}, {0,Aim,-21,-1,16,4}, {1,Thrust,18,18,-9,-5}, {3,Volley,-23,-12,-16,24}
    }
};

inline bool DrawsBow(const FMove& Move)
{
    return Move.Gesture==Aim || Move.Gesture==Volley;
}

struct FGesture
{
    FRotator Body;
    FVector Palm;
    float Weight;
    float OffHand;
    float Strike;
};

inline FGesture Sample(const FMove& Move, float Phase)
{
    const float Load = FMath::Sin(PI*FMath::Min(1.f,Phase));
    const float Strike = FMath::SmoothStep(.38f,1.f,Phase)*(1-FMath::SmoothStep(1.13f,1.9f,Phase));
    const float Weight = FMath::SmoothStep(0.f,.44f,Phase)*(1-FMath::SmoothStep(1.24f,1.94f,Phase));
    const float Follow = FMath::Sin(PI*FMath::Max(0.f,Phase-1));
    float Twist = Move.Turn*(Strike-.58f*Load);
    const float Lean = Move.Lean*(Strike-.45f*Load);
    FVector Hand(-35,-30,130);
    float GripWeight = 1;
    switch (Move.Gesture)
    {
    case Cast: Hand = {-28-36*Strike,-23,142+Move.Height}; break;
    case Sweep: Hand = {-22,-18-45*Strike,145+Move.Height}; break;
    case Raise: Hand = {-15,-42,130+Move.Height+17*Strike}; break;
    case Slam: Hand = {-42,-23,163-57*Strike+Move.Height*.45f}; break;
    case Guard: Hand = {-42,-8,125+Move.Height+20*Load}; break;
    case DrawIn: Hand = {-54+31*Strike,-33+24*Strike,128+Move.Height}; break;
    case Open: Hand = {-23,-23-41*Strike,141+Move.Height}; break;
    case Rush: Hand = {24*Strike-23*Load,-46,103+Move.Height}; break;
    case Throw: Hand = {-52+54*Strike,-44,153-36*Strike}; break;
    case Aim: case Volley: GripWeight = 0; break;
    case Cut: case Thrust: GripWeight = .35f; Hand = {12,-44,114+Move.Height}; break;
    case Spin: Twist += Move.Turn*Follow; Hand = {-8,-65,127+Move.Height}; break;
    }
    return {{Lean,Twist,Move.Bank*(Strike+.5f*Follow)},Hand,Weight,GripWeight*Weight,Strike};
}

inline bool StaffPose(const FMove& Move,const FGesture& G,FVector& Grip,FVector& Axis)
{
    const float Push = G.Strike;
    switch (Move.Gesture)
    {
    case Open:
        Grip = {-18,30+37*Push,132+Move.Height*Push};
        Axis = {-.12,.88,.67};
        break;
    case Raise:
        Grip = {-18,38,127+(27+Move.Height)*Push};
        Axis = {-.28,.21,1};
        break;
    case DrawIn:
        Grip = {-48+19*Push,31,118+Move.Height};
        Axis = {-.85+.8*Push,.05,1};
        break;
    case Guard:
        Grip = {-42,33,96+Move.Height+15*Push};
        Axis = {-.18,-.34,.88};
        break;
    case Cast:
    case Thrust:
        Grip = {-21-39*Push,26,130+Move.Height*.75};
        Axis = {-Push*1.35,.15,.98-Push*.9};
        break;
    default:
        return false;
    }
    return true;
}

inline void Pose(const FMove& Move,const FGesture& G,FHeirPose& Body,Combat::FPose& Archery,bool Bow)
{
    auto& Head = Body.Rotation[int32(EHeirPart::Head)];
    Head = FRotator(-G.Body.Pitch*.38,-G.Body.Yaw*.46,-G.Body.Roll*.4).Quaternion()*Head;
    if (Bow)
    {
        Archery.Body += G.Body;
        if (DrawsBow(Move))
        {
            const FVector Offset(0,Move.Turn*G.Strike*.36,Move.Height*G.Strike);
            Archery.Grip += Offset;
            Archery.FreeHand += Offset*.55;
            Archery.Weapon += FRotator(-Move.Height*.55,Move.Turn*.32,Move.Bank)*G.Strike;
        }
        else
        {
            const FVector Grip = Move.Gesture==Sweep ? FVector(-49,48-86*G.Strike,127) :
                FVector(-29-19*G.Strike,39,133+Move.Height);
            Archery.Grip = FMath::Lerp(Archery.Grip,Grip,G.Weight);
            Archery.FreeHand = FMath::Lerp(Archery.FreeHand,G.Palm,G.Weight);
            Archery.Weapon = FMath::Lerp(Archery.Weapon,FRotator(0,G.Body.Yaw,Move.Gesture==Sweep ? 89 : 26),G.Weight);
        }
        return;
    }
    auto& Torso = Body.Rotation[int32(EHeirPart::Torso)];
    Torso = G.Body.Quaternion()*Torso;
    auto& Arm = Body.Rotation[int32(EHeirPart::Arm1)];
    const float Lift = Move.Height*G.Strike;
    Arm = FRotator(Lift*.7,0,Move.Bank*G.Strike*.7).Quaternion()*Arm;
}
}
