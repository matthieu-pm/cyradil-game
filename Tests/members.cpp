#include "../Source/Cyradil/Members.h"
#include <cassert>
#include <cstdio>
#include <fstream>
#include <set>

int main()
{
    using namespace Members;
    std::ifstream File("Content/World/sites.txt");
    std::stringstream Text;
    Text << File.rdbuf();
    const auto Atlas = ReadPlaces(Text.str());
    assert(Atlas.size() == 139 && std::size(Far) == Atlas.size() && Atlas[5].Name == "Wickbarrow" && Atlas[5].Kind == Terra::Capital);

    // A village with beds, workers and the first two named adventurers.
    Briar::FState V;
    for (int I = 0; I < Briar::Parcels; ++I) V.Site[I] = {Briar::House,3,0};
    V.Site[20] = {Briar::Farm,2,0};
    V.Site[21] = {Briar::Apothecary,1,0};
    V.Stock[Briar::Bakery] = 60;
    V.Stock[Briar::Apothecary] = 40;
    Recruit::FState Band;
    FState G;
    std::vector<int> Party;
    for (int I = 0; I < 20; ++I) assert(V.Recruit());
    Band.Joined[Recruit::Sera] = true;
    G.Sync(V,Band,Party,9);
    assert(G.Living() == 21 && G.People[0].Rolled && G.People[Slot(Recruit::First)].Level == 8);
    assert(G.Name(0) == "Kit Moss" && G.Name(13) == "Lina Lake" && G.Name(Slot(Recruit::First)) == "Sera Holt");
    for (const auto& P : G.People)
        if (P.Here) assert(P.Trait[0] != P.Trait[1] && P.Level >= 1 && P.Status() == Idle);

    // Everyone alive has a name of their own, however many came before.
    {
        auto Many = G;
        std::set<std::string> Names;
        for (int I = 0; I < Numbered; ++I) Many.People[I].Generation = I*7%5;
        for (int I = 0; I < Slots; ++I) assert(Names.insert(Many.Name(I)).second);
    }

    // Work, and work left undone while away.
    assert(V.Assign(1,Briar::Farm) && V.Staff(Briar::Farm) == 1);
    G.Sync(V,Band,Party,9);
    assert(G.People[1].Status() == Working);
    G.People[1].Wound = 100;
    G.Sync(V,Band,Party,9);
    assert(G.People[1].Status() == Wounded && V.Staff(Briar::Farm) == 0);
    const float Before = G.People[1].Wound;
    assert(G.Treat(1) && G.People[1].Wound == Before/2);
    G.Tick(60,Atlas,V);
    assert(G.People[1].Wound == 0 && !G.Treat(1));
    G.Sync(V,Band,Party,9);
    assert(V.Staff(Briar::Farm) == 1);

    // Gear is worth something, and only what fits.
    const int Fighter = 0;
    assert(G.Class(Fighter) == Training::Warrior);
    const int Plain = G.MaxHealth(Fighter), Weak = G.Blow(Fighter,13);
    Loot::FRandom Random(5);
    auto Sword = Loot::RollLegendary(Random);
    assert(G.Suits(Fighter,Sword) && G.Gain(Fighter,Sword) > 0 && !G.Suits(2,Sword));
    assert(G.Give(Fighter,Sword).Base == -1 && G.Weapon(Fighter) == Sword.Base && G.People[Fighter].GearScore() >= 14);
    assert(G.Give(Fighter,Loot::FItem::Make(Loot::Weapon,Training::Longsword)).Base == Sword.Base);
    G.Give(Fighter,Sword);
    assert(G.MaxHealth(Fighter) > Plain && G.Blow(Fighter,13) >= Weak);

    // The board fills with work somebody here could do.
    for (int I = 0; I < 400; ++I) G.Tick(1,Atlas,V);
    assert(int(G.Board.size()) == FState::MostPosted(V.Rank()));
    std::set<int> Kinds;
    int Safe = 0;
    for (int Try = 0; Try < 400; ++Try)
    {
        const auto C = G.Draw(Atlas,Random,Try%3 == 0);
        Kinds.insert(C.Kind);
        assert(C.Seconds >= 120 && C.Seconds <= 720 && C.Gold > 0 && C.Level >= 1 && C.Level <= Training::MaxLevel);
        assert(std::abs(C.Level-G.Best()) <= 12);
    }
    assert(Kinds.size() == KindCount);
    for (int Best : {1,30,60,95})
    {
        auto Other = G;
        for (auto& P : Other.People) P.Level = Best;
        for (int Try = 0; Try < 200; ++Try)
        {
            const auto C = Other.Draw(Atlas,Random,false);
            assert(C.Level >= 1 && C.Level <= 100 && std::abs(C.Level-Best) <= 10);
        }
    }

    // Better parties do better, and the reasons add up.
    FContract Job{Delve,2,8,0,300,60,20};
    auto Odds = [&](std::vector<int> Who, bool Food, bool Potions) { return G.Odds(Job,Who,Food,Potions); };
    for (auto& P : G.People) { P.Level = 8; P.Trait[0] = Studious; P.Trait[1] = Hale; P.Mood = 60; }
    const std::vector<int> Full{0,3,1,2,4};
    assert(G.Class(3) == Training::Priest && Odds(Full,true,true).Chance > Odds(Full,false,false).Chance);
    assert(Odds(Full,true,true).Chance > Odds({0,1},true,true).Chance+20);
    assert(Odds(Full,true,true).Fatal < Odds({0,1},true,false).Fatal);
    Job.Level = 20;
    assert(Odds(Full,true,true).Chance < 40 && Odds(Full,true,true).Death > 0);
    // Easy work can never kill.
    assert(G.Odds({Patrol,0,3,0,120,10,5},{0,1},false,false).Death == 0);
    for (const auto& C : G.Board)
        if (C.Hard == 0 && Work[C.Kind].Peril < 2) { ++Safe; assert(G.Odds(C,{0,1,3},true,true).Death == 0 || C.Level > 9); }
    assert(Safe > 0);

    // Sending: supplies are taken, nobody goes twice, everyone returns once.
    G.Board = {{Patrol,0,6,0,150,20,9},{Hunt,1,8,0,200,30,9},{Escort,1,8,0,200,30,9},{Escort,1,8,0,200,30,9}};
    const int Food = G.Meals(V);
    assert(!G.Send(9,{0},false,false,V) && !G.Send(0,{0,0},false,false,V) && !G.Send(0,{40},false,false,V));
    assert(G.Send(0,{0,1,3},true,true,V) && G.Meals(V) == Food-3 && G.Board.size() == 3);
    assert(G.People[1].Status() == OnMission && V.Staff(Briar::Farm) == 0);
    assert(!G.Send(0,{0,2},false,false,V) && G.Send(0,{2,4},false,false,V) && !G.Send(0,{5},false,false,V));
    assert(G.MostOut(0) == 2 && G.Out.size() == 2);
    const auto Saved = G;
    assert(Saved == G);
    assert(G.Tick(100,Atlas,V).empty() && !(Saved == G));
    assert(G.Tick(3600,Atlas,V,true).size() == 2 && G.Out.empty() && G.Reports.size() == 2 && G.Reports[0].Lines.size() >= 3);
    for (const auto& R : G.Reports)
        for (const auto& Line : R.Lines) assert(!Line.empty() && Line.size() < 200);

    // Over many missions: outcomes match the odds shown, and so do the dead.
    {
        int Won = 0, Died = 0, Runs = 4000, Expected = 0, Deaths = 0;
        for (int Run = 0; Run < Runs; ++Run)
        {
            auto W = G;
            auto Town = V;
            for (auto& P : W.People) { P.Wound = 0; P.Errand = 0; }
            W.Seed = 1000u+unsigned(Run)*2654435761u;
            W.Board = {{Delve,2,12,1,300,60,20}};
            const auto O = W.Odds(W.Board[0],Full,true,true);
            Expected = O.Chance;
            Deaths = O.Death;
            assert(W.Send(0,Full,true,true,Town));
            W.Tick(5000,Atlas,Town,true);
            assert(W.Reports[0].Lost < 5);
            Won += W.Reports[0].Outcome <= Success;
            Died += W.Reports[0].Lost;
            assert(int(W.Graves.size()) == W.Reports[0].Lost);
        }
        assert(std::abs(100*Won/Runs-Expected) <= 3);
        assert(std::abs(100.*Died/(5*Runs)-Deaths) <= 2.5);
        printf("delve: %d%% shown, %d%% won; %d%% death shown, %.1f%% died\n",Expected,100*Won/Runs,Deaths,100.*Died/(5*Runs));
    }

    // Death frees the bed, keeps the name on a stone and leaves the place to somebody new.
    {
        const int Living = V.Living(), Size = V.Size;
        const auto Name = G.Name(1);
        G.People[1].Missions = 4;
        G.Kill(1,"Fell at Pipfold, ambushed on patrol",V);
        assert(V.Living() == Living-1 && V.Size == Size && !V.Present(1) && V.Staff(Briar::Farm) == 0 && !V.Assign(1,Briar::Farm));
        assert(G.Graves.back().Name == Name && G.Graves.back().Missions == 4 && G.People[1].Status() == Absent && G.Name(1) != Name);
        assert(V.NextPlace() == 1 && V.Recruit() && V.Present(1) && V.Size == Size);
        G.Sync(V,Band,Party,9);
        assert(G.People[1].Here && G.People[1].Missions == 0 && G.People[1].Generation == 1);
        const int Hero = Slot(Recruit::First);
        G.Kill(Hero,"Left on the field",V);
        G.Sync(V,Band,Party,9);
        assert(G.People[Hero].Status() == Dead && !G.People[Hero].Here && G.Graves.back().Id == Recruit::First);
        Band.Joined[1] = true;
        G.Sync(V,Band,Party,9);
        assert(G.Dismiss(Numbered+1,V,Band) && !Band.Joined[1] && G.Graves.size() >= 2);
        const auto Graves = G.Graves.size();
        assert(G.Dismiss(5,V,Band) && !V.Present(5) && G.Graves.size() == Graves);
    }

    // Raids: muster, travel, fight, and what is left afterwards.
    for (auto& P : G.People) P.Wound = 0;
    FRaidPlan Plan;
    Plan.Level = 8;
    Plan.Where = "Toll Camp";
    for (int I = 6; I < 18; ++I) Plan.Picks.push_back({I,I%4});
    assert(G.Match(Plan,9) > 60);
    auto Alone = Plan;
    Alone.Foes = Host(Plan.Aim,Plan.Level,12);
    Alone.Picks.resize(2);
    assert(G.Match(Alone,9) < G.Match(Plan,9)/2);
    auto Armed = Alone;
    Armed.Aim = Fort;
    const int Bare = G.Match(Armed,9);
    Armed.Siege = 3;
    assert(G.Match(Armed,9) > Bare && Armed.Shaken() < .65f && Armed.Shaken() > .63f);
    Armed.Aim = WorldBoss;
    assert(Armed.Shaken() == 1);
    FRaid Raid;
    assert(G.March(Raid,Plan,V) && !G.March(Raid,Plan,V) && Raid.Band.size() == 12 && !Raid.Plan.Foes.empty());
    assert(G.People[6].Status() == Raiding && !G.CanSend({6},false,false,V));
    assert(!Raid.Tick(1,500,0,false) && Raid.Tick(4,500,0,false) && Raid.Stage == Travel);
    assert(!Raid.Tick(1,500,0,false) && Raid.Tick(1,30,9,false) && Raid.Stage == Fight);
    auto& F = Raid.Band[0];
    assert(!F.Hurt(F.Most/2) && F.Hurt(F.Most) && !F.Up() && !F.Hurt(5) && !F.Tick(10) && F.Raise() && F.Up() && F.Health < F.Most/2);
    F.Mend(9999);
    assert(F.Health == F.Most);
    Raid.Band[1].Hurt(1e6f);
    assert(Raid.Band[1].Tick(DownSeconds+1) && Raid.Band[1].Dead && !Raid.Band[1].Raise() && Raid.Standing() == 11);
    G.Kill(Slot(Raid.Band[1].Id),"Fell at Toll Camp",V);
    Raid.Band[2].Hurt(1e6f);
    assert(!Raid.Tick(3,30,4,false) && Raid.Tick(1,30,0,false) && Raid.Stage == Won);
    auto Worse = Raid;
    auto Sad = G;
    auto Town = V;
    const auto Haul = G.Settle(Raid,true,V);
    assert(Haul.Gold > 0 && Haul.Items.size() == 3 && G.People[8].Status() == Wounded && G.People[6].Raids == 1 && G.Reports[0].Raid);
    for (const auto& P : G.People) assert(!P.InRaid);
    for (auto& Each : Worse.Band)
        if (!Each.Dead) Each.Hurt(1e6f);
    const int Alive = Sad.Living();
    Sad.Settle(Worse,false,Town);
    assert(Worse.Stage == Lost && Sad.Living() < Alive && Sad.Living() == Town.Living()+0);
    FRaid Fallen;
    Fallen.Begin(Plan);
    assert(Fallen.Tick(.1f,0,5,true) && Fallen.Stage == Lost);

    // Losing a defence.
    const int Living = G.Living(), Strength = G.Strength();
    assert(G.Cull(3,"Killed when the Copper Riders took the hall",V) == 3 && G.Living() == Living-3 && G.Strength() < Strength);
    assert(G.Cull(999,"Everyone",V) == Living-3 && G.Living() == 0 && V.Living() == 0);

    // Learning: a member keeps pace with the work.
    {
        auto W = FState();
        Briar::FState Small;
        for (int I = 0; I < 4; ++I) Small.Site[I] = {Briar::House,3,0};
        Small.Recruit();
        Small.Recruit();
        W.Sync(Small,{},{},1);
        int Runs = 0;
        for (; W.Best() < 10 && Runs < 400; ++Runs)
        {
            W.Board = {W.Draw(Atlas,Random,true)};
            for (auto& P : W.People) P.Wound = 0;
            assert(W.Send(0,{0,1},false,false,Small));
            W.Tick(1000,Atlas,Small,true);
            assert(W.Living() == 2);
        }
        printf("two beginners reach level 10 in %d safe missions\n",Runs);
        assert(Runs > 15 && Runs < 90);
    }
    // Filling a raid: shields in front, healers behind, nobody twice, nobody who is busy.
    {
        auto W = FState();
        for (int I = 0; I < Slots; ++I)
        {
            auto& P = W.People[I];
            P.Here = true;
            P.Level = 1+I%9;
            P.Role = I%8 == 0 ? Tank : I%8 == 1 ? Healer : I%8 == 2 ? Scout : Damage;
        }
        W.People[8].Wound = 50;
        W.People[16].Works = true;
        FRaidPlan Big;
        W.Fill(Big);
        int Count[Squads]{};
        std::vector<int> Seen;
        for (const auto& P : Big.Picks)
        {
            ++Count[P.Squad];
            assert(Slot(P.Id) != 8 && std::find(Seen.begin(),Seen.end(),P.Id) == Seen.end());
            Seen.push_back(P.Id);
        }
        assert(int(Big.Picks.size()) == MostFighters && Count[0] >= 3 && Count[3] >= 3);
        for (auto& P : W.People) P.Here = P.Role == Tank;
        W.Fill(Big);
        assert(Big.Picks.size() == 6);
        // The best party beats the first names on the list, and leaves the hero's friends alone.
        for (auto& P : W.People) P.Here = true;
        W.People[1].Follows = true;
        FContract C;
        C.Kind = Delve;
        C.Level = 6;
        const auto Best = W.Suggest(C,4,false,false);
        assert(Best.size() == 4 && std::find(Best.begin(),Best.end(),1) == Best.end());
        assert(W.Odds(C,Best,false,false).Chance > W.Odds(C,{0,2,3,4},false,false).Chance);
        // A lost defence only takes people who were there.
        Briar::FState Small;
        for (auto& P : W.People) P.Follows = true;
        assert(W.Cull(2,"Nobody home",Small) == 0);
    }
    puts("members: ok");
}
