#include "Habitats.h"
#include "Rites.h"
#include <cassert>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <set>
#include <string>

namespace
{
using namespace Beast;

struct FHero
{
    float Dps = 0;
    int Health = 0;
};

/** A warrior of this level who kept the best of up to sixty drops from the last ten levels and only ever swings. */
FHero Played(int Level, int Seed)
{
    Training::FStats Points;
    // Three points in five go to Strength, the rest to Vitality, then whatever is left once both are full.
    const int Spare = Training::StatPoints(Level);
    Points.Value[Training::Strength] = std::min(100,Spare*3/5);
    Points.Value[Training::Vitality] = std::min(100,Spare-Points.Value[Training::Strength]);
    std::array<Loot::FItem,Loot::SlotCount> Worn;
    for (int Slot=0; Slot<Loot::SlotCount; ++Slot) Worn[Slot]=Loot::FItem::Make(Slot,Slot==Loot::Weapon ? int(Training::Longsword) : 2);
    const auto Measure=[&](const auto& Set) {
        auto Stats=Points;
        for (const auto& Item : Set)
            for (int Stat=0; Stat<Training::StatCount; ++Stat) Stats.Value[Stat]+=Item.Bonus[Stat];
        const Training::FLoadout Gear(Training::Warrior,Set[0].Base,Set[1].Base,Set[2].Base,Set[3].Base,Set[4].Base,Set[5].Base,Stats);
        return FHero{Gear.Skill.Damage/Gear.Skill.Recovery,Stats.MaxHealth()};
    };
    Loot::FRandom Random(Seed*977+Level);
    const int Drops=std::min(60,3*Level-3);
    for (int I=0; I<Drops; ++I)
    {
        const int From=std::max(1,Level-10+I*10/Drops);
        const auto Found=Loot::RollGear(Random,Loot::RollRarity(Random,I%3==0,0,From),From);
        if (Found.Type==Loot::Weapon && !Training::CanWield(Training::Warrior,Found.Base)) continue;
        auto Tried=Worn;
        Tried[Found.Type]=Found;
        const auto Now=Measure(Worn), Then=Measure(Tried);
        if (Then.Dps*Then.Health>Now.Dps*Now.Health) Worn=Tried;
    }
    return Measure(Worn);
}

FHero HeroAt(int Level)
{
    constexpr int Lives=9;
    FHero Mean;
    for (int Seed=1; Seed<=Lives; ++Seed)
    {
        const auto One=Played(Level,Seed);
        Mean.Dps+=One.Dps/Lives;
        Mean.Health+=One.Health;
    }
    Mean.Health/=Lives;
    return Mean;
}

/** Seconds between two blows of a creature nobody interrupts. */
constexpr float Beat=RestSeconds;
/** Share of a fight spent striking rather than walking and dodging. */
constexpr float Busy=.7f;

void Basics()
{
    int Families[FamilyCount]{};
    std::set<std::string> Names, Labels;
    for (int Id=0; Id<SpeciesCount; ++Id)
    {
        const auto& S = Species[Id];
        assert(S.Name && S.Label && Names.insert(S.Name).second && Labels.insert(S.Label).second);
        ++Families[S.Family];
        assert(S.Contact>.1f && S.Contact<SwingSeconds && S.Reach>S.Radius && S.Half>=S.Radius*.9f);
        assert(Loot::Elite(S.Source) == (S.Rank != Common));
        assert(S.Shot==NoShot ? S.Reach<600 : S.Reach>=600 && S.Sight>S.Reach);
        const auto Base = Stats(Id,S.First);
        assert(Base.Health==S.Health && Base.Damage==S.Damage && Base.Xp==S.Xp);
        for (int Level=1; Level<100; ++Level)
        {
            const auto Now = Stats(Id,Level), Next = Stats(Id,Level+1);
            assert(Now.Level==Level && Now.Health>0 && Now.Damage>0);
            assert(Next.Health>=Now.Health && Next.Damage>=Now.Damage && Next.Xp>=Now.Xp);
        }
        FCombat Foe(Id,S.First);
        assert(!Foe.Tick(5,true) && !Foe.Engaged && !Foe.Swing);
        assert(!Foe.Strike(1) && Foe.Engaged);
        assert(!Foe.Tick(1,false) && !Foe.Swing);
        assert(!Foe.Tick(.05f,true) && Foe.Swing>0);
        assert(!Foe.Tick(S.Contact-.05f,true));
        assert(Foe.Tick(.1f,true)==S.Damage);
        assert(!Foe.Tick(.2f,true));
        assert(!Foe.Tick(3,true) && !Foe.Tick(.01f,true) && Foe.Swing>0);
        assert(!Foe.Tick(S.Contact+.05f,false));
        assert(Foe.Strike(5000000)==S.Xp && !Foe.Health && !Foe.Engaged);
        assert(!Foe.Strike(5000000) && !Foe.Tick(30,true) && Foe.Dead==30);
    }
    for (int N : Families) assert(N);
    static_assert(Stats(Wolf,1).Health==50 && Stats(Wolf,5).Damage==13 && Stats(AlphaWolf,7).Xp==240);
    assert(RespawnSeconds(OvenKeeper)>RespawnSeconds(Knuckle) && RespawnSeconds(Knuckle)>RespawnSeconds(Wolf));
}

void Balance()
{
    // One blow of a common creature takes about a fifteenth of the hero, at every level, and one elite is a fight.
    std::puts("level  hero dps  health | common dies  kills in | elite dies  kills in | kills per level");
    for (int Level : {1,5,9,12,18,25,32,40,50,60,70,80,90,100})
    {
        const auto Hero=HeroAt(Level);
        const float Dps=Hero.Dps*Busy;
        const auto Usual=Stats(Level<9 ? Wolf : HollowBoar,Level), Tough=Stats(Level<9 ? AlphaWolf : Soloist,Level);
        const float Kill=Usual.Health/Dps, Die=Hero.Health/float(Usual.Damage)*Beat;
        const float Long=Tough.Health/Dps, Doom=Hero.Health/float(Tough.Damage)*Beat;
        const float Kills=Training::XpToNext(Level)/float(Usual.Xp);
        std::printf("%5d %9.0f %7d | %10.1fs %8.1fs | %9.1fs %8.1fs | %.0f\n",Level,Hero.Dps,Hero.Health,Kill,Die,Long,Doom,Kills);
        assert(Kill>.8f && Kill<9 && Die>14 && Die<40);
        // A lone hero beats a common creature with plenty to spare, and an elite only by dodging, drinking or casting.
        assert(Die>3*Kill);
        assert(Level<9 || (Long>2*Kill && Doom<Die*.75f));
        assert(Long<18 && Doom>7 && Long<Doom*1.6f);
        assert(Level==100 || Kills<150);
    }
    for (int Id=Burrdog; Id<SpeciesCount; ++Id)
    {
        const auto& S=Species[Id];
        const auto Common=Stats(HollowBoar,S.First);
        const auto Mine=Stats(Id,S.First);
        if (S.Rank==Beast::Common) assert(Mine.Health<Common.Health*1.3f && Mine.Damage<=Common.Damage*1.3f);
        if (S.Rank==Elite) assert(Mine.Health>Common.Health*2 && Mine.Damage>Common.Damage*1.5f && Mine.Xp>Common.Xp*3);
    }
    for (int Id : {RimeAuditor,KiteMother,CloudRay,Archivore,WalkingKiln})
    {
        const auto& S=Species[Id];
        const auto Hero=HeroAt(S.First);
        // Fifteen members deal three fifths of a hero's damage each and stand up to four fifths of the punishment.
        const float Raid=Hero.Dps*Busy*(1+15*.6f), Pool=Hero.Health*(1+15*.8f);
        const float Fight=S.Health/Raid;
        float Blows=S.Damage/Beat, Storm=Blows;
        // Announced blows are dodged most of the time. Those who fail to are caught three at a time.
        for (const auto& R : Rites)
            if (R.Who==Id && R.Deed!=Call) Storm+=.4f*3*S.Damage*R.Percent/100.f/(R.Every+R.Warn);
        std::printf("%-12s raid of 16 wins in %.0fs, falls in %.0fs without healing, a lone hero in %.0fs\n",
            S.Name,Fight,Pool/Storm,Hero.Health/Blows);
        assert(Fight>120 && Fight<420);
        // Without healers it is close to lost. With them, and dodging, it is won.
        assert(Pool/Storm>Fight*.2f && Pool/Storm<Fight*1.1f);
        assert(Hero.Health/Blows<20 && S.Health/(Hero.Dps*Busy)>600);
        int Deeds=0;
        for (const auto& R : Rites)
            if (R.Who==Id) assert(S.Damage*R.Percent/100<Hero.Health*2/3 && ++Deeds);
        assert(Deeds>=2 && Deeds<=MostRites && RiteCount(Id)==Deeds);
    }
}

void Targets()
{
    const FFoe Alone[]{{900,0,false}};
    assert(Choose(Alone,1)==0 && Choose(nullptr,0)==-1);
    FFoe Pair[]{{300,0,true},{260,0,false}};
    assert(Choose(Pair,2)==0);
    Pair[1].Distance=100;
    assert(Choose(Pair,2)==1);
    // Damage pulls it off whoever stands closer.
    FFoe Fight[]{{150,20,true},{420,900,false}};
    assert(Choose(Fight,2)==1);
    Fight[1].Distance=1500;
    assert(Choose(Fight,2)==0);
    // Equal blows, but the tank's keep it off the one beside it.
    FFoe Shield[]{{200,100,true},{260,100,false}};
    assert(Choose(Shield,2)==0);
    Shield[1].Threat*=TankPull;
    assert(Choose(Shield,2)==1);
}

void Bolts()
{
    const float From[]{0,0,100}, To[]{600,0,100}, Aside[]{600,120,100}, Behind[]{-200,0,100}, Above[]{300,0,400};
    const auto Hits=[&](const float (&Body)[3]) {
        auto Bolt=FBolt::Loose(From,To,1200,700,9);
        for (; Bolt.Life>0;)
        {
            Bolt.Step(.05f);
            if (Bolt.Meets(Body,45,100,.05f)) return true;
        }
        return false;
    };
    assert(Hits(To) && !Hits(Aside) && !Hits(Behind) && !Hits(Above));
    auto Bolt=FBolt::Loose(From,To,1200,700,9);
    float Flown=0;
    while (Bolt.Life>0) { Bolt.Step(.01f); Flown+=12; }
    assert(Flown>700 && Flown<1000);
    // Walking pace is enough to be gone before it arrives from its full range.
    for (int Id=0; Id<SpeciesCount; ++Id)
        if (const auto& S=Species[Id]; S.Shot!=NoShot)
            assert(S.Reach/Shots[S.Shot].Speed*270>45+20);
}

void Rituals()
{
    for (const auto& R : Rites)
    {
        const auto& S=Species[R.Who];
        assert(S.Rank!=Common && R.Warn>=1 && R.Every>R.Warn*3);
        assert(R.Deed==Call ? R.Count>0 && Species[R.Helper].Rank==Common : R.Percent>=150 && R.Range>S.Radius);
        // Whoever stands beside it can walk or run out of the ring in time.
        if (R.Deed==Slam) assert((R.Range-S.Radius-38)/R.Warn<330);
        if (R.Deed==Fall) assert(R.Range/R.Warn<270);
        if (R.Deed==Charge) assert((R.Breadth+40)/R.Warn<270);
        assert(FirstRite(R.Who)>=0 && RiteCount(R.Who)<=MostRites);
    }
    assert(FirstRite(Wolf)==-1 && !FRitual(Wolf).Tick(100,0,true,false) && !FRitual(Wolf).Announced());
    for (int I=0; I<int(std::size(Rites)); ++I)
        for (int J=FirstRite(Rites[I].Who); J<=I; ++J) assert(Rites[J].Who==Rites[I].Who);
    FRitual Mind(RimeAuditor);
    int Seen[MostRites]{};
    float Warned=0;
    for (float T=0; T<120; T+=.1f)
    {
        if (Mind.Announced()) Warned+=.1f;
        if (const auto* Done=Mind.Tick(.1f,300,true,false))
        {
            ++Seen[Done-&Rites[FirstRite(RimeAuditor)]];
            assert(Warned>=Done->Warn-.15f && !Mind.Announced());
            Warned=0;
        }
    }
    assert(Seen[0]>=5 && Seen[1]>=9 && Seen[2]>=3 && Seen[1]<20);
    FRitual Far(WalkingKiln);
    assert(!Far.Tick(60,5000,true,false) && !Far.Announced());
    const auto& Ring=Rites[FirstRite(RimeAuditor)];
    assert(Struck(Ring,600,0) && !Struck(Ring,600,300));
    const auto& Lane=Rites[FirstRite(KiteMother)];
    assert(Struck(Lane,1400,100) && Struck(Lane,1400,-100) && !Struck(Lane,700,300) && !Struck(Lane,-400,0) && !Struck(Lane,1900,0));
}

void Places()
{
    static_assert(std::string_view(Species[Soldier(0,0)].Name)=="Vale0" && std::string_view(Species[Soldier(10,2)].Name)=="Keld2");
    for (int Realm=0; Realm<RealmCount; ++Realm)
    {
        assert(Species[Soldier(Realm,0)].Shot==NoShot && Species[Soldier(Realm,1)].Shot!=NoShot && Species[Soldier(Realm,2)].Rank==Elite);
        for (int Rank=0; Rank<3; ++Rank) assert(Species[Soldier(Realm,Rank)].Family==Soldiers);
    }
    std::set<int> Used;
    std::ifstream Sites("Content/World/sites.txt");
    int Index, Kind, Realm, Biome, Low, High, Count=0;
    std::string Name;
    while (Sites>>Index>>Kind>>Realm>>Biome>>Low>>High && std::getline(Sites,Name))
    {
        ++Count;
        const auto* Home=HomeOf(Index);
        const bool Hostile=Kind==Terra::Mine || Kind==Terra::Dungeon || Kind==Terra::Den || Kind==Terra::Boss || Kind==Terra::Wild;
        if (Hostile) assert(Home);
        if (!Home) continue;
        assert(!Terra::Settled(Kind) && Home->Dens>=4 && Home->Dens<=9);
        for (int I=0; I<3; ++I)
        {
            const int Id=Home->Kinds[I];
            if (Id==Nobody) { assert(I==2); continue; }
            assert(Species[Id].Rank==Common);
            Used.insert(Id);
        }
        assert(Species[Home->Elite].Rank==(Kind==Terra::Boss ? Boss : Elite));
        Used.insert(Home->Elite);
        for (int Den=0; Den<Home->Dens; ++Den) assert(Dweller(*Home,Den)!=Nobody);
    }
    assert(Count==139);
    for (int I=1; I<int(std::size(Homes)); ++I) assert(Homes[I].Place>Homes[I-1].Place);
    for (const auto& Row : Roamers)
        for (int Id : Row)
        {
            assert(Species[Id].Rank==Common);
            Used.insert(Id);
        }
    for (int Id=Burrdog; Id<FirstSoldier; ++Id)
        if (!Used.count(Id)) std::printf("%s lives nowhere\n",Species[Id].Name), assert(false);
    // Everything has its model.
    for (int Id=Burrdog; Id<SpeciesCount; ++Id)
    {
        const std::string Path=std::string("Content/Voxels/")+Species[Id].Folder+"/"+Species[Id].Name;
        assert(std::ifstream(Path+".poses").good() || std::ifstream(Path+"/motion.bin").good());
    }
    for (int I=1; I<ShotCount; ++I) assert(std::ifstream(std::string("Content/Voxels/Props/Shot")+Shots[I].Name+".vxm").good());
}
}

int main()
{
    Basics();
    Balance();
    Targets();
    Bolts();
    Rituals();
    Places();
    std::printf("%d creatures: levels, balance, targets, bolts, rites and homes passed\n",int(SpeciesCount));
}
