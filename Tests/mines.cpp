#include "MinePlan.h"
#include <cassert>
#include <cstdio>
#include <map>
#include <set>
#include <string>

using namespace Mine;

int main()
{
    const std::map<std::string,int> Sockets = {
        {"RailStop",1},{"RailBend",3},{"RailStraight",5},{"RailSwitch",7},{"RailCross",15}
    };
    for (int Mask=1; Mask<16; ++Mask)
    {
        const auto Rail = Track(Mask);
        int Edges = Sockets.at(Rail.Name);
        for (int I=0; I<Rail.Turn; ++I) Edges = ((Edges<<1)&15) | (Edges>>3);
        assert(Edges==Mask);
    }
    std::set<std::string> Layouts;
    std::set<int> Masks;
    for (unsigned Seed=0; Seed<1000; ++Seed)
    {
        auto Plan = Generate(Seed);
        assert(Plan[Start].Mask==1);
        auto Repeat = Generate(Seed);
        std::string Layout;
        std::set<int> Ores;
        std::set<int> Visited{Start};
        std::vector<int> Queue{Start};
        while (!Queue.empty())
        {
            int C = Queue.back();
            Queue.pop_back();
            const auto& Tile = Plan[C];
            assert(Track(Tile.Mask).Name);
            Masks.insert(Tile.Mask);
            if (Tile.Deposit>=0)
            {
                assert(!Tile.Open(Tile.Deposit));
                Ores.insert(Tile.Ore);
            }
            for (int D=0; D<4; ++D)
            {
                if (!Tile.Open(D))
                {
                    assert(Ride(Plan,C,D).empty());
                    continue;
                }
                int Other = Neighbor(C,D);
                assert(Other>=0 && Plan[Other].Open((D+2)%4));
                if (Visited.insert(Other).second) Queue.push_back(Other);
                if (Track(Tile.Mask).Bend) continue;
                auto Route = Ride(Plan,C,D);
                assert(!Route.empty() && Route.back().Out==-1);
                auto Last = Center(C);
                Last.Yaw = D*90;
                for (auto L : Route)
                {
                    auto P = L.Sample(0);
                    assert(std::hypot(P.X-Last.X,P.Y-Last.Y)<1e-6);
                    assert(std::abs(std::remainder(P.Yaw-Last.Yaw,360.))<1e-6);
                    Last = L.Sample(L.Length());
                }
                auto Stop = Center(Route.back().Cell);
                assert(std::hypot(Stop.X-Last.X,Stop.Y-Last.Y)<1e-6);
            }
        }
        for (int C=0; C<Count; ++C)
        {
            assert(bool(Plan[C].Mask)==bool(Visited.count(C)));
            assert(Plan[C].Mask==Repeat[C].Mask && Plan[C].Deposit==Repeat[C].Deposit &&
                   Plan[C].Ore==Repeat[C].Ore && Plan[C].Prop==Repeat[C].Prop);
            Layout += char(Plan[C].Mask);
        }
        assert(Ores.size()==4);
        Layouts.insert(Layout);
    }
    assert(Masks.size()==15 && Layouts.size()>950);
    std::printf("%zu distinct layouts, all 15 rail masks connected\n",Layouts.size());
}
