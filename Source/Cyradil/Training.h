#pragma once

#include <algorithm>
#include <array>
#include <iterator>

namespace Training
{
struct FSkill
{
    const char* Name;
    int Damage;
    float Reach;
    float Delay;
    float Recovery;
    unsigned Color;
};

inline constexpr std::array<FSkill,5> Skills{{
    {"Ember bolt", 36, 740, .40f, 1.15f, 0xff6935},
    {"Cleave", 30, 210, .30f, .75f, 0xfadca4},
    {"Sunstrike", 26, 550, .32f, .85f, 0xffdc56},
    {"Quick stab", 19, 170, .16f, .4f, 0xa680ff},
    {"Piercing arrow", 24, 900, .31f, .65f, 0x86efd2}
}};

enum EWeapon { Staff, Longsword, Scepter, Dirk, Bow };

enum ETier { Common, Rare, Epic, Legendary };

struct FItem
{
    const char* Name;
    int Power;
    int Haste;
    int Speed;
    int Tier = Common;
};

struct FWeapon
{
    const char* Name;
    int Power;
    int Haste;
    int Speed;
    int Tier;
    EWeapon Kind;
};

// Item index doubles as the mesh suffix, so new entries only ever go at the end.
inline constexpr FItem Head[] = {{"Forest hood",0,3,2},{"Sage hat",3,0,-1},{"Veil",1,5,0},{"Bare",0,0,0},
#include "Gear/Head.inl"
};
inline constexpr FItem Cape[] = {{"Quiver cloak",2,0,3},{"Star mantle",4,0,-3},{"Crimson cape",0,4,0},{"None",0,0,0},
#include "Gear/Cloak.inl"
};
inline constexpr FItem Torso[] = {{"Hunting leathers",1,0,5},{"Silk robes",2,5,-2},{"Steel plate",6,-3,-7},
#include "Gear/Torso.inl"
};
inline constexpr FItem Hands[] = {{"Bracers",1,3,0},{"Silk wraps",0,8,0},{"Gauntlets",4,-2,-1},
#include "Gear/Hands.inl"
};
inline constexpr FItem Feet[] = {{"Trail boots",0,0,10},{"Soft shoes",0,3,5},{"Sabatons",3,0,-4},
#include "Gear/Feet.inl"
};
// The first five are the starter weapons; their index equals their kind.
inline constexpr FWeapon Weapon[] = {{"Ash staff",5,0,0,Common,Staff},{"Longsword",9,-9,-3,Common,Longsword},
                                     {"Sun scepter",3,5,1,Common,Scepter},{"Dirk",2,10,5,Common,Dirk},
                                     {"Yew bow",4,2,2,Common,Bow},
#include "Gear/Staff.inl"
#include "Gear/Longsword.inl"
#include "Gear/Scepter.inl"
#include "Gear/Dirk.inl"
#include "Gear/Bow.inl"
};

inline constexpr int HeadCount = int(std::size(Head));
inline constexpr int CapeCount = int(std::size(Cape));
inline constexpr int TorsoCount = int(std::size(Torso));
inline constexpr int HandsCount = int(std::size(Hands));
inline constexpr int FeetCount = int(std::size(Feet));
inline constexpr int WeaponCount = int(std::size(Weapon));
inline constexpr int NoHead = 3;
inline constexpr int NoCape = 3;
inline constexpr int StarterTorsos = 3;

constexpr EWeapon KindOf(int Held)
{
    return Held >= 0 && Held < WeaponCount ? Weapon[Held].Kind : Staff;
}

inline constexpr std::array<std::array<int,2>,5> ClassWeapons{{
    {Staff, Scepter},
    {Longsword, Dirk},
    {Scepter, Staff},
    {Dirk, Bow},
    {Bow, Dirk}
}};

constexpr bool CanWield(int Job, int Held)
{
    const auto& Pair = ClassWeapons[Job];
    return Held >= 0 && Held < WeaponCount && (KindOf(Held) == Pair[0] || KindOf(Held) == Pair[1]);
}

constexpr int Equip(int Job, int Held)
{
    return CanWield(Job,Held) ? Held : ClassWeapons[Job][0];
}

// Steps through every weapon the class can wield: the primary kind first, then the alternate,
// each starting with its starter weapon.
constexpr int CycleWeapon(int Job, int Held, int Direction)
{
    int Order[WeaponCount] = {};
    int Count = 0;
    int At = 0;
    const int Current = Equip(Job,Held);
    for (int Kind : ClassWeapons[Job])
        for (int Id = 0; Id < WeaponCount; ++Id)
            if (Weapon[Id].Kind == Kind)
            {
                if (Id == Current) At = Count;
                Order[Count++] = Id;
            }
    return Order[((At+Direction)%Count+Count)%Count];
}

constexpr int AttackCount = 5;

constexpr FSkill BasicAttack(int Job, int Held)
{
    const int Id = KindOf(Equip(Job,Held));
    FSkill Result = Skills[Job];
    Result.Reach = Skills[Id].Reach;
    if (Id != Staff && Id != Scepter)
    {
        Result.Name = Skills[Id].Name;
        Result.Delay = Skills[Id].Delay;
    }
    return Result;
}

struct FLoadout
{
    FSkill Skill;
    float Speed = 1;

    FLoadout(int Job, int Hood, int Cloak, int Coat, int Gloves, int Boots, int Held)
        : Skill(BasicAttack(Job,Held))
    {
        int Haste = 0;
        auto Wear = [&](const auto& Item)
        {
            Skill.Damage += Item.Power;
            Haste += Item.Haste;
            Speed += Item.Speed*.01f;
        };
        Wear(Head[Hood]);
        Wear(Cape[Cloak]);
        Wear(Torso[Coat]);
        Wear(Hands[Gloves]);
        Wear(Feet[Boots]);
        Wear(Weapon[Equip(Job,Held)]);
        Skill.Recovery *= 1.f-Haste*.01f;
        Skill.Delay = std::min(Skill.Delay,Skill.Recovery*.58f);
    }
};

struct FTarget
{
    int Health = 100;
    float Recovery = 0;
    float Impact = 0;
    float Reset = 0;
    float Flash = 0;
    bool InReach = true;

    bool Attack(const FSkill& Skill, double Distance)
    {
        if (Recovery > 0 || Reset > 0) return false;
        InReach = Distance <= Skill.Reach;
        if (!InReach) return false;
        Impact = Skill.Delay;
        Recovery = Skill.Recovery;
        return true;
    }

    float MotionPhase(const FSkill& Skill, EWeapon Kind) const
    {
        const float Elapsed = Skill.Recovery-Recovery;
        const bool Melee = Kind == Longsword || Kind == Dirk;
        const float Contact = Skill.Delay*(Melee ? 1.f : .68f);
        const float Finish = std::min(Skill.Recovery,Contact+.42f);
        if (Elapsed < Contact) return Elapsed/Contact;
        return 1.f+std::min(1.f,(Elapsed-Contact)/(Finish-Contact));
    }

    void Tick(const FSkill& Skill, float Delta)
    {
        Recovery = std::max(0.f, Recovery-Delta);
        Flash = std::max(0.f, Flash-Delta);
        if (Reset > 0 && (Reset -= Delta) <= 0) Health = 100;
        if (Impact > 0 && (Impact -= Delta) <= 0)
        {
            Health = std::max(0, Health-Skill.Damage);
            Flash = .22f;
            if (Health == 0) Reset = 1.8f;
        }
    }
};
}
