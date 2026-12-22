#pragma once

#include "Loot.h"

/** Shop rules for Vellmoor: what each shop stocks, what it buys and how Charm moves prices. */
namespace Trade
{
enum EShop { Apothecary, Armory, TradingPost, Importer, ShopCount };
inline constexpr const char* ShopNames[ShopCount] = {"Apothecary","Armorer & weaponsmith","Trading post","Dockside importer"};

inline constexpr std::array<int,Loot::RarityCount> RarityValue{12,32,75,170};
inline constexpr std::array<int,Loot::MaterialCount> MaterialValue{3,14,8,24, 5,4,6,7,3, 9,5,8,38,6,34,9,65,90,
#define GOOD(Id,Name,Art,Weight,Value) Value,
#include "Goods/Materials.inl"
#undef GOOD
};
inline constexpr std::array<int,Loot::PotionCount> PotionValue{15,40,95,24,24,60,75,60,34,150};
constexpr int LegendaryValue = 650;
constexpr int AffixValue = 4;
/** Charm discounts and premiums stop here, in percent. */
constexpr int MaxDiscount = 40;
constexpr int MaxPremium = 50;

/** What one piece of Item is worth before any shop's margin. */
constexpr int Value(const Loot::FItem& Item)
{
    if (Item.Kind == Loot::Material) return MaterialValue[Item.Type];
    if (Item.Kind == Loot::Potion) return PotionValue[Item.Type];
    if (Item.Kind == Loot::Tool) return Loot::GradeValue[Item.Base];
    if (Item.Kind != Loot::Gear) return Item.Good().Value;
    int Points = 0;
    for (int Bonus : Item.Bonus) Points += Bonus;
    const bool Legendary = Item.Type == Loot::Weapon && Training::IsLegendary(Item.Base);
    const int Stone = Item.Set ? Loot::Inlays[Item.Set-1].Value/2 : 0;
    return (Legendary ? LegendaryValue : RarityValue[Item.Rarity])+AffixValue*Points+Stone;
}

/** The shop's markup on what it sells, in percent of Value. */
constexpr int Markup(int Shop)
{
    return Shop == Importer ? 175 : Shop == TradingPost ? 120 : 100;
}

/** Share of Value a shop pays when buying, in percent. Zero means it buys none of that kind. */
constexpr int Offer(int Shop, const Loot::FItem& Item)
{
    if (Shop == Armory && Item.Kind == Loot::Gear) return Training::IsLegendary(Item.Base) && Item.Type == Loot::Weapon ? 50 : 40;
    if (Shop == TradingPost && Item.Kind != Loot::Gear && Item.Kind != Loot::Potion)
        return Item.Kind == Loot::Material || Item.Kind == Loot::Ware || Item.Kind == Loot::Gift ? 100 : 60;
    return 0;
}

constexpr bool Buys(int Shop, const Loot::FItem& Item) { return Offer(Shop,Item) > 0; }

/** Gold the heir pays for one piece. Charm takes off its negotiation percent, up to MaxDiscount. */
constexpr int BuyPrice(int Shop, const Loot::FItem& Item, int Negotiation)
{
    const int Discount = std::clamp(Negotiation,0,MaxDiscount);
    return std::max(1,(Value(Item)*Markup(Shop)*(100-Discount)+5000)/10000);
}

/** Gold the heir receives for one piece, or 0 if the shop won't take it. Charm adds up to MaxPremium. */
constexpr int SellPrice(int Shop, const Loot::FItem& Item, int Negotiation)
{
    const int Share = Offer(Shop,Item);
    if (!Share) return 0;
    const int Premium = std::clamp(Negotiation,0,MaxPremium);
    return std::max(1,(Value(Item)*Share*(100+Premium)+5000)/10000);
}

struct FOffer
{
    Loot::FItem Item;
    /** Pieces left; stacks sell one at a time. */
    int Left = 1;
};

/** What a shop has on its shelves for one visit. The same Seed always gives the same stock. */
inline std::vector<FOffer> Stock(int Shop, std::uint32_t Seed)
{
    Loot::FRandom Random(Seed*2654435761u+std::uint32_t(Shop)*97u+1u);
    std::vector<FOffer> Shelf;
    auto Gear = [&](int Count, int Low, int High) {
        for (int I = 0; I < Count; ++I) Shelf.push_back({Loot::RollGear(Random,Random.Range(Low,High)),1});
    };
    switch (Shop)
    {
    case Apothecary:
        Shelf.push_back({Loot::FItem::Stack(Loot::Potion,Loot::Minor,1),12});
        Shelf.push_back({Loot::FItem::Stack(Loot::Potion,Loot::Greater,1),5});
        break;
    case Armory:
        Gear(6,Loot::Common,Loot::Rare);
        break;
    case TradingPost:
        Shelf.push_back({Loot::FItem::Stack(Loot::Potion,Loot::Minor,1),4});
        Gear(3,Loot::Common,Loot::Common);
        break;
    case Importer:
        Gear(4,Loot::Rare,Loot::Epic);
        if (Random.Chance(250)) Shelf.push_back({Loot::RollLegendary(Random),1});
        break;
    default:
        break;
    }
    return Shelf;
}
}
