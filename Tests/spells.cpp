#include "Spells.h"
#include "Spells/Glyphs.h"
#include <cassert>
#include <set>
#include <string>
#include <iostream>

int main()
{
    using namespace Spells;
    FResources Shared;
    Training::FTarget Target;
    assert(Shared.Attack(Target,Training::Skills[Training::Mage],0,100,true));
    assert(Shared.Spend(Training::Mage,0));
    const float AfterCast = 88-Book[Training::Mage][0].Cost();
    assert(Shared.Mana==AfterCast);
    assert(Shared.Tick(1,true));
    assert(Shared.Mana==AfterCast && Shared.Stamina==85);
    assert(Shared.Spend(Training::Warrior,0));
    Shared.Tick(1.5f,false);
    assert(Shared.Stamina==85-Book[Training::Warrior][0].Cost()+5.5f);
    assert(Shared.Mana==AfterCast+12);
    assert(Shared.Cooldown[Training::Mage][0]==Book[Training::Mage][0].Cooldown-2.5f);

    std::set<std::string> Names, Icons;
    int Checked = 0;
    for (int Job=0; Job<Classes; ++Job)
    for (int Id=0; Id<Count; ++Id)
    {
        const auto& Spell = Book[Job][Id];
        std::string Icon;
        for (const auto& Row : Glyphs[Job][Id].Rows)
        {
            assert(std::string(Row).size()==FGlyph::Side);
            for (int X=0; X<FGlyph::Side; ++X) Icon += Row[X]=='.' ? '.' : '#';
        }
        assert(Icons.emplace(Icon).second);
        assert(Spell.Name && Names.emplace(Spell.Name).second);
        assert(Spell.Cooldown>=3 && Spell.Windup>=12 && Spell.Windup<=75);
        assert(!Available(Id,Levels[Id]-1) && Available(Id,Levels[Id]));
        FResources Resources;
        assert(Resources.Spend(Job,Id));
        assert(Resources.Pool(Job)==100-Spell.Cost());
        assert(!Resources.Spend(Job,Id));
        Resources.Tick(30);
        assert(Resources.Pool(Job)==100 && Resources.Cooldown[Job][Id]==0);
        Resources.Pool(Job)=0;
        assert(!Resources.Spend(Job,Id));
        for (int I=0; I<3; ++I)
        {
            const auto& R = Spell.Ranks[I];
            assert(Rank(Mastery[I])==I);
            assert(Rank(Mastery[I]-1)==std::max(0,I-1));
            if (R.Shape==Self) assert(R.Power==0 && R.Reach==0 && R.Effect>=Mend && R.Effect<=Empower);
            else assert(R.Power>0 && R.Reach>0 && R.Reach<=1100);
            if (I)
            {
                const auto& Prev = Spell.Ranks[I-1];
                assert(R.Power>Prev.Power || R.Potency>Prev.Potency);
                assert(R.Power>=Prev.Power && R.Potency>=Prev.Potency && R.Seconds>=Prev.Seconds);
                assert(R.Reach>=Prev.Reach && R.Spread>=Prev.Spread);
                assert(R.Effect==Prev.Effect || Prev.Effect==Plain);
                assert(R.Shape==Prev.Shape || (Prev.Shape==Single && (R.Shape==Line || R.Shape==Burst)));
            }
            if (R.Shape==Line || R.Shape==Cone)
            {
                assert(R.Covers(60,0,500));
                assert(!R.Covers(-60,0,500));
                assert(!R.Covers(R.Reach+1,0,0));
            }
            if (R.Shape==Burst) assert(R.Covers(0,0,R.Spread) && !R.Covers(0,0,R.Spread+1));
            if (R.Shape==Nova) assert(R.Covers(-R.Reach,0,0) && !R.Covers(0,R.Reach+1,0));
            FStatus Status;
            Status.Apply(R,100);
            if (R.Effect==Ward)
            {
                assert(Status.Incoming(10,50)==0);
                assert(Status.Incoming(100,0)==105-R.Potency);
            }
            int Pulses = Status.Tick(.5f);
            assert(!Pulses);
            Pulses += Status.Tick(1.7f);
            Pulses += Status.Tick(20);
            assert(Pulses==(R.Effect==Burn ? R.Seconds*R.Potency : 0));
            assert(!Status.Tick(1) && !Status.Remaining[R.Effect]);
            ++Checked;
        }
    }
    assert(Names.size()==100 && Checked==300);
    std::cout << Names.size() << " spells, " << Checked << " ranks passed\n";
}
