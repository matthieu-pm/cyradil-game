#include "WolfCombat.h"
#include "Training.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Wolves;
    constexpr FStats Base[] = {{1,50,7,30},{2,60,8,36},{3,70,10,42},{4,80,11,48},{5,90,13,54}};
    constexpr FStats Elite[] = {{4,120,13,150},{5,144,16,180},{6,168,18,210},{7,192,21,240}};
    for (auto Rank : {ERank::Base, ERank::Elite})
    {
        const auto* Table = Rank==ERank::Base ? Base : Elite;
        const int Count = Rank==ERank::Base ? 5 : 4;
        for (int I=-1; I<=Count; ++I)
        {
            const auto Expected = Table[std::clamp(I,0,Count-1)];
            const auto Actual = Stats(Rank,Table[0].Level+I);
            assert(Actual.Level==Expected.Level && Actual.Health==Expected.Health);
            assert(Actual.Damage==Expected.Damage && Actual.Xp==Expected.Xp);
            FCombat Wolf(Actual);
            assert(Wolf.Tick(5,true)==0 && !Wolf.Engaged && !Wolf.Bite);
            assert(!Wolf.Strike(1) && Wolf.Engaged);
            assert(!Wolf.Tick(1,false) && !Wolf.Bite);
            assert(!Wolf.Tick(.05f,true) && Wolf.Bite>0);
            assert(!Wolf.Tick(.4f,true));
            assert(Wolf.Tick(.15f,true)==Expected.Damage);
            assert(!Wolf.Tick(.7f,true));
            assert(!Wolf.Tick(.6f,true) && Wolf.Bite>0);
            assert(!Wolf.Tick(.6f,false));
            assert(!Wolf.Tick(.4f,true));
            assert(Wolf.Strike(1000)==Expected.Xp && !Wolf.Health && !Wolf.Engaged);
            assert(!Wolf.Strike(1000) && !Wolf.Tick(30,true) && Wolf.Dead==RespawnSeconds);
        }
    }
    for (const auto& Skill : Training::Skills)
    {
        Training::FAttack Timing;
        assert(Timing.Attack(Skill,Skill.Reach));
        assert(!Timing.Advance(Skill.Delay*.5f));
        assert(Timing.Advance(Skill.Delay*.5f));
        assert(!Timing.Attack(Skill,0));
        assert(!Timing.Advance(Skill.Recovery));
        assert(Timing.Attack(Skill,0));
    }
    std::puts("Wolf levels, retaliation, dodge, kill rewards and player timing passed");
}
