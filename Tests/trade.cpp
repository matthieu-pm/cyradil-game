#include "Trade.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Trade;
    using Loot::FItem;
    const auto Minor = FItem::Stack(Loot::Potion,Loot::Minor,1);
    const auto Greater = FItem::Stack(Loot::Potion,Loot::Greater,1);
    const auto Tooth = FItem::Stack(Loot::Material,Loot::GoblinTooth,1);
    const auto Pelt = FItem::Stack(Loot::Material,Loot::AlphaPelt,1);
    auto Sword = FItem::Make(Loot::Weapon,1,Loot::Rare);
    Sword.Bonus[Training::Strength] = 3;
    Sword.Bonus[Training::Charm] = 2;

    assert(Value(Minor) == 15 && Value(Greater) == 40 && Value(Pelt) == 24);
    assert(Value(Sword) == 75+4*5);
    assert(Value(FItem::Make(Loot::Weapon,Training::FirstLegendary)) == LegendaryValue);

    // The apothecary and importer only sell; the armory takes gear and the trading post takes materials.
    assert(!Buys(Apothecary,Minor) && !Buys(Apothecary,Sword) && !Buys(Importer,Sword) && !Buys(Importer,Pelt));
    assert(Buys(Armory,Sword) && !Buys(Armory,Pelt) && !Buys(Armory,Minor));
    assert(Buys(TradingPost,Tooth) && !Buys(TradingPost,Sword) && !Buys(TradingPost,Minor));
    assert(SellPrice(Apothecary,Minor,0) == 0);

    // Charm lowers what the heir pays and raises what they get, both capped.
    assert(BuyPrice(Apothecary,Minor,0) == 15 && BuyPrice(Apothecary,Greater,0) == 40);
    assert(BuyPrice(Apothecary,Greater,20) == 32);
    assert(BuyPrice(Apothecary,Greater,MaxDiscount) == BuyPrice(Apothecary,Greater,95));
    assert(BuyPrice(Importer,Sword,0) > BuyPrice(Armory,Sword,0));
    assert(SellPrice(TradingPost,Pelt,0) == 24 && SellPrice(TradingPost,Pelt,25) == 30);
    assert(SellPrice(TradingPost,Pelt,MaxPremium) == SellPrice(TradingPost,Pelt,200));
    assert(SellPrice(Armory,Sword,0) == 38);
    assert(SellPrice(TradingPost,Tooth,0) >= 1 && BuyPrice(TradingPost,Tooth,MaxDiscount) >= 1);
    // Selling back never pays more than buying, whatever the charm.
    for (int Charm : {0,10,25,40,60,100})
        for (int Shop = 0; Shop < ShopCount; ++Shop)
            for (const auto& Offer : Stock(Shop,7))
                assert(!Buys(Shop,Offer.Item) || SellPrice(Shop,Offer.Item,Charm) <= BuyPrice(Shop,Offer.Item,Charm));

    // Stock is deterministic per seed, valid, and fits each shop's trade.
    for (std::uint32_t Seed = 1; Seed < 300; ++Seed)
    {
        for (int Shop = 0; Shop < ShopCount; ++Shop)
        {
            const auto Shelf = Stock(Shop,Seed);
            const auto Again = Stock(Shop,Seed);
            assert(!Shelf.empty() && Shelf.size() == Again.size());
            for (std::size_t I = 0; I < Shelf.size(); ++I)
            {
                const auto& Item = Shelf[I].Item;
                assert(Item.Valid() && Shelf[I].Left > 0);
                assert(Item.Kind == Again[I].Item.Kind && Item.Base == Again[I].Item.Base && Item.Bonus == Again[I].Item.Bonus);
                if (Shop == Apothecary) assert(Item.Kind == Loot::Potion);
                if (Shop == Armory) assert(Item.Kind == Loot::Gear && Item.Rarity <= Loot::Rare);
                if (Shop == Importer) assert(Item.Kind == Loot::Gear && Item.Rarity >= Loot::Rare);
                if (Shop == TradingPost) assert(Item.Kind == Loot::Potion || Item.Rarity == Loot::Common);
            }
        }
    }
    int Legendaries = 0;
    for (std::uint32_t Seed = 1; Seed < 400; ++Seed)
        for (const auto& Offer : Stock(Importer,Seed))
            Legendaries += Offer.Item.Type == Loot::Weapon && Training::IsLegendary(Offer.Item.Base);
    assert(Legendaries > 40 && Legendaries < 160);
    std::puts("trade ok");
}
