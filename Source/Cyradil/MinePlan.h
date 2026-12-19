#pragma once

#include <array>
#include <cmath>
#include <random>
#include <vector>

namespace Mine
{
constexpr int Width = 7, Count = Width*(Width+1), Start = 2;
constexpr int Size = 600, Radius = Size/2;
constexpr int North[] = {1,0,-1,0}, East[] = {0,1,0,-1};

inline int Neighbor(int Cell, int Dir)
{
    const int Col = Cell%Width + East[Dir], Row = Cell/Width + North[Dir];
    return Col<0 || Col>=Width || Row<0 || Row>Width ? -1 : Row*Width+Col;
}

struct FTrack
{
    const char* Name;
    int Turn;
    bool Bend = false;
};

inline FTrack Track(int Mask)
{
    for (int I=0; I<4; ++I)
    {
        switch (Mask)
        {
        case 1: return {"RailStop",I};
        case 3: return {"RailBend",I,true};
        case 5: return {"RailStraight",I};
        case 7: return {"RailSwitch",I};
        case 15: return {"RailCross",I};
        }
        Mask = (Mask>>1) | ((Mask&1)<<3);
    }
    return {nullptr,0};
}

struct FCell
{
    int Mask = 0;
    int Floor = 0;
    int Wall[4] = {};
    int Deposit = -1;
    int Ore = 0;
    int Prop = 0;
    bool Open(int Dir) const { return Mask & (1<<Dir); }
};

using FPlan = std::array<FCell,Count>;

inline FPlan Generate(unsigned Seed)
{
    std::mt19937 Random(Seed);
    std::array<bool,Count> Dug{};
    Dug[Start] = true;
    const int First = Start+Width;
    Dug[First] = true;
    std::vector<int> Frontier{First};
    // Carve on alternate cells, leaving space for a tunnel between chambers.
    while (!Frontier.empty())
    {
        const int Index = Random()%Frontier.size();
        const int From = Frontier[Index];
        const int Offset = Random()%4;
        Frontier.erase(Frontier.begin()+Index);
        for (int I=0; I<4; ++I)
        {
            const int Dir = (Offset+I)%4, Mid = Neighbor(From,Dir);
            if (Mid<0) continue;
            const int To = Neighbor(Mid,Dir);
            if (To<0 || Dug[To]) continue;
            Dug[Mid] = Dug[To] = true;
            Frontier.push_back(To);
            Frontier.push_back(From);
            break;
        }
    }
    for (int C=Width; C<Count; ++C)
        if (!Dug[C] && ((C/Width+C%Width)%2==0) && Random()%3==0) Dug[C] = true;

    FPlan Result{};
    int Deposits = 0;
    for (int C=0; C<Count; ++C)
    {
        if (!Dug[C]) continue;
        auto& Tile = Result[C];
        Tile.Floor = Random()%3;
        Tile.Prop = Random()%10;
        for (int D=0; D<4; ++D)
        {
            const int Other = Neighbor(C,D);
            if (Other>=0 && Dug[Other]) Tile.Mask |= 1<<D;
            Tile.Wall[D] = Random()%3;
        }
        if (C==Start || Random()%3!=0)
        {
            for (int D : {0,3,1})
                if (!Tile.Open(D))
                {
                    Tile.Deposit = D;
                    Tile.Ore = Deposits++%4;
                    break;
                }
        }
    }
    return Result;
}

struct FPosition
{
    double X,Y,Yaw;
};

inline FPosition Center(int C)
{
    return {double(C/Width*Size),double((C%Width-Start)*Size),0};
}

struct FLeg
{
    int Cell, In, Out;
    // -1 marks a station at the cell centre. Other ends are edge midpoints.
    double Length() const
    {
        if (In<0 || Out<0) return Radius;
        return (In+2)%4==Out ? Size : Radius*1.5707963267948966;
    }

    FPosition Sample(double Distance) const
    {
        const auto P = Center(Cell);
        const int Dir = Out<0 ? (In+2)%4 : Out;
        if (In<0 || Out<0 || (In+2)%4==Out)
        {
            const double T = Distance-(In<0 ? 0 : Radius);
            return {P.X+North[Dir]*T,P.Y+East[Dir]*T,90.*Dir};
        }
        const double Angle = Distance/Radius;
        const double A = Radius*(1-std::sin(Angle)), B = Radius*(1-std::cos(Angle));
        const int Sign = (Out+4-In)%4==1 ? -1 : 1;
        return {P.X+North[In]*A+North[Out]*B,P.Y+East[In]*A+East[Out]*B,
                90.*((In+2)%4)+Sign*90*Distance/Length()};
    }
};

inline std::vector<FLeg> Ride(const FPlan& Plan, int Cell, int Dir)
{
    if (!Plan[Cell].Open(Dir)) return {};
    std::vector<FLeg> Legs{{Cell,-1,Dir}};
    for (int I=0; I<Count; ++I)
    {
        Cell = Neighbor(Cell,Dir);
        const int In = (Dir+2)%4;
        int Next = -1;
        for (int D=0; D<4; ++D)
            if (D!=In && Plan[Cell].Open(D))
            {
                if (Next!=-1) { Next = -1; break; }
                Next = D;
            }
        Legs.push_back({Cell,In,Next});
        if (Next<0) return Legs;
        Dir = Next;
    }
    return {};
}
}
