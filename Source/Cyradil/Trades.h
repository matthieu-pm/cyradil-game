#pragma once

#include "Briarwell.h"
#include "Recruits.h"
#include "Trade.h"
#include <cmath>
#include <cstdint>
#include <cstring>
#include <initializer_list>
#include <vector>

/** The job system: gathering, refining and making, for the heir by hand and for guild members on their own. */
namespace Trades
{
enum ETrade {
    Mining, Woodcutting, Herbalism, Fishing, Hunting, Farming,
    Smithing, Tailoring, Alchemy, Cooking, Jewelling, Enchanting, Carpentry, TradeCount
};
constexpr int FirstCraft = Smithing;
/** Benches are numbered like the trades that use them. */
constexpr int StationCount = TradeCount-FirstCraft;
constexpr bool Makes(int Trade) { return Trade >= FirstCraft && Trade < TradeCount; }
inline constexpr const char* Names[TradeCount] = {
    "Mining","Woodcutting","Herbalism","Fishing","Hunting","Farming",
    "Smithing","Tailoring","Alchemy","Cooking","Jewelling","Enchanting","Carpentry"
};
inline constexpr const char* Workers[TradeCount] = {
    "miner","woodcutter","herbalist","angler","hunter","farmer","smith","tailor","alchemist","cook","jeweler","enchanter","carpenter"
};
inline constexpr const char* Stations[StationCount] = {
    "Forge and anvil","Tailor's table","Alchemist's still","Kitchen hearth","Jeweler's bench","Rune table","Carpenter's bench"
};

constexpr int MaxLevel = 100;
constexpr int XpToNext(int Level) { return Level >= MaxLevel ? 0 : 60+14*Level; }
/** Six bands of materials, each a stretch of the world's levels. */
constexpr int TierCount = 6;
constexpr int Opens[TierCount+1] = {0,1,10,25,40,58,78};
constexpr int TierOf(int Level)
{
    int Tier = 1;
    while (Tier < TierCount && Level >= Opens[Tier+1]) ++Tier;
    return Tier;
}
/** Each building level lets its workers handle two more bands. */
constexpr int Handles(int BuildingLevel) { return 2*BuildingLevel; }

struct FSkill
{
    bool operator==(const FSkill&) const = default;
    int Level = 1, Xp = 0;

    /** Returns the levels gained. */
    constexpr int Gain(int Amount)
    {
        const int Before = Level;
        Xp += std::max(Amount,0);
        while (Level < MaxLevel && Xp >= XpToNext(Level)) Xp -= XpToNext(Level++);
        if (Level >= MaxLevel) Xp = 0;
        return Level-Before;
    }
};
/** Work far beneath a level teaches little. */
constexpr int Learned(int Xp, int Level, int Asks)
{
    const int Gap = Level-Asks;
    return Gap <= 20 ? Xp : Gap <= 40 ? (Xp+1)/2 : std::max(1,Xp/5);
}

/** Village goods share a number space with materials: a good is Goods plus its Briar::EKind. */
constexpr int Goods = 1000;
struct FNeed { int Id = -1, Count = 0; };
struct FNeeds
{
    FNeed Row[4]{};
    constexpr FNeeds() = default;
    constexpr FNeeds(std::initializer_list<FNeed> List) { std::copy(List.begin(),List.end(),Row); }
    constexpr const FNeed* begin() const { return Row; }
    constexpr const FNeed* end() const { return Row+4; }
};
constexpr bool IsGood(int Id) { return Id >= Goods; }
constexpr const char* NameOf(int Id) { return IsGood(Id) ? Briar::Goods[Id-Goods] : Loot::MaterialNames[Id]; }
constexpr int ValueOf(int Id) { return IsGood(Id) ? 4 : Trade::MaterialValue[Id]; }

struct FRecipe
{
    const char* Name = "";
    int Trade = 0, Level = 1;
    /** Strikes the timing step takes, and half the cycles a guild member needs. */
    int Work = 3;
    FNeeds Needs{};
    int Kind = Loot::Material;
    /** Slot for gear, or -1 for anything the trade wears or wields. Otherwise the item's type, or the tool's. */
    int Type = 0;
    /** Tier for gear, grade for tools. */
    int Base = 0;
    /** Weapon form, or -1. */
    int Form = -1;
    int Yield = 1;
    bool Star = false;

    constexpr int Tier() const { return TierOf(Level); }
    constexpr int Xp() const { return (9+2*Level)*Work/3; }
};

constexpr FRecipe Stack(const char* Name, int Trade, int Level, int Work, FNeeds Needs, int Kind, int Type, int Yield = 1)
{
    return {Name,Trade,Level,Work,Needs,Kind,Type,0,-1,Yield};
}
constexpr FRecipe Refine(const char* Name, int Trade, int Level, int Work, FNeeds Needs, int Type, int Yield = 1)
{
    return Stack(Name,Trade,Level,Work,Needs,Loot::Material,Type,Yield);
}
constexpr FRecipe Tooling(const char* Name, int Level, int Work, FNeeds Needs, int Grade)
{
    return {Name,Smithing,Level,Work,Needs,Loot::Tool,0,Grade};
}
constexpr FRecipe Equip(const char* Name, int Trade, int Level, int Work, FNeeds Needs, int Slot, int Tier)
{
    return {Name,Trade,Level,Work,Needs,Loot::Gear,Slot,Tier};
}
constexpr FRecipe Arm(const char* Name, int Trade, int Level, int Work, FNeeds Needs, int Form, int Tier)
{
    return {Name,Trade,Level,Work,Needs,Loot::Gear,Loot::Weapon,Tier,Form};
}
constexpr FRecipe Starforged(const char* Name, int Trade, int Level, FNeeds Needs)
{
    return {Name,Trade,Level,7,Needs,Loot::Gear,-1,Loot::Epic,-1,1,true};
}

namespace Book
{
using namespace Loot;
constexpr int Grain = Goods+Briar::Farm, Ore = Goods+Briar::Mine, Timber = Goods+Briar::Lumber, Homespun = Goods+Briar::Tailor,
    Hides = Goods+Briar::Hunter;
inline constexpr FRecipe Recipes[] = {
#include "Recipes.inl"
};
}
using Book::Recipes;
constexpr int RecipeCount = int(std::size(Recipes));

/** Catalogue entries made of metal, by armour slot. The rest is cloth and leather. */
constexpr bool Metal(int Slot, int Base)
{
    constexpr int Heads[] = {7,16,18,20,22,24,25,26,28,29,30,31,33,34,35};
    constexpr int Torsos[] = {2,12,19,20,21,26,27,29,30};
    constexpr int Hands[] = {2,5,10,14,17,19,20,21,23,26,27,29,32,33,34};
    constexpr int Feet[] = {2,6,14,15,19,22,26,29,30,33};
    auto In = [Base](const auto& List) {
        for (int Id : List) if (Id == Base) return true;
        return false;
    };
    return Slot == Loot::Head ? In(Heads) : Slot == Loot::Torso ? In(Torsos) : Slot == Loot::Hands ? In(Hands) :
        Slot == Loot::Feet && In(Feet);
}

/** The trade that makes a piece, or -1 for what nobody can make. */
constexpr int Maker(int Slot, int Base)
{
    if (Base == Loot::Nothing(Slot)) return -1;
    if (Slot != Loot::Weapon) return Metal(Slot,Base) ? Smithing : Tailoring;
    if (Training::IsLegendary(Base)) return -1;
    const int Form = Training::Form(Base);
    return Form == Training::Longsword || Form == Training::Dirk ? Smithing : Form == Training::Scepter ? Jewelling : Carpentry;
}

struct FPattern { int Slot = 0, Base = 0; };
/** Every design a recipe can turn out. One entry for anything that is always the same. */
inline std::vector<FPattern> Patterns(const FRecipe& R)
{
    std::vector<FPattern> List;
    if (R.Kind == Loot::Tool)
        for (int Kind = 0; Kind < Loot::ToolCount; ++Kind) List.push_back({Kind,R.Base});
    else if (R.Kind == Loot::Gear)
    {
        for (int Slot = 0; Slot < Loot::SlotCount; ++Slot)
            for (int Base = 0; Base < Loot::Bases[Slot]; ++Base)
                if ((R.Type < 0 || R.Type == Slot) && Maker(Slot,Base) == R.Trade && Loot::Tier(Slot,Base) == R.Base &&
                    (R.Form < 0 || Training::Form(Base) == R.Form)) List.push_back({Slot,Base});
    }
    else List.push_back({R.Type,0});
    return List;
}

/** Score for work nobody timed: a batch, or a guild member's. */
constexpr double Plain = .35;
constexpr double Fine = .8;

/** Per-mille chance that gear comes out one rarity better. */
constexpr int LiftChance(double Score, int Over, int Luck)
{
    return std::clamp(int(700*Score*Score)+4*std::max(Over,0)+4*std::max(Luck,0),0,900);
}
/** Per-mille chance of one more from the same materials. */
constexpr int SpareChance(double Score, int Over) { return std::clamp(int(420*Score*Score)+3*std::max(Over,0),0,650); }
constexpr bool Cuts(const FRecipe& R) { return R.Kind == Loot::Inlay && R.Type <= Loot::RoseQuartz; }

/** Finishes a recipe. Over is how far the maker's level is above it. */
inline Loot::FItem Make(const FRecipe& R, FPattern Pattern, double Score, int Level, int Luck, Loot::FRandom& Random)
{
    using namespace Loot;
    const int Over = Level-R.Level;
    if (R.Kind != Gear)
    {
        auto Item = FItem::Stack(R.Kind,Pattern.Slot,R.Yield);
        if (R.Kind == Tool) Item.Base = R.Base;
        else if (Cuts(R)) Item.Type += Score >= Fine ? FineEmerald : 0;
        else if (Random.Chance(SpareChance(Score,Over))) ++Item.Count;
        return Item;
    }
    int Rarity = R.Base;
    if (Rarity < Epic && Random.Chance(LiftChance(Score,Over,Luck)))
    {
        ++Rarity;
        if (Rarity < Epic && Random.Chance(LiftChance(Score,Over,Luck)/5)) ++Rarity;
    }
    auto Item = FItem::Make(Pattern.Slot,Pattern.Base,Rarity);
    RollAffixes(Random,Item,R.Level);
    const std::array<int,2> Points{Affix(AffixPoints[Rarity][0],R.Level),Affix(AffixPoints[Rarity][1],R.Level)};
    for (int& Bonus : Item.Bonus)
    {
        if (!Bonus) continue;
        const double Aim = .3*Random.Range(0,100)*.01+.7*Score;
        Bonus = Points[0]+int(std::lround((Points[1]-Points[0])*Aim));
        if (R.Star) Bonus = std::max(Bonus,Affix(5,R.Level));
    }
    return Item;
}

/** Sets a gem or rune in a piece, or uses up a rune that changes the piece itself. */
inline bool Apply(int Inlay, Loot::FItem& Piece, Loot::FRandom& Random)
{
    using namespace Loot;
    if (Piece.Kind != Gear || Inlay < 0 || Inlay >= InlayCount) return false;
    if (Sets(Inlay))
    {
        if (Piece.Set == Inlay+1) return false;
        Piece.Set = Inlay+1;
        return true;
    }
    const int Best = *std::max_element(Piece.Bonus.begin(),Piece.Bonus.end());
    if (Inlay == RuneDeepen)
    {
        bool Any = false;
        const int Most = std::max(AffixPoints[Epic][1],Best);
        for (int& Bonus : Piece.Bonus)
            if (Bonus && Bonus < Most)
            {
                Bonus = std::min(Most,Bonus+std::max(1,Best/8));
                Any = true;
            }
        return Any;
    }
    if (Piece.Rarity >= Epic) return false;
    ++Piece.Rarity;
    std::vector<int> Free;
    for (int Stat = 0; Stat < Training::StatCount; ++Stat) if (!Piece.Bonus[Stat]) Free.push_back(Stat);
    const auto Points = AffixPoints[Piece.Rarity];
    Piece.Bonus[Free[Random.Range(0,int(Free.size())-1)]] = std::max(Random.Range(Points[0],Points[1]),Best*3/4);
    return true;
}
/** Stat points a set gem gives. */
constexpr int GemPoints(int Set, int Stat)
{
    return Set < 1 || Set > Loot::FineRoseQuartz+1 || (Set-1)%Training::StatCount != Stat ? 0 : Set-1 < Training::StatCount ? 3 : 6;
}
constexpr int RuneDamage(int Set) { return Set == Loot::RuneEdge+1 ? 5 : 0; }
constexpr int RuneHastePercent(int Set) { return Set == Loot::RuneHaste+1 ? 5 : 0; }
constexpr int RuneSpeedPercent(int Set) { return Set == Loot::RuneRoad+1 ? 5 : 0; }

/** How each bench asks for its strikes. */
enum ERhythm { Hammer, Stir, Sew, Carve, Inset };
constexpr int RhythmOf(int Trade)
{
    return Trade == Smithing ? Hammer : Trade == Tailoring ? Sew : Trade == Carpentry ? Carve :
        Trade == Jewelling || Trade == Enchanting ? Inset : Stir;
}
inline constexpr const char* Verbs[] = {"Strike","Stir","Stitch","Carve","Set"};

/** A marker over a bar with a sweet spot. Each strike scores 0 to 1 and moves the spot. */
struct FTiming
{
    int Rhythm = Hammer, Strikes = 3, Done = 0;
    float Clock = 0, Period = 1.7f, Width = .16f, Sweet = .5f, Total = 0, Last = -1;
    Loot::FRandom Random{1};

    void Begin(const FRecipe& R, int Level, std::uint32_t Seed)
    {
        constexpr float Periods[] = {1.75f,2.1f,1.25f,1.6f,2.3f}, Widths[] = {.17f,.16f,.21f,.16f,.13f};
        constexpr int More[] = {0,0,2,0,-1};
        *this = {};
        Random = Loot::FRandom(Seed);
        Rhythm = RhythmOf(R.Trade);
        Strikes = std::max(2,R.Work+More[Rhythm]);
        Period = Periods[Rhythm]*(1-.05f*(R.Tier()-1));
        Width = Widths[Rhythm]*(1+std::min(.6f,.012f*std::max(0,Level-R.Level)));
        Place();
    }
    void Place()
    {
        const float Free = Random.Range(0,100)*.01f;
        Sweet = Rhythm == Sew ? (Done%2 ? .72f+.1f*Free : .18f+.1f*Free) : Rhythm == Carve ? .55f+.32f*Free : .18f+.64f*Free;
    }
    bool Finished() const { return Done >= Strikes; }
    void Tick(float Delta) { Clock += Delta; }
    float Position() const
    {
        const float P = std::fmod(Clock,Period)/Period;
        switch (Rhythm)
        {
        case Stir: return P;
        case Carve: return P*P;
        case Inset: return .5f-.5f*std::cos(6.2831853f*P);
        default: return 1-std::abs(2*P-1);
        }
    }
    float Gap() const
    {
        const float Off = std::abs(Position()-Sweet);
        return Rhythm == Stir ? std::min(Off,1-Off) : Off;
    }
    float Strike()
    {
        if (Finished()) return 0;
        const float Half = Width/2, Off = Gap();
        Last = Off <= Half*.45f ? 1.f : Off <= Half ? 1-.3f*(Off-Half*.45f)/(Half*.55f) : std::max(0.f,.45f-(Off-Half)*2.5f);
        Total += Last;
        ++Done;
        Place();
        return Last;
    }
    float Score() const { return Done ? Total/Done : 0; }
};
constexpr const char* Praise(double Score)
{
    return Score >= .92 ? "Masterful" : Score >= Fine ? "Fine work" : Score >= .55 ? "Sound work" : Score >= .3 ? "Rough work" : "Clumsy";
}

struct FResource
{
    /** Model and node name, as in the world's files. */
    const char* Key;
    int Trade, Level, Id;
    /** The usual yield. */
    int Low, High;
    /** What turns up now and then. */
    int Rare;
};
inline constexpr FResource Resources[] = {
    {"Clay",Mining,1,Loot::BlueClay,1,2,Loot::RoughGem},
    {"Ore",Mining,1,Goods+Briar::Mine,2,3,Loot::RoughGem},
    {"Wood",Woodcutting,1,Goods+Briar::Lumber,2,3,Loot::Amber},
    {"Herbs",Herbalism,1,Loot::Herbs,1,2,Loot::Moonseed},
    {"Berries",Farming,1,Loot::Berries,1,2,Loot::Moonseed},
    {"Wax",Farming,1,Loot::Wax,1,2,Loot::Amber},
    {"Honey",Farming,1,Loot::Honey,1,2,Loot::Amber},
    {"Shoal",Fishing,1,Loot::Shoal,1,2,Loot::Pearl},
    {"OreCopper",Mining,5,Loot::OreCopper,1,3,Loot::RoughGem},
    {"OreTin",Mining,8,Loot::OreTin,1,3,Loot::RoughGem},
    {"OreSalt",Mining,12,Loot::OreSalt,2,3,Loot::RoughGem},
    {"OreIron",Mining,18,Loot::OreIron,1,3,Loot::RoughGem},
    {"OreSilver",Mining,30,Loot::OreSilver,1,2,Loot::RoughGem},
    {"OreCobalt",Mining,42,Loot::OreCobalt,1,3,Loot::RoughGem},
    {"OreGold",Mining,50,Loot::OreGold,1,2,Loot::RoughGem},
    {"OreObsidian",Mining,60,Loot::OreObsidian,1,2,Loot::RoughGem},
    {"OreCrystal",Mining,68,Loot::OreCrystal,1,2,Loot::RoughGem},
    {"OreStarmetal",Mining,82,Loot::OreStarmetal,1,2,Loot::RoughGem},
    {"LogOak",Woodcutting,5,Loot::LogOak,1,3,Loot::Amber},
    {"LogFir",Woodcutting,15,Loot::LogFir,1,3,Loot::Amber},
    {"LogPalm",Woodcutting,25,Loot::LogPalm,1,3,Loot::Amber},
    {"LogCedar",Woodcutting,30,Loot::LogCedar,1,3,Loot::Amber},
    {"LogIronwood",Woodcutting,60,Loot::LogIronwood,1,2,Loot::Amber},
    {"HerbSunpetal",Herbalism,10,Loot::HerbSunpetal,1,3,Loot::Moonseed},
    {"HerbFrostcap",Herbalism,25,Loot::HerbFrostcap,1,2,Loot::Moonseed},
    {"HerbGlowmoss",Herbalism,42,Loot::HerbGlowmoss,1,2,Loot::Moonseed},
    {"HerbEmberbloom",Herbalism,60,Loot::HerbEmberbloom,1,2,Loot::Moonseed},
    {"HerbDreamroot",Herbalism,80,Loot::HerbDreamroot,1,2,Loot::Moonseed},
    {"FibreFlax",Farming,4,Loot::FibreFlax,2,3,Loot::Moonseed},
    {"FibreCotton",Farming,22,Loot::FibreCotton,1,3,Loot::Moonseed},
    {"FibreSilkpod",Farming,48,Loot::FibreSilkpod,1,2,Loot::Pearl}
};
constexpr int ResourceCount = int(std::size(Resources));
inline int FindResource(const char* Key)
{
    for (int I = 0; I < ResourceCount; ++I) if (!std::strcmp(Resources[I].Key,Key)) return I;
    return -1;
}
constexpr int ToolFor(int Trade)
{
    constexpr int Kinds[FirstCraft] = {Loot::Pick,Loot::Axe,Loot::Sickle,Loot::Rod,Loot::Knife,Loot::Sickle};
    return Trade < FirstCraft ? Kinds[Trade] : -1;
}
/** Bare hands do for anything, slowly. Grade is -1 without a tool. */
constexpr float GatherSeconds(int Trade, int Over, int Grade)
{
    const float Base = Trade == Mining || Trade == Woodcutting ? 4.2f : 3.f;
    return Base*100/(100+std::clamp(Over,0,50)+(Grade < 0 ? 0 : Loot::GradeHaste[Grade]));
}
constexpr int GatherXp(int Asks) { return 9+2*Asks; }
/** Harder land teaches more. Fish differ by water rather than by name, so there the land decides. */
constexpr int Asks(const FResource& R, int Place)
{
    return std::max(R.Level,R.Trade == Fishing ? Place-8 : std::min(Place-8,R.Level+25));
}
/** One spot in six glints and gives half as much again. */
constexpr int GlintChance = 160;

struct FHaul { int Count = 0, Rare = -1, Xp = 0; };
/** Place is the level of the land around. Clean is a well-timed swing, or a well-played fish. */
inline FHaul Gather(const FResource& R, int Level, int Grade, int Luck, int Place, bool Glint, bool Clean, Loot::FRandom& Random)
{
    FHaul Haul;
    Haul.Count = Random.Range(R.Low,R.High)+Clean;
    const int Over = std::max(0,Level-R.Level);
    if (Random.Chance(8*std::min(Over,50)+10*(Grade < 0 ? 0 : Loot::GradeMore[Grade])+6*std::max(Luck,0))) ++Haul.Count;
    if (Glint) Haul.Count += (Haul.Count+1)/2;
    const int Find = std::min(320,Loot::Lucky(22+Level+std::clamp(Place-R.Level,0,40)/2+(Glint ? 60 : 0),Luck));
    if (Random.Chance(Find)) Haul.Rare = R.Rare;
    const int Worth = std::min(Asks(R,Place),Level);
    Haul.Xp = Learned(GatherXp(Worth),Level,Worth)*(Glint ? 3 : 2)/2;
    return Haul;
}
/** Extra from a beast with hide or horn worth taking: the sinew chance grows with the hunter. */
struct FSkinning { int More = 0; bool Sinew = false; int Xp = 0; };
inline FSkinning Skin(int BeastLevel, bool Elite, int Level, int Grade, int Luck, Loot::FRandom& Random)
{
    FSkinning Cut;
    Cut.More = Random.Chance(150+6*Level+10*(Grade < 0 ? 0 : Loot::GradeMore[Grade]));
    Cut.Sinew = Random.Chance(std::min(700,Loot::Lucky((Elite ? 350 : 70)+3*Level,Luck)));
    Cut.Xp = Learned(GatherXp(BeastLevel),Level,BeastLevel)*(Elite ? 3 : 1);
    return Cut;
}
constexpr bool Hide(int Material)
{
    return Material == Loot::WolfPelt || Material == Loot::AlphaPelt || Material == Loot::WhitePelt || Material == Loot::BoarTusk ||
        Material == Loot::CrabShell;
}

/** What a workplace gathers and what it makes, or -1. */
constexpr int GathersAt(int Job)
{
    switch (Job)
    {
    case Briar::Farm: return Farming;
    case Briar::Apothecary: return Herbalism;
    case Briar::Mine: return Mining;
    case Briar::Lumber: return Woodcutting;
    case Briar::Hunter: return Hunting;
    case Briar::Fishery: return Fishing;
    default: return -1;
    }
}
constexpr int MakesAt(int Job)
{
    switch (Job)
    {
    case Briar::Bakery: case Briar::Tavern: return Cooking;
    case Briar::Apothecary: return Alchemy;
    case Briar::Smithy: case Briar::Forge: return Smithing;
    case Briar::Lumber: case Briar::Builder: return Carpentry;
    case Briar::Jeweler: return Jewelling;
    case Briar::Tailor: return Tailoring;
    case Briar::Enchanter: return Enchanting;
    default: return -1;
    }
}

struct FMealBuff { int Stat, Points, Second, More, Seconds; };
inline constexpr FMealBuff MealBuffs[Loot::MealCount] = {
    {Training::Vitality,2,-1,0,480}, {Training::Luck,2,-1,0,480}, {Training::Vitality,4,-1,0,600},
    {Training::Strength,4,-1,0,600}, {Training::Agility,6,-1,0,600}, {Training::Strength,6,Training::Vitality,3,720},
    {Training::Intelligence,8,Training::Vitality,3,720}, {Training::Strength,8,Training::Vitality,6,720}, {-1,6,-1,0,900}
};
constexpr int MealPoints(int Meal, int Stat)
{
    if (Meal < 0) return 0;
    const auto& B = MealBuffs[Meal];
    return B.Stat < 0 ? B.Points : B.Stat == Stat ? B.Points : B.Second == Stat ? B.More : 0;
}

struct FBrew { int Amount, Seconds; };
/** Might: damage percent. Stoneskin: percent of harm turned aside. Swiftness: speed percent. Fortune: Luck. */
constexpr FBrew BrewOf(int Potion)
{
    return Potion == Loot::Might ? FBrew{20,90} : Potion == Loot::Stoneskin ? FBrew{25,90} :
        Potion == Loot::Swiftness ? FBrew{20,60} : Potion == Loot::Fortune ? FBrew{10,300} : FBrew{0,0};
}
constexpr int FirstBrew = Loot::Might;
inline constexpr int ArrowDamage[] = {3,7,12};
constexpr int ArrowShots = 40;
inline constexpr int TackSpeed[] = {0,10,20};

/** Guild members keep their number; the eight named recruits follow. */
constexpr int Hands = Briar::Members+Recruit::Count;
constexpr int HandOf(int Id) { return Id < Briar::Members ? Id : Briar::Members+Id-Recruit::First; }
constexpr int IdOf(int Hand) { return Hand < Briar::Members ? Hand : Recruit::First+Hand-Briar::Members; }

struct FHand
{
    bool operator==(const FHand&) const = default;
    std::array<FSkill,TradeCount> Skill{};
    /** What they are making, for which order, and the cycles left. */
    int Recipe = -1, Pattern = 0, Order = 0, Left = 0;
};
struct FOrder
{
    bool operator==(const FOrder&) const = default;
    int Id = 0, Recipe = 0, Pattern = 0, Count = 1, Made = 0, Priority = 1;
    bool Repeat = false;
};
enum EHold { Working, Ready, NoWorker, LowLevel, LowBuilding, Short };
constexpr int MaxOrders = 24;

struct FState
{
    bool operator==(const FState&) const = default;
    std::array<FSkill,TradeCount> Hero{};
    std::array<FHand,Hands> Hand{};
    /** Workplaces of the named recruits, whose houses are their own business. */
    std::array<int,Recruit::Count> Job{};
    std::array<int,Loot::MaterialCount> Store{};
    /** Finished work waiting for the heir. */
    std::vector<Loot::FItem> Shelf;
    std::vector<FOrder> Orders;
    int NextOrder = 1;
    int Meal = -1, Arrows = -1, Shots = 0, Tack = 0;
    float MealLeft = 0;
    std::array<float,Loot::PotionCount-FirstBrew> Brew{};
    std::uint32_t Seed = 4711;

    int JobOf(const Briar::FState& G, int Who) const
    {
        return Who < Briar::Members ? (Who < G.Size ? G.People[Who].Job : Briar::Empty) : Job[Who-Briar::Members];
    }
    /** Named recruits only work where a workplace stands. */
    bool Assign(const Briar::FState& G, int Who, int Kind)
    {
        if (Who < 0 || Who >= Recruit::Count || (Kind && (Kind < Briar::Farm || Kind >= Briar::Market || !G.Level(Kind)))) return false;
        Job[Who] = Kind;
        Hand[Briar::Members+Who].Recipe = -1;
        return true;
    }

    int Stored(const Briar::FState& G, int Id) const { return IsGood(Id) ? G.Stock[Id-Goods] : Store[Id]; }
    void Put(Briar::FState& G, int Id, int Count) { (IsGood(Id) ? G.Stock[Id-Goods] : Store[Id]) += Count; }
    bool Affords(const Briar::FState& G, const FRecipe& R) const
    {
        for (const auto& Need : R.Needs) if (Need.Count && Stored(G,Need.Id) < Need.Count) return false;
        return true;
    }
    void ShelveItem(const Loot::FItem& Item)
    {
        if (Item.Kind == Loot::Material)
        {
            Store[Item.Type] += Item.Count;
            return;
        }
        for (auto& Other : Shelf)
            if (Other.Stacks(Item))
            {
                Other.Count += Item.Count;
                return;
            }
        Shelf.push_back(Item);
    }

    int Order(int Recipe, int Pattern, int Count, bool Repeat, int Priority)
    {
        if (Recipe < 0 || Recipe >= RecipeCount || Count < 1 || Count > 99 || int(Orders.size()) >= MaxOrders) return 0;
        if (Pattern < 0 || Pattern >= int(Patterns(Recipes[Recipe]).size())) return 0;
        Orders.push_back({NextOrder,Recipe,Pattern,Count,0,std::clamp(Priority,0,2),Repeat});
        return NextOrder++;
    }
    FOrder* Find(int Id)
    {
        for (auto& O : Orders) if (O.Id == Id) return &O;
        return nullptr;
    }
    /** Materials already on a bench go back to the stores. */
    bool Cancel(Briar::FState& G, int Id)
    {
        const auto At = std::find_if(Orders.begin(),Orders.end(),[Id](const FOrder& O) { return O.Id == Id; });
        if (At == Orders.end()) return false;
        for (auto& H : Hand)
            if (H.Recipe >= 0 && H.Order == Id)
            {
                for (const auto& Need : Recipes[H.Recipe].Needs) if (Need.Count) Put(G,Need.Id,Need.Count);
                H.Recipe = -1;
            }
        Orders.erase(At);
        return true;
    }
    int Underway(int Id) const
    {
        int N = 0;
        for (const auto& H : Hand) N += H.Recipe >= 0 && H.Order == Id;
        return N;
    }
    /** Why an order waits. Away says who is off with the heir or on a mission. */
    template<typename F>
    EHold Status(const Briar::FState& G, const FOrder& O, F Away) const
    {
        if (Underway(O.Id)) return Working;
        const auto& R = Recipes[O.Recipe];
        EHold Best = NoWorker;
        for (int I = 0; I < Hands; ++I)
        {
            const int Place = JobOf(G,I);
            if (MakesAt(Place) != R.Trade || Away(IdOf(I))) continue;
            const EHold Hold = Hand[I].Skill[R.Trade].Level < R.Level ? LowLevel : Handles(G.Level(Place)) < R.Tier() ? LowBuilding :
                Affords(G,R) ? Ready : Short;
            if (Hold == Ready) return Ready;
            Best = std::max(Best,Hold);
        }
        return Best;
    }

    /** Forgets everything a place in the roll knew, for when somebody dies or leaves. */
    void Forget(int Id) { Hand[HandOf(Id)] = {}; }

    /** One thirty-second cycle of the village at work. Returns the levels its people gained. */
    template<typename F>
    int Cycle(Briar::FState& G, F Away)
    {
        Loot::FRandom Random(Seed);
        int Raised = 0;
        for (int I = 0; I < Hands; ++I)
        {
            const int Place = JobOf(G,I);
            if (!Place || Away(IdOf(I))) continue;
            const int Cap = Handles(G.Level(Place));
            if (!Cap) continue;
            if (const int Trade = MakesAt(Place); Trade >= 0) Raised += MakeAt(G,Hand[I],Trade,Cap,Random);
            if (const int Trade = GathersAt(Place); Trade >= 0) Raised += GatherAt(G,Hand[I],Trade,Cap,Random);
        }
        Seed = Random.Next();
        return Raised;
    }

    int MakeAt(Briar::FState& G, FHand& H, int Trade, int Cap, Loot::FRandom& Random)
    {
        auto& Skill = H.Skill[Trade];
        if (H.Recipe >= 0 && (Recipes[H.Recipe].Trade != Trade || !Find(H.Order))) H.Recipe = -1;
        if (H.Recipe < 0)
        {
            const FOrder* Pick = nullptr;
            for (const auto& O : Orders)
            {
                const auto& R = Recipes[O.Recipe];
                if (R.Trade != Trade || R.Level > Skill.Level || R.Tier() > Cap || O.Made+Underway(O.Id) >= O.Count || !Affords(G,R)) continue;
                if (!Pick || O.Priority > Pick->Priority) Pick = &O;
            }
            if (!Pick) return Skill.Gain(Learned(6,Skill.Level,1));
            const auto& R = Recipes[Pick->Recipe];
            for (const auto& Need : R.Needs) if (Need.Count) Put(G,Need.Id,-Need.Count);
            H.Recipe = Pick->Recipe;
            H.Pattern = Pick->Pattern;
            H.Order = Pick->Id;
            H.Left = std::max(1,(R.Work+1)/2-(Skill.Level >= R.Level+30));
        }
        if (--H.Left > 0) return 0;
        const auto& R = Recipes[H.Recipe];
        const auto List = Patterns(R);
        ShelveItem(Make(R,List[std::min<std::size_t>(H.Pattern,List.size()-1)],Plain,Skill.Level,0,Random));
        H.Recipe = -1;
        if (auto* O = Find(H.Order); O && ++O->Made >= O->Count)
        {
            if (O->Repeat) O->Made = 0;
            else Orders.erase(Orders.begin()+(O-Orders.data()));
        }
        return Skill.Gain(Learned(R.Xp(),Skill.Level,R.Level));
    }

    /** What the open orders are short of comes first, then whatever grows best. */
    int GatherAt(Briar::FState& G, FHand& H, int Trade, int Cap, Loot::FRandom& Random)
    {
        auto& Skill = H.Skill[Trade];
        int Fit[ResourceCount], N = 0, Wanted = -1, Most = 0;
        for (int I = 0; I < ResourceCount; ++I)
        {
            const auto& R = Resources[I];
            if (R.Trade != Trade || IsGood(R.Id) || R.Level > Skill.Level || TierOf(R.Level) > Cap) continue;
            Fit[N++] = I;
            int Asked = 0;
            for (const auto& O : Orders)
                for (const auto& Need : Recipes[O.Recipe].Needs)
                    if (Need.Count && Need.Id == R.Id) Asked += Need.Count*std::max(1,O.Count-O.Made);
            if (Asked-Store[R.Id] > Most)
            {
                Most = Asked-Store[R.Id];
                Wanted = I;
            }
        }
        if (Trade == Hunting)
        {
            if (Random.Chance(250)) Store[Loot::WolfPelt] += 1+(Skill.Level >= 40);
            if (Random.Chance(20+2*Skill.Level)) ++Store[Loot::GreatSinew];
            return Skill.Gain(Learned(GatherXp(std::min(Skill.Level,20*Cap)),Skill.Level,20*Cap));
        }
        if (!N) return Skill.Gain(GatherXp(1));
        const auto& R = Resources[Wanted >= 0 ? Wanted : Fit[Random.Range(0,N-1)]];
        Store[R.Id] += 1+Skill.Level/40;
        if (Random.Chance(8+Skill.Level/2)) ++Store[R.Rare];
        return Skill.Gain(Learned(GatherXp(R.Level),Skill.Level,R.Level));
    }

    void Drink(int Potion) { Brew[Potion-FirstBrew] = float(BrewOf(Potion).Seconds); }
    int Brewed(int Potion) const { return Brew[Potion-FirstBrew] > 0 ? BrewOf(Potion).Amount : 0; }
    void Eat(int Kind)
    {
        Meal = Kind;
        MealLeft = float(MealBuffs[Kind].Seconds);
    }
    void Pass(float Delta)
    {
        for (float& Left : Brew) Left = std::max(0.f,Left-Delta);
        MealLeft = std::max(0.f,MealLeft-Delta);
        if (!MealLeft) Meal = -1;
        if (!Shots) Arrows = -1;
    }
    /** One arrow gone, if there is a bow to shoot it. */
    void Loose(bool Bow) { if (Bow && Shots > 0 && --Shots == 0) Arrows = -1; }
    int Horse() const { return TackSpeed[std::clamp(Tack,0,2)]; }
    /** Puts right anything a damaged or older save got wrong. */
    void Fit()
    {
        auto Trim = [](FSkill& S) {
            S.Level = std::clamp(S.Level,1,MaxLevel);
            S.Xp = std::clamp(S.Xp,0,std::max(0,XpToNext(S.Level)-1));
        };
        for (auto& S : Hero) Trim(S);
        for (auto& H : Hand)
        {
            for (auto& S : H.Skill) Trim(S);
            if (H.Recipe >= RecipeCount) H.Recipe = -1;
        }
        for (int& Count : Store) Count = std::max(0,Count);
        std::erase_if(Shelf,[](const Loot::FItem& Item) { return !Item.Valid(); });
        std::erase_if(Orders,[](const FOrder& O) {
            return O.Recipe < 0 || O.Recipe >= RecipeCount || O.Count < 1 || O.Pattern < 0 || O.Pattern >= int(Patterns(Recipes[O.Recipe]).size());
        });
        if (Meal < 0 || Meal >= Loot::MealCount) Meal = -1;
        if (Arrows < 0 || Arrows > 2) Arrows = -1, Shots = 0;
        Tack = std::clamp(Tack,0,2);
    }
};
}
