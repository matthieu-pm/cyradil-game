#pragma once

#include "Creatures.h"
#include <cstdint>

/** The mission board: what gets asked of the guild, and what it pays. */
namespace Quest
{
enum EKind { None, Hunt, Elite, Gather, Deliver, Supply, Rescue, Dungeon, KindCount };
enum EState { Open, Taken, Ready };
enum EDungeon { LightOven, ClearOven, SlayKeeper, DungeonCount };
/** Neighbours who live too far out to come to the board, in the order of their names in the region. */
enum ENeighbour { Fen, Hazel, Barnaby, Corporal, NeighbourCount };
inline constexpr const char* Labels[KindCount] = {"","BOUNTY","WANTED","GATHERING","DELIVERY","SUPPLY","MISSING","DELVE"};

constexpr int Slots = 12;
constexpr int Hold = 5;
constexpr int DaySeconds = 120;
constexpr int RefillSeconds = 120;
constexpr int LostSpots = 12;

struct FQuest
{
    bool operator==(const FQuest&) const = default;
    int Kind = None;
    /** Family, species, material, neighbour, trade good, lost spot or EDungeon, by Kind. */
    int Target = 0;
    int Need = 1;
    int Have = 0;
    int Level = 1;
    /** Picks the villager who pinned it up. */
    int Giver = 0;
    int State = Open;
    int Gold = 0, Fame = 0, Xp = 0;
};

struct FOffer
{
    int Target, Level, Low, High;
};
inline constexpr FOffer Hunts[] = {
    {Beast::Briars,1,3,4},{Beast::Wolves,1,2,4},{Beast::Boars,2,2,3},{Beast::Goblins,2,3,5},
    {Beast::Crabs,3,3,4},{Beast::Clay,4,3,5},{Beast::Wicks,5,3,4},{Beast::Cinders,6,3,4}
};
inline constexpr FOffer Elites[] = {
    {Beast::AlphaWolf,5,1,1},{Beast::Knuckle,5,1,1},{Beast::PitGolem,6,1,1},{Beast::Glazeback,7,1,1},{Beast::WhiteMuzzle,9,1,1}
};
inline constexpr FOffer Gathers[] = {
    {Loot::Berries,1,3,5},{Loot::BlueClay,1,3,5},{Loot::Honey,2,2,3},{Loot::Herbs,3,3,5},{Loot::Wax,4,3,5}
};
inline constexpr FOffer Deliveries[] = {{Fen,1,1,1},{Barnaby,1,1,1},{Corporal,2,1,1},{Hazel,4,1,1}};
/** Trade goods by Briar::EKind: grain, ore and wood arrive in every village. */
inline constexpr FOffer Supplies[] = {{2,1,3,5},{5,1,3,5},{7,1,3,5}};
inline constexpr int LostLevels[LostSpots] = {2,2,3,4,4,5,1,2,1,4,6,5};
inline constexpr FOffer Delves[] = {{LightOven,6,3,3},{ClearOven,5,6,8},{SlayKeeper,8,1,1}};

/** Hundredths of the usual pay for the work involved. */
constexpr int Pay(int Kind)
{
    constexpr int Share[KindCount] = {0,100,220,90,80,95,160,260};
    return Share[Kind];
}

/** Two posters to begin with, and another for every six people in the village. */
constexpr int Posters(int Villagers) { return std::min(Slots,2+std::max(Villagers,0)/6); }

struct FBoard
{
    bool operator==(const FBoard&) const = default;
    FQuest Slot[Slots];
    int Wait[Slots]{};
    std::uint32_t Seed = 20261;
    int Done = 0;

    int Held() const
    {
        int N = 0;
        for (const auto& Q : Slot) N += Q.Kind && Q.State != Open;
        return N;
    }

    bool Posted(int Kind, int Target) const
    {
        for (const auto& Q : Slot)
            if (Q.Kind == Kind && Q.Target == Target) return true;
        return false;
    }

    /** Something a heir of this level can do that nobody has asked for yet. */
    FQuest Make(int Level, int Villagers)
    {
        Loot::FRandom Random(Seed);
        FQuest Q;
        auto Pick = [&]<int Size>(int Kind, const FOffer (&Offers)[Size]) {
            int Fit[Size], N = 0;
            for (int I = 0; I < Size; ++I)
                if (Offers[I].Level <= Level+1 && !Posted(Kind,Offers[I].Target)) Fit[N++] = I;
            if (!N) return false;
            const auto& Offer = Offers[Fit[Random.Range(0,N-1)]];
            Q = {Kind,Offer.Target,Random.Range(Offer.Low,Offer.High)};
            Q.Level = std::max(Offer.Level,std::min(Level,Offer.Level+2));
            return true;
        };
        for (int Try = 0; Try < 40 && !Q.Kind; ++Try)
        {
            const int Roll = Random.Range(0,99);
            if (Roll < 30) Pick(Hunt,Hunts);
            else if (Roll < 41) Pick(Elite,Elites);
            else if (Roll < 60) Pick(Gather,Gathers);
            else if (Roll < 71) Pick(Deliver,Deliveries);
            else if (Roll < 79) Pick(Supply,Supplies);
            else if (Roll < 91)
            {
                const int Spot = Random.Range(0,LostSpots-1);
                if (LostLevels[Spot] <= Level+1 && !Posted(Rescue,Spot)) Q = {Rescue,Spot,1,0,LostLevels[Spot]};
            }
            else Pick(Dungeon,Delves);
        }
        if (Q.Kind)
        {
            Q.Giver = Random.Range(0,std::max(Villagers,1)-1);
            Q.Gold = (14+7*Q.Level)*Pay(Q.Kind)/100;
            Q.Fame = (8+2*Q.Level)*Pay(Q.Kind)/100;
            Q.Xp = (24+16*Q.Level)*Pay(Q.Kind)/100;
        }
        Seed = Random.Next();
        return Q;
    }

    /** One second of village time. Unread posters are swapped each morning unless someone is reading the board. */
    bool Tick(int Villagers, int Level, int Time, bool Reading)
    {
        const int Limit = Posters(Villagers);
        bool Changed = false;
        for (int I = 0; I < Slots; ++I)
        {
            auto& Q = Slot[I];
            const bool Stale = Q.Kind && Q.State == Open && !Reading && (I >= Limit || Time%DaySeconds == 0);
            if (Stale)
            {
                Q = {};
                Changed = true;
            }
            if (Q.Kind || I >= Limit) continue;
            if (Wait[I] > 0) --Wait[I];
            else
            {
                Q = Make(Level,Villagers);
                Changed = true;
            }
        }
        return Changed;
    }

    bool Take(int I)
    {
        if (I < 0 || I >= Slots || !Slot[I].Kind || Slot[I].State != Open || Held() >= Hold) return false;
        Slot[I].State = Taken;
        return true;
    }

    void Clear(int I)
    {
        Slot[I] = {};
        Wait[I] = RefillSeconds;
    }

    bool Drop(int I)
    {
        if (I < 0 || I >= Slots || !Slot[I].Kind || Slot[I].State == Open) return false;
        Clear(I);
        return true;
    }

    /** Hands in a finished mission and returns it for its reward. */
    FQuest Claim(int I)
    {
        if (I < 0 || I >= Slots || Slot[I].State != Ready) return {};
        const FQuest Q = Slot[I];
        Clear(I);
        ++Done;
        return Q;
    }

    bool Step(FQuest& Q, int Count = 1)
    {
        if (Q.State != Taken) return false;
        Q.Have = std::min(Q.Need,Q.Have+Count);
        if (Q.Have == Q.Need) Q.State = Ready;
        return true;
    }

    /** Counts a kill towards every bounty it fits. */
    bool Slay(int Species, bool Inside)
    {
        bool Any = false;
        for (auto& Q : Slot)
        {
            const bool Fits = Q.Kind == Hunt ? Q.Target == Beast::Species[Species].Family :
                Q.Kind == Elite ? Q.Target == Species :
                Q.Kind == Dungeon && (Q.Target == ClearOven ? Inside : Q.Target == SlayKeeper && Species == Beast::OvenKeeper);
            if (Fits) Any |= Step(Q);
        }
        return Any;
    }

    /** A neighbour got their parcel, someone lost is home, or the oven burns again. */
    bool Reach(int Kind, int Target, int Count = 1)
    {
        for (auto& Q : Slot)
            if (Q.Kind == Kind && Q.Target == Target && Step(Q,Count)) return true;
        return false;
    }

    const FQuest* Find(int Kind, int Target) const
    {
        for (const auto& Q : Slot)
            if (Q.Kind == Kind && Q.Target == Target && Q.State != Open) return &Q;
        return nullptr;
    }
};
}
