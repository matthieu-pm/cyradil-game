#pragma once

#include "Trades.h"

/** What the shops of the wide world's towns keep, by trade and by how wild the land around is. */
namespace Stores
{
/** In the order of the towns' shop signs. */
enum EStore { Armourer, Apothecary, TradingPost, Tailor, Importer, Smithy, Joiner, Jeweller, StoreCount };
inline constexpr const char* Names[StoreCount] = {"Armourer","Apothecary","Trading post","Tailor","Importer","Smithy","Joiner","Jeweller"};
inline constexpr const char* Wanted[StoreCount] = {
    "Buys weapons and armour you aren't wearing","Buys herbs, essences and brews","Buys spoils, wares, gifts and raw goods","Buys cloth, hides and clothing",
    "Buys gifts, gems and fine arms","Buys ore, bars, tools and metal arms","Buys logs, planks, bows and staves","Buys gems, precious bars and scepters"
};
/** The bench that stands in the shop. */
constexpr int Bench(int Store)
{
    constexpr int Trades[StoreCount] = {Trades::Smithing,Trades::Alchemy,Trades::Cooking,Trades::Tailoring,Trades::Enchanting,Trades::Smithing,Trades::Carpentry,Trades::Jewelling};
    return Trades[Store]-Trades::FirstCraft;
}

/** The trades whose goods and makings a shop deals in. */
constexpr bool Deals(int Store, int Trade)
{
    switch (Store)
    {
    case Armourer: case Smithy: return Trade == Trades::Smithing || Trade == Trades::Mining;
    case Apothecary: return Trade == Trades::Alchemy || Trade == Trades::Herbalism;
    case TradingPost: return Trade == Trades::Cooking || Trade <= Trades::Farming;
    case Tailor: return Trade == Trades::Tailoring || Trade == Trades::Farming;
    case Importer: return Trade == Trades::Enchanting || Trade == Trades::Jewelling;
    case Joiner: return Trade == Trades::Carpentry || Trade == Trades::Woodcutting;
    default: return Trade == Trades::Jewelling;
    }
}
/** The trade a material comes from, or Hunting for whatever beasts leave. */
inline int Source(int Material)
{
    for (const auto& R : Trades::Resources) if (R.Id == Material) return R.Trade;
    for (const auto& R : Trades::Recipes) if (R.Kind == Loot::Material && R.Type == Material) return R.Trade;
    return Material == Loot::RoughGem || Material == Loot::Amber || Material == Loot::Pearl || Material == Loot::Moonseed ? int(Trades::Jewelling) : int(Trades::Hunting);
}
inline bool Buys(int Store, const Loot::FItem& Item)
{
    using namespace Loot;
    switch (Item.Kind)
    {
    case Gear:
    {
        const int Maker = Trades::Maker(Item.Type,Item.Base);
        return Store == Armourer || (Store == Importer && Item.Rarity >= Rare) || (Maker >= 0 && Store != TradingPost && Store != Importer && Deals(Store,Maker));
    }
    case Material: return Store == TradingPost || Deals(Store,Source(Item.Type));
    case Potion: return Store == Apothecary;
    case Tool: return Store == Smithy || Store == TradingPost;
    case Inlay: return Store == Jeweller || Store == Importer;
    case Meal: return Store == TradingPost;
    default:
        if (Store == TradingPost || (Item.Kind == Gift && Store == Importer)) return true;
        for (const auto& R : Trades::Recipes) if (R.Kind == Item.Kind && R.Type == Item.Type) return Deals(Store,R.Trade);
        return false;
    }
}

/** Percent of an item's value asked and offered before Charm. */
constexpr int Ask(const Loot::FItem& Item) { return Item.Kind == Loot::Material ? 220 : Item.Kind == Loot::Gear ? 140 : 180; }
constexpr int Bid(const Loot::FItem& Item) { return Item.Kind == Loot::Gear ? 40 : Item.Kind == Loot::Ware || Item.Kind == Loot::Gift ? 85 : 60; }
constexpr int SellPrice(const Loot::FItem& Item, int Charm)
{
    return std::max(1,(Trade::Value(Item)*Bid(Item)*(100+std::clamp(Charm,0,Trade::MaxPremium))+5000)/10000);
}
/** Realm is what the place's rulers do to the price, in percent. */
constexpr int BuyPrice(const Loot::FItem& Item, int Charm, int Realm)
{
    const long long Worth = static_cast<long long>(Trade::Value(Item))*Ask(Item)*(100-std::clamp(Charm,0,Trade::MaxDiscount))*Realm;
    // Never less than any shop would pay for it, however charming the buyer.
    return std::max(SellPrice(Item,Charm)+1,int((Worth+500000)/1000000));
}

/** One visit's shelves. The same seed always gives the same stock. */
inline std::vector<Trade::FOffer> Stock(int Store, int Level, std::uint32_t Seed)
{
    using namespace Loot;
    FRandom Random(Seed*2654435761u+std::uint32_t(Store)*131u+7u);
    std::vector<Trade::FOffer> Shelf;
    auto Put = [&](FItem Item, int Left) {
        for (const auto& O : Shelf) if (O.Item == Item) return;
        Shelf.push_back({Item,Left});
    };
    auto Worn = [&](int Count, int Low, int High, auto&& Fits) {
        for (int Try = 0; Try < 400 && Count > 0; ++Try)
            if (const auto Item = RollGear(Random,Random.Range(Low,High),Level); Fits(Item)) Shelf.push_back({Item,1}), --Count;
    };
    const int Top = Level < 15 ? Uncommon : Level < 45 ? Rare : Epic;
    // Makings the land's own craftsmen use, up to their level.
    std::vector<int> Makings;
    for (const auto& R : Trades::Resources)
        if (!Trades::IsGood(R.Id) && R.Level <= Level+4 && R.Level >= Level-45 && Deals(Store,R.Trade)) Makings.push_back(R.Id);
    for (const auto& R : Trades::Recipes)
        if (R.Kind == Material && R.Level <= Level+2 && R.Level >= Level-45 && Deals(Store,R.Trade)) Makings.push_back(R.Type);
    const int Kinds = Store == Armourer ? 2 : Store == Importer ? 3 : 6;
    for (int K = 0; K < Kinds && !Makings.empty(); ++K)
    {
        const int Pick = Random.Range(0,int(Makings.size())-1);
        Put(FItem::Stack(Material,Makings[Pick],1),Random.Range(5,14));
        Makings.erase(Makings.begin()+Pick);
    }
    const int Grade = Level < 25 ? IronGrade : Level < 48 ? SteelGrade : Level < 80 ? CobaltGrade : StarGrade;
    auto Made = [&](int Trade) { return [Trade](const FItem& I) { return Trades::Maker(I.Type,I.Base) == Trade; }; };
    // Finished work of the trade: brews, meals, gems and wares.
    auto Finished = [&](int Trade, int Count, int Left) {
        std::vector<const Trades::FRecipe*> Fit;
        for (const auto& R : Trades::Recipes)
            if (R.Trade == Trade && R.Kind != Material && R.Kind != Gear && R.Kind != Tool && R.Level <= Level+6) Fit.push_back(&R);
        for (int K = 0; K < Count && !Fit.empty(); ++K)
        {
            // The newest work sells best.
            const int From = std::max(0,int(Fit.size())-Count*2), Pick = Random.Range(From,int(Fit.size())-1);
            Put(FItem::Stack(Fit[Pick]->Kind,Fit[Pick]->Type,1),Left);
            Fit.erase(Fit.begin()+Pick);
        }
    };
    switch (Store)
    {
    case Armourer: Worn(7,Common,Top,[](const FItem&) { return true; }); break;
    case Apothecary:
        Put(FItem::Stack(Potion,Minor,1),12);
        if (Level > 8) Put(FItem::Stack(Potion,Greater,1),8);
        if (Level > 40) Put(FItem::Stack(Potion,Superior,1),5);
        Finished(Trades::Alchemy,4,3);
        break;
    case TradingPost:
        Put(FItem::Stack(Potion,Minor,1),5);
        for (int Tool = 0; Tool < ToolCount; ++Tool)
            if (auto Item = FItem::Stack(Loot::Tool,Tool,1); Tool != Knife || Random.Chance(600)) Item.Base = Random.Chance(700) ? Grade : std::max(0,Grade-1), Put(Item,1);
        Finished(Trades::Cooking,3,4);
        break;
    case Tailor: Worn(5,Common,Top,Made(Trades::Tailoring)); Finished(Trades::Tailoring,2,1); break;
    case Importer:
        Worn(4,Rare,Epic,[](const FItem&) { return true; });
        if (Random.Chance(200)) Shelf.push_back({RollLegendary(Random,Level),1});
        for (int K = 0; K < 2; ++K) Put(FItem::Stack(Gift,Random.Range(0,std::min(GiftCount-1,1+Level/16)),1),1);
        Finished(Trades::Enchanting,2,1);
        break;
    case Smithy:
        Worn(4,Common,Top,Made(Trades::Smithing));
        for (int Tool = 0; Tool < ToolCount; ++Tool)
        {
            auto Item = FItem::Stack(Loot::Tool,Tool,1);
            Item.Base = Grade;
            Put(Item,1);
        }
        break;
    case Joiner: Worn(4,Common,Top,Made(Trades::Carpentry)); Finished(Trades::Carpentry,3,2); break;
    default:
        Put(FItem::Stack(Material,RoughGem,1),Random.Range(2,6));
        Put(FItem::Stack(Material,Amber,1),Random.Range(2,5));
        Worn(2,Common,Top,Made(Trades::Jewelling)); Finished(Trades::Jewelling,5,1); break;
    }
    return Shelf;
}
}
