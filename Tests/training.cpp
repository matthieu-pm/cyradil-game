#include "Training.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <set>
#include <string>

template<class T, int N>
void CheckCatalog(const T (&Items)[N], int First, const char* Slot)
{
    // Every slot gains 32 items after its starters: 8 per tier, in tier order.
    assert(N-First == 32);
    std::set<std::string> Names;
    for (int I = 0; I < N; ++I)
    {
        const auto& Item = Items[I];
        assert(Item.Name && std::strlen(Item.Name) > 0 && std::strlen(Item.Name) <= 24);
        assert(Names.insert(Item.Name).second);
        if (I >= First) assert(Item.Tier == (I-First)/8);
    }
    std::printf("%s: %d items\n", Slot, N);
}

int main()
{
    constexpr int Allowed[5][2] = {{0,2},{1,3},{2,0},{3,4},{4,3}};
    constexpr float Ranges[] = {740,210,550,170,900};
    constexpr int Weapons = Training::WeaponCount;
    CheckCatalog(Training::Head,4,"Head");
    CheckCatalog(Training::Cape,4,"Cloak");
    CheckCatalog(Training::Torso,3,"Torso");
    CheckCatalog(Training::Hands,3,"Hands");
    CheckCatalog(Training::Feet,3,"Feet");
    // Starters (index = kind), then the legendary swords, then 32 of each kind in tier order.
    static_assert(Training::FirstLegendary == 5 && Training::LegendaryCount == 7 && Weapons == 12+5*32);
    std::set<std::string> WeaponNames;
    for (int Id=0; Id<Weapons; ++Id)
    {
        const auto& Item = Training::Weapon[Id];
        assert(WeaponNames.insert(Item.Name).second);
        if (Id < 5) assert(Item.Kind == Id && Item.Tier == Training::Common);
        else if (Id < 12) assert(Training::IsLegendary(Id) && Item.Kind == Training::Longsword && Item.Tier == Training::Epic);
        else assert(Item.Kind == (Id-12)/32 && Item.Tier == (Id-12)%32/8 && Item.Glow == 0 && !Training::IsLegendary(Id));
    }
    auto Wields = [&](int Job, int Held) {
        return Held >= 0 && Held < Weapons && (Training::Form(Held) == Allowed[Job][0] || Training::Form(Held) == Allowed[Job][1]);
    };
    for (int Job=0; Job<5; ++Job)
    {
        const auto [Primary,Alternate] = Allowed[Job];
        for (int Held=-1; Held<=Weapons; ++Held)
        {
            assert(Training::CanWield(Job,Held) == Wields(Job,Held));
            assert(Training::Equip(Job,Held) == (Wields(Job,Held) ? Held : Primary));
        }
        // Cycling visits every wieldable weapon once in each direction and returns to the start.
        int Seen = 0;
        for (int Step : {1,-1})
        {
            int Held = Primary;
            for (int I=0; I<Weapons; ++I)
            {
                const int Next = Training::NextWeapon(Job,Held,Step);
                assert(Wields(Job,Next) && Training::NextWeapon(Job,Next,-Step) == Held);
                Held = Next;
                Seen += Step > 0 && Held != Primary;
                if (Held == Primary) break;
            }
            assert(Held == Primary);
        }
        assert(Seen == (Job == 1 ? 72 : 65));
    }
    // The extremes of every slot must still leave a playable hero.
    for (int Job=0; Job<5; ++Job)
    for (int Sign : {-1,1})
    {
        auto Best = [Sign](const auto& Items, auto Score)
        {
            int Pick = 0;
            for (int I=0; I<int(std::size(Items)); ++I)
                if (Sign*Score(Items[I]) > Sign*Score(Items[Pick])) Pick = I;
            return Pick;
        };
        auto Haste = [](const auto& Item) { return Item.Haste; };
        auto Speed = [](const auto& Item) { return Item.Speed; };
        int Fastest = Training::ClassWeapons[Job][0];
        for (int Id=0; Id<Weapons; ++Id)
            if (Training::CanWield(Job,Id) && Sign*Training::Weapon[Id].Haste > Sign*Training::Weapon[Fastest].Haste) Fastest = Id;
        Training::FLoadout Quick(Job,Best(Training::Head,Haste),Best(Training::Cape,Haste),Best(Training::Torso,Haste),
                                 Best(Training::Hands,Haste),Best(Training::Feet,Haste),Fastest);
        assert(Quick.Skill.Recovery > .1f && Quick.Skill.Recovery > Quick.Skill.Delay);
        Training::FLoadout Light(Job,Best(Training::Head,Speed),Best(Training::Cape,Speed),Best(Training::Torso,Speed),
                                 Best(Training::Hands,Speed),Best(Training::Feet,Speed),Job);
        assert(Light.Speed > .4f && Light.Speed < 2.f);
    }
    assert(Training::NextWeapon(1,Training::Dirk,1) == 5 && Training::NextWeapon(1,11,1) == 44);
    assert(Training::NextWeapon(1,Training::Longsword,-1) == 139 && Training::NextWeapon(0,Training::Staff,1) == Training::Scepter);
    int Count = 0;
    for (int Job=0; Job<5; ++Job)
    for (int Hood=0; Hood<4; ++Hood)
    for (int Cape=0; Cape<4; ++Cape)
    for (int Coat=0; Coat<3; ++Coat)
    for (int Gloves=0; Gloves<3; ++Gloves)
    for (int Boots=0; Boots<3; ++Boots)
    for (int Weapon=0; Weapon<Weapons; ++Weapon)
    {
        Training::FLoadout Gear(Job,Hood,Cape,Coat,Gloves,Boots,Weapon);
        const int Id = Wields(Job,Weapon) ? Weapon : Allowed[Job][0];
        const int Form = Training::Form(Id);
        const bool Magic = Job == 0 || Job == 2;
        assert(Gear.Skill.Name == Training::Skills[Magic ? Job : Form].Name);
        assert(Gear.Skill.Color == (Training::IsLegendary(Id) ? Training::Weapon[Id].Glow : Training::Skills[Job].Color));
        assert(Gear.Skill.Reach == Ranges[Form]);
        Training::FLoadout Expected(Job,Hood,Cape,Coat,Gloves,Boots,Id);
        assert(Gear.Skill.Damage == Expected.Skill.Damage && Gear.Skill.Recovery == Expected.Skill.Recovery);
        assert(Gear.Speed == Expected.Speed);
        Training::FTarget Target;
        assert(Target.Attack(Gear.Skill,Gear.Skill.Reach+1) && !Target.HasTarget);
        assert(!Target.Attack(Gear.Skill,1) && !Target.HasTarget);
        Target.Tick(Gear.Skill,Gear.Skill.Recovery);
        assert(Target.Health==100 && Target.Flash==0);
        assert(Target.Attack(Gear.Skill,Gear.Skill.Reach));
        assert(Target.MotionPhase(Gear.Skill,Id) == 0);
        Target.Tick(Gear.Skill,Gear.Skill.Delay*.5f);
        assert(std::abs(Target.MotionPhase(Gear.Skill,Id)-Target.MotionPhase(Gear.Skill,Form)) < 1e-6f);
        Target.Tick(Gear.Skill,Gear.Skill.Delay*.5f);
        assert(Target.MotionPhase(Gear.Skill,Id) > .999f);
        assert(Target.Health == 100-Gear.Skill.Damage);
        Target.Tick(Gear.Skill,Gear.Skill.Recovery);
        assert(Target.MotionPhase(Gear.Skill,Id) > 1.999f);
        assert(Gear.Skill.Recovery > Gear.Skill.Delay);
        assert(Gear.Speed > 0 && Gear.Skill.Damage >= Training::Skills[Job].Damage);
        ++Count;
    }
    std::printf("%d class and equipment combinations passed\n", Count);
    for (const auto& Skill : Training::Skills)
    {
        Training::FTarget Dummy;
        assert(Dummy.Attack(Skill,std::nullopt) && !Dummy.HasTarget);
        Dummy.Tick(Skill,Skill.Recovery);
        assert(Dummy.Health==100 && Dummy.Flash==0);
        assert(Dummy.Attack(Skill,Skill.Reach));
        assert(!Dummy.Attack(Skill,0));
        Dummy.Tick(Skill,Skill.Delay*.5f);
        assert(Dummy.Health==100);
        Dummy.Tick(Skill,Skill.Delay*.5f);
        assert(Dummy.Health==100-Skill.Damage);
        assert(!Dummy.Attack(Skill,0));
        for (int Count=1; Dummy.Health>0; ++Count)
        {
            assert(Count<10);
            Dummy.Tick(Skill,Skill.Recovery);
            assert(Dummy.Attack(Skill,1));
            Dummy.Tick(Skill,Skill.Delay);
        }
        assert(Dummy.Health==0);
        Dummy.Tick(Skill,1.3f);
        assert(Dummy.Attack(Skill,1) && !Dummy.HasTarget);
        Dummy.Tick(Skill,Skill.Recovery+.6f);
        assert(Dummy.Health==100);
        assert(Dummy.Attack(Skill,0));
        std::printf("%s passed\n",Skill.Name);
    }

    using namespace Training;
    static_assert(StatPoints(1) == 5 && StatPoints(2) == 10 && StatPoints(0) == 5);
    static_assert(DamageStat(Staff) == Intelligence && DamageStat(Scepter) == Intelligence);
    static_assert(DamageStat(Longsword) == Strength && DamageStat(Dirk) == Strength && DamageStat(Bow) == Agility);
    for (int Id=FirstLegendary; Id<FirstLegendary+LegendaryCount; ++Id)
    {
        assert(DamageStat(Id) == Strength && Weapon[Id].Glow != 0);
        // Every legendary sword out-hits the longsword it fights as.
        assert(FLoadout(Warrior,3,3,0,0,0,Id).Skill.Damage > FLoadout(Warrior,3,3,0,0,0,Longsword).Skill.Damage);
    }
    FStats Fresh;
    assert(Fresh.Unspent(1) == 5 && Fresh.MaxHealth() == 100);
    FStats Capped;
    Capped.Value[Vitality] = StatCap;
    assert(!Capped.CanRaise(Vitality,200) && Capped.CanRaise(Luck,200) && !Capped.CanRaise(Luck,20));
    assert(Capped.MaxHealth() == 600);
    FStats Wild{{250,-4,40,40,0,30}};
    Wild.Fit(3);
    assert(Wild.Spent() == StatPoints(3) && Wild.Value[Vitality] == 15 && Wild.Value[Intelligence] == 0);
    assert(Wild.Value[Agility] == 0 && Wild.Value[Charm] == 0);
    FStats Rich{{100,100,100,100,100,100}};
    Rich.Fit(200);
    assert(Rich.Spent() == StatPoints(MaxLevel));
    for (int Job=0; Job<5; ++Job)
    for (int Held : ClassWeapons[Job])
    {
        const FLoadout Plain(Job,3,3,0,0,0,Held);
        for (int Stat=0; Stat<StatCount; ++Stat)
        {
            FStats Stats;
            Stats.Value[Stat] = 20;
            const FLoadout Gear(Job,3,3,0,0,0,Held,Stats);
            const bool Scaled = Stat == DamageStat(Held);
            const int Expected = Scaled ? (Plain.Skill.Damage*(100+20*DamagePercent(Stat))+50)/100 : Plain.Skill.Damage;
            assert(Gear.Skill.Damage == Expected);
            assert(Gear.Skill.Recovery == Plain.Skill.Recovery);
            assert(std::abs(Gear.Speed-Plain.Speed-(Stat == Agility ? .2f : 0.f)) < 1e-5f);
        }
    }
    FStats Strong;
    Strong.Value[Strength] = 10;
    assert(FLoadout(1,3,3,0,0,0,Longsword,Strong).Skill.Damage == (FLoadout(1,3,3,0,0,0,Longsword).Skill.Damage*150+50)/100);
    static_assert(StatPoints(MaxLevel) == 500 && StatPoints(MaxLevel+5) == 500);
    assert(XpToNext(1) == 100 && XpToNext(2) == 303 && XpToNext(10) == 3981);
    assert(XpToNext(99) == 155961 && XpToNext(MaxLevel) == 0);
    for (int Level=1; Level<MaxLevel-1; ++Level) assert(XpToNext(Level+1) > XpToNext(Level));
    int Level = 1, Xp = 0;
    GainXp(Level,Xp,99);
    assert(Level == 1 && Xp == 99);
    GainXp(Level,Xp,1+303+5);
    assert(Level == 3 && Xp == 5);
    GainXp(Level,Xp,-50);
    assert(Level == 3 && Xp == 5);
    GainXp(Level,Xp,2000000000);
    assert(Level == MaxLevel && Xp == 0);
    std::printf("Levels passed: %d XP from level 1 to %d\n",[] { int Total=0; for (int L=1; L<MaxLevel; ++L) Total+=XpToNext(L); return Total; }(),MaxLevel);
    std::printf("Stats passed\n");
}
