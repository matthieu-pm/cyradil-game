#include "../Source/Cyradil/Resources.h"
#include <cassert>

int main()
{
    Training::FResources Pool;
    Training::FTarget Target;
    const auto Magic = Training::Skills[Training::Mage];
    assert(Pool.Attack(Target,Magic,0,800,true) && !Target.HasTarget && Pool.Mana == 88);
    Target.Tick(Magic,2);
    assert(Target.Health == 100);
    Pool.Tick(2,false);
    assert(Pool.Attack(Target,Magic,0,std::nullopt,false) && !Target.HasTarget && Pool.Mana == 88);
    Target.Tick(Magic,2);
    Pool.Tick(2,false);
    assert(Pool.Attack(Target,Magic,0,100,true) && Pool.Mana == 88);
    assert(!Pool.Attack(Target,Magic,0,100,true) && Pool.Mana == 88);
    Pool.Tick(.5f,false);
    assert(Pool.Mana == 88 && Pool.Stamina == 100);
    Pool.Tick(2,false);
    assert(Pool.Mana == 100);
    Target = {};
    assert(Pool.Attack(Target,Training::Skills[1],5,100,false) && Pool.Stamina == 92);
    Target = {};
    Pool.Mana = 11;
    assert(!Pool.Attack(Target,Magic,2,100,false) && Target.Impact == 0);
    assert(Pool.Tick(1,true) && Pool.Stamina == 77);
    assert(!Pool.Tick(6,true) && Pool.Stamina == 0);
    assert(!Pool.Attack(Target,Training::Skills[4],4,50,false));
    assert(!Pool.Tick(1,true) && Pool.Stamina < 20);
    assert(!Pool.Tick(1,true) && Pool.Stamina >= 20);
    assert(Pool.Tick(.1f,true));
}
