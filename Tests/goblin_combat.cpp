#include "GoblinCombat.h"
#include "Training.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Goblin;
    for (auto Kind : {EKind::Thorn, EKind::Bog, EKind::Knuckle})
    {
        const bool Elite = Kind == EKind::Knuckle;
        assert(Stats(Kind,0).Level == (Elite ? 4 : 1));
        assert(Stats(Kind,100).Level == (Elite ? 7 : 5));
        for (int Level=Minimum(Kind); Level<=Maximum(Kind); ++Level)
        {
            FFighter Enemy(Kind,Level);
            const int Step = Level-Minimum(Kind);
            const int Damage[] = {12,14,17,19};
            assert(Enemy.Attributes.Level == Level);
            assert(Enemy.Health == (Elite ? 100+20*Step : 30+6*Step));
            assert(Enemy.Attributes.Damage == (Elite ? Damage[Step] : 5+Step));
            const int Reward = Elite ? 150+30*Step : 30+6*Step;
            assert(Enemy.Attributes.Xp == Reward);
            assert(Enemy.TickSwing(10,true) == 0 && !Enemy.Engaged && Enemy.Swing == 0);
            assert(Enemy.Hit(1) == 0 && Enemy.Engaged);
            assert(Enemy.TickSwing(.61f,false) == 0);
            assert(Enemy.TickSwing(.55f,true) == 0);
            assert(Enemy.TickSwing(.1f,false) == 0);
            assert(Enemy.TickSwing(.6f,true) == 0);
            assert(Enemy.TickSwing(.61f,true) == Enemy.Attributes.Damage);
            assert(Enemy.TickSwing(.2f,true) == 0);
            assert(Enemy.Hit(500) == Reward && Enemy.Health == 0);
            assert(Enemy.Hit(500) == 0 && Enemy.TickSwing(2,true) == 0);
        }
    }
    Training::FTarget Target;
    auto Skill = Training::Skills[Training::Longsword];
    Target.Reset = 1;
    assert(Target.Attack(Skill,100) && !Target.HasTarget);
    assert(!Target.Advance(Skill.Recovery) && Target.Flash==0);
    assert(Target.Attack(Skill,100,false));
    assert(!Target.Advance(.1f) && Target.Advance(.3f));
    assert(!Target.Advance(.1f) && !Target.Attack(Skill,100,false));
    assert(!Target.Advance(1) && Target.Health == 100);
    std::puts("Goblin levels, retaliation, dodge, reward and cooldown passed");
}
