#pragma once

#include "Terra.h"
#include <array>
#include <map>

/** Work the towns of the wide world put up on their boards, what grows where, and what the heir has seen and emptied. */
namespace Contract
{
constexpr unsigned Bit(int B) { return 1u<<B; }
constexpr unsigned Everywhere = ~0u;
struct FGrown
{
    /** Shared by the models, the trades and this table. */
    const char* Key;
    const char* Name;
    int Level;
    unsigned Biomes;
};
inline constexpr FGrown Grown[] = {
    {"OreCopper","copper ore",5,Everywhere},{"OreTin","tin ore",8,Everywhere},
    {"OreSalt","rock salt",12,Bit(Terra::Desert)|Bit(Terra::Moss)|Bit(Terra::Volcanic)|Bit(Terra::Reef)|Bit(Terra::Savanna)},
    {"OreIron","iron ore",18,Everywhere},{"OreSilver","silver ore",30,Everywhere},
    {"OreCobalt","cobalt ore",42,Bit(Terra::Snow)|Bit(Terra::Ice)|Bit(Terra::Cedar)|Bit(Terra::Taiga)|Bit(Terra::Heath)|Bit(Terra::Maple)},
    {"OreGold","gold ore",50,Everywhere&~Bit(Terra::Ice)},
    {"OreObsidian","obsidian",60,Bit(Terra::Volcanic)|Bit(Terra::Moss)|Bit(Terra::Desert)|Bit(Terra::Maple)},
    {"OreCrystal","crystal",68,Bit(Terra::Glasswood)|Bit(Terra::Ice)|Bit(Terra::Snow)|Bit(Terra::Orchard)|Bit(Terra::Reef)},
    {"OreStarmetal","starmetal",82,Everywhere},
    {"LogOak","oak logs",5,Bit(Terra::Meadow)|Bit(Terra::Orchard)|Bit(Terra::Dalewood)|Bit(Terra::Vineyard)|Bit(Terra::Heath)},
    {"LogFir","fir logs",15,Bit(Terra::Taiga)|Bit(Terra::Snow)|Bit(Terra::Heath)|Bit(Terra::Steppe)},
    {"LogPalm","palm logs",25,Bit(Terra::Oasis)|Bit(Terra::Desert)|Bit(Terra::Reef)|Bit(Terra::Mangrove)|Bit(Terra::Savanna)},
    {"LogCedar","cedar logs",30,Bit(Terra::Cedar)|Bit(Terra::Maple)|Bit(Terra::Mangrove)|Bit(Terra::Vineyard)},
    {"LogIronwood","ironwood logs",60,Bit(Terra::Glasswood)|Bit(Terra::Savanna)|Bit(Terra::Dalewood)|Bit(Terra::Volcanic)|Bit(Terra::Mangrove)},
    {"HerbSunpetal","sunpetal",10,Bit(Terra::Meadow)|Bit(Terra::Orchard)|Bit(Terra::Steppe)|Bit(Terra::Vineyard)|Bit(Terra::Savanna)|Bit(Terra::Oasis)|Bit(Terra::Desert)},
    {"HerbFrostcap","frostcap",25,Bit(Terra::Snow)|Bit(Terra::Ice)|Bit(Terra::Taiga)|Bit(Terra::Heath)},
    {"HerbGlowmoss","glowmoss",42,Bit(Terra::Moss)|Bit(Terra::Mangrove)|Bit(Terra::Dalewood)|Bit(Terra::Cedar)|Bit(Terra::Glasswood)},
    {"HerbEmberbloom","emberbloom",60,Bit(Terra::Volcanic)|Bit(Terra::Desert)|Bit(Terra::Maple)|Bit(Terra::Savanna)},
    {"HerbDreamroot","dreamroot",80,Everywhere&~Bit(Terra::Desert)},
    {"FibreFlax","flax",4,Bit(Terra::Meadow)|Bit(Terra::Orchard)|Bit(Terra::Heath)|Bit(Terra::Steppe)|Bit(Terra::Moss)|Bit(Terra::Dalewood)},
    {"FibreCotton","cotton",22,Bit(Terra::Savanna)|Bit(Terra::Oasis)|Bit(Terra::Vineyard)|Bit(Terra::Desert)},
    {"FibreSilkpod","silkpods",48,Bit(Terra::Maple)|Bit(Terra::Mangrove)|Bit(Terra::Glasswood)|Bit(Terra::Cedar)|Bit(Terra::Reef)}
};
constexpr int GrownCount = int(std::size(Grown));

/** What a wild spot holds, from its land and how dangerous that is. Ore only where Ore is set. Always finds something. */
inline int Growth(int Biome, int Level, std::uint32_t Roll, bool Ore = false)
{
    int Fit[GrownCount], N = 0;
    for (int Slack : {42,70,200})
    {
        for (int I = 0; I < GrownCount; ++I)
        {
            const auto& G = Grown[I];
            if (!(G.Biomes&Bit(Biome)) || G.Level > Level+2 || Level > G.Level+Slack || (Ore && G.Key[0] != 'O')) continue;
            Fit[N++] = I;
        }
        if (N) return Fit[Roll%N];
    }
    return 0;
}

enum EKind { None, Cull, Bounty, Parcel, Gather, Delve, KindCount };
inline constexpr const char* Labels[KindCount] = {"","CULL","BOUNTY","PARCEL","GATHERING","DELVE"};
struct FJob
{
    int Kind = None;
    /** Place that pays, and place the work is at. */
    int From = 0, To = 0;
    /** Row of Grown for gathering. */
    int Item = 0;
    int Need = 1, Have = 0, Level = 1;
    int Gold = 0, Xp = 0, Fame = 0;
    bool operator==(const FJob&) const = default;
    /** Goods are counted from the pack, so gathering is never finished here. */
    bool Done() const { return Kind != Gather && Have >= Need; }
};
constexpr int Pay(int Kind)
{
    constexpr int Share[KindCount] = {0,110,260,120,100,240};
    return Share[Kind];
}
constexpr bool Hostile(int Kind)
{
    return Kind == Terra::Den || Kind == Terra::Wild || Kind == Terra::Ruin || Kind == Terra::Mine ||
        Kind == Terra::Dungeon || Kind == Terra::Boss || Kind == Terra::Secret;
}
inline double Gap(const Terra::FPlace& A, const Terra::FPlace& B) { return std::hypot(A.X-B.X,A.Y-B.Y); }

constexpr int Offers = 5;
/** What hangs on a place's board on a day. The same day always shows the same work. */
inline std::vector<FJob> Board(const Terra::FWorld& World, int Place, int Day, int Count = Offers)
{
    const auto& Here = World.Places[Place];
    std::vector<int> Near;
    for (int I = 0; I < int(World.Places.size()); ++I)
        if (I != Place && World.Places[I].Kind != Terra::Home) Near.push_back(I);
    std::sort(Near.begin(),Near.end(),[&](int A, int B) { return Gap(World.Places[A],Here) < Gap(World.Places[B],Here); });
    std::vector<FJob> List;
    int Salt = 0;
    auto Dice = [&](int N) { return int(Terra::Hash(Place*131+Day,Salt++,977)%unsigned(std::max(N,1))); };
    auto Pick = [&](auto&& Fits, int Among) {
        std::vector<int> Fit;
        for (int I : Near)
            if (Fits(World.Places[I]) && World.Places[I].Low <= Here.High+14)
            {
                Fit.push_back(I);
                if (int(Fit.size()) == Among) break;
            }
        return Fit.empty() ? -1 : Fit[Dice(int(Fit.size()))];
    };
    for (int Try = 0; Try < 60 && int(List.size()) < Count; ++Try)
    {
        FJob J;
        J.From = Place;
        const int Roll = Dice(100);
        J.Kind = Roll < 30 ? Cull : Roll < 48 ? Bounty : Roll < 66 ? Parcel : Roll < 84 ? Gather : Delve;
        switch (J.Kind)
        {
        case Cull:
            J.To = Pick([](const Terra::FPlace& P) { return P.Kind == Terra::Den || P.Kind == Terra::Wild || P.Kind == Terra::Ruin || P.Kind == Terra::Mine; },5);
            J.Need = 5+Dice(5);
            break;
        case Bounty: J.To = Pick([](const Terra::FPlace& P) { return P.Kind == Terra::Den || P.Kind == Terra::Boss || P.Kind == Terra::Dungeon || P.Kind == Terra::Secret; },4); break;
        case Parcel: J.To = Pick([](const Terra::FPlace& P) { return Terra::Settled(P.Kind) || P.Kind == Terra::Fort || P.Kind == Terra::Guild; },6); break;
        case Gather:
            J.To = Place;
            J.Level = std::max(Here.Low,5);
            J.Item = Growth(Here.Biome,Here.Low+Dice(Here.High-Here.Low+1),Terra::Hash(Place,Day*61+Try,5));
            J.Need = 6+Dice(7);
            break;
        default: J.To = Pick([](const Terra::FPlace& P) { return P.Kind == Terra::Dungeon || P.Kind == Terra::Mine; },3);
        }
        if (J.To < 0) continue;
        if (std::any_of(List.begin(),List.end(),[&](const FJob& B) { return B.Kind == J.Kind && B.To == J.To && B.Item == J.Item; })) continue;
        const auto& There = World.Places[J.To];
        if (J.Kind != Gather) J.Level = J.Kind == Parcel ? Here.Low : There.Low+(J.Kind == Bounty ? (There.High-There.Low)/2 : Dice(1+(There.High-There.Low)/3));
        // Long roads pay for the shoe leather.
        const double Far = 1+Gap(There,Here)/(J.Kind == Parcel ? 1600. : 4000.);
        J.Gold = int((14+7*J.Level)*Pay(J.Kind)*Far/100);
        J.Xp = int((24+16*J.Level)*Pay(J.Kind)*Far/100);
        J.Fame = (6+J.Level/2)*Pay(J.Kind)/100;
        List.push_back(J);
    }
    return List;
}

constexpr int Slots = 6;
/** The heir's own record of the wide world. */
struct FState
{
    FJob Held[Slots];
    int Done = 0;
    /** Seconds of play spent in the world, sleep and journeys included. */
    double Clock = 0;
    /** Places walked into, one flag each. */
    std::vector<std::uint8_t> Seen;
    /** Chests, nodes and lairs emptied, and when. */
    std::map<int,double> Emptied;
    /** Offers already signed today: place*8 plus the poster. */
    std::vector<int> Signed;
    int SignedDay = -1;
    /** Where the heir left off, in metres, with a room of 0 for Briarwell's hall and 1 for open country. */
    double X = 0, Y = 0;
    int Out = 0;
    bool Horse = true;
    bool operator==(const FState&) const = default;

    static constexpr double DayLength = 1200;
    int Day() const { return int(Clock/DayLength); }
    bool Knows(int Place) const { return Place >= 0 && Place < int(Seen.size()) && Seen[Place]; }
    bool See(int Place)
    {
        if (Place < 0 || Knows(Place)) return false;
        if (Place >= int(Seen.size())) Seen.resize(Place+1);
        Seen[Place] = 1;
        return true;
    }
    bool Empty(int Key, double Regrow) const
    {
        const auto Found = Emptied.find(Key);
        return Found != Emptied.end() && Clock-Found->second < Regrow;
    }
    void Drain(int Key) { Emptied[Key] = Clock; }
    /** Forgets what has long grown back. */
    void Tidy(double Longest) { std::erase_if(Emptied,[&](const auto& E) { return Clock-E.second > Longest; }); }

    int Free() const
    {
        for (int I = 0; I < Slots; ++I)
            if (!Held[I].Kind) return I;
        return -1;
    }
    bool HasSigned(int Place, int Poster) const { return SignedDay == Day() && std::count(Signed.begin(),Signed.end(),Place*8+Poster); }
    bool Sign(int Place, int Poster, const FJob& Job)
    {
        const int Slot = Free();
        if (Slot < 0 || HasSigned(Place,Poster)) return false;
        if (SignedDay != Day()) Signed.clear(), SignedDay = Day();
        Signed.push_back(Place*8+Poster);
        Held[Slot] = Job;
        return true;
    }
    /** Something died near a place. Returns whether any contract moved. */
    bool Slay(int Place, bool Leader)
    {
        bool Moved = false;
        for (auto& J : Held)
            if (J.To == Place && !J.Done() && (J.Kind == Cull || (J.Kind == Bounty && Leader))) ++J.Have, Moved = true;
        return Moved;
    }
    bool Reach(int Place, int Kind)
    {
        bool Moved = false;
        for (auto& J : Held)
            if (J.Kind == Kind && J.To == Place && !J.Done()) J.Have = J.Need, Moved = true;
        return Moved;
    }
    /** Any board in the paying realm settles up, and parcels are paid for on delivery. */
    bool Settles(const Terra::FWorld& World, const FJob& J, int Place) const
    {
        return J.Kind && Place >= 0 && (Place == J.From || (J.Kind == Parcel && Place == J.To) || World.Places[Place].Realm == World.Places[J.From].Realm);
    }
};
}
