#include "DungeonPlan.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <set>
#include <string>

using namespace Dungeon;

int main()
{
    static_assert(Pitch-RoomSize==600 && Rise==10*12);
    std::set<std::string> Defaults;
    for (auto Theme : {ETheme::Desert,ETheme::Forest,ETheme::Mountain,ETheme::Mine,ETheme::Tomb})
    {
        std::set<std::string> Layouts;
        for (unsigned Seed=0; Seed<1000; ++Seed)
        {
            const auto Plan = Generate(Theme,Seed), Repeat = Generate(Theme,Seed);
            assert(Plan[Start].Mask==1 && Plan[Start].Height==0);
            assert(Plan[First].Treasure && std::abs(Plan[First].Height)==Rise);
            std::set<int> Reached{Start};
            std::vector<int> Stack{Start};
            while (!Stack.empty())
            {
                const int C = Stack.back();
                Stack.pop_back();
                for (int D=0; D<4; ++D)
                {
                    if (!Plan[C].Open(D)) continue;
                    const int Next = Neighbor(C,D);
                    assert(Next>=0 && Plan[Next].Open((D+2)%4));
                    const int H = std::abs(Plan[C].Height-Plan[Next].Height);
                    assert(H==0 || H==Rise);
                    if (Reached.insert(Next).second) Stack.push_back(Next);
                }
            }
            int Chests = 0, Traps = 0, Pits = 0;
            std::string Layout;
            for (int C=0; C<Count; ++C)
            {
                const auto& A = Plan[C];
                const auto& B = Repeat[C];
                assert(A.Mask==B.Mask && A.Height==B.Height && A.Style==B.Style);
                assert(A.Treasure==B.Treasure && A.Trap==B.Trap && A.Pit==B.Pit);
                assert(bool(A.Mask)==bool(Reached.count(C)));
                assert(A.Trap+A.Pit+A.Treasure<=1);
                Pits += A.Pit;
                Chests += A.Treasure;
                Traps += A.Trap;
                Layout += char('A'+A.Mask);
            }
            assert(Reached.size()>=10 && Chests>=2 && Traps>=1 && Pits>=1);
            Layouts.insert(Layout);
            if (Seed==47) assert(Defaults.insert(Layout).second);
        }
        assert(Layouts.size()>=16);
        std::printf("%zu distinct graphs in 1000 seeds\n",Layouts.size());
    }
}
