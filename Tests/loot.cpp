#include "Loot.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Loot;
    static_assert(Bases[Weapon] == std::size(Training::Weapon));
    static_assert(Bases[Head] == std::size(Training::Head) && Bases[Cloak] == std::size(Training::Cape));
    static_assert(Bases[Torso] == std::size(Training::Torso) && Bases[Feet] == std::size(Training::Feet));
    for (int Slot = 0; Slot < SlotCount; ++Slot)
        for (int Base = 0; Base < Bases[Slot]; ++Base)
            assert(Base == Nothing(Slot) ? GearWeight(Slot,Base) == 0 : GearWeight(Slot,Base) > 0 && GearWeight(Slot,Base) < 250);
    assert(GearWeight(Weapon,Training::FirstLegendary) == 60 && GearWeight(Head,Training::NoHead) == 0);

    assert(Capacity(0) == 500 && Capacity(30) == 800);
    assert(FItem::Make(Torso,2).Weight() == 180);
    assert(FItem::Stack(Material,WolfPelt,3).Weight() == 60);
    assert(FItem::Stack(Potion,Minor,2).Stacks(FItem::Stack(Potion,Minor,1)));
    assert(!FItem::Stack(Potion,Minor,2).Stacks(FItem::Stack(Potion,Greater,1)));
    assert(!FItem::Make(Weapon,1).Stacks(FItem::Make(Weapon,1)));

    auto Bad = FItem::Make(Weapon,1,Uncommon);
    Bad.Bonus[0] = Bad.Bonus[1] = 1;
    assert(!Bad.Valid() && !FItem::Make(Head,Training::NoHead).Valid() && FItem::Make(Head,2).Valid());
    assert(FItem::Make(Head,4).Rarity == Common && FItem::Make(Head,35).Rarity == Epic && FItem::Make(Head,35,Rare).Rarity == Epic);
    assert(FItem::Make(Weapon,Training::FirstLegendary).Rarity == Epic && FItem::Make(Weapon,12+16).Rarity == Rare);
    auto Cheap = FItem::Make(Torso,34);
    Cheap.Rarity = Rare;
    assert(Cheap.Valid() == false && FItem::Make(Torso,34).Valid());

    assert(Usable(0,Training::Staff) && Usable(0,Training::Scepter) && !Usable(0,Training::Bow));
    assert(Usable(3,Training::Bow) && !Usable(1,Training::Bow));
    assert(Usable(Training::Warrior,Training::FirstLegendary+2) && !Usable(Training::Archer,Training::FirstLegendary));
    assert(PoolSize(Common) == 100 && PoolSize(Epic) == 340 && FItem::Make(Weapon,Training::WeaponCount-1).Valid() && !FItem::Make(Weapon,Training::WeaponCount).Valid());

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
        assert(Item.Valid() && Item.Rarity == Rarity && Tier(Item.Type,Item.Base) <= Rarity);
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
    assert(Slots[Weapon] > 8600 && Slots[Weapon] < 9800 && Slots[Head] > 1900 && Slots[Head] < 2450);

    int Blessed = 0, Plain = 0;
    for (int I = 0; I < 20000; ++I)
    {
        Plain += RollRarity(Random,true,0) >= Rare;
        Blessed += RollRarity(Random,true,40) >= Rare;
    }
    assert(Blessed > Plain*1.1);

    for (int Id = 0; Id < int(ESource::SourceCount); ++Id)
    {
        const auto Source = ESource(Id);
        if (Source == ESource::Keeper || WorldBoss(Source)) continue;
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
    int Swords = 0;
    for (int I = 0; I < 1000; ++I)
    {
        const auto Drop = Roll(ESource::Keeper,9,0,Random);
        assert(Drop.Items[0].Type == KeeperBrand && Drop.Items.size() > 1);
        for (const auto& Item : Drop.Items) Swords += Item.Kind == Loot::Gear && Item.Type == Weapon && Training::IsLegendary(Item.Base);
    }
    assert(Swords > 200 && Swords < 300);
    // Past the vale rarer gear turns up and its affixes grow, so level 100 is still worth looting.
    static_assert(Affix(3,1) == 3 && Affix(6,12) == 6 && Affix(6,TopLevel) == 30 && Affix(6,56) > 15);
    double Before = 0;
    for (int Level : {1,12,30,50,75,100})
    {
        int Epics = 0, Best = 0;
        double Points = 0;
        for (int I = 0; I < 20000; ++I)
        {
            const int Rarity = RollRarity(Random,I%4 == 0,0,Level);
            const auto Item = RollGear(Random,Rarity,Level);
            assert(Item.Valid());
            Epics += Rarity == Epic;
            for (int Bonus : Item.Bonus)
            {
                Points += Bonus/20000.;
                Best = std::max(Best,Bonus);
            }
        }
        std::printf("level %3d: %4.1f%% epic, %4.1f points on a piece, best line %d\n",Level,Epics/200.,Points,Best);
        assert(Points > Before*.97 && Best == Affix(6,Level));
        assert(Level < 100 || (Points > 25 && Points < 45 && Epics > 2500 && Epics < 4500));
        Before = Points;
    }
    int Pieces = 0, Marks = 0;
    for (int I = 0; I < 1000; ++I)
    {
        const auto Drop = Roll(ESource::Noon,100,0,Random);
        for (const auto& Item : Drop.Items)
        {
            assert(Item.Valid());
            Pieces += Item.Kind == Loot::Gear;
            Marks += Item.Kind == Material && Item.Type == NoonCrystal;
        }
    }
    assert(Pieces > 4300 && Pieces < 4700 && Marks == 1000);
    for (int Id = 0; Id < MaterialCount; ++Id) assert(MaterialNames[Id] && *MaterialNames[Id] && MaterialWeight[Id] > 0);
    FRandom Same(7), Again(7);
    const auto First = Roll(ESource::AlphaWolf,5,10,Same);
    const auto Second = Roll(ESource::AlphaWolf,5,10,Again);
    assert(First.Gold == Second.Gold && First.Items.size() == Second.Items.size());
    std::puts("Loot rules pass");
}
