#include "Training.h"
#include <cassert>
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
    CheckCatalog(Training::Head,4,"Head");
    CheckCatalog(Training::Cape,4,"Cloak");
    CheckCatalog(Training::Torso,3,"Torso");
    CheckCatalog(Training::Hands,3,"Hands");
    CheckCatalog(Training::Feet,3,"Feet");
    assert(Training::WeaponCount == 5+5*32);
    std::set<std::string> WeaponNames;
    for (int Id=0; Id<Training::WeaponCount; ++Id)
    {
        const auto& Item = Training::Weapon[Id];
        assert(Item.Kind == (Id < 5 ? Id : (Id-5)/32));
        assert(Id < 5 || Item.Tier == (Id-5)%32/8);
        assert(WeaponNames.insert(Item.Name).second);
    }
    for (int Job=0; Job<5; ++Job)
    {
        const auto [Primary,Alternate] = Allowed[Job];
        for (int Held=-1; Held<=Training::WeaponCount; ++Held)
        {
            const int Kind = Training::KindOf(Held);
            const bool Valid = Held >= 0 && Held < Training::WeaponCount && (Kind == Primary || Kind == Alternate);
            assert(Training::Equip(Job,Held) == (Valid ? Held : Primary));
        }
        int Held = Primary, Steps = 0;
        do
        {
            const int Next = Training::CycleWeapon(Job,Held,1);
            assert(Training::CanWield(Job,Next) && Training::CycleWeapon(Job,Next,-1) == Held);
            Held = Next;
            ++Steps;
        } while (Held != Primary);
        assert(Steps == 66 && Training::CycleWeapon(Job,Primary,1) == 5+32*Primary);
        assert(Training::CycleWeapon(Job,Primary,-1) == 5+32*Alternate+31);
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
        for (int Id=0; Id<Training::WeaponCount; ++Id)
            if (Training::CanWield(Job,Id) && Sign*Training::Weapon[Id].Haste > Sign*Training::Weapon[Fastest].Haste) Fastest = Id;
        Training::FLoadout Quick(Job,Best(Training::Head,Haste),Best(Training::Cape,Haste),Best(Training::Torso,Haste),
                                 Best(Training::Hands,Haste),Best(Training::Feet,Haste),Fastest);
        assert(Quick.Skill.Recovery > .1f && Quick.Skill.Recovery > Quick.Skill.Delay);
        Training::FLoadout Light(Job,Best(Training::Head,Speed),Best(Training::Cape,Speed),Best(Training::Torso,Speed),
                                 Best(Training::Hands,Speed),Best(Training::Feet,Speed),Job);
        assert(Light.Speed > .4f && Light.Speed < 2.f);
    }
    int Count = 0;
    for (int Job=0; Job<5; ++Job)
    for (int Hood=0; Hood<4; ++Hood)
    for (int Cape=0; Cape<4; ++Cape)
    for (int Coat=0; Coat<3; ++Coat)
    for (int Gloves=0; Gloves<3; ++Gloves)
    for (int Boots=0; Boots<3; ++Boots)
    for (int Weapon=0; Weapon<5; ++Weapon)
    {
        Training::FLoadout Gear(Job,Hood,Cape,Coat,Gloves,Boots,Weapon);
        const int Id = Weapon == Allowed[Job][1] ? Weapon : Allowed[Job][0];
        const auto Kind = Training::KindOf(Id);
        const bool Magic = Job == 0 || Job == 2;
        assert(Gear.Skill.Name == Training::Skills[Magic ? Job : Id].Name);
        assert(Gear.Skill.Color == Training::Skills[Job].Color);
        assert(Gear.Skill.Reach == Ranges[Id]);
        Training::FLoadout Expected(Job,Hood,Cape,Coat,Gloves,Boots,Id);
        assert(Gear.Skill.Damage == Expected.Skill.Damage && Gear.Skill.Recovery == Expected.Skill.Recovery);
        assert(Gear.Speed == Expected.Speed);
        Training::FTarget Target;
        assert(!Target.Attack(Gear.Skill,Gear.Skill.Reach+1));
        assert(Target.Attack(Gear.Skill,Gear.Skill.Reach));
        assert(Target.MotionPhase(Gear.Skill,Kind) == 0);
        Target.Tick(Gear.Skill,Gear.Skill.Delay);
        assert(Target.MotionPhase(Gear.Skill,Kind) > .999f);
        assert(Target.Health == 100-Gear.Skill.Damage);
        Target.Tick(Gear.Skill,Gear.Skill.Recovery);
        assert(Target.MotionPhase(Gear.Skill,Kind) > 1.999f);
        assert(Gear.Skill.Recovery > Gear.Skill.Delay);
        assert(Gear.Speed > 0 && Gear.Skill.Damage >= Training::Skills[Job].Damage);
        ++Count;
    }
    std::printf("%d class and equipment combinations passed\n", Count);
    for (const auto& Skill : Training::Skills)
    {
        Training::FTarget Dummy;
        assert(!Dummy.Attack(Skill,Skill.Reach+1));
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
        assert(!Dummy.Attack(Skill,1));
        Dummy.Tick(Skill,.6f);
        assert(Dummy.Health==100);
        assert(Dummy.Attack(Skill,0));
        std::printf("%s passed\n",Skill.Name);
    }
}
