#pragma once

#include <array>
#include <random>
#include <vector>

namespace Dungeon
{
enum class ETheme { Desert, Forest, Mountain, Mine, Tomb };
constexpr int Width = 5, Count = Width*Width, Start = 2, First = Start+Width;
constexpr int North[] = {1,0,-1,0}, East[] = {0,1,0,-1};
constexpr int Pitch = 1500, RoomSize = 900, Rise = 120;

struct FRoom
{
    int Mask = 0;
    int Height = 0;
    int Style = 0;
    bool Treasure = false;
    bool Trap = false;
    bool Pit = false;
    bool Open(int D) const { return Mask & (1<<D); }
};

using FPlan = std::array<FRoom,Count>;

inline int Neighbor(int C, int D)
{
    const int Row = C/Width+North[D], Col = C%Width+East[D];
    return Row<0 || Row>=Width || Col<0 || Col>=Width ? -1 : Row*Width+Col;
}

inline FPlan Generate(ETheme Theme, unsigned Seed)
{
    FPlan Plan{};
    std::mt19937 Random(Seed);
    auto Link = [&](int C, int D) {
        const int Next = Neighbor(C,D);
        Plan[C].Mask |= 1<<D;
        Plan[Next].Mask |= 1<<((D+2)%4);
        return Next;
    };
    Link(Start,0);
    switch (Theme)
    {
    case ETheme::Desert:
    {
        // A ring of courtyards with outlying shrines.
        const int Depth = 2+Random()%2;
        for (int D : {1,3})
        {
            int C = Link(First,D);
            const int Shrine = Random()%(Depth+1);
            for (int I=0; I<=Depth; ++I)
            {
                if (I==Shrine) Link(C,D);
                if (I<Depth) C = Link(C,0);
            }
            Link(C,(D+2)%4);
        }
        if (Depth==2) Link(First+2*Width,0);
        break;
    }
    case ETheme::Forest:
    {
        // Grow a tree one free edge at a time, keeping the entrance clear.
        std::vector<int> Frontier{First};
        for (int I=0; I<11; ++I)
        {
            std::vector<int> Edges;
            for (int C : Frontier)
                for (int D=0; D<4; ++D)
                {
                    const int Next = Neighbor(C,D);
                    if (Next>=Width && !Plan[Next].Mask) Edges.push_back(4*C+D);
                }
            const int Edge = Edges[Random()%Edges.size()];
            Frontier.push_back(Link(Edge/4,Edge%4));
        }
        break;
    }
    case ETheme::Mountain:
    {
        int C = First, D = Random()%2 ? 1 : 3;
        for (int Row=1; Row<Width; ++Row)
        {
            const int Target = Start+East[D]*(1+int(Random()%2));
            if (Row==1) Link(C,(D+2)%4);
            while (C%Width!=Target) C = Link(C,D);
            if (Row<Width-1) C = Link(C,0);
            D = (D+2)%4;
        }
        break;
    }
    case ETheme::Mine:
    {
        // Parallel galleries with a variable set of crosscuts.
        for (int Row : {1,3})
            for (int I=0; I<Width-1; ++I) Link(Row*Width+I,1);
        for (int Col : {int(Random()%2),2,3+int(Random()%2)})
            Link(Link(Width+Col,0),0);
        for (int Col : {int(Random()%2),3+int(Random()%2)}) Link(3*Width+Col,0);
        break;
    }
    case ETheme::Tomb:
        for (int C=First; C<Count; C+=Width)
        {
            if (C+Width<Count) Link(C,0);
            for (int D : {1,3})
            {
                const int Crypt = Link(C,D);
                if (Random()%2) Link(Crypt,D);
            }
        }
        break;
    }
    std::vector<int> Halls;
    for (int C=0; C<Count; ++C)
    {
        auto& Room = Plan[C];
        if (!Room.Mask) continue;
        Room.Style = Random()%12;
        if (Theme==ETheme::Mountain) Room.Height = C/Width*Rise;
        else if (Theme==ETheme::Tomb) Room.Height = -(C/Width)*Rise;
        else if (C==First || (C!=Start && Random()%2)) Room.Height = Rise;
        Room.Treasure = C!=Start && (!(Room.Mask & (Room.Mask-1)) || C==First);
        if (C!=Start && !Room.Treasure) Halls.push_back(C);
    }
    const int Offset = Random()%Halls.size();
    for (int I=0; I<int(Halls.size()); ++I)
    {
        auto& Room = Plan[Halls[(I+Offset)%Halls.size()]];
        Room.Pit = I%5==0;
        Room.Trap = I%5==1 || I%5==3;
    }
    return Plan;
}
}
