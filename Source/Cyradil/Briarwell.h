#pragma once

#include <algorithm>
#include <iterator>

namespace Briar
{
enum EKind {
    Empty, House, Farm, Bakery, Apothecary, Mine, Smithy, Lumber, Builder, Jeweler,
    Tailor, Tavern, Hunter, Fishery, Enchanter, Market, Library, Hall, Council, Vale, Forge, Pantry,
    WestBridge, EastBridge, Mill, Docks, Stalls, Shrine, Lamps, Watchtower, Count
};
inline constexpr const char* Names[] = {
    "Empty land","Guild house","Farm","Bakery","Apothecary","Ore yard","Smithy","Lumberyard",
    "Builder's shop","Jeweler","Tailor","Tavern","Hunting lodge","Fishery","Enchanter","Market",
    "Library","Guild hall","Town hall","Vale cottage","Oren's forge","Seed pantry",
    "West bridge","East bridge","Water mill","River docks","Market square","Moon shrine","Street lamps","Watchtower"
};
inline constexpr const char* Roles[] = {
    "Adventurer","","Farmer","Baker","Alchemist","Miner","Smith","Lumberjack","Builder",
    "Jeweler","Tailor","Cook","Hunter","Fisherman","Enchanter","Merchant"
};
inline constexpr const char* Goods[] = {
    "","","Grain","Bread","Tonics","Ore","Tools","Wood","","Gems","Cloth","Meals","Hides","Fish","Runes",""
};
inline constexpr const char* Styles[] = {"Rose","Willow","Ember","Ivy","Bluebell","Saffron","Pear","Briar"};
inline constexpr const char* First[] = {"Kit","Lina","Rowan","Theo","Esme","Finn","Ada","Corin","Nell","Pip","Bea","Ivor"};
inline constexpr const char* Last[] = {"Moss","Lake","Fenn","Reed","Hawthorn","Stone","Birch","Brook","West","Hill","Dale","Fox"};
inline constexpr const char* Renovations[] = {
    "Hall restoration","Lantern pillars","Stairs and sleeping quarters","Grand balcony","East and west wings",
    "Third storey and study","Upper galleries","Guild banners","Guildmaster’s suite","Crowned guild crest"
};
constexpr int Ingredient(int Kind)
{
    switch (Kind)
    {
        case Bakery: return Farm;
        case Smithy: case Jeweler: return Mine;
        case Tailor: return Hunter;
        case Tavern: return Fishery;
        case Enchanter: return Jeweler;
        default: return Empty;
    }
}
constexpr int Parcels=23, West=34, Guild=35, TownHall=36, Vales=37, OldForge=38, Seeds=39, Works=40, Sites=48;
constexpr int Members=48, Day=120;
/** Job of a place in the guild whose holder died or left. The next recruit takes it over. */
constexpr int Gone=-1;
struct FSite
{
    bool operator==(const FSite&) const = default;
    int Kind=Empty, Level=0, Style=0, Work=0;
    int Beds() const { return Kind==House ? Level*2 : 0; }
    int Limit() const { return Kind==Hall ? 10 : Kind>=WestBridge ? 1 : 3; }
};
struct FMember
{
    int Home=-1, Job=Empty;
    /** Wounded or out on a mission, so their work waits. Worked out again after loading. */
    bool Away=false;
    bool operator==(const FMember& M) const { return Home==M.Home && Job==M.Job; }
};
struct FCost
{
    int Coins, Wood, Ore, Seconds, Fame;
};
/** The landmarks the village lost, cheapest first where it matters: the west bridge opens the wild country. */
struct FWork
{
    FCost Cost;
    const char* Benefit;
};
inline constexpr FWork Restorations[Sites-Works] = {
    {{10,4,0,6,0},"Opens the road to the west and the wild country"},
    {{25,8,2,12,0},"Opens the east bank   /   2 more gold per cycle"},
    {{45,12,6,20,15},"2 more grain per cycle, and farmers bring in double"},
    {{40,14,4,20,15},"Pell’s boats land 2 fish per cycle"},
    {{60,12,6,24,30},"Every sale pays 2 more gold   /   Marta buys your finds"},
    {{35,4,10,18,20},"Pray there for health and a day’s blessing"},
    {{50,6,14,20,40},"Every adventurer on patrol brings in 1 more gold"},
    {{70,16,12,28,60},"Bram marks elite beasts on your map"}
};

struct FState
{
    bool operator==(const FState&) const = default;
    FSite Site[Sites];
    FMember People[Members];
    int Stock[Count]{};
    int Size=0, Reputation=0, Time=0;
    bool Funded=false;
    /** Extra gold the hall's standing adds to every mission. */
    int Bonus() const { return Rank()*3; }
    void Gather(int Kind,int N) { Stock[Kind]+=N; }
    bool Restored(int Kind) const { return Site[Works+Kind-WestBridge].Level>0; }
    /** Families in the cottages and members of the guild. */
    int Villagers() const
    {
        int N=Living();
        for (int I=Parcels; I<=West; ++I) N+=Site[I].Beds();
        return N;
    }
    FState()
    {
        for (int I=Parcels; I<=West; ++I) Site[I]={House,I<Parcels+2 ? 1 : 0,(I-Parcels)%8};
        for (int I=Works; I<Sites; ++I) Site[I]={WestBridge+I-Works};
        Site[Guild]={Hall};
        Site[TownHall]={Council,1};
        Site[Vales]={Vale,1};
        Site[OldForge]={Forge,1};
        Site[Seeds]={Pantry,1};
        Stock[Lumber]=20;
        Stock[Mine]=10;
    }
    int Rank() const { return Site[Guild].Level; }
    int Beds() const
    {
        int N=0;
        for (int I=0; I<Parcels; ++I) N+=Site[I].Beds();
        return std::min(N,Members);
    }
    int Occupants(int Id) const
    {
        int N=0;
        for (int I=0; I<Size; ++I) N+=People[I].Home==Id;
        return N;
    }
    int Vacancy(int Skip=-1) const
    {
        for (int I=0; I<Parcels; ++I)
            if (I!=Skip && Occupants(I)<Site[I].Beds()) return I;
        return -1;
    }
    bool Present(int Id) const { return Id>=0 && Id<Size && People[Id].Job!=Gone; }
    int Living() const
    {
        int N=0;
        for (int I=0; I<Size; ++I) N+=Present(I);
        return N;
    }
    /** The place the next recruit takes, or Members when the guild is full. */
    int NextPlace() const
    {
        int Id=0;
        while (Id<Size && Present(Id)) ++Id;
        return Id;
    }
    void Leave(int Id)
    {
        if (Present(Id)) People[Id]={-1,Gone};
    }
    bool Recruit()
    {
        const int Home=Vacancy(), Id=NextPlace();
        if (Home<0 || Id>=Members) return false;
        People[Id]={Home};
        Size=std::max(Size,Id+1);
        Reputation+=3;
        return true;
    }
    bool HouseMember(int Id,int Home)
    {
        if (!Present(Id) || Home<0 || Home>=Parcels || Occupants(Home)>=Site[Home].Beds()) return false;
        People[Id].Home=Home;
        return true;
    }
    int Find(int Kind) const
    {
        for (int I=0; I<Parcels; ++I)
            if (Site[I].Kind==Kind) return I;
        return -1;
    }
    int Level(int Kind) const
    {
        const int Id=Find(Kind);
        return Id<0 ? 0 : Site[Id].Level;
    }
    int Staff(int Job) const
    {
        int N=0;
        for (int I=0; I<Size; ++I) N+=People[I].Job==Job && !People[I].Away;
        return N;
    }
    bool Assign(int Id,int Job)
    {
        if (!Present(Id) || (Job!=Empty && (Job<Farm || Job>Market || !Level(Job)))) return false;
        People[Id].Job=Job;
        return true;
    }
    bool Swap(int A,int B)
    {
        if (A<0 || B<0 || A>=Parcels || B>=Parcels || Site[A].Work || Site[B].Work) return false;
        std::swap(Site[A],Site[B]);
        for (int I=0; I<Size; ++I)
        {
            int& H=People[I].Home;
            if (H==A) H=B;
            else if (H==B) H=A;
        }
        return true;
    }
    bool Remove(int Id)
    {
        if (Id<0 || Id>=Parcels || Site[Id].Work || Site[Id].Kind!=House) return false;
        int Capacity=0;
        for (int I=0; I<Parcels; ++I) if (I!=Id) Capacity+=Site[I].Beds();
        if (Capacity<Living()) return false;
        Site[Id]={};
        for (int I=0; I<Size; ++I)
            if (People[I].Home==Id) People[I].Home=Vacancy();
        return true;
    }
    FCost Cost(int Id) const
    {
        const int N=Site[Id].Level+1;
        if (Id>=Parcels && Id<=West && N==1) return {6,2,1,6,0};
        if (Id>=Works) return Restorations[Id-Works].Cost;
        if (Id==Guild) return {18*N,5+2*N,3+N,12+4*N,10*N*N};
        return {12*N,4*N,2*N,10*N,0};
    }
    bool Start(int Id,int Kind,int Style,int& Gold)
    {
        if (Id<0 || Id>=Sites || Style<0 || Style>=8) return false;
        auto& S=Site[Id];
        if (S.Work || S.Level>=S.Limit()) return false;
        if (S.Kind==Empty)
        {
            if (Kind<House || Kind>Library || (Kind!=House && Find(Kind)>=0)) return false;
        }
        else if (Kind!=S.Kind) return false;
        const auto C=Cost(Id);
        if (Gold<C.Coins || Stock[Lumber]<C.Wood || Stock[Mine]<C.Ore || Reputation<C.Fame) return false;
        Gold-=C.Coins;
        Stock[Lumber]-=C.Wood;
        Stock[Mine]-=C.Ore;
        if (S.Kind==Empty) S={Kind,0,Style};
        S.Work=C.Seconds;
        return true;
    }
    int Speed() const { return 1+std::min(5,Staff(Builder)*Level(Builder)); }
    int Price() const { return 2+Site[TownHall].Level+Level(Market)*(Staff(Market)>0)+2*Restored(Stalls); }
    int Training() const { return 1+Level(Library); }
    bool Trade(int Kind,bool Buy,int& Gold)
    {
        if (Kind<Farm || Kind>=Market || Kind==Builder) return false;
        if (Buy)
        {
            if ((Kind!=Lumber && Kind!=Mine) || Gold<8) return false;
            Gold-=8;
            Gather(Kind,1);
        }
        else
        {
            if (!Stock[Kind]) return false;
            const int N=std::min(5,Stock[Kind]);
            Gold+=Price()*N;
            Stock[Kind]-=N;
        }
        return true;
    }
    bool Tick(int& Gold)
    {
        ++Time;
        bool Changed=false;
        const int Rate=Speed();
        for (auto& S : Site)
        {
            if (!S.Work) continue;
            S.Work=std::max(0,S.Work-Rate);
            if (S.Work) continue;
            ++S.Level;
            Reputation+=5*S.Level;
            Changed=true;
        }
        if (Time%30) return Changed;
        Gather(Farm,Site[Vales].Level+Site[Seeds].Level-1+2*Restored(Mill));
        Gather(Fishery,2*Restored(Docks));
        Gather(Mine,Site[OldForge].Level);
        Gather(Lumber,1);
        Gold+=2+Rank()+2*Restored(EastBridge)+Staff(Market)*Level(Market)+Staff(Empty)*(Training()+Restored(Lamps));
        for (int Kind=Farm; Kind<Market; ++Kind)
        {
            if (Kind==Builder) continue;
            int N=Staff(Kind)*Level(Kind)*(Kind==Farm && Restored(Mill) ? 2 : 1);
            const int Input=Ingredient(Kind);
            if (Input)
            {
                N=std::min(N,Stock[Input]);
                Stock[Input]-=N;
            }
            Gather(Kind,N);
        }
        return true;
    }
};
}
