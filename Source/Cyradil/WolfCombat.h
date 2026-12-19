#pragma once

#include <algorithm>

namespace Wolves
{
enum class ERank { Base, Elite };

struct FStats
{
    int Level;
    int Health;
    int Damage;
    int Xp;
};

constexpr int MinLevel(ERank Rank) { return Rank == ERank::Elite ? 4 : 1; }
constexpr int MaxLevel(ERank Rank) { return Rank == ERank::Elite ? 7 : 5; }

constexpr FStats Stats(ERank Rank, int Level)
{
    Level = std::clamp(Level, MinLevel(Rank), MaxLevel(Rank));
    const int Steps = Level-MinLevel(Rank);
    auto Scale = [Steps](int Base) { return Base+(Base*Steps+2)/5; };
    if (Rank == ERank::Elite) return {Level,Scale(120),Scale(13),Scale(150)};
    return {Level,Scale(50),Scale(7),Scale(30)};
}

constexpr float RespawnSeconds = 30;
constexpr float BiteContact = .52f;
constexpr float BiteDuration = 1.2f;
constexpr float BiteRange = 155;
constexpr float HitDuration = .32f;

struct FCombat
{
    FStats Stats;
    int Health;
    bool Engaged = false;
    float Cooldown = 0;
    float Bite = 0;
    float Hit = 0;
    float Dead = 0;

    explicit FCombat(FStats InStats) : Stats(InStats), Health(Stats.Health) {}

    int Strike(int Damage)
    {
        if (Health == 0 || Damage <= 0) return 0;
        Health = std::max(0, Health-Damage);
        Engaged = Health > 0;
        if (!Engaged)
        {
            Hit = Bite = 0;
            return Stats.Xp;
        }
        if (Bite <= 0 && Hit <= 0) Hit = HitDuration;
        return 0;
    }

    int Tick(float Delta, bool InRange)
    {
        if (!Health)
        {
            Dead += Delta;
            return 0;
        }
        if (!Engaged) return 0;
        Hit = std::max(0.f, Hit-Delta);
        Cooldown = std::max(0.f, Cooldown-Delta);
        if (Bite > 0)
        {
            const float Contact = BiteDuration-BiteContact;
            const bool Pending = Bite > Contact;
            Bite = std::max(0.f, Bite-Delta);
            if (Pending && Bite <= Contact && InRange) return Stats.Damage;
        }
        else if (InRange && Cooldown == 0 && Hit == 0)
        {
            Hit = 0;
            Bite = BiteDuration;
            Cooldown = 1.7f;
        }
        return 0;
    }
};
}
