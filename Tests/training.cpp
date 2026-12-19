#include "Training.h"
#include <cassert>
#include <cstdio>

int main()
{
    constexpr int Allowed[5][2] = {{0,2},{1,3},{2,0},{3,4},{4,3}};
    constexpr float Ranges[] = {740,210,550,170,900};
    for (int Job=0; Job<5; ++Job)
    {
        const auto [Primary,Alternate] = Allowed[Job];
        assert(Training::OtherWeapon(Job,Primary) == Alternate);
        assert(Training::OtherWeapon(Job,Alternate) == Primary);
        for (int Held=-1; Held<=5; ++Held)
            assert(Training::Equip(Job,Held) == (Held == Alternate ? Alternate : Primary));
    }
    int Count = 0;
    for (int Job=0; Job<5; ++Job)
    for (int Hood=0; Hood<4; ++Hood)
    for (int Cape=0; Cape<4; ++Cape)
    for (int Coat=0; Coat<3; ++Coat)
    for (int Gloves=0; Gloves<3; ++Gloves)
    for (int Boots=0; Boots<3; ++Boots)
    for (int Weapon=0; Weapon<5; ++Weapon)
    {
        Training::FLoadout Gear(Job,Hood,Cape,Coat,Gloves,Boots,Weapon);
        const int Id = Weapon == Allowed[Job][1] ? Weapon : Allowed[Job][0];
        const bool Magic = Job == 0 || Job == 2;
        assert(Gear.Skill.Name == Training::Skills[Magic ? Job : Id].Name);
        assert(Gear.Skill.Color == Training::Skills[Job].Color);
        assert(Gear.Skill.Reach == Ranges[Id]);
        Training::FLoadout Expected(Job,Hood,Cape,Coat,Gloves,Boots,Id);
        assert(Gear.Skill.Damage == Expected.Skill.Damage && Gear.Skill.Recovery == Expected.Skill.Recovery);
        assert(Gear.Speed == Expected.Speed);
        Training::FTarget Target;
        assert(!Target.Attack(Gear.Skill,Gear.Skill.Reach+1));
        assert(Target.Attack(Gear.Skill,Gear.Skill.Reach));
        assert(Target.MotionPhase(Gear.Skill,Id) == 0);
        Target.Tick(Gear.Skill,Gear.Skill.Delay);
        assert(Target.MotionPhase(Gear.Skill,Id) > .999f);
        assert(Target.Health == 100-Gear.Skill.Damage);
        Target.Tick(Gear.Skill,Gear.Skill.Recovery);
        assert(Target.MotionPhase(Gear.Skill,Id) > 1.999f);
        assert(Gear.Skill.Recovery > Gear.Skill.Delay);
        assert(Gear.Speed > 0 && Gear.Skill.Damage >= Training::Skills[Job].Damage);
        ++Count;
    }
    std::printf("%d class and equipment combinations passed\n", Count);
    for (const auto& Skill : Training::Skills)
    {
        Training::FTarget Dummy;
        assert(!Dummy.Attack(Skill,Skill.Reach+1));
        assert(Dummy.Attack(Skill,Skill.Reach));
        assert(!Dummy.Attack(Skill,0));
        Dummy.Tick(Skill,Skill.Delay*.5f);
        assert(Dummy.Health==100);
        Dummy.Tick(Skill,Skill.Delay*.5f);
        assert(Dummy.Health==100-Skill.Damage);
        assert(!Dummy.Attack(Skill,0));
        for (int Count=1; Dummy.Health>0; ++Count)
        {
            assert(Count<10);
            Dummy.Tick(Skill,Skill.Recovery);
            assert(Dummy.Attack(Skill,1));
            Dummy.Tick(Skill,Skill.Delay);
        }
        assert(Dummy.Health==0);
        Dummy.Tick(Skill,1.3f);
        assert(!Dummy.Attack(Skill,1));
        Dummy.Tick(Skill,.6f);
        assert(Dummy.Health==100);
        assert(Dummy.Attack(Skill,0));
        std::printf("%s passed\n",Skill.Name);
    }
}
