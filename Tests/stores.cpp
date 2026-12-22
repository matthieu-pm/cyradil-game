// xcrun clang++ -std=c++20 -Wall -I Source/Cyradil Tests/stores.cpp -o /tmp/stores && /tmp/stores
#include "Stores.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Stores;
    for (int Store = 0; Store < StoreCount; ++Store)
    {
        assert(Bench(Store) >= 0 && Bench(Store) < Trades::StationCount);
        for (int Level : {4,12,30,55,80,100})
            for (unsigned Seed = 0; Seed < 60; ++Seed)
            {
                const auto Shelf = Stock(Store,Level,Seed);
                assert(int(Shelf.size()) >= 4 && int(Shelf.size()) <= 24);
                for (const auto& O : Shelf)
                {
                    assert(O.Item.Valid() && O.Left > 0);
                    if (!Buys(Store,O.Item) && O.Item.Kind != Loot::Potion && O.Item.Kind != Loot::Ware) std::printf("%s sells but never buys kind %d type %d\n",Names[Store],O.Item.Kind,O.Item.Type);
                    // Going round in circles never earns, even for the most charming friend of the realm.
                    assert(BuyPrice(O.Item,100,75) >= SellPrice(O.Item,100));
                }
                const auto Again = Stock(Store,Level,Seed);
                assert(Again.size() == Shelf.size() && Again.front().Item == Shelf.front().Item);
            }
    }
    // Whatever a hero carries, some shop takes it.
    auto Taken = [](const Loot::FItem& Item) {
        for (int Store = 0; Store < StoreCount; ++Store) if (Buys(Store,Item)) return true;
        return false;
    };
    for (int I = 0; I < Loot::MaterialCount; ++I) assert(Taken(Loot::FItem::Stack(Loot::Material,I,1)));
    for (int I = 0; I < Loot::WareCount; ++I) assert(Taken(Loot::FItem::Stack(Loot::Ware,I,1)));
    std::printf("Shops passed\n");
}
