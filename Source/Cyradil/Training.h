#pragma once

#include <algorithm>
#include <array>
#include <cmath>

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

struct FItem
{
    const char* Name;
    int Power;
    int Haste;
    int Speed;
    /** Hit flash and blade glow color for legendary weapons, or 0. */
    unsigned Glow = 0;
};

inline constexpr FItem Head[] = {{"Forest hood",0,3,2},{"Sage hat",3,0,-1},{"Veil",1,5,0},{"Bare",0,0,0}};
inline constexpr FItem Cape[] = {{"Quiver cloak",2,0,3},{"Star mantle",4,0,-3},{"Crimson cape",0,4,0},{"None",0,0,0}};
inline constexpr FItem Torso[] = {{"Hunting leathers",1,0,5},{"Silk robes",2,5,-2},{"Steel plate",6,-3,-7}};
inline constexpr FItem Hands[] = {{"Bracers",1,3,0},{"Silk wraps",0,8,0},{"Gauntlets",4,-2,-1}};
inline constexpr FItem Feet[] = {{"Trail boots",0,0,10},{"Soft shoes",0,3,5},{"Sabatons",3,0,-4}};
inline constexpr FItem Weapon[] = {{"Ash staff",5,0,0},{"Longsword",9,-9,-3},{"Sun scepter",3,5,1},
                                    {"Dirk",2,10,5},{"Yew bow",4,2,2},
                                    {"Voidblade",16,-6,-2,0x38f29a},
                                    {"Fate of the Wanderer",12,0,4,0x4cc8ff},
                                    {"Tear of the Divine Dragon",20,-12,-4,0x3fe0ff},
                                    {"Revenge of the Phoenix",15,-3,0,0xff4a2a},
                                    {"Sword of Forgotten Dreams",11,6,1,0x46f0d8},
                                    {"Twilight Blade",14,-2,2,0xff2e3c},
                                    {"Aurora Radiance",13,3,0,0xa77bff}};

enum EWeapon { Staff, Longsword, Scepter, Dirk, Bow, FirstLegendary };
enum EClass { Mage, Warrior, Priest, Assassin, Archer };

constexpr int WeaponCount = int(std::size(Weapon));

constexpr bool IsLegendary(int Held)
{
    return Held >= FirstLegendary && Held < WeaponCount;
}

/** The weapon whose motions, reach and scaling a weapon uses. Legendary swords fight as longswords. */
constexpr int Form(int Held)
{
    return IsLegendary(Held) ? Longsword : Held;
}

inline constexpr std::array<std::array<int,2>,5> ClassWeapons{{
    {Staff, Scepter},
    {Longsword, Dirk},
    {Scepter, Staff},
    {Dirk, Bow},
    {Bow, Dirk}
}};

/** A class wields its two class weapons. Warriors also wield every legendary sword. */
constexpr bool CanWield(int Job, int Held)
{
    const auto& Pair = ClassWeapons[Job];
    return Held == Pair[0] || Held == Pair[1] || (Job == Warrior && IsLegendary(Held));
}

constexpr int Equip(int Job, int Held)
{
    return CanWield(Job,Held) ? Held : ClassWeapons[Job][0];
}

/** The next weapon the class can wield, in weapon order, stepping by Direction (1 or -1). */
constexpr int NextWeapon(int Job, int Held, int Direction)
{
    int Next = Equip(Job,Held);
    do Next = (Next+Direction+WeaponCount)%WeaponCount;
    while (!CanWield(Job,Next));
    return Next;
}

constexpr int AttackCount = 5;

constexpr FSkill BasicAttack(int Job, int Held)
{
    const int Id = Equip(Job,Held);
    const FSkill& Style = Skills[Form(Id)];
    FSkill Result = Skills[Job];
    Result.Reach = Style.Reach;
    if (Id != Staff && Id != Scepter)
    {
        Result.Name = Style.Name;
        Result.Delay = Style.Delay;
    }
    if (Weapon[Id].Glow) Result.Color = Weapon[Id].Glow;
    return Result;
}

enum EStat { Vitality, Intelligence, Agility, Strength, Luck, Charm };

constexpr int StatCount = 6;
constexpr int StatCap = 100;
constexpr int StartingPoints = 5;
constexpr int PointsPerLevel = 5;
constexpr int BaseHealth = 100;
constexpr int HealthPerVitality = 5;

inline constexpr const char* StatNames[StatCount] = {"Vitality","Intelligence","Agility","Strength","Luck","Charm"};

constexpr int MaxLevel = 100;
constexpr int BaseXp = 100;

constexpr int StatPoints(int Level)
{
    return StartingPoints+PointsPerLevel*(std::clamp(Level,1,MaxLevel)-1);
}

/** XP needed to go from Level to Level+1: BaseXp × Level^1.6, or 0 at the level cap. */
inline int XpToNext(int Level)
{
    return Level >= MaxLevel ? 0 : int(std::lround(BaseXp*std::pow(std::max(Level,1),1.6)));
}

/** Adds XP, carrying the remainder through every level it completes. XP stays 0 at the cap. */
inline void GainXp(int& Level, int& Xp, int Amount)
{
    Xp += std::max(Amount,0);
    while (Level < MaxLevel && Xp >= XpToNext(Level)) Xp -= XpToNext(Level++);
    if (Level >= MaxLevel) Xp = 0;
}

/** The stat that scales a weapon's basic attack: spells use Intelligence, the bow Agility, blades Strength. */
constexpr int DamageStat(int Held)
{
    const int Id = Form(Held);
    return Id == Bow ? Agility : Id == Longsword || Id == Dirk ? Strength : Intelligence;
}

/** Damage bonus in percent per point of DamageStat. */
constexpr int DamagePercent(int Stat)
{
    return Stat == Agility ? 3 : 5;
}

struct FStats
{
    std::array<int,StatCount> Value{};

    constexpr int Spent() const
    {
        int Total = 0;
        for (int Points : Value) Total += Points;
        return Total;
    }

    constexpr int Unspent(int Level) const { return StatPoints(Level)-Spent(); }
    constexpr bool CanRaise(int Stat, int Level) const { return Value[Stat] < StatCap && Unspent(Level) > 0; }
    constexpr int MaxHealth() const { return BaseHealth+HealthPerVitality*Value[Vitality]; }
    constexpr int LootPercent() const { return 5*Value[Luck]; }
    constexpr int NegotiationPercent() const { return 5*Value[Charm]; }

    /** Clamps each stat to the cap, then refunds points from the last stats until the level can afford them. */
    constexpr void Fit(int Level)
    {
        for (int& Points : Value) Points = std::clamp(Points,0,StatCap);
        for (int Stat = StatCount-1; Stat >= 0 && Unspent(Level) < 0; --Stat)
            Value[Stat] = std::max(0,Value[Stat]+Unspent(Level));
    }
};

struct FLoadout
{
    FSkill Skill;
    float Speed = 1;

    FLoadout(int Job, int Hood, int Cloak, int Coat, int Gloves, int Boots, int Held, const FStats& Stats = {})
        : Skill(BasicAttack(Job,Held))
    {
        int Haste = 0;
        for (auto Item : {Head[Hood],Cape[Cloak],Torso[Coat],Hands[Gloves],Feet[Boots],Weapon[Equip(Job,Held)]})
        {
            Skill.Damage += Item.Power;
            Haste += Item.Haste;
            Speed += Item.Speed*.01f;
        }
        Skill.Recovery *= 1.f-Haste*.01f;
        Skill.Delay = std::min(Skill.Delay,Skill.Recovery*.58f);
        const int Stat = DamageStat(Equip(Job,Held));
        Skill.Damage = (Skill.Damage*(100+DamagePercent(Stat)*Stats.Value[Stat])+50)/100;
        Speed += Stats.Value[Agility]*.01f;
    }
};

struct FAttack
{
    float Recovery = 0;
    float Impact = 0;
    float Flash = 0;
    bool InReach = true;

    bool Attack(const FSkill& Skill, double Distance)
    {
        if (Recovery > 0) return false;
        InReach = Distance <= Skill.Reach;
        if (!InReach) return false;
        Impact = Skill.Delay;
        Recovery = Skill.Recovery;
        return true;
    }

    float MotionPhase(const FSkill& Skill, int Held) const
    {
        const float Elapsed = Skill.Recovery-Recovery;
        const bool Melee = Form(Held) == Longsword || Form(Held) == Dirk;
        const float Contact = Skill.Delay*(Melee ? 1.f : .68f);
        const float Finish = std::min(Skill.Recovery,Contact+.42f);
        if (Elapsed < Contact) return Elapsed/Contact;
        return 1.f+std::min(1.f,(Elapsed-Contact)/(Finish-Contact));
    }

    bool Advance(float Delta)
    {
        Recovery = std::max(0.f, Recovery-Delta);
        Flash = std::max(0.f, Flash-Delta);
        if (Impact <= 0 || (Impact -= Delta) > 0) return false;
        Flash = .22f;
        return true;
    }
};

struct FTarget : FAttack
{
    int Health = 100;
    float Reset = 0;

    bool Attack(const FSkill& Skill, double Distance, bool Dummy = true)
    {
        return (!Dummy || Reset <= 0) && FAttack::Attack(Skill,Distance);
    }

    bool Advance(float Delta)
    {
        if (Reset > 0 && (Reset -= Delta) <= 0) Health = 100;
        return FAttack::Advance(Delta);
    }

    void Tick(const FSkill& Skill, float Delta)
    {
        if (Advance(Delta))
        {
            Health = std::max(0, Health-Skill.Damage);
            if (Health == 0) Reset = 1.8f;
        }
    }
};
}
