#pragma once

#include "Training.h"

namespace Training
{
struct FResources
{
    float Mana = 100;
    float Stamina = 100;
    float ManaDelay = 0;
    float StaminaDelay = 0;
    bool Exhausted = false;

    static bool Magical(int Held) { return Form(Held) == Staff || Form(Held) == Scepter; }
    static int Cost(int Held) { return Magical(Held) ? 12 : 8; }
    bool Ready(int Held) const { return (Magical(Held) ? Mana : Stamina) >= Cost(Held); }

    bool Attack(FTarget& Target, const FSkill& Skill, int Held, std::optional<double> Distance, bool Dummy)
    {
        if (!Ready(Held) || !Target.Attack(Skill,Distance,Dummy)) return false;
        (Magical(Held) ? Mana : Stamina) -= Cost(Held);
        (Magical(Held) ? ManaDelay : StaminaDelay) = .65f;
        return true;
    }

    bool Tick(float Delta, bool Sprinting)
    {
        auto Recover = [Delta](float& Value, float& Delay, float Rate) {
            Value = std::min(100.f,Value+Rate*std::max(0.f,Delta-Delay));
            Delay = std::max(0.f,Delay-Delta);
        };
        Recover(Mana,ManaDelay,10);
        if (Sprinting && !Exhausted && Stamina > 0)
        {
            Stamina = std::max(0.f,Stamina-15*Delta);
            StaminaDelay = .65f;
            Exhausted = Stamina == 0;
            return !Exhausted;
        }
        if (Stamina == 0) Exhausted = true;
        Recover(Stamina,StaminaDelay,20);
        if (Stamina >= 20) Exhausted = false;
        return false;
    }
};
}
