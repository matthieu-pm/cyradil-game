#pragma once

#include <algorithm>

namespace Goblin
{
enum class EKind { Thorn, Bog, Knuckle };

struct FStats
{
    int Level;
    int Health;
    int Damage;
    int Xp;
};

constexpr int Minimum(EKind Kind) { return Kind == EKind::Knuckle ? 4 : 1; }
constexpr int Maximum(EKind Kind) { return Kind == EKind::Knuckle ? 7 : 5; }
constexpr float RespawnSeconds = 60;

constexpr FStats Stats(EKind Kind, int Level)
{
    const bool Elite = Kind == EKind::Knuckle;
    const int First = Minimum(Kind);
    Level = std::clamp(Level, First, Maximum(Kind));
    const auto Scale = [=](int Base) { return (Base*(5+Level-First)+2)/5; };
    return {Level, Scale(Elite ? 100 : 30), Scale(Elite ? 12 : 5), Scale(Elite ? 150 : 30)};
}

struct FFighter
{
    EKind Kind;
    FStats Attributes;
    int Health;
    float Swing = 0;
    float Hurt = 0;
    float Dead = 0;
    bool Engaged = false;

    FFighter(EKind Type, int Level)
        : Kind(Type), Attributes(Stats(Type, Level)), Health(Attributes.Health) {}

    int Hit(int Damage)
    {
        if (!Health || Damage <= 0) return 0;
        Health = std::max(0, Health-Damage);
        Engaged = true;
        Hurt = .6f;
        return Health == 0 ? Attributes.Xp : 0;
    }

    int TickSwing(float Delta, bool InRange)
    {
        Hurt = std::max(0.f, Hurt-Delta);
        if (!Health || !Engaged) return 0;
        if (Swing <= 0 && InRange && Hurt <= 0) Swing = 1.2f;
        const float Previous = Swing;
        Swing = std::max(0.f, Swing-Delta);
        return Previous > .6f && Swing <= .6f && InRange ? Attributes.Damage : 0;
    }
};
}
