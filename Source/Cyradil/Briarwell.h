#pragma once

#include <algorithm>
#include <iterator>

namespace Briar
{
enum EKind {
    Empty, House, Farm, Bakery, Apothecary, Mine, Smithy, Lumber, Builder, Jeweler,
    Tailor, Tavern, Hunter, Fishery, Enchanter, Market, Library, Hall, Council, Vale, Forge, Pantry, Count
};
inline constexpr const char* Names[] = {
    "Empty land","Guild house","Farm","Bakery","Apothecary","Ore yard","Smithy","Lumberyard",
    "Builder's shop","Jeweler","Tailor","Tavern","Hunting lodge","Fishery","Enchanter","Market",
    "Library","Guild hall","Town hall","Vale cottage","Oren's forge","Seed pantry"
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
constexpr int Parcels=23, West=34, Guild=35, TownHall=36, Vales=37, OldForge=38, Seeds=39, Sites=40;
constexpr int Members=48, Day=120;
struct FSite
{
    bool operator==(const FSite&) const = default;
    int Kind=Empty, Level=0, Style=0, Work=0;
    int Beds() const { return Kind==House ? Level*2 : 0; }
    int Limit() const { return Kind==Hall ? 10 : 3; }
};
struct FMember
{
    bool operator==(const FMember&) const = default;
    int Home=-1, Job=Empty;
};
struct FCost
{
    int Coins, Wood, Ore, Seconds, Fame;
};

struct FState
{
    bool operator==(const FState&) const = default;
    FSite Site[Sites];
    FMember People[Members];
    int Stock[Count]{};
    int Size=0, Reputation=0, Time=0, Kills=-1, Orders=0, Supplies=-1;
    bool Funded=false;
    int Reward() const { return 32+Rank()*3; }
    int Progress(bool Hunt) const { return Hunt ? Kills : std::min(Supplies,Stock[Order()]); }
    bool Accept(bool Hunt)
    {
        int& Count=Hunt ? Kills : Supplies;
        if (Count>=0) return false;
        Count=0;
        return true;
    }
    void Kill()
    {
        if (Kills>=0 && Kills<3) ++Kills;
    }
    void Gather(int Kind,int N)
    {
        Stock[Kind]+=N;
        if (Supplies>=0 && Kind==Order()) Supplies=std::min(4,Supplies+N);
    }
    FState()
    {
        for (int I=Parcels; I<=West; ++I) Site[I]={House,0,(I-Parcels)%8};
        Site[Guild]={Hall};
        Site[TownHall]={Council,1};
        Site[Vales]={Vale,1};
        Site[OldForge]={Forge,1};
        Site[Seeds]={Pantry,1};
        Stock[Lumber]=30;
        Stock[Mine]=18;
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
    bool Recruit()
    {
        const int Home=Vacancy();
        if (Home<0 || Size>=Members) return false;
        People[Size++]={Home};
        Reputation+=3;
        return true;
    }
    bool HouseMember(int Id,int Home)
    {
        if (Id<0 || Id>=Size || Home<0 || Home>=Parcels || Occupants(Home)>=Site[Home].Beds()) return false;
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
        for (int I=0; I<Size; ++I) N+=People[I].Job==Job;
        return N;
    }
    bool Assign(int Id,int Job)
    {
        if (Id<0 || Id>=Size || (Job!=Empty && (Job<Farm || Job>Market || !Level(Job)))) return false;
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
        if (Capacity<Size) return false;
        Site[Id]={};
        for (int I=0; I<Size; ++I)
            if (People[I].Home==Id) People[I].Home=Vacancy();
        return true;
    }
    FCost Cost(int Id) const
    {
        const int N=Site[Id].Level+1;
        if (Id>=Parcels && Id<=West && N==1) return {6,2,1,6,0};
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
    int Price() const { return 2+Site[TownHall].Level+Level(Market)*(Staff(Market)>0); }
    int Training() const { return 1+Level(Library); }
    int Order() const
    {
        constexpr int Sequence[]={Farm,Lumber,Mine,Bakery,Fishery,Hunter,Smithy,Tailor,Apothecary,Jeweler,Tavern,Enchanter};
        return Sequence[Orders%std::size(Sequence)];
    }
    bool Contract(bool Hunt,int& Gold)
    {
        if (Hunt)
        {
            if (Kills<3) return false;
            Kills=-1;
        }
        else
        {
            if (Progress(false)<4) return false;
            Supplies=-1;
            Stock[Order()]-=4;
            ++Orders;
        }
        Gold+=Reward();
        Reputation+=15;
        return true;
    }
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
        Gather(Farm,Site[Vales].Level+Site[Seeds].Level-1);
        Gather(Mine,Site[OldForge].Level);
        Gather(Lumber,1);
        Gold+=2+Rank()+Staff(Market)*Level(Market)+Staff(Empty)*Training();
        for (int Kind=Farm; Kind<Market; ++Kind)
        {
            if (Kind==Builder) continue;
            int N=Staff(Kind)*Level(Kind);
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
