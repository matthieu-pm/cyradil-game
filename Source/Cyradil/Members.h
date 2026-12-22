#pragma once

#include "Briarwell.h"
#include "Recruits.h"
#include "Terra.h"
#include <cstdint>
#include <iterator>
#include <string>
#include <vector>

/** The guild's people: who they are, what they are sent to do, and what becomes of them. */
namespace Members
{
/** Records come in two runs: the 48 places in the guild, then the eight named adventurers. */
constexpr int Numbered = Briar::Members, Slots = Numbered+Recruit::Count;
constexpr int Slot(int Id) { return Id >= Recruit::First ? Numbered+Id-Recruit::First : Id; }
constexpr int IdOf(int I) { return I < Numbered ? I : Recruit::First+I-Numbered; }

enum ERole { Tank, Healer, Damage, Scout, RoleCount };
inline constexpr const char* RoleNames[RoleCount] = {"Tank","Healer","Damage","Scout"};
enum EStatus { Absent, Idle, Working, WithHero, OnMission, Raiding, Wounded, Dead };
inline constexpr const char* StatusNames[] = {"","Idle","Working","With you","On mission","On a raid","Wounded","Dead"};
inline constexpr const char* ClassNames[] = {"Mage","Warrior","Priest","Assassin","Archer"};

/** The two parts each class can play. The first is what newcomers do. */
inline constexpr int Parts[5][2] = {{Damage,Healer},{Tank,Damage},{Healer,Damage},{Scout,Damage},{Damage,Scout}};
constexpr bool Plays(int Class, int Role) { return Parts[Class][0] == Role || Parts[Class][1] == Role; }

enum ETrait { Brave, Careful, Lucky, Greedy, Sturdy, Homesick, Swift, Cheerful, Studious, Hale, TraitCount };
struct FTrait { const char* Name; const char* Effect; };
inline constexpr FTrait Traits[TraitCount] = {
    {"Brave","10% harder blows, better on dangerous work, dies a little easier"},
    {"Careful","Wounded and killed far less often"},
    {"Lucky","Better odds and more finds on missions"},
    {"Greedy","Brings back 15% more gold, sulks after poorly paid work"},
    {"Sturdy","20% more health"},
    {"Homesick","At their best in the vale, unhappy far from it"},
    {"Swift","The party travels 8% faster"},
    {"Cheerful","Lifts the mood of everyone they travel with"},
    {"Studious","Learns 25% faster"},
    {"Hale","Recovers from wounds twice as fast"}
};

/** A worn piece of gear, or nothing while Base is -1. */
struct FPiece
{
    bool operator==(const FPiece&) const = default;
    int Base = -1, Rarity = 0;
    std::array<int,Training::StatCount> Bonus{};

    static FPiece From(const Loot::FItem& Item) { return {Item.Base,Item.Rarity,Item.Bonus}; }
    Loot::FItem Item(int Part) const
    {
        auto Result = Loot::FItem::Make(Part,Base,Rarity);
        Result.Bonus = Bonus;
        return Result;
    }
    /** Up to 18 of the 100 points a full set is worth. */
    int Score() const
    {
        int Points = 0;
        for (int B : Bonus) Points += B;
        return Base < 0 ? 0 : 2+4*Rarity+std::min(4,Points/3);
    }
};

struct FRecord
{
    bool operator==(const FRecord&) const = default;
    /** Alive and in the guild. */
    bool Here = false;
    /** Named adventurers only. Everyone else's place goes to somebody new. */
    bool Dead = false;
    /** Level and traits are set, also for a named adventurer who left and may return. */
    bool Rolled = false;
    /** How many people held this place before. */
    int Generation = 0;
    int Role = Damage, Level = 1, Xp = 0;
    int Trait[2] = {0,1};
    int Mood = 65;
    int Missions = 0, Kills = 0, Raids = 0;
    int Since = 1;
    /** Seconds of rest a wound still needs. */
    float Wound = 0;
    FPiece Gear[Loot::SlotCount];
    /** Number of the mission they are on, or 0. */
    int Errand = 0;
    // Worked out by Sync and raids, never saved.
    bool Works = false, Follows = false, InRaid = false;

    bool Has(int T) const { return Trait[0] == T || Trait[1] == T; }
    int GearScore() const
    {
        int N = 0;
        for (const auto& Piece : Gear) N += Piece.Score();
        return std::min(100,N);
    }
    EStatus Status() const
    {
        return Dead ? EStatus::Dead : !Here ? Absent : InRaid ? Raiding : Errand ? OnMission : Wound > 0 ? Wounded :
            Follows ? WithHero : Works ? Working : Idle;
    }
    bool Free() const { return Here && !Errand && !InRaid && Wound <= 0; }
};

struct FGrave
{
    bool operator==(const FGrave&) const = default;
    std::string Name, Cause;
    int Class = 0, Level = 1, Day = 1, Missions = 0, Kills = 0, Raids = 0;
    /** Named adventurers keep their number so their stone can be told apart. */
    int Id = -1;
};

// Missions.
enum EKind { Patrol, Escort, Hunt, Gather, Explore, Rescue, Guard, Delve, Spy, KindCount };
enum EOutcome { Great, Success, Partial, Failure, OutcomeCount };
inline constexpr const char* OutcomeNames[OutcomeCount] = {"Great success","Success","Partial success","Failure"};
struct FWork
{
    const char* Name;
    const char* Task;
    /** Hands the job was priced for. */
    int Need;
    /** One bit per role that helps. */
    int Wants;
    int Peril;
    /** Hundredths of the usual pay. */
    int Pay;
    int Seconds;
    /** Chance in a hundred of coming across a piece of gear. */
    int Finds;
};
inline constexpr FWork Work[KindCount] = {
    {"Patrol","Walk the roads and keep them quiet",2,1<<Damage|1<<Scout,0,80,0,8},
    {"Escort","See a caravan safely through",3,1<<Tank|1<<Healer,1,110,60,12},
    {"Hunt","Bring down what has been killing travellers",3,1<<Tank|1<<Damage,2,120,60,35},
    {"Gathering","Bring home whatever the land gives",2,1<<Scout,0,60,40,5},
    {"Exploration","Map what nobody has mapped",2,1<<Scout|1<<Healer,1,90,60,40},
    {"Rescue","Find the missing and bring them back",3,1<<Healer|1<<Scout,2,130,90,12},
    {"Guard post","Hold the watch until relief comes",3,1<<Tank|1<<Damage,1,100,120,10},
    {"Delve","Go down, clear it out, come back up",5,1<<Tank|1<<Healer|1<<Damage,3,180,180,65},
    {"Spying","Listen, remember, and never be noticed",1,1<<Scout,2,140,60,15}
};
inline constexpr const char* Hardness[3] = {"Steady","Hard","Perilous"};

/** Bearing of each of the world's places from Briarwell in hundreds of metres, in the order of sites.txt. */
inline constexpr int Far[] = {
    1,4,4,3,6,4,19,19,14,21,29,40,42,32,58,54,27,81,48,39,62,53,60,64,71,91,101,108,91,161,178,203,221,192,165,144,150,159,171,160,207,214,
    195,183,192,206,178,92,94,81,92,101,100,113,118,127,117,106,118,135,144,115,57,53,61,55,69,63,81,70,84,75,94,101,110,88,9,170,116,24,29,
    26,22,28,33,21,26,31,35,47,54,73,69,86,92,150,154,147,152,170,161,152,154,199,193,189,191,205,213,209,202,95,88,89,96,114,119,127,119,131,
    124,108,99,125,125,130,137,57,54,59,61,75,69,81,84,92,91,99,98
};
constexpr int Distance(int Place) { return Place >= 0 && Place < int(std::size(Far)) ? Far[Place] : 3; }

struct FPlace
{
    int Kind = 0, Realm = 0, Biome = 0, Low = 1, High = 1;
    std::string Name;
};
/** Reads sites.txt. */
inline std::vector<FPlace> ReadPlaces(const std::string& Text)
{
    std::vector<FPlace> List;
    std::istringstream In(Text);
    std::string Row;
    while (std::getline(In,Row))
    {
        std::istringstream Words(Row);
        int I;
        FPlace P;
        if (!(Words >> I >> P.Kind >> P.Realm >> P.Biome >> P.Low >> P.High)) continue;
        std::getline(Words >> std::ws,P.Name);
        if (!P.Name.empty() && P.Name.back() == '\r') P.Name.pop_back();
        List.push_back(P);
    }
    return List;
}

struct FContract
{
    bool operator==(const FContract&) const = default;
    int Kind = Patrol, Place = 0, Level = 1, Hard = 0, Seconds = 120, Gold = 0, Fame = 0;
    /** Seconds the paper stays up. */
    float Left = 600;
};

constexpr int MostHands = 5;
struct FMission
{
    bool operator==(const FMission&) const = default;
    int Id = 0;
    FContract Job;
    std::vector<int> Party;
    bool Food = false, Potions = false;
    float Left = 0, Total = 1;
};

struct FReason
{
    std::string Text;
    int Points;
};
struct FOdds
{
    /** Hundredths. Chance includes great successes. */
    int Chance = 0, Great = 0, Partial = 0, Failure = 0;
    /** Per member, over every way it could go. 0 deaths means nobody can die. */
    int Wound = 0, Death = 0;
    /** Per member once the mission has failed. */
    int Fatal = 0;
    float Seconds = 0;
    std::vector<FReason> Reasons;
};

struct FReport
{
    bool operator==(const FReport&) const = default;
    int Day = 1, Kind = 0, Place = -1, Outcome = 0, Gold = 0, Fame = 0, Lost = 0;
    bool Raid = false, Read = false;
    std::string Title;
    std::vector<std::string> Lines;
};
/** What a party puts on the table. */
struct FHaul
{
    int Gold = 0, Fame = 0;
    int Stock[Briar::Count]{};
    std::vector<Loot::FItem> Items;
};

// Raids.
enum EAim { WorldBoss, Fort, GuildPost, Defence, AimCount };
inline constexpr const char* AimNames[AimCount] = {"World boss","Fort","Guild post","Defend Briarwell"};
constexpr int Squads = 4, MostFighters = 15;
inline constexpr const char* SquadNames[Squads] = {"Shield","Blade","Bow","Lantern"};
struct FFoe
{
    bool operator==(const FFoe&) const = default;
    int Species = 0, Level = 1, Count = 1;
};
struct FPick
{
    bool operator==(const FPick&) const = default;
    /** Party number: 0 to 47, or from Recruit::First. */
    int Id = -1, Squad = 0;
};
struct FRaidPlan
{
    bool operator==(const FRaidPlan&) const = default;
    int Aim = Fort, Level = 1;
    /** Row in sites.txt, or -1 for somewhere in the vale. */
    int Place = -1;
    std::string Where;
    std::vector<FPick> Picks;
    bool Food = false, Potions = false;
    /** Kinds of siege supplies the band brings against walls: ladders, fire pots, a ram. */
    int Siege = 0;
    bool Walled() const { return Aim == Fort || Aim == GuildPost; }
    /** Share of their health the defenders have left once the supplies have done their work. */
    float Shaken() const { return Walled() ? 1-.12f*std::clamp(Siege,0,3) : 1.f; }
    /** Left empty, Host fills it in. */
    std::vector<FFoe> Foes;
};
enum EStage { NoRaid, Muster, Travel, Fight, Won, Lost };
inline constexpr const char* StageNames[] = {"","Muster","On the march","Fighting","Won","Lost"};

constexpr float MusterSeconds = 4;
constexpr float DownSeconds = 40;
/** Metres from the field at which the fight begins. */
constexpr double FieldReach = 45;

/** Someone standing in a fight, on a raid or beside the hero. */
struct FFighter
{
    int Id = -1, Squad = 0;
    float Health = 1, Most = 1;
    /** Seconds until a fallen member is past help. */
    float Down = 0;
    bool Dead = false;

    bool Up() const { return !Dead && Down <= 0; }
    /** Returns true when the blow puts them on the ground. */
    bool Hurt(float Damage)
    {
        if (!Up() || Damage <= 0) return false;
        Health = std::max(0.f,Health-Damage);
        if (Health > 0) return false;
        Down = DownSeconds;
        return true;
    }
    bool Raise()
    {
        if (Dead || Down <= 0) return false;
        Down = 0;
        Health = Most*.4f;
        return true;
    }
    void Mend(float Amount) { if (Up()) Health = std::min(Most,Health+Amount); }
    /** Returns true when help came too late. */
    bool Tick(float Delta)
    {
        if (Dead || Down <= 0 || (Down -= Delta) > 0) return false;
        Down = 0;
        return Dead = true;
    }
};

/** The course of one raid, from the muster to the last blow. */
struct FRaid
{
    FRaidPlan Plan;
    EStage Stage = NoRaid;
    float Clock = 0;
    std::vector<FFighter> Band;
    std::vector<std::string> Fallen;

    bool Running() const { return Stage >= Muster && Stage <= Fight; }
    int Standing() const
    {
        int N = 0;
        for (const auto& F : Band) N += F.Up();
        return N;
    }
    bool Begin(const FRaidPlan& NewPlan)
    {
        if (Running() || NewPlan.Picks.size() > MostFighters) return false;
        *this = {};
        Plan = NewPlan;
        Stage = Muster;
        return true;
    }
    /** Metres is how far the hero still is from the field. Returns true when the raid moves on. */
    bool Tick(float Delta, double Metres, int FoesLeft, bool HeroDown)
    {
        if (!Running()) return false;
        Clock += Delta;
        const auto Was = Stage;
        if (HeroDown) Stage = Lost;
        else if (Stage == Muster && Clock >= MusterSeconds) Stage = Travel;
        else if (Stage == Travel && Metres <= FieldReach) Stage = Fight;
        else if (Stage == Fight && Clock > 2 && FoesLeft == 0) Stage = Won;
        if (Stage != Was) Clock = 0;
        return Stage != Was;
    }
};

/** Who waits at the other end. New beasts and armed people belong in here. */
inline std::vector<FFoe> Host(int Aim, int Level, int Fighters)
{
    using namespace Beast;
    const int Lead = Level+2, N = std::max(Fighters,1);
    switch (Aim)
    {
    case WorldBoss:
        return Level < 12 ? std::vector<FFoe>{{Level < 6 ? WhiteMuzzle : OvenKeeper,Lead,1},{Level < 6 ? AlphaWolf : PitGolem,Level,1+N/5}} :
            std::vector<FFoe>{{OvenKeeper,Lead,1},{PitGolem,Level,1+N/6},{Cinderling,Level,N/3}};
    case Fort: return {{Knuckle,Lead,1+N/7},{Bog,Level,1+N/3},{Shard,Level,1+N/4},{Kettle,Level,N/5}};
    case GuildPost: return {{Knuckle,Lead,1+N/6},{Shard,Level,1+N/3},{Thorn,Level,1+N/3}};
    default: return {{Knuckle,Level,1+N/8},{Thorn,Level,2+N/3},{Bog,Level,1+N/3}};
    }
}

/** What a guild needs to know of its own people. The game owns the village and hands it in. */
struct FState
{
    bool operator==(const FState&) const = default;
    FRecord People[Slots];
    std::vector<FContract> Board;
    std::vector<FMission> Out;
    /** Newest first. */
    std::vector<FReport> Reports;
    std::vector<FGrave> Graves;
    std::uint32_t Seed = 71993;
    int NextErrand = 1;
    float Pin = 0, Drift = 0;

    /** Which of the eight builds, and so which class, somebody has. */
    int Build(int I) const { return (I+3*People[I].Generation)%8; }
    int Class(int I) const
    {
        constexpr int Hands[8] = {Training::Warrior,Training::Archer,Training::Mage,Training::Priest,
            Training::Assassin,Training::Warrior,Training::Mage,Training::Archer};
        return I >= Numbered ? Recruit::Band[I-Numbered].Job : Hands[Build(I)];
    }
    /** The first to hold a place keep the names the village always knew them by. */
    std::string Name(int I) const
    {
        constexpr const char* Later[24] = {"Hugh","Mabel","Osric","Tilda","Jory","Agnes","Piers","Wilma","Ned","Clemence","Gil","Hester",
            "Abel","Rosamund","Dorrin","Peg","Cuthbert","Isa","Lowen","Marjory","Walt","Edda","Simkin","Avis"};
        if (I >= Numbered) return Recruit::Band[I-Numbered].Name;
        const int G = People[I].Generation;
        return std::string(G ? Later[I%12+12*((G-1)%2)] : Briar::First[I%12])+" "+Briar::Last[(I/12+4*G)%12];
    }
    std::string FirstName(int I) const
    {
        const auto Full = Name(I);
        return Full.substr(0,Full.find(' '));
    }

    int MaxHealth(int I) const
    {
        constexpr int Base[5] = {62,105,70,78,70};
        const auto& P = People[I];
        const int Share = (100+P.GearScore())*(P.Has(Sturdy) ? 12 : 10)*(P.Role == Tank ? 13 : 10)/100;
        return std::max(1,Base[Class(I)]*(4+P.Level)*Share/500);
    }
    /** How much harder a member hits than at level 1. Past the vale it follows the toughness of what they fight. */
    static double Might(int Level)
    {
        return std::max((4+Level)/5.,.8*Beast::Curve(&Beast::FGrade::Health,Level)/(100.*Beast::Grades[0].Health));
    }
    /** What a level is worth in a fight, might and toughness together: 5 at level 1. */
    static double Worth(int Level) { return 5*std::sqrt(Might(Level)*(4+Level)/5.); }
    /** A technique's damage in this member's hands. */
    int Blow(int I, int Base) const
    {
        const auto& P = People[I];
        const int Share = (100+P.GearScore())*(I >= Numbered ? 13 : 10)*(P.Has(Brave) ? 11 : 10)*(P.Role == Damage ? 12 : 10)/1000;
        return std::max(1,int(Base*Might(P.Level)*Share/100));
    }

    int Living() const
    {
        int N = 0;
        for (const auto& P : People) N += P.Here;
        return N;
    }
    /** The guild's weight in the eyes of others. The wounded count for half. */
    int Strength() const
    {
        int N = 0;
        for (const auto& P : People)
            if (P.Here) N += (10*P.Level+P.GearScore())/(P.Wound > 0 ? 20 : 10);
        return N;
    }
    /** Average level of the five strongest. */
    int Best() const
    {
        std::vector<int> Levels;
        for (const auto& P : People)
            if (P.Here) Levels.push_back(P.Level);
        std::sort(Levels.rbegin(),Levels.rend());
        const int N = std::min<int>(5,int(Levels.size()));
        int Sum = 0;
        for (int I = 0; I < N; ++I) Sum += Levels[I];
        return N ? std::max(1,Sum/N) : 1;
    }

    void Arrive(int I, int HeroLevel, int Day)
    {
        auto& P = People[I];
        P.Here = true;
        if (P.Rolled) return;
        Loot::FRandom Random(Seed+7919u*unsigned(I+1)+104729u*unsigned(P.Generation));
        for (int K = 0; K < 8; ++K) Random.Next();
        P.Rolled = true;
        P.Role = Parts[Class(I)][0];
        P.Trait[0] = Random.Range(0,TraitCount-1);
        P.Trait[1] = (P.Trait[0]+Random.Range(1,TraitCount-1))%TraitCount;
        const int Known = std::clamp(HeroLevel,1,Training::MaxLevel);
        P.Level = std::max(1,I >= Numbered ? Known-1 : Known*2/3-Random.Range(0,1));
        P.Mood = Random.Range(55,75);
        P.Since = Day;
        Seed = Random.Next();
    }

    /** Brings the records in line with the village's own lists. */
    void Sync(Briar::FState& Village, const Recruit::FState& Band, const std::vector<int>& Party, int HeroLevel)
    {
        for (int I = 0; I < Slots; ++I)
        {
            auto& P = People[I];
            const bool Living = I < Numbered ? Village.Present(I) : Band.Joined[I-Numbered] && !P.Dead;
            if (Living && !P.Here) Arrive(I,HeroLevel,1+Village.Time/Briar::Day);
            else if (!Living) P.Here = false;
            P.Works = Living && I < Numbered && Village.People[I].Job > 0;
            P.Follows = Living && std::find(Party.begin(),Party.end(),IdOf(I)) != Party.end();
            if (Living && I < Numbered) Village.People[I].Away = P.Errand || P.InRaid || P.Wound > 0;
        }
    }

    // Growing, mending and giving.
    /** Returns the levels gained. */
    int Learn(int I, int Amount)
    {
        auto& P = People[I];
        if (!P.Here) return 0;
        const int Was = P.Level;
        Training::GainXp(P.Level,P.Xp,P.Has(Studious) ? Amount*5/4 : Amount);
        return P.Level-Was;
    }
    void Cheer(int I, int Points) { People[I].Mood = std::clamp(People[I].Mood+Points,0,100); }
    /** Clothes fit anyone; weapons only the class that wields them. */
    bool Suits(int I, const Loot::FItem& Item) const
    {
        return People[I].Here && Item.Kind == Loot::Gear && Item.Valid() &&
            (Item.Type != Loot::Weapon || Loot::Usable(Class(I),Item.Base));
    }
    /** How many points a piece would add, below zero if it is worse than what they wear. */
    int Gain(int I, const Loot::FItem& Item) const { return FPiece::From(Item).Score()-People[I].Gear[Item.Type].Score(); }
    /** Dresses them in it and hands back what they wore. */
    FPiece Give(int I, const Loot::FItem& Item)
    {
        if (!Suits(I,Item)) return FPiece::From(Item);
        const int Better = Gain(I,Item);
        const auto Old = People[I].Gear[Item.Type];
        People[I].Gear[Item.Type] = FPiece::From(Item);
        if (Better > 0) Cheer(I,1+Better/2);
        return Old;
    }
    int Weapon(int I) const
    {
        const auto& P = People[I].Gear[Loot::Weapon];
        return P.Base >= 0 ? P.Base : I >= Numbered ? Recruit::Band[I-Numbered].Held : Training::ClassWeapons[Class(I)][0];
    }
    void Injure(int I, bool Badly, Loot::FRandom& Random)
    {
        auto& P = People[I];
        P.Wound = std::max(P.Wound,float(Badly ? Random.Range(480,720) : Random.Range(150,300)));
        Cheer(I,Badly ? -10 : -4);
    }
    /** A tonic halves what is left of a wound. */
    bool Treat(int I)
    {
        if (!People[I].Here || People[I].Wound <= 0) return false;
        People[I].Wound = People[I].Wound < 60 ? 0 : People[I].Wound/2;
        return true;
    }

    /** Death is for good. The bed is free at once and the place waits for somebody new. */
    void Kill(int I, const std::string& Cause, Briar::FState& Village)
    {
        auto& P = People[I];
        if (!P.Here) return;
        Graves.push_back({Name(I),Cause,Class(I),P.Level,1+Village.Time/Briar::Day,P.Missions,P.Kills,P.Raids,I >= Numbered ? IdOf(I) : -1});
        for (auto& M : Out) std::erase(M.Party,I);
        if (I >= Numbered)
        {
            P.Here = P.InRaid = P.Follows = false;
            P.Dead = true;
            P.Errand = 0;
            P.Wound = 0;
        }
        else
        {
            Village.Leave(I);
            const int Generation = P.Generation+1;
            P = {};
            P.Generation = Generation;
        }
        for (int J = 0; J < Slots; ++J)
            if (People[J].Here) Cheer(J,-5);
    }
    bool Dismiss(int I, Briar::FState& Village, Recruit::FState& Band)
    {
        auto& P = People[I];
        if (!P.Free()) return false;
        P.Here = P.Follows = false;
        if (I >= Numbered)
        {
            // They go back to where they were met and can be asked again.
            Band.Joined[I-Numbered] = false;
            return true;
        }
        Village.Leave(I);
        const int Generation = P.Generation+1;
        P = {};
        P.Generation = Generation;
        return true;
    }
    /** Takes people who are at home, at random, and returns how many died. Whoever is with the hero is spared. */
    int Cull(int Count, const std::string& Cause, Briar::FState& Village)
    {
        Loot::FRandom Random(Seed);
        int Fell = 0;
        for (; Fell < Count; ++Fell)
        {
            std::vector<int> Home;
            for (int I = 0; I < Slots; ++I)
                if (People[I].Here && !People[I].Errand && !People[I].InRaid && !People[I].Follows) Home.push_back(I);
            if (Home.empty()) break;
            Kill(Home[Random.Range(0,int(Home.size())-1)],Cause,Village);
        }
        Seed = Random.Next();
        return Fell;
    }

    // Supplies.
    static int Meals(const Briar::FState& V) { return V.Stock[Briar::Tavern]+V.Stock[Briar::Bakery]+V.Stock[Briar::Fishery]; }
    static int Tonics(const Briar::FState& V) { return V.Stock[Briar::Apothecary]; }
    static int TonicsFor(int Hands) { return (Hands+1)/2; }
    static void Take(Briar::FState& V, int Hands, bool Food, bool Potions)
    {
        if (Potions) V.Stock[Briar::Apothecary] -= TonicsFor(Hands);
        for (int Kind : {Briar::Tavern,Briar::Bakery,Briar::Fishery})
        {
            if (!Food) break;
            const int N = std::min(Hands,V.Stock[Kind]);
            V.Stock[Kind] -= N;
            Hands -= N;
        }
    }

    // Missions.
    static int MostOut(int Rank) { return 2+Rank/2; }
    static int MostPosted(int Rank) { return std::min(9,5+Rank/2); }

    FContract Draw(const std::vector<FPlace>& Atlas, Loot::FRandom& Random, bool Gentle) const
    {
        // What there is to do depends on the kind of place.
        constexpr int Jobs[Terra::KindCount][4] = {
            {Patrol,Guard,Gather,Patrol},{Spy,Escort,Guard,Patrol},{Patrol,Escort,Guard,Spy},{Escort,Guard,Spy,Patrol},{Patrol,Gather,Escort,Guard},
            {Guard,Spy,Rescue,Patrol},{Spy,Escort,Spy,Guard},{Escort,Hunt,Patrol,Gather},{Gather,Delve,Rescue,Gather},{Delve,Delve,Rescue,Explore},
            {Hunt,Hunt,Explore,Rescue},{Hunt,Rescue,Explore,Hunt},{Explore,Rescue,Gather,Explore},{Explore,Escort,Explore,Guard},{Explore,Explore,Spy,Rescue},
            {Guard,Escort,Patrol,Rescue},{Gather,Hunt,Explore,Gather}
        };
        const int Reach = Best();
        std::vector<int> Fit;
        for (int Slack = Gentle ? 4 : 7; Fit.empty() && Slack < 200; Slack += 4)
            for (int I = 0; I < int(Atlas.size()); ++I)
                if (Atlas[I].Low <= Reach+Slack && Atlas[I].High >= Reach-6) Fit.push_back(I);
        if (Fit.empty()) return {};
        // Two draws, keeping the nearer: word travels best from close by.
        const int A = Fit[Random.Range(0,int(Fit.size())-1)], B = Fit[Random.Range(0,int(Fit.size())-1)];
        FContract C;
        C.Place = Distance(A) < Distance(B) ? A : B;
        const auto& P = Atlas[C.Place];
        C.Kind = Jobs[P.Kind][Random.Range(0,3)];
        if (Gentle && Work[C.Kind].Peril > 1) C.Kind = Random.Chance(500) ? Patrol : Gather;
        C.Level = std::clamp(Reach+(Gentle ? Random.Range(-2,0) : Random.Range(-1,4)),std::max(1,P.Low-4),P.High);
        C.Hard = Gentle ? 0 : Random.Chance(180) ? 2 : Random.Chance(400) ? 1 : 0;
        const auto& W = Work[C.Kind];
        C.Seconds = std::clamp(120+Distance(C.Place)*24/22+W.Seconds+75*C.Hard+C.Level/2+Random.Range(-10,20),120,720);
        const int Pay = W.Pay*(100+40*C.Hard)/100*(60+C.Seconds/4)/100;
        C.Gold = std::max(4,(14+7*C.Level)*Pay/100);
        C.Fame = std::max(2,(7+C.Level)*Pay/100);
        C.Left = float(Random.Range(420,900));
        return C;
    }

    /** Keeps the board full. One paper in three is safe work for beginners. */
    bool Post(const std::vector<FPlace>& Atlas, int Rank)
    {
        if (Atlas.empty() || int(Board.size()) >= MostPosted(Rank)) return false;
        Loot::FRandom Random(Seed);
        int Gentle = 0;
        for (const auto& C : Board) Gentle += !C.Hard && Work[C.Kind].Peril < 2 && C.Level <= Best();
        for (int Try = 0; Try < 12; ++Try)
        {
            const auto C = Draw(Atlas,Random,Gentle < 2);
            const bool Twice = std::any_of(Board.begin(),Board.end(),[&](const FContract& B) { return B.Kind == C.Kind && B.Place == C.Place; });
            if (Twice && Try < 11) continue;
            Board.push_back(C);
            break;
        }
        Seed = Random.Next();
        return true;
    }

    FOdds Odds(const FContract& C, const std::vector<int>& Party, bool Food, bool Potions) const
    {
        FOdds O;
        const auto& W = Work[C.Kind];
        const int N = int(Party.size());
        O.Seconds = float(C.Seconds);
        if (!N) return O;
        auto Add = [&](const std::string& Text, int Points) { if (Points) O.Reasons.push_back({Text,Points}); };
        int Levels = 0, Gear = 0, Mood = 0, Has = 0, Brisk = 0, Luck = 0, Nerve = 0, Home = 0;
        for (int I : Party)
        {
            const auto& P = People[I];
            Levels += P.Level;
            Gear += P.GearScore();
            Mood += P.Mood;
            Has |= 1<<P.Role;
            Brisk += P.Has(Swift);
            Luck += 3*P.Has(Lucky);
            Nerve += 3*(P.Has(Brave) && W.Peril > 1);
            Home += P.Has(Homesick) ? (Distance(C.Place) < 15 ? 3 : -5) : 0;
        }
        const int Average = Levels/N;
        Add("Average level "+std::to_string(Average)+" for level "+std::to_string(C.Level)+" work",
            std::clamp((Average < C.Level ? 5 : 3)*(Average-C.Level),-70,24));
        Add(N < W.Need ? "Too few hands, "+std::to_string(W.Need)+" advised" : "Hands to spare",
            N < W.Need ? -14*(W.Need-N) : std::min(12,6*(N-W.Need)));
        for (int R = 0; R < RoleCount; ++R)
            if (W.Wants>>R&1) Add(std::string(Has>>R&1 ? "" : "No ")+(R == Damage ? (Has>>R&1 ? "Strong blades and bows" : "strong blades or bows") :
                Has>>R&1 ? std::string(RoleNames[R])+" in the party" : R == Tank ? "tank" : R == Healer ? "healer" : "scout"),Has>>R&1 ? 7 : -9);
        Add(Gear/N < std::min(70,8+C.Level) ? "Poorly equipped" : "Well equipped",std::clamp((Gear/N-std::min(70,8+C.Level))/4,-8,12));
        Add(Mood/N < 50 ? "Low spirits" : "Good spirits",std::clamp((Mood/N-50)/6,-7,7));
        Add("Lucky",Luck);
        Add("Brave",Nerve);
        Add(Home < 0 ? "Homesick so far away" : "Glad to stay in the vale",Home);
        Add(Food ? "Food for the road" : "No food packed",Food ? 5 : C.Seconds > 300 ? -6 : -2);
        Add("Healing tonics",Potions ? 5 : 0);
        Add(C.Hard == 2 ? "Perilous work" : "Hard work",-10*C.Hard);
        int Sum = 58;
        for (const auto& R : O.Reasons) Sum += R.Points;
        O.Chance = std::clamp(Sum,4,96);
        O.Great = O.Chance/5;
        O.Partial = (100-O.Chance)*45/100;
        O.Failure = 100-O.Chance-O.Partial;
        O.Seconds *= 1-.08f*std::min(Brisk,2);
        const int Danger = 2*W.Peril+2*C.Hard+std::max(0,C.Level-Average)*3/2-2*(Has>>Healer&1)-2*Potions;
        O.Fatal = Danger < 4 ? 0 : std::clamp(3*(Danger-2),4,36);
        O.Death = O.Fatal ? std::max(1,(O.Failure*O.Fatal+O.Partial*O.Fatal/3+50)/100) : 0;
        O.Wound = (O.Failure*60+O.Partial*35+(O.Chance-O.Great)*(4+3*W.Peril))/100*(Potions ? 3 : 4)/4;
        return O;
    }

    /** The party of up to Hands people most likely to manage a job, picked one after another. */
    std::vector<int> Suggest(const FContract& C, int Hands, bool Food, bool Potions) const
    {
        std::vector<int> Party;
        while (int(Party.size()) < std::min(Hands,MostHands))
        {
            int Best = -1;
            double Top = -1e9;
            for (int I = 0; I < Slots; ++I)
            {
                if (!People[I].Free() || std::find(Party.begin(),Party.end(),I) != Party.end()) continue;
                Party.push_back(I);
                const auto O = Odds(C,Party,Food,Potions);
                Party.pop_back();
                // Workers and the hero's own companions are only taken when they make a difference.
                const double Worth = O.Chance-O.Death*2-3*People[I].Works-3*People[I].Follows+People[I].Level*.01;
                if (Worth > Top) { Top = Worth; Best = I; }
            }
            if (Best < 0) break;
            Party.push_back(Best);
        }
        return Party;
    }

    bool CanSend(const std::vector<int>& Party, bool Food, bool Potions, const Briar::FState& Village) const
    {
        const int N = int(Party.size());
        if (N < 1 || N > MostHands || int(Out.size()) >= MostOut(Village.Rank())) return false;
        for (int A = 0; A < N; ++A)
        {
            if (Party[A] < 0 || Party[A] >= Slots || !People[Party[A]].Free()) return false;
            for (int B = 0; B < A; ++B)
                if (Party[A] == Party[B]) return false;
        }
        return (!Food || Meals(Village) >= N) && (!Potions || Tonics(Village) >= TonicsFor(N));
    }
    bool Send(int Paper, const std::vector<int>& Party, bool Food, bool Potions, Briar::FState& Village)
    {
        if (Paper < 0 || Paper >= int(Board.size()) || !CanSend(Party,Food,Potions,Village)) return false;
        const auto Job = Board[Paper];
        const float Seconds = Odds(Job,Party,Food,Potions).Seconds;
        Take(Village,int(Party.size()),Food,Potions);
        Out.push_back({NextErrand,Job,Party,Food,Potions,Seconds,Seconds});
        for (int I : Party)
        {
            People[I].Errand = NextErrand;
            People[I].Follows = false;
            if (I < Numbered) Village.People[I].Away = true;
        }
        ++NextErrand;
        Board.erase(Board.begin()+Paper);
        return true;
    }

    static std::string ItemName(const Loot::FItem& Item)
    {
        using namespace Training;
        if (Item.Kind == Loot::Material) return Loot::MaterialNames[Item.Type];
        if (Item.Kind == Loot::Potion) return Loot::PotionNames[Item.Type];
        const char* const Name = Item.Type == Loot::Head ? Head[Item.Base].Name : Item.Type == Loot::Cloak ? Cape[Item.Base].Name :
            Item.Type == Loot::Torso ? Torso[Item.Base].Name : Item.Type == Loot::Hands ? Hands[Item.Base].Name :
            Item.Type == Loot::Feet ? Feet[Item.Base].Name : Training::Weapon[Item.Base].Name;
        return Item.Rarity ? std::string(Loot::RarityNames[Item.Rarity])+" "+Name : Name;
    }

    /** Goods the land around a place gives, as one of the village stores. */
    static int Yield(int Biome, Loot::FRandom& Random)
    {
        using namespace Briar;
        using namespace Terra;
        switch (Biome)
        {
        case Dalewood: case Taiga: case Cedar: case Maple: case Glasswood: return Random.Chance(700) ? Lumber : Hunter;
        case Snow: case Ice: case Desert: case Volcanic: return Random.Chance(650) ? Briar::Mine : Hunter;
        case Mangrove: case Reef: return Random.Chance(700) ? Fishery : Lumber;
        case Meadow: case Orchard: case Vineyard: case Oasis: return Random.Chance(600) ? Farm : Lumber;
        default: return Random.Chance(500) ? Hunter : Briar::Mine;
        }
    }

    static std::string Listed(const std::vector<std::string>& Words)
    {
        std::string Text;
        for (std::size_t I = 0; I < Words.size(); ++I) Text += (I ? I+1 == Words.size() ? " and " : ", " : "")+Words[I];
        return Text;
    }

    void File(FReport Report)
    {
        Reports.insert(Reports.begin(),std::move(Report));
        if (Reports.size() > 40) Reports.resize(40);
    }

    /** A party is back: what they did, what it cost and what they carry. */
    FHaul Return(const FMission& M, const std::vector<FPlace>& Atlas, Briar::FState& Village)
    {
        Loot::FRandom Random(Seed);
        const auto& C = M.Job;
        const auto& W = Work[C.Kind];
        const auto O = Odds(C,M.Party,M.Food,M.Potions);
        const FPlace Nowhere;
        const auto& P = C.Place >= 0 && C.Place < int(Atlas.size()) ? Atlas[C.Place] : Nowhere;
        FHaul Haul;
        FReport Report;
        const int Roll = Random.Range(0,99);
        const int How = Roll < O.Great ? Great : Roll < O.Chance ? Success : Roll < O.Chance+O.Partial ? Partial : Failure;
        Report.Day = 1+Village.Time/Briar::Day;
        Report.Kind = C.Kind;
        Report.Place = C.Place;
        Report.Outcome = How;
        Report.Title = std::string(W.Name)+" at "+P.Name;
        std::vector<std::string> Names;
        for (int I : M.Party) Names.push_back(FirstName(I));
        Report.Lines.push_back(Listed(Names)+(Names.size() > 1 ? " have" : " has")+" come back from "+P.Name+".");
        Report.Lines.push_back(Tale(C.Kind,How));

        constexpr int Share[OutcomeCount] = {150,100,45,0}, Lesson[OutcomeCount] = {45,34,20,10};
        int Bonus = 100;
        for (int I : M.Party) Bonus += People[I].Has(Greedy) ? 15 : 0;
        Haul.Gold = C.Gold*Share[How]/100*Bonus/100+(How < Failure ? Village.Bonus() : 0);
        Haul.Fame = How == Failure ? -std::min(Village.Reputation,1+C.Fame/4) : C.Fame*Share[How]/100;
        auto Bring = [&](int Kind, int N) { if (N > 0) Haul.Stock[Kind] += N; };
        const int Hands = int(M.Party.size());
        if (C.Kind == Gather && How < Failure)
            for (int K = 0; K < Hands; ++K) Bring(Yield(P.Biome,Random),(How == Great ? 4 : How == Success ? 3 : 1)+C.Level/12);
        else if (How < Partial && Random.Chance(400)) Bring(Yield(P.Biome,Random),2+C.Level/10);
        if (C.Kind == Hunt && How < Failure)
            Haul.Items.push_back(Loot::FItem::Stack(Loot::Material,Loot::Remains(Loot::ESource(Random.Range(0,int(Loot::ESource::SourceCount)-2))),
                How == Partial ? 1 : Random.Range(2,3)));
        int Finds = How == Failure ? 0 : W.Finds*(How == Great ? 2 : How == Success ? 1 : 0)+10*C.Hard;
        for (int I : M.Party) Finds += How < Failure && People[I].Has(Lucky) ? 8 : 0;
        for (; Finds > 0; Finds -= 100)
            if (Random.Chance(10*std::min(Finds,100)))
                Haul.Items.push_back(Loot::RollGear(Random,Loot::RollRarity(Random,C.Hard > 0 || C.Level > 30 || How == Great,C.Level/8,C.Level),C.Level));

        // Someone has to be left to tell the tale.
        const int Risk = How == Failure ? O.Fatal : How == Partial ? O.Fatal/3 : 0;
        const int Harm = How == Failure ? 60 : How == Partial ? 35 : How == Success ? 4+3*W.Peril : 0;
        std::vector<int> Fell, Party = M.Party;
        for (int K = Hands-1; K > 0; --K) std::swap(Party[K],Party[Random.Range(0,K)]);
        for (int I : Party)
        {
            auto& R = People[I];
            R.Errand = 0;
            const int Own = Risk*(R.Has(Careful) ? 5 : R.Has(Brave) ? 12 : 10);
            if (Own && Random.Chance(Own) && (Hands == 1 || int(Fell.size()) < Hands-1))
            {
                Fell.push_back(I);
                continue;
            }
            if (Random.Chance(Harm*(R.Has(Careful) ? 6 : 10)*(M.Potions ? 3 : 4)/4))
            {
                Injure(I,How == Failure && Random.Chance(450),Random);
                Report.Lines.push_back(FirstName(I)+(R.Wound > 400 ? " was carried home badly hurt." : " came home wounded."));
            }
            ++R.Missions;
            const int Up = Learn(I,Training::XpToNext(std::min(C.Level,R.Level+3))*Lesson[How]/100*(80+W.Pay/5)/100+5);
            if (Up) Report.Lines.push_back(FirstName(I)+" reached level "+std::to_string(R.Level)+".");
            constexpr int Joy[OutcomeCount] = {9,5,-2,-8};
            int Mood = Joy[How];
            for (int J : Party) Mood += 3*(J != I && People[J].Has(Cheerful));
            if (R.Has(Homesick) && Distance(C.Place) >= 15) Mood -= 6;
            if (R.Has(Greedy) && Haul.Gold < C.Gold) Mood -= 4;
            Cheer(I,Mood);
        }
        std::vector<std::string> Carried;
        if (Haul.Gold) Carried.push_back(std::to_string(Haul.Gold)+" gold");
        for (int K = 0; K < Briar::Count; ++K)
            if (Haul.Stock[K])
            {
                std::string Goods = Briar::Goods[K];
                Goods[0] = char(std::tolower(Goods[0]));
                Carried.push_back(std::to_string(Haul.Stock[K])+" "+Goods);
            }
        for (const auto& Item : Haul.Items) Carried.push_back(Item.Count > 1 ? std::to_string(Item.Count)+" x "+ItemName(Item) : ItemName(Item));
        Report.Lines.push_back(Carried.empty() ? "They brought nothing home." : "On the table: "+Listed(Carried)+".");
        for (int I : Fell)
        {
            const std::string Cause = std::string("Fell at ")+P.Name+", "+Ending(C.Kind);
            Report.Lines.push_back(Name(I)+" did not come back. "+Cause+".");
            Kill(I,Cause,Village);
        }
        Report.Gold = Haul.Gold;
        Report.Fame = Haul.Fame;
        Report.Lost = int(Fell.size());
        File(std::move(Report));
        Seed = Random.Next();
        return Haul;
    }

    static const char* Tale(int Kind, int How)
    {
        constexpr const char* Tales[KindCount][OutcomeCount] = {
            {"The robbers saw them coming and left their takings behind.","A quiet road is the best sort of news.","They kept one road safe and lost another.","Ambushed on the second night. They ran, and were right to."},
            {"Every wagon arrived early, and the drivers sang the last mile.","The caravan is in and nobody is missing.","Half the wagons got through.","The caravan burned. They saved the drivers and little else."},
            {"One clean fight, and the whole country has heard of it.","The beast is dead and the road is open.","They hurt it and drove it off. It will be back.","It was bigger than anyone had said."},
            {"A forgotten store under the leaves! They needed a second cart.","A good harvest, dry and well packed.","Rain got into most of it.","Somebody had been there first."},
            {"They found a way in that is on no map, and what was behind it.","The map is finished, and it is a good one.","Half a map, and an argument about the rest.","They walked in circles for two days."},
            {"All of them, alive, and walking on their own feet.","The missing are home with their families.","They found some. The others were past finding.","They came too late."},
            {"Three attacks, three times thrown back.","The watch was long and cold and nothing got past.","They held the gate and lost the yard.","The post was overrun."},
            {"They reached the bottom and swept it clean.","The deep rooms are quiet now.","They cleared the upper halls and turned back.","The dark was stronger than their lamps."},
            {"They copied every letter and put each one back.","A name, a date and a road. It is enough.","They heard something. They are not sure what.","They were seen, and had to run for the border."}
        };
        return Tales[Kind][How];
    }
    static const char* Ending(int Kind)
    {
        constexpr const char* Ends[KindCount] = {"ambushed on patrol","defending a caravan","fighting the beast they were sent for","lost in bad weather",
            "in a place no map shows","carrying somebody out","holding the gate","deep below the ground","caught behind the lines"};
        return Ends[Kind];
    }

    /** Lets time pass and returns what every returning party brought. Offline leaves the board alone. */
    std::vector<FHaul> Tick(float Seconds, const std::vector<FPlace>& Atlas, Briar::FState& Village, bool Offline = false)
    {
        std::vector<FHaul> Hauls;
        const float Care = 1+.25f*Village.Level(Briar::Apothecary);
        for (auto& P : People)
            if (P.Here && P.Wound > 0) P.Wound = std::max(0.f,P.Wound-Seconds*Care*(P.Has(Hale) ? 2 : 1));
        for (std::size_t I = 0; I < Out.size();)
        {
            if ((Out[I].Left -= Seconds) > 0) { ++I; continue; }
            const auto Done = Out[I];
            Out.erase(Out.begin()+I);
            Hauls.push_back(Return(Done,Atlas,Village));
        }
        for (Drift += std::min(Seconds,1800.f); Drift >= 30; Drift -= 30)
            for (auto& P : People)
            {
                const int Calm = P.Has(Cheerful) ? 75 : 62;
                if (P.Here && !P.Errand && P.Mood != Calm) P.Mood += P.Mood < Calm ? 1 : -1;
            }
        if (Offline) return Hauls;
        std::erase_if(Board,[&](FContract& C) { return (C.Left -= Seconds) <= 0; });
        if ((Pin -= Seconds) <= 0) Pin = Post(Atlas,Village.Rank()) && int(Board.size()) >= 4 ? 25.f : 0.f;
        return Hauls;
    }

    // Raids.
    /** How the band measures up to its foes, in hundredths: 100 is an even fight. */
    int Match(const FRaidPlan& Plan, int HeroLevel) const
    {
        double Ours = 1.6*Worth(HeroLevel), Theirs = 0;
        int Has = 0;
        for (const auto& Pick : Plan.Picks)
        {
            const auto& P = People[Slot(Pick.Id)];
            Ours += Worth(P.Level)*(100+P.GearScore())/100.;
            Has |= 1<<P.Role;
        }
        Ours *= 1+.06*(Has>>Tank&1)+.08*(Has>>Healer&1)+.05*Plan.Food+.08*Plan.Potions;
        const auto Foes = Plan.Foes.empty() ? Host(Plan.Aim,Plan.Level,int(Plan.Picks.size())) : Plan.Foes;
        for (const auto& F : Foes)
        {
            // Toughness and bite as a wolf's, which is worth about one member of its level.
            const auto S = Beast::Stats(F.Species,F.Level);
            Theirs += F.Count*5*std::sqrt(double(S.Health)*Plan.Shaken()*S.Damage/350.)*.85;
        }
        return int(100*Ours/std::max(Theirs,1.));
    }
    /** Shields in front, blades behind them, then everyone who fights from afar, and the healers last. */
    int SquadFor(int I) const
    {
        const auto& P = People[I];
        return P.Role == Tank ? 0 : P.Role == Healer ? 3 : Class(I) == Training::Warrior || Class(I) == Training::Assassin ? 1 : 2;
    }
    /** Fills a plan with the strongest people who are free, with a healer for every four where there are enough. */
    void Fill(FRaidPlan& Plan, int Most = MostFighters) const
    {
        std::vector<int> Free, Healers, Tanks;
        for (int I = 0; I < Slots; ++I)
            if (People[I].Free()) (People[I].Role == Healer ? Healers : People[I].Role == Tank ? Tanks : Free).push_back(I);
        const auto Stronger = [&](int A, int B) { return 10*People[A].Level+People[A].GearScore() > 10*People[B].Level+People[B].GearScore(); };
        std::stable_sort(Free.begin(),Free.end(),Stronger);
        std::stable_sort(Healers.begin(),Healers.end(),Stronger);
        std::stable_sort(Tanks.begin(),Tanks.end(),Stronger);
        // Somebody has to stand in front. Whoever is left of them waits with the rest.
        const int Front = std::min<int>(int(Tanks.size()),(Most+2)/5);
        Free.insert(Free.end(),Tanks.begin()+Front,Tanks.end());
        std::stable_sort(Free.begin(),Free.end(),Stronger);
        Free.insert(Free.begin(),Tanks.begin(),Tanks.begin()+Front);
        const int Mending = std::min<int>(int(Healers.size()),std::max((Most+1)/4,Most-int(Free.size())));
        Plan.Picks.clear();
        for (int K = 0; K < Mending; ++K) Plan.Picks.push_back({IdOf(Healers[K]),3});
        for (int K = 0; K < int(Free.size()) && int(Plan.Picks.size()) < Most; ++K) Plan.Picks.push_back({IdOf(Free[K]),SquadFor(Free[K])});
    }
    static const char* Verdict(int Match)
    {
        return Match >= 170 ? "They will not last long against us" : Match >= 120 ? "The odds are ours" : Match >= 85 ? "An even fight. People may die." :
            Match >= 60 ? "The odds are against us. People will die." : "This would be a slaughter";
    }
    FFighter Ready(int I, int Squad = 0) const
    {
        const float Most = float(MaxHealth(I));
        return {IdOf(I),Squad,Most,Most};
    }
    bool March(FRaid& Raid, const FRaidPlan& Plan, Briar::FState& Village)
    {
        const int N = int(Plan.Picks.size());
        for (const auto& Pick : Plan.Picks)
            if (Slot(Pick.Id) < 0 || Slot(Pick.Id) >= Slots || !People[Slot(Pick.Id)].Free()) return false;
        if ((Plan.Food && Meals(Village) < N) || (Plan.Potions && Tonics(Village) < TonicsFor(N)) || !Raid.Begin(Plan)) return false;
        Take(Village,N,Plan.Food,Plan.Potions);
        if (Raid.Plan.Foes.empty()) Raid.Plan.Foes = Host(Plan.Aim,Plan.Level,N);
        for (const auto& Pick : Plan.Picks)
        {
            auto& P = People[Slot(Pick.Id)];
            P.InRaid = true;
            auto F = Ready(Slot(Pick.Id),std::clamp(Pick.Squad,0,Squads-1));
            // A fed band fights longer.
            F.Health = F.Most *= Plan.Food ? 1.1f : 1.f;
            Raid.Band.push_back(F);
        }
        return true;
    }
    /** Pays out a finished raid. Whoever lies on the field is carried home after a win and may be lost after a defeat. */
    FHaul Settle(FRaid& Raid, bool Victory, Briar::FState& Village)
    {
        Loot::FRandom Random(Seed);
        const auto& Plan = Raid.Plan;
        const int N = int(Raid.Band.size());
        FHaul Haul;
        FReport Report;
        Report.Raid = true;
        Report.Kind = Plan.Aim;
        Report.Place = Plan.Place;
        Report.Day = 1+Village.Time/Briar::Day;
        Report.Outcome = Victory ? Success : Failure;
        Report.Title = (Plan.Aim == Defence ? "The defence of " : "The raid on ")+(Plan.Where.empty() ? std::string("Briarwell") : Plan.Where);
        Report.Lines.push_back(Victory ? "The field is ours. "+std::to_string(N)+" went out behind you." : "The band broke and fell back to Briarwell.");
        std::vector<std::string> Hurt, Risen;
        for (const auto& F : Raid.Band)
        {
            const int I = Slot(F.Id);
            auto& P = People[I];
            if (F.Dead || !P.Here) continue;
            P.InRaid = false;
            ++P.Raids;
            if (!F.Up() && !Victory && Random.Chance(P.Has(Careful) ? 200 : 350))
            {
                const auto Lost = Name(I);
                Kill(I,"Left on the field at "+Plan.Where,Village);
                Raid.Fallen.push_back(Lost);
                continue;
            }
            if (!F.Up()) Injure(I,true,Random);
            else if (F.Health < F.Most*.4f && Random.Chance(500)) Injure(I,false,Random);
            if (P.Wound > 0) Hurt.push_back(FirstName(I));
            if (Learn(I,Training::XpToNext(std::min(Plan.Level,P.Level+3))*(Victory ? 60 : 18)/100)) Risen.push_back(FirstName(I));
            Cheer(I,Victory ? 10 : -8);
        }
        if (Victory)
        {
            Haul.Gold = (30+12*Plan.Level)*(10+N)/10;
            Haul.Fame = 30+3*Plan.Level;
            for (int K = 0; K < 1+N/5; ++K) Haul.Items.push_back(Loot::RollGear(Random,Loot::RollRarity(Random,true,Plan.Level/5,Plan.Level),Plan.Level));
            std::vector<std::string> Taken{std::to_string(Haul.Gold)+" gold"};
            for (const auto& Item : Haul.Items) Taken.push_back(ItemName(Item));
            Report.Lines.push_back("Taken: "+Listed(Taken)+".");
        }
        else Haul.Fame = -std::min(Village.Reputation,10+Plan.Level);
        if (!Hurt.empty()) Report.Lines.push_back("Wounded: "+Listed(Hurt)+".");
        if (!Risen.empty()) Report.Lines.push_back("Gained a level: "+Listed(Risen)+".");
        if (!Raid.Fallen.empty()) Report.Lines.push_back("We buried "+Listed(Raid.Fallen)+".");
        Report.Gold = Haul.Gold;
        Report.Fame = Haul.Fame;
        Report.Lost = int(Raid.Fallen.size());
        File(std::move(Report));
        Seed = Random.Next();
        Raid.Stage = Victory ? Won : Lost;
        return Haul;
    }
};
}
