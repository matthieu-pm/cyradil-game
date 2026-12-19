#pragma once

#include "Training.h"

namespace Spells
{
enum EShape { Single, Burst, Line, Cone, Nova, Self };
enum EEffect { Plain, Mend, Ward, Haste, Empower, Leech, Execute, Burn, Slow, Mark, Weaken, Stun, EffectCount };

struct FRank
{
    EShape Shape;
    int Power;
    int Reach;
    int Spread;
    EEffect Effect;
    int Potency;
    int Seconds;

    int Damage(int Base) const { return (Base*Power+50)/100; }
    bool Covers(double Forward, double Side, double ToPrimary) const
    {
        if (Shape == Burst) return ToPrimary <= Spread;
        const double Distance = std::hypot(Forward,Side);
        if (Distance > Reach) return false;
        if (Shape == Cone) return Forward >= Distance*std::cos(Spread*3.141592653589793/180.);
        if (Shape == Line) return Forward >= 0 && std::abs(Side) <= Spread;
        return Shape == Nova;
    }
};

struct FSpell
{
    const char* Name;
    unsigned Color;
    int Cooldown;
    int Windup;
    FRank Ranks[3];

    int Cost() const { return 9 + Cooldown + Windup/5; }
};

inline constexpr int Classes = int(Training::Skills.size());
inline constexpr int Count = 20;
inline constexpr int Slots = 5;
inline constexpr int Levels[Count] = {1,1,1,2,3,4,5,6,8,10,12,15,18,21,24,28,32,36,40,45};
inline constexpr int Mastery[] = {0,10,30};
constexpr int Rank(int Casts) { return Casts >= Mastery[2] ? 2 : Casts >= Mastery[1] ? 1 : 0; }
constexpr bool Magic(int Job) { return Job == Training::Mage || Job == Training::Priest; }
constexpr bool Available(int Id, int Level) { return Id >= 0 && Id < Count && Levels[Id] <= Level; }

// Each spell index is also its permanent save ID within its class.
inline constexpr FSpell Book[Classes][Count] = {
    {
#include "Spells/MageA.inl"
#include "Spells/MageB.inl"
    },{
#include "Spells/WarriorA.inl"
#include "Spells/WarriorB.inl"
    },{
#include "Spells/PriestA.inl"
#include "Spells/PriestB.inl"
    },{
#include "Spells/AssassinA.inl"
#include "Spells/AssassinB.inl"
    },{
#include "Spells/ArcherA.inl"
#include "Spells/ArcherB.inl"
    }
};

struct FStatus
{
    int Amount[EffectCount]{};
    float Remaining[EffectCount]{};
    int PulseCount = 0;

    void Apply(const FRank& R, int Damage)
    {
        if (!R.Seconds) return;
        Amount[R.Effect] = R.Potency;
        Remaining[R.Effect] = float(R.Seconds);
        if (R.Effect == Burn)
        {
            PulseCount = R.Seconds;
            Amount[Burn] = std::max(1,(Damage*R.Potency+50)/100);
        }
    }

    int Tick(float Delta)
    {
        for (int I=0; I<EffectCount; ++I)
        {
            Remaining[I] = std::max(0.f,Remaining[I]-Delta);
            if (!Remaining[I] && I != Burn) Amount[I] = 0;
        }
        const int Next = int(std::ceil(Remaining[Burn]));
        const int Damage = (PulseCount-Next)*Amount[Burn];
        PulseCount = Next;
        return Damage;
    }

    int Incoming(int Damage, int Reduction)
    {
        const int Hit = (Damage*(100-Reduction)+50)/100;
        const int Block = std::min(Hit,Amount[Ward]);
        Amount[Ward] -= Block;
        if (!Amount[Ward]) Remaining[Ward] = 0;
        return Hit-Block;
    }
};

struct FResources
{
    float Mana = 100;
    float Stamina = 100;
    float Cooldown[Classes][Count]{};
    float Rest = 0;

    float& Pool(int Job) { return Magic(Job) ? Mana : Stamina; }
    void Tick(float Delta)
    {
        for (auto& Row : Cooldown)
            for (float& Time : Row) Time = std::max(0.f,Time-Delta);
        const float Regen = std::max(0.f,Delta-Rest);
        Rest = std::max(0.f,Rest-Delta);
        Mana = std::min(100.f,Mana+Regen*8);
        Stamina = std::min(100.f,Stamina+Regen*11);
    }
    bool Spend(int Job, int Id)
    {
        const FSpell& Spell = Book[Job][Id];
        if (Cooldown[Job][Id] > 0 || Pool(Job) < Spell.Cost()) return false;
        Pool(Job) -= Spell.Cost();
        Cooldown[Job][Id] = float(Spell.Cooldown);
        Rest = 1;
        return true;
    }
};
}
