#include "Trades.h"
#include <cassert>
#include <cstdio>
#include <map>
#include <set>
#include <string>

using namespace Trades;

namespace
{
int Cost(const FRecipe& R)
{
    int Gold = 0;
    for (const auto& Need : R.Needs) if (Need.Count) Gold += Need.Count*ValueOf(Need.Id);
    return Gold;
}

/** What a piece is worth in a fight: base numbers plus its affixes. */
double Power(const Loot::FItem& Item)
{
    using namespace Training;
    auto Sum = [](const auto& Row) { return Row.Power+.5*Row.Haste+.5*Row.Speed; };
    double Total = Item.Type == Loot::Head ? Sum(Head[Item.Base]) : Item.Type == Loot::Cloak ? Sum(Cape[Item.Base]) :
        Item.Type == Loot::Torso ? Sum(Torso[Item.Base]) : Item.Type == Loot::Hands ? Sum(Training::Hands[Item.Base]) :
        Item.Type == Loot::Feet ? Sum(Feet[Item.Base]) : Sum(Training::Weapon[Item.Base]);
    for (int Points : Item.Bonus) Total += Points;
    return Total;
}

void Catalogue()
{
    assert(RecipeCount >= 120);
    assert(Loot::MaterialCount-Loot::OreCopper >= 55);
    std::set<int> Made, Gathered, Used;
    std::set<std::string> Titles;
    for (const auto& R : Resources)
    {
        Gathered.insert(R.Id);
        Gathered.insert(R.Rare);
        assert(R.Trade < FirstCraft && R.Low >= 1 && R.High >= R.Low && FindResource(R.Key) >= 0);
        assert(ToolFor(R.Trade) >= 0);
    }
    // Every name in the shared contract is known.
    for (const char* Key : {"OreCopper","OreTin","OreIron","OreSilver","OreGold","OreCobalt","OreCrystal","OreSalt","OreObsidian","OreStarmetal",
        "LogOak","LogFir","LogCedar","LogPalm","LogIronwood","HerbFrostcap","HerbSunpetal","HerbGlowmoss","HerbEmberbloom","HerbDreamroot",
        "FibreFlax","FibreCotton","FibreSilkpod","Shoal","Clay","Herbs","Wax","Honey","Berries","Wood","Ore"}) assert(FindResource(Key) >= 0);
    assert(FindResource("OreOfNowhere") < 0);
    Gathered.insert(Loot::GreatSinew);
    for (int I = 0; I <= Loot::KeeperBrand; ++I) Gathered.insert(I);

    // Beasts of the wide world drop these.
    for (int I = Loot::BarbedWool; I <= Loot::EverburningCoal; ++I) Gathered.insert(I);

    int Banded[TradeCount][TierCount+1]{};
    for (const auto& R : Recipes)
    {
        assert(Titles.insert(R.Name).second && Makes(R.Trade) && R.Level >= 1 && R.Level <= MaxLevel && R.Work >= 2 && R.Yield >= 1);
        ++Banded[R.Trade][R.Tier()];
        const auto List = Patterns(R);
        assert(!List.empty());
        if (R.Kind == Loot::Material) Made.insert(R.Type);
        int Kinds = 0;
        for (const auto& Need : R.Needs)
            if (Need.Count)
            {
                ++Kinds;
                Used.insert(Need.Id);
                assert(Need.Count > 0 && (IsGood(Need.Id) ? Need.Id-Goods < Briar::Market : Need.Id < Loot::MaterialCount));
            }
        assert(Kinds >= 1);
    }
    // Each trade has something new to make in every stretch of the world.
    for (int Trade = FirstCraft; Trade < TradeCount; ++Trade)
        for (int Tier = 1; Tier <= TierCount; ++Tier)
            if (!Banded[Trade][Tier]) std::printf("  %s has nothing in band %d\n",Names[Trade],Tier);
    // Nothing is asked for that cannot be had, and no material is a dead end.
    for (int Id : Used) assert(IsGood(Id) || Made.count(Id) || Gathered.count(Id));
    for (int Id = Loot::OreCopper; Id < Loot::MaterialCount; ++Id)
    {
        if (!Used.count(Id) || !(Made.count(Id) || Gathered.count(Id))) std::printf("  dead end: %s\n",NameOf(Id));
        assert(Used.count(Id) && (Made.count(Id) || Gathered.count(Id)));
    }
    // A recipe never needs a material that only a much better maker or gatherer could supply.
    std::map<int,int> Opens;
    for (const auto& R : Resources) if (!Opens.count(R.Id) || Opens[R.Id] > R.Level) Opens[R.Id] = R.Level;
    for (const auto& R : Recipes)
        if (R.Kind == Loot::Material && (!Opens.count(R.Type) || Opens[R.Type] > R.Level)) Opens[R.Type] = R.Level;
    for (const auto& R : Recipes)
        for (const auto& Need : R.Needs)
            if (Need.Count && Opens.count(Need.Id) && Opens[Need.Id] > R.Level+6)
                std::printf("  %s (%d) needs %s (%d)\n",R.Name,R.Level,NameOf(Need.Id),Opens[Need.Id]), assert(false);

    // Every wearable design but the legendary swords can be made somewhere.
    std::set<std::pair<int,int>> Designs;
    for (const auto& R : Recipes)
        if (R.Kind == Loot::Gear && R.Type >= 0)
            for (const auto& P : Patterns(R)) Designs.insert({P.Slot,P.Base});
    int Wearable = 0;
    for (int Slot = 0; Slot < Loot::SlotCount; ++Slot)
        for (int Base = 0; Base < Loot::Bases[Slot]; ++Base)
            Wearable += Base != Loot::Nothing(Slot) && !(Slot == Loot::Weapon && Training::IsLegendary(Base));
    assert(int(Designs.size()) == Wearable);
}

void Prices(bool Print)
{
    for (const auto& R : Recipes)
    {
        const int In = Cost(R);
        if (R.Kind == Loot::Gear) continue;
        auto Item = Loot::FItem::Stack(R.Kind,R.Type,1);
        Item.Base = R.Kind == Loot::Tool ? R.Base : 0;
        const int Out = Trade::Value(Item)*R.Yield;
        const bool Fair = R.Kind == Loot::Material || R.Kind == Loot::Tool ? Out >= In*.8 && Out <= std::max(In*1.8,In+8.) : Out >= In*1.1 && Out <= In*2.2+12;
        if (Print && !Fair) std::printf("  %-24s in %4d out %4d\n",R.Name,In,Out);
        assert(Print || Fair);
    }
}

void Skills()
{
    FSkill S;
    assert(S.Gain(XpToNext(1)-1) == 0 && S.Level == 1 && S.Gain(1) == 1 && S.Level == 2 && S.Xp == 0);
    S.Gain(1<<20);
    assert(S.Level == MaxLevel && S.Xp == 0 && XpToNext(MaxLevel) == 0);
    assert(TierOf(1) == 1 && TierOf(9) == 1 && TierOf(10) == 2 && TierOf(57) == 4 && TierOf(100) == 6);
    assert(Learned(100,10,10) == 100 && Learned(100,35,10) == 50 && Learned(100,80,10) == 20);
    // Somebody who keeps to the best node they can work needs a few hundred of them, not thousands.
    for (int Trade = 0; Trade < FirstCraft; ++Trade)
    {
        if (Trade == Hunting) continue;
        FSkill Hand;
        int Acts = 0;
        Loot::FRandom Random(9);
        while (Hand.Level < MaxLevel && Acts < 9000)
        {
            const FResource* Best = nullptr;
            for (const auto& R : Resources) if (R.Trade == Trade && R.Level <= Hand.Level && (!Best || R.Level > Best->Level)) Best = &R;
            Hand.Gain(Gather(*Best,Hand.Level,-1,0,Hand.Level,false,false,Random).Xp);
            ++Acts;
        }
        std::printf("  %-12s %5d gathers to level 100\n",Names[Trade],Acts);
    }
}

void Timing()
{
    for (const auto& R : Recipes)
    {
        FTiming Good, Bad;
        Good.Begin(R,R.Level,7);
        Bad.Begin(R,R.Level,7);
        while (!Good.Finished())
        {
            float Nearest = 1;
            for (float T = 0; T < Good.Period; T += .008f)
            {
                Good.Tick(.008f);
                Nearest = std::min(Nearest,Good.Gap());
                if (Good.Gap() < Good.Width*.12f) break;
            }
            assert(Nearest < Good.Width*.25f);
            Good.Strike();
        }
        while (!Bad.Finished())
        {
            for (float T = 0; T < 2*Bad.Period && Bad.Gap() < .3f; T += .008f) Bad.Tick(.008f);
            Bad.Strike();
        }
        assert(Good.Score() > .9f && Bad.Score() < .3f && Good.Strike() == 0);
        assert(Good.Strikes >= 2 && Good.Strikes <= 9);
    }
    // Practice widens the sweet spot.
    FTiming New, Old;
    New.Begin(Recipes[0],1,3);
    Old.Begin(Recipes[0],60,3);
    assert(Old.Width > New.Width*1.5f);
}

void Balance()
{
    Loot::FRandom Random(77);
    // Band 3 brings gems and runes instead of new gear.
    std::puts("  band   crafted plain / fine     shop    normal drop   elite drop");
    for (int Tier : {1,2,4,5,6})
    {
        double PlainSum = 0, FineSum = 0;
        int N = 0, Levels = 0;
        for (const auto& R : Recipes)
        {
            if (R.Kind != Loot::Gear || R.Tier() != Tier) continue;
            for (const auto& P : Patterns(R))
                for (int I = 0; I < 40; ++I)
                {
                    const auto A = Make(R,P,Plain,R.Level+4,0,Random), B = Make(R,P,.92,R.Level+4,0,Random);
                    assert(A.Valid() && B.Valid() && A.Rarity >= R.Base && B.Rarity >= R.Base);
                    PlainSum += Power(A);
                    FineSum += Power(B);
                    Levels += R.Level;
                    ++N;
                }
        }
        const int Level = Levels/N;
        double Shop = 0, Normal = 0, Elite = 0;
        constexpr int Rolls = 20000;
        // Shops in low country rarely show better than uncommon work.
        for (int I = 0; I < Rolls; ++I)
        {
            Shop += Power(Loot::RollGear(Random,Random.Range(Loot::Common,std::min<int>(Loot::Rare,Tier/2+1)),Level));
            Normal += Power(Loot::RollGear(Random,Loot::RollRarity(Random,false,0,Level),Level));
            Elite += Power(Loot::RollGear(Random,Loot::RollRarity(Random,true,0,Level),Level));
        }
        Shop /= Rolls; Normal /= Rolls; Elite /= Rolls;
        std::printf("  %d      %5.1f / %5.1f          %5.1f      %5.1f        %5.1f\n",Tier,PlainSum/N,FineSum/N,Shop,Normal,Elite);
        // A well-made piece beats the shelf at its level. Drops stay in the running until the last bands.
        assert(FineSum > PlainSum);
        if (Tier >= 2) assert(FineSum/N > Shop && FineSum/N > Normal);
        if (Tier <= 3) assert(PlainSum/N < Elite*1.25);
    }
    auto Best = Loot::RollLegendary(Random);
    assert(Power(Best) > 0);
}

void Crafting()
{
    Loot::FRandom Random(5);
    int Lifted[2] = {}, Spare[2] = {};
    const FRecipe* Sword = nullptr;
    const FRecipe* Draught = nullptr;
    const FRecipe* Gem = nullptr;
    for (const auto& R : Recipes)
    {
        if (!std::strcmp(R.Name,"Steel sword")) Sword = &R;
        if (!std::strcmp(R.Name,"Greater health potion")) Draught = &R;
        if (!std::strcmp(R.Name,"Set a ruby")) Gem = &R;
    }
    for (int I = 0; I < 4000; ++I)
        for (int Good = 0; Good < 2; ++Good)
        {
            const double Score = Good ? 1 : .1;
            Lifted[Good] += Make(*Sword,Patterns(*Sword)[0],Score,24,0,Random).Rarity > Loot::Uncommon;
            Spare[Good] += Make(*Draught,{Loot::Greater,0},Score,16,0,Random).Count > 1;
        }
    assert(Lifted[1] > 2400 && Lifted[0] < 200 && Spare[1] > 1400 && Spare[0] < 100);
    assert(Make(*Gem,{Loot::Ruby,0},.95,30,0,Random).Type == Loot::FineRuby && Make(*Gem,{Loot::Ruby,0},.5,30,0,Random).Type == Loot::Ruby);

    auto Piece = Loot::FItem::Make(Loot::Torso,3,Loot::Uncommon);
    Piece.Bonus[Training::Strength] = 2;
    assert(Apply(Loot::Ruby,Piece,Random) && Piece.Set == Loot::Ruby+1 && Piece.Valid() && !Apply(Loot::Ruby,Piece,Random));
    assert(GemPoints(Piece.Set,Training::Strength) == 3 && GemPoints(Piece.Set,Training::Luck) == 0 && GemPoints(Loot::FineOpal+1,Training::Luck) == 6);
    assert(Apply(Loot::RuneDeepen,Piece,Random) && Piece.Bonus[Training::Strength] == 3);
    assert(Apply(Loot::RuneWaken,Piece,Random) && Piece.Rarity == Loot::Rare && Piece.Valid());
    assert(Apply(Loot::RuneWaken,Piece,Random) && Piece.Rarity == Loot::Epic && Piece.Valid() && !Apply(Loot::RuneWaken,Piece,Random));
    for (int I = 0; I < 9; ++I) Apply(Loot::RuneDeepen,Piece,Random);
    assert(Piece.Valid());
    auto Potion = Loot::FItem::Stack(Loot::Potion,Loot::Minor,1);
    assert(!Apply(Loot::Ruby,Potion,Random));
}

void Village()
{
    using namespace Briar;
    auto Nobody = [](int) { return false; };
    Briar::FState G;
    Trades::FState T;
    int Gold = 100000;
    auto Raise = [&](int Plot, int Kind, int Level) { G.Site[Plot] = {Kind,Level,0}; };
    Raise(0,House,3);
    Raise(1,Smithy,1);
    Raise(2,Mine,1);
    while (G.Recruit()) {}
    assert(G.Size == 6 && G.Assign(0,Smithy) && G.Assign(1,Mine));

    // The old goods still come in, with or without orders.
    const int Tools = G.Stock[Smithy], Ores = G.Stock[Mine];
    for (int I = 0; I < 30; ++I) G.Tick(Gold);
    T.Cycle(G,Nobody);
    assert(G.Stock[Smithy] == Tools+1 && G.Stock[Mine] > Ores-1);
    assert(T.Hand[0].Skill[Smithing].Xp > 0 && T.Hand[1].Skill[Mining].Xp > 0 && T.Hand[2].Skill[Smithing].Xp == 0);

    const int Bar = 0;
    assert(!std::strcmp(Recipes[Bar].Name,"Vale iron bar"));
    const int Id = T.Order(Bar,0,2,false,1);
    assert(Id && T.Status(G,T.Orders[0],Nobody) == Trades::Short);
    G.Stock[Mine] = 40;
    T.Store[Loot::Charcoal] = 9;
    assert(T.Status(G,T.Orders[0],Nobody) == Trades::Ready);
    assert(T.Status(G,T.Orders[0],[](int Who) { return Who == 0; }) == Trades::NoWorker);
    T.Cycle(G,Nobody);
    assert(T.Status(G,T.Orders[0],Nobody) == Trades::Working && G.Stock[Mine] == 37 && T.Store[Loot::Charcoal] == 8);
    for (int I = 0; I < 3; ++I) T.Cycle(G,Nobody);
    assert(T.Orders.empty() && T.Store[Loot::IronBar] >= 2);

    // Cancelling gives back what lay on the bench.
    const int Again = T.Order(Bar,0,1,false,1);
    T.Cycle(G,Nobody);
    const int Before = G.Stock[Mine];
    assert(T.Cancel(G,Again) && G.Stock[Mine] == Before+3 && !T.Cancel(G,Again));

    // Urgent work first, level and building both gate it, and a repeating order never ends.
    int Steel = -1, Dirk = -1;
    for (int I = 0; I < RecipeCount; ++I)
    {
        if (!std::strcmp(Recipes[I].Name,"Steel bar")) Steel = I;
        if (!std::strcmp(Recipes[I].Name,"Cobalt dirk")) Dirk = I;
    }
    T.Hand[0].Skill[Smithing] = {};
    T.Order(Steel,0,1,false,2);
    assert(T.Status(G,T.Orders[0],Nobody) == Trades::LowLevel);
    T.Hand[0].Skill[Smithing].Level = 45;
    T.Order(Dirk,3,1,true,0);
    assert(T.Status(G,T.Orders[1],Nobody) == Trades::LowBuilding);
    G.Site[1].Level = 2;
    T.Store[Loot::OreIron] = 2;
    T.Store[Loot::CobaltBar] = T.Store[Loot::SilverBar] = T.Store[Loot::FrostEssence] = 2;
    T.Cycle(G,Nobody);
    assert(T.Hand[0].Recipe == Steel);
    for (int I = 0; I < 12; ++I) T.Cycle(G,Nobody);
    assert(T.Orders.size() == 1 && T.Orders[0].Repeat && T.Store[Loot::SteelBar] >= 1);
    assert(T.Shelf.size() == 2 && T.Shelf[0].Kind == Loot::Gear && T.Shelf[0].Valid() && T.Status(G,T.Orders[0],Nobody) == Trades::Short);

    // Gatherers go for what the orders lack.
    G.Site[2].Level = 3;
    T.Hand[1].Skill[Mining].Level = 45;
    T.Orders.clear();
    int Cobalt = -1;
    for (int I = 0; I < RecipeCount; ++I) if (!std::strcmp(Recipes[I].Name,"Cobalt steel")) Cobalt = I;
    T.Hand[0].Skill[Smithing].Level = 1;
    T.Order(Cobalt,0,3,false,1);
    T.Store[Loot::OreCobalt] = 0;
    T.Cycle(G,Nobody);
    T.Cycle(G,Nobody);
    assert(T.Store[Loot::OreCobalt] >= 4);

    // Named recruits work too, but only where there is a workplace.
    assert(!T.Assign(G,Recruit::Orla,Tailor) && T.Assign(G,Recruit::Orla,Smithy));
    T.Cycle(G,Nobody);
    assert(T.Hand[HandOf(Recruit::First+Recruit::Orla)].Skill[Smithing].Xp > 0);
    const auto Held = T.Hand[HandOf(Recruit::First+Recruit::Orla)];
    T.Cycle(G,[](int Who) { return Who >= Recruit::First; });
    assert(Held == T.Hand[HandOf(Recruit::First+Recruit::Orla)]);
    T.Forget(Recruit::First+Recruit::Orla);
    assert(T.Hand[HandOf(Recruit::First+Recruit::Orla)] == FHand{});

    // A member learns slower than a busy heir, but gets there.
    int Cycles = 0;
    T.Orders.clear();
    T.Hand[1].Skill[Mining] = {};
    while (T.Hand[1].Skill[Mining].Level < 50 && Cycles < 5000) T.Cycle(G,Nobody), ++Cycles;
    std::printf("  a miner reaches level 50 in %d cycles\n",Cycles);
    assert(Cycles > 200 && Cycles < 1500);

    T.Eat(Loot::SpicedCurry);
    T.Drink(Loot::Might);
    assert(MealPoints(T.Meal,Training::Strength) == 6 && MealPoints(T.Meal,Training::Vitality) == 3 && MealPoints(T.Meal,Training::Luck) == 0);
    assert(MealPoints(Loot::DreamCake,Training::Charm) == 6 && T.Brewed(Loot::Might) == 20 && T.Brewed(Loot::Stoneskin) == 0);
    T.Pass(91);
    assert(!T.Brewed(Loot::Might) && T.Meal == Loot::SpicedCurry);
    T.Pass(700);
    assert(T.Meal == -1);

    T.Orders.push_back({99,RecipeCount+4});
    T.Shelf.push_back(Loot::FItem::Stack(Loot::Material,Loot::MaterialCount,1));
    T.Hero[0].Level = 400;
    T.Fit();
    assert(T.Orders.empty() && T.Hero[0].Level == MaxLevel);
    for (const auto& Item : T.Shelf) assert(Item.Valid());
}

void Gathering()
{
    Loot::FRandom Random(31);
    const auto& Copper = Resources[FindResource("OreCopper")];
    long Bare = 0, Skilled = 0, Glint = 0;
    int Gems[2] = {};
    for (int I = 0; I < 6000; ++I)
    {
        const auto A = Gather(Copper,5,-1,0,8,false,false,Random), B = Gather(Copper,55,Loot::CobaltGrade,10,60,false,true,Random);
        const auto C = Gather(Copper,5,-1,0,8,true,false,Random);
        assert(A.Count >= 1 && B.Count >= 2 && B.Count <= 6);
        Bare += A.Count;
        Skilled += B.Count;
        Glint += C.Count;
        Gems[0] += A.Rare >= 0;
        Gems[1] += B.Rare >= 0;
    }
    assert(Skilled > Bare*3/2 && Glint > Bare*5/4 && Gems[1] > Gems[0]*2 && Gems[1] < 2400);
    assert(GatherSeconds(Mining,0,-1) > GatherSeconds(Mining,0,Loot::IronGrade) && GatherSeconds(Mining,50,Loot::StarGrade) > 1);
    assert(Skin(5,true,30,1,0,Random).Xp > Skin(5,false,30,1,0,Random).Xp && Hide(Loot::WolfPelt) && !Hide(Loot::Wax));
}
}

int main(int Count, char**)
{
    if (Count > 1)
    {
        Prices(true);
        return 0;
    }
    Catalogue();
    Prices(false);
    Skills();
    Timing();
    Balance();
    Crafting();
    Gathering();
    Village();
    std::printf("trades ok: %d recipes, %d materials\n",RecipeCount,Loot::MaterialCount);
}
