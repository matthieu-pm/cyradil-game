#pragma once

#include "CoreMinimal.h"
#include "Members.h"
#include "Company.generated.h"

class AHeir;
class AMonster;
class USceneComponent;
class UProceduralMeshComponent;

using FRaidPlan = Members::FRaidPlan;

/** Everyone in the guild, the missions they are on and the graves of those who fell. */
USTRUCT()
struct FMembersSave
{
    GENERATED_BODY()

    Members::FState State;
    /** When the guild's clock last moved, in Unix seconds. Missions catch up from here after loading. */
    int64 Clock = 0;

    bool operator==(const FMembersSave&) const = default;
    bool Serialize(FArchive& Ar);
};

template<> struct TStructOpsTypeTraits<FMembersSave> : public TStructOpsTypeTraitsBase2<FMembersSave>
{
    enum { WithSerializer=true, WithIdenticalViaEquality=true };
};

namespace Squad
{
enum EOrder { Attack, Hold, Follow, FallBack, OrderCount };
inline constexpr const TCHAR* OrderNames[OrderCount] = {TEXT("Attack"),TEXT("Hold"),TEXT("Follow"),TEXT("Fall back")};
inline constexpr uint32 Colors[Members::Squads] = {0x6aa8ff,0xff7a5c,0x8fe07a,0xffd76a};
}

/** What somebody fighting beside the hero is doing. */
struct FFighterMind
{
    TWeakObjectPtr<AMonster> Enemy;
    /** Seconds until they look round for a better target. */
    float Think = 0;
    float Mercy = 0;
    /** Seconds spent bent over somebody who has fallen. */
    float Aid = 0;
    float Skipped = 0;
    float Stuck = 0;
    bool bDrank = false;
};

/** Where a beast's blow landed. */
struct FBite
{
    /** Party number of whoever was hit, or INDEX_NONE for the hero. */
    int32 Id = INDEX_NONE;
    int32 Damage = 0;
};

/** A place in the vale worth a raid. */
struct FQuarry
{
    const TCHAR* Key;
    const char* Name;
    int32 Aim, Level;
};
