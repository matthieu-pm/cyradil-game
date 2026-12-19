#pragma once

#include "Training.h"
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

namespace Loot
{
/** Equipment slots, in the order of Training::Head, Cape, Torso, Hands, Feet and Weapon. */
enum ESlot { Head, Cloak, Torso, Hands, Feet, Weapon, SlotCount };
enum ERarity { Common, Uncommon, Rare, Epic, RarityCount };
enum EKind { Gear, Material, Potion };
enum EMaterial { GoblinTooth, IronBand, WolfPelt, AlphaPelt, MaterialCount };
enum EPotion { Minor, Greater, PotionCount };
enum class ESource { Goblin, EliteGoblin, Wolf, AlphaWolf };

inline constexpr const char* SlotNames[SlotCount] = {"Head","Cloak","Torso","Hands","Feet","Weapon"};
inline constexpr const char* RarityNames[RarityCount] = {"Common","Uncommon","Rare","Epic"};
inline constexpr const char* MaterialNames[MaterialCount] = {"Goblin tooth","Iron band","Wolf pelt","Alpha pelt"};
inline constexpr const char* PotionNames[PotionCount] = {"Minor health potion","Greater health potion"};

/** Wearable bases per slot, matching the Training catalogs. */
inline constexpr std::array<int,SlotCount> Bases{Training::HeadCount,Training::CapeCount,Training::TorsoCount,
    Training::HandsCount,Training::FeetCount,Training::WeaponCount};
constexpr bool Optional(int Slot) { return Slot == Head || Slot == Cloak; }
/** The catalog entry for wearing nothing in Head and Cloak, -1 elsewhere. */
constexpr int Nothing(int Slot) { return Slot == Head ? Training::NoHead : Slot == Cloak ? Training::NoCape : -1; }
constexpr int LegendaryCount = Training::LegendaryCount;
static_assert(int(Training::Common) == Common && int(Training::Epic) == Epic);

/** The lowest rarity a base comes in. Starters are Common and the legendary swords Epic. */
constexpr int Tier(int Slot, int Base)
{
    if (Slot < 0 || Slot >= SlotCount || Base < 0 || Base >= Bases[Slot]) return Common;
    switch (Slot)
    {
    case Head: return Training::Head[Base].Tier;
    case Cloak: return Training::Cape[Base].Tier;
    case Torso: return Training::Torso[Base].Tier;
    case Hands: return Training::Hands[Base].Tier;
    case Feet: return Training::Feet[Base].Tier;
    default: return Training::Weapon[Base].Tier;
    }
}

/** Whether a regular gear drop of Rarity can be this base. Legendary swords drop separately. */
constexpr bool Droppable(int Slot, int Base, int Rarity)
{
    return Base != Nothing(Slot) && !(Slot == Weapon && Training::IsLegendary(Base)) && Tier(Slot,Base) <= Rarity;
}

constexpr int PoolSize(int Rarity)
{
    int Size = 0;
    for (int Slot = 0; Slot < SlotCount; ++Slot)
        for (int Base = 0; Base < Bases[Slot]; ++Base) Size += Droppable(Slot,Base,Rarity);
    return Size;
}

/** Weights are in tenths of a kilogram. Starters and legendary swords are weighed by hand. */
inline constexpr std::array<std::array<int,3>,Weapon> StarterWeight{{{5,8,3},{20,25,15},{60,30,180},{10,3,30},{20,10,40}}};
inline constexpr std::array<int,Training::FirstLegendary+Training::LegendaryCount> FirstWeaponWeight{
    30,50,25,10,20, 60,40,80,60,40,50,50};
/** Typical weight of the rest of the catalog, by armor slot and by weapon form. */
inline constexpr std::array<int,Weapon> ArmorWeight{8,20,70,12,22};
inline constexpr std::array<int,5> FormWeight{30,50,25,10,20};

/** Lighter for quick gear, heavier for slow gear. */
constexpr int GearWeight(int Slot, int Base)
{
    if (Base == Nothing(Slot)) return 0;
    if (Slot == Weapon)
    {
        if (Base < int(FirstWeaponWeight.size())) return FirstWeaponWeight[Base];
        return std::max(1,FormWeight[Training::Weapon[Base].Kind]*(100-4*Training::Weapon[Base].Speed)/100);
    }
    if (Base < 3) return StarterWeight[Slot][Base];
    const int Speed = Slot == Head ? Training::Head[Base].Speed : Slot == Cloak ? Training::Cape[Base].Speed :
        Slot == Torso ? Training::Torso[Base].Speed : Slot == Hands ? Training::Hands[Base].Speed : Training::Feet[Base].Speed;
    return std::max(1,ArmorWeight[Slot]*(100-4*Speed)/100);
}

inline constexpr std::array<int,MaterialCount> MaterialWeight{1,15,20,30};
inline constexpr std::array<int,PotionCount> PotionWeight{3,5};
/** Health restored, in percent of max HP. */
inline constexpr std::array<int,PotionCount> PotionHeal{30,60};

constexpr float PotionCooldown = 5;
constexpr float BagSeconds = 120;
constexpr float BagReach = 170;
constexpr int BaseCapacity = 500;
constexpr int CapacityPerStrength = 10;
constexpr float BurdenSpeed = .6f;

/** Stat points per affix line, inclusive, by rarity. Each rarity rolls as many lines as its index. */
inline constexpr std::array<std::array<int,2>,RarityCount> AffixPoints{{{0,0},{1,3},{2,4},{3,6}}};

struct FItem
{
    int Kind = Gear;
    /** Slot for gear, EMaterial or EPotion otherwise. */
    int Type = 0;
    int Base = 0;
    int Rarity = Common;
    /** Bonus points per Training::EStat while worn. */
    std::array<int,Training::StatCount> Bonus{};
    int Count = 1;

    /** Raises Rarity to the base's tier. */
    static constexpr FItem Make(int Slot, int Base, int Rarity = Common)
    {
        FItem Item;
        Item.Type = Slot;
        Item.Base = Base;
        Item.Rarity = std::max(Rarity,Tier(Slot,Base));
        return Item;
    }

    static constexpr FItem Stack(int Kind, int Type, int Count)
    {
        FItem Item;
        Item.Kind = Kind;
        Item.Type = Type;
        Item.Count = Count;
        return Item;
    }

    constexpr bool Stacks(const FItem& Other) const
    {
        return Kind != Gear && Kind == Other.Kind && Type == Other.Type;
    }

    constexpr int Weight() const
    {
        const int Each = Kind == Gear ? GearWeight(Type,Base) : Kind == Material ? MaterialWeight[Type] : PotionWeight[Type];
        return Each*Count;
    }

    constexpr bool Valid() const
    {
        if (Count < 1) return false;
        if (Kind == Material) return Type >= 0 && Type < MaterialCount;
        if (Kind == Potion) return Type >= 0 && Type < PotionCount;
        if (Kind != Gear || Type < 0 || Type >= SlotCount || Base < 0 || Base >= Bases[Type] || Base == Nothing(Type)) return false;
        if (Count != 1 || Rarity < Tier(Type,Base) || Rarity >= RarityCount) return false;
        int Lines = 0;
        for (int Points : Bonus)
        {
            if (Points < 0 || Points > AffixPoints[Epic][1]) return false;
            Lines += Points > 0;
        }
        return Lines <= Rarity;
    }
};

constexpr int Capacity(int Strength) { return BaseCapacity+CapacityPerStrength*std::max(Strength,0); }

constexpr bool Usable(int Job, int Weapon) { return Training::CanWield(Job,Weapon); }

constexpr int Heal(int Potion, int MaxHealth) { return (MaxHealth*PotionHeal[Potion]+50)/100; }

/** The smallest owned potion that heals all missing HP, else the largest owned. -1 at full HP or with none. */
constexpr int ChoosePotion(int Health, int MaxHealth, std::array<int,PotionCount> Owned)
{
    if (Health >= MaxHealth) return -1;
    int Largest = -1;
    for (int Potion = 0; Potion < PotionCount; ++Potion)
    {
        if (Owned[Potion] <= 0) continue;
        if (Heal(Potion,MaxHealth) >= MaxHealth-Health) return Potion;
        Largest = Potion;
    }
    return Largest;
}

/** Scales a chance or amount by Luck: +5% per point. */
constexpr int Lucky(int Value, int Luck) { return Value*(100+5*std::max(Luck,0))/100; }

/** Small deterministic generator so drop tables are testable. */
struct FRandom
{
    std::uint32_t State;

    explicit FRandom(std::uint32_t Seed) : State(Seed ? Seed : 0x9e3779b9u) {}

    std::uint32_t Next()
    {
        State ^= State << 13;
        State ^= State >> 17;
        State ^= State << 5;
        return State;
    }

    /** Uniform integer in [Low, High]. */
    int Range(int Low, int High) { return Low+int(Next()%std::uint32_t(High-Low+1)); }

    bool Chance(int PerMille) { return Range(0,999) < PerMille; }
};

constexpr bool Elite(ESource Source) { return Source == ESource::EliteGoblin || Source == ESource::AlphaWolf; }

/** Per-mille chances. Luck multiplies each before the 100% cap. */
constexpr int GearChance(ESource Source) { return Elite(Source) ? 500 : 80; }
constexpr int PotionChance(ESource Source) { return Elite(Source) ? 350 : 100; }
constexpr int GreaterShare(ESource Source) { return Elite(Source) ? 600 : 250; }
constexpr int LegendaryChance(ESource Source) { return Elite(Source) ? 30 : 0; }

inline constexpr std::array<int,RarityCount> NormalRarity{600,280,100,20};
inline constexpr std::array<int,RarityCount> EliteRarity{250,400,270,80};

inline int RollRarity(FRandom& Random, bool IsElite, int Luck)
{
    auto Weights = IsElite ? EliteRarity : NormalRarity;
    for (int Tier = Uncommon; Tier < RarityCount; ++Tier) Weights[Tier] = Lucky(Weights[Tier],Luck);
    int Total = 0;
    for (int Weight : Weights) Total += Weight;
    int Pick = Random.Range(0,Total-1);
    for (int Tier = 0; Tier < RarityCount; ++Tier)
        if ((Pick -= Weights[Tier]) < 0) return Tier;
    return Common;
}

/** Gives Item one distinct stat affix per rarity tier. */
inline void RollAffixes(FRandom& Random, FItem& Item)
{
    std::array<int,Training::StatCount> Order{0,1,2,3,4,5};
    for (int I = Training::StatCount-1; I > 0; --I) std::swap(Order[I],Order[Random.Range(0,I)]);
    for (int Line = 0; Line < Item.Rarity; ++Line)
        Item.Bonus[Order[Line]] = Random.Range(AffixPoints[Item.Rarity][0],AffixPoints[Item.Rarity][1]);
}

/** A random non-legendary wearable of tier Rarity or below, from any slot, with Rarity distinct stat affixes. */
inline FItem RollGear(FRandom& Random, int Rarity)
{
    int Pick = Random.Range(0,PoolSize(Rarity)-1);
    int Slot = 0, Base = 0;
    for (;; ++Base)
    {
        if (Base == Bases[Slot])
        {
            ++Slot;
            Base = 0;
        }
        if (Droppable(Slot,Base,Rarity) && Pick-- == 0) break;
    }
    FItem Item = FItem::Make(Slot,Base,Rarity);
    RollAffixes(Random,Item);
    return Item;
}

/** One of the legendary swords, always Epic. */
inline FItem RollLegendary(FRandom& Random)
{
    FItem Item = FItem::Make(Weapon,Training::FirstLegendary+Random.Range(0,LegendaryCount-1),Epic);
    RollAffixes(Random,Item);
    return Item;
}

struct FDrop
{
    int Gold = 0;
    std::vector<FItem> Items;
};

/** Everything a defeated enemy leaves behind: gold and a material always; gear, legendary swords and potions by chance. */
inline FDrop Roll(ESource Source, int Level, int Luck, FRandom& Random)
{
    const bool IsElite = Elite(Source);
    FDrop Drop;
    Drop.Gold = Lucky(IsElite ? Random.Range(8,16)+2*Level : Random.Range(1,4)+Level, Luck);
    switch (Source)
    {
    case ESource::Goblin: Drop.Items.push_back(FItem::Stack(Material,GoblinTooth,Random.Range(1,2))); break;
    case ESource::EliteGoblin: Drop.Items.push_back(FItem::Stack(Material,IronBand,1)); break;
    case ESource::Wolf: Drop.Items.push_back(FItem::Stack(Material,WolfPelt,1)); break;
    case ESource::AlphaWolf: Drop.Items.push_back(FItem::Stack(Material,AlphaPelt,1)); break;
    }
    if (Random.Chance(Lucky(GearChance(Source),Luck)))
        Drop.Items.push_back(RollGear(Random,RollRarity(Random,IsElite,Luck)));
    if (Random.Chance(Lucky(LegendaryChance(Source),Luck))) Drop.Items.push_back(RollLegendary(Random));
    if (Random.Chance(Lucky(PotionChance(Source),Luck)))
        Drop.Items.push_back(FItem::Stack(Potion,Random.Chance(GreaterShare(Source)) ? Greater : Minor,1));
    return Drop;
}
}
