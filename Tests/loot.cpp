#include "Loot.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Loot;
    static_assert(Bases[Weapon] == std::size(Training::Weapon));
    static_assert(Bases[Head]+1 == std::size(Training::Head) && Bases[Cloak]+1 == std::size(Training::Cape));
    static_assert(Bases[Torso] == std::size(Training::Torso) && Bases[Feet] == std::size(Training::Feet));
    for (int Slot = 0; Slot < SlotCount; ++Slot)
        for (int Base = 0; Base < Bases[Slot]; ++Base) assert(GearWeight[Slot][Base] > 0);

    assert(Capacity(0) == 500 && Capacity(30) == 800);
    assert(FItem::Make(Torso,2).Weight() == 180);
    assert(FItem::Stack(Material,WolfPelt,3).Weight() == 60);
    assert(FItem::Stack(Potion,Minor,2).Stacks(FItem::Stack(Potion,Minor,1)));
    assert(!FItem::Stack(Potion,Minor,2).Stacks(FItem::Stack(Potion,Greater,1)));
    assert(!FItem::Make(Weapon,1).Stacks(FItem::Make(Weapon,1)));

    auto Bad = FItem::Make(Weapon,1,Uncommon);
    Bad.Bonus[0] = Bad.Bonus[1] = 1;
    assert(!Bad.Valid() && !FItem::Make(Head,3).Valid() && FItem::Make(Head,2).Valid());

    assert(Usable(0,Training::Staff) && Usable(0,Training::Scepter) && !Usable(0,Training::Bow));
    assert(Usable(3,Training::Bow) && !Usable(1,Training::Bow));
    assert(Usable(Training::Warrior,Training::FirstLegendary+2) && !Usable(Training::Archer,Training::FirstLegendary));
    assert(PoolSize() == 20 && FItem::Make(Weapon,Training::WeaponCount-1).Valid() && !FItem::Make(Weapon,Training::WeaponCount).Valid());

    assert(Heal(Minor,100) == 30 && Heal(Greater,150) == 90);
    assert(ChoosePotion(100,100,{3,3}) == -1);
    assert(ChoosePotion(50,100,{0,0}) == -1);
    assert(ChoosePotion(80,100,{1,1}) == Minor);
    assert(ChoosePotion(50,100,{1,1}) == Greater);
    assert(ChoosePotion(10,100,{1,1}) == Greater);
    assert(ChoosePotion(10,100,{1,0}) == Minor);
    assert(ChoosePotion(80,100,{0,1}) == Greater);
    assert(Lucky(80,0) == 80 && Lucky(80,20) == 160);

    FRandom Random(1234);
    int Counts[RarityCount] = {};
    int Slots[SlotCount] = {};
    for (int I = 0; I < 20000; ++I)
    {
        const int Rarity = RollRarity(Random,false,0);
        ++Counts[Rarity];
        const FItem Item = RollGear(Random,Rarity);
        assert(Item.Valid() && Item.Rarity == Rarity);
        int Lines = 0;
        for (int Points : Item.Bonus)
            if (Points)
            {
                ++Lines;
                assert(Points >= AffixPoints[Rarity][0] && Points <= AffixPoints[Rarity][1]);
            }
        assert(Lines == Rarity);
        ++Slots[Item.Type];
        assert(!Training::IsLegendary(Item.Base) || Item.Type != Weapon);
        const FItem Sword = RollLegendary(Random);
        assert(Sword.Valid() && Sword.Rarity == Epic && Training::IsLegendary(Sword.Base));
    }
    assert(Counts[Common] > 11400 && Counts[Common] < 12600);
    assert(Counts[Epic] > 250 && Counts[Epic] < 550);
    assert(Slots[Weapon] > 4500 && Slots[Weapon] < 5500 && Slots[Head] > 2700 && Slots[Head] < 3300);

    int Blessed = 0, Plain = 0;
    for (int I = 0; I < 20000; ++I)
    {
        Plain += RollRarity(Random,true,0) >= Rare;
        Blessed += RollRarity(Random,true,40) >= Rare;
    }
    assert(Blessed > Plain*1.1);

    for (auto Source : {ESource::Goblin,ESource::EliteGoblin,ESource::Wolf,ESource::AlphaWolf})
    {
        int Gear = 0, Potions = 0, LuckyGear = 0, Swords = 0;
        for (int I = 0; I < 10000; ++I)
        {
            const FDrop Drop = Roll(Source,3,0,Random);
            assert(Drop.Gold > 0 && !Drop.Items.empty() && Drop.Items[0].Kind == Material);
            for (const auto& Item : Drop.Items)
            {
                assert(Item.Valid());
                const bool Legendary = Item.Kind == Loot::Gear && Item.Type == Weapon && Training::IsLegendary(Item.Base);
                Gear += Item.Kind == Loot::Gear && !Legendary;
                Swords += Legendary;
                Potions += Item.Kind == Potion;
            }
            for (const auto& Item : Roll(Source,3,20,Random).Items)
                LuckyGear += Item.Kind == Loot::Gear && !(Item.Type == Weapon && Training::IsLegendary(Item.Base));
        }
        const int Expected = GearChance(Source)*10;
        assert(Gear > Expected*.85 && Gear < Expected*1.15);
        assert(LuckyGear > Gear*1.7);
        assert(Elite(Source) ? Swords > 200 && Swords < 400 : Swords == 0);
        assert(Potions > PotionChance(Source)*8.5 && Potions < PotionChance(Source)*11.5);
    }
    FRandom Same(7), Again(7);
    const auto First = Roll(ESource::AlphaWolf,5,10,Same);
    const auto Second = Roll(ESource::AlphaWolf,5,10,Again);
    assert(First.Gold == Second.Gold && First.Items.size() == Second.Items.size());
    std::puts("Loot rules pass");
}
