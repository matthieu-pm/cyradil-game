#include "RealmsLetters.h"
#include <cassert>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <set>
#include <sstream>
#include <thread>

using namespace Realms;

namespace
{
/** Stands in for the game's archive. */
struct FTape
{
    std::vector<int> Data;
    std::size_t At = 0;
    bool Reading = false;
    FTape& operator<<(int& V)
    {
        if (Reading) V = Data.at(At++);
        else Data.push_back(V);
        return *this;
    }
};

void Sound(const FState& W)
{
    for (int I = 0; I < Places; ++I)
    {
        const auto& L = W.Land[I];
        assert(Sites[I].Held || L.Owner == Nobody);
        assert(L.Owner >= Nobody && L.Owner < Factions && L.Garrison >= 0 && L.Garrison <= 400 && L.Fort >= 0 && L.Fort <= 5);
        assert(L.Unrest >= 0 && L.Unrest <= 100);
        assert(L.Owner < 0 || W.Power[L.Owner].Alive);
    }
    for (int A = 0; A < Factions; ++A)
    {
        const auto& P = W.Power[A];
        assert(P.Army >= 0 && P.Stability >= 0 && P.Stability <= 100 && P.Weary >= 0 && P.Weary <= 100 && P.Gold >= 0);
        assert(P.Lord != A && (P.Lord < 0 || W.Power[P.Lord].Alive));
        if (A != You) assert(bool(P.Alive) == (W.Holds(A) > 0));
        if (A != You && P.Alive) assert(P.Seat >= 0 && W.Land[P.Seat].Owner == A);
        assert(!W.Pacts[A][A]);
        for (int B = 0; B < Factions; ++B)
        {
            const int K = W.Pacts[A][B];
            assert(K == W.Pacts[B][A]);
            assert(!(K&War) || !(K&(Trade|Passage|Peace|Alliance|Truce)));
            assert(!K || (P.Alive && W.Power[B].Alive));
            const int S = W.Standing(A,B);
            assert(S >= -100 && S <= 100);
        }
    }
    assert(W.Letters.size() <= 40 && W.News.size() <= 60 && W.Raids.size() <= 3);
}

struct FRun { int Alive = 0, Peak = 0, Wars = 0, Taken = 0, Seats = 0, Wiped = 0, Back = 0, Raids = 0, Beaten = 0, Dead = 0, Letters = 0; double Total = 0, Slow = 0; long Turns = 0; };

/** Lives through Days with a guild that behaves in one of three ways: 0 keeps to itself, 1 makes friends, 2 picks fights. */
FRun Live(unsigned Seed, int Days, int Manner)
{
    FState W(Seed);
    FGuild G;
    G.Gold = 300;
    FRun R;
    for (int D = 0; D < Days; ++D)
    {
        G.Rank = std::min(10,D/30);
        G.Members = std::min(40,D/6);
        G.Level = std::min(90,1+D/5);
        G.Hero = std::min(100,2+D/4);
        G.Renown = D*10;
        G.Gold += 40+D/2;
        if (Manner && D%3 == 0)
        {
            const int F = W.Roll(0,Kingdoms-1);
            if (Manner == 1)
            {
                for (int Act : {Envoy,GiveGold,OfferTrade,OfferPeace,OfferAlliance}) W.Act(Act,F,0,G);
            }
            else
            {
                W.Act(Envoy,F,0,G);
                for (int Act : {Insult,Spy,DemandTribute}) W.Act(Act,F,0,G);
                if (D > 60)
                {
                    W.Hire(std::min(30,G.Gold/8),G);
                    for (int I = 0; I < Places; ++I)
                    {
                        const int Owner = W.OwnerOf(I);
                        if (Owner < 0 || Owner == You || !W.Reaches(You,I) || W.AttackOdds(You,I,W.Power[You].Army) < 70 || W.Marching(You)) continue;
                        if (!W.AtWar(You,Owner)) W.Act(DeclareWar,Owner,0,G);
                        W.March(You,I,W.Power[You].Army);
                    }
                }
            }
        }
        for (int S = 0; S < Day; ++S)
        {
            const bool Turn = (W.Time+1)%Step == 0;
            const auto From = std::chrono::steady_clock::now();
            const auto Pulse = W.Tick(G);
            if (Turn)
            {
                const double Took = std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-From).count();
                R.Total += Took;
                ++R.Turns;
                for (const auto& N : W.News)
                    if (N.Time == W.Time)
                    {
                        R.Wars += N.Kind == WarBegan;
                        R.Wiped += N.Kind == WipedOut;
                        R.Back += N.Kind == Restored;
                    }
            }
            for (const auto& N : W.News)
                if (N.Time == W.Time)
                {
                    R.Taken += N.Kind == PlaceTaken;
                    R.Seats += N.Kind == SeatFell;
                }
            auto Done = Pulse.Outcomes;
            if (Pulse.Arrived) Done.push_back(W.Resolve(Pulse.Arrived,G));
            for (const auto& O : Done)
            {
                ++R.Raids;
                R.Beaten += O.Won;
                R.Dead += O.Lost;
                G.Gold = std::max(0,G.Gold-G.Gold*O.GoldShare/100+O.Booty);
            }
            R.Letters += Pulse.NewLetters;
        }
        assert(G.Gold >= 0);
        if (D%5 == 0) Sound(W);
        for (int F = 0; F < Kingdoms; ++F) R.Peak = std::max(R.Peak,W.Holds(F));
        for (auto& L : W.Letters)
        {
            assert(!Title(L).empty() && Title(L).find('{') == std::string::npos && Body(L).size() > 20 && Body(L).find('{') == std::string::npos);
            if (Manner == 1 && L.Waiting() && W.CanAnswer(L,0,G)) { W.Reply(L.Id,0,G); break; }
        }
        for (const auto& N : W.News) assert(Line(N).size() > 8);
    }
    for (int F = 0; F < Kingdoms; ++F) R.Alive += W.Power[F].Alive;
    return R;
}

void Rules()
{
    // The table matches the file the world is built from.
    std::ifstream File("Content/World/sites.txt");
    std::string Row;
    int Seen = 0;
    while (std::getline(File,Row))
    {
        std::istringstream In(Row);
        int Id, Kind, Realm, Biome, Low, High;
        if (!(In >> Id >> Kind >> Realm >> Biome >> Low >> High)) continue;
        std::string Name;
        std::getline(In >> std::ws,Name);
        assert(Id == Seen++ && Sites[Id].Kind == Kind && Sites[Id].Realm == Realm && Sites[Id].Biome == Biome && Sites[Id].High == High && Name == Sites[Id].Name);
    }
    assert(Seen == Places);
    for (int F = 0; F < Kingdoms; ++F) assert(Throne(Lands[F].Capital) && City(Lands[F].Capital));

    // Every holding can be reached from every other.
    std::set<int> Reached{Home};
    for (bool More = true; More;)
    {
        More = false;
        for (int I : std::set<int>(Reached))
            for (const auto& R : Atlas().Roads[I]) More |= Reached.insert(R.To).second;
    }
    assert(int(Reached.size()) == FState::AllHeld()+1);

    FState W(7);
    Sound(W);
    int Cities = 0;
    for (int I = 0; I < Places; ++I) Cities += City(I);
    assert(int(W.Chapters.size()) == Cities && Cities > 20);
    for (const auto& C : W.Chapters) assert(!MasterOf(C).empty() && W.League(C.Place).size() >= 3);
    assert(W.OwnerOf(24) == 3 && W.OwnerOf(38) == 4 && W.OwnerOf(66) == Nobody && W.OwnerOf(Home) == You);
    assert(W.Standing(2,3) < -20 && W.Standing(7,10) > 15 && W.Standing(0,You) == 0);

    // Meeting, giving and signing.
    FGuild G{1000,100,2,6,8,9,true,false};
    assert(!W.Act(OfferTrade,5,0,G).Done);
    assert(W.Act(Envoy,5,0,G).Done && W.Met[5] && G.Gold == 985 && W.Standing(5,You) > 0);
    assert(!W.Act(Envoy,5,0,G).Done);
    const int Before = W.Weigh(You,5,OfferTrade).Percent();
    assert(W.Act(GiveItem,5,120,G).Agreed && W.Weigh(You,5,OfferTrade).Percent() > Before);
    assert(!W.Weigh(You,5,OfferTruce).Percent());
    W.Remember(5,You,Gifts,60);
    int Tries = 0;
    while (!W.Has(5,You,Trade) && Tries++ < 40) { W.Ready[5][OfferTrade] = 0; W.Act(OfferTrade,5,0,G); }
    assert(W.Has(5,You,Trade) && W.TradeGold(5,You) > 0 && W.Weigh(You,5,OfferTrade).Never);

    // A grudge fades, and a gift does too.
    FState M(3);
    M.Remember(2,You,Insulted,-30);
    assert(M.Standing(2,You) == -30);
    M.Time += 20*Day;
    assert(M.Standing(2,You) == -16);
    M.Time += 60*Day;
    assert(M.Standing(2,You) == 0);

    // Breaking a sworn peace costs you everywhere.
    M.Sign(You,0,Peace);
    M.Act(DeclareWar,0,0,G);
    assert(M.AtWar(You,0) && M.Standing(0,You) < -50 && M.Standing(10,You) < 0);

    // Taking a capital, ruling it, giving it back.
    M.Power[You].Army = 60;
    M.Conquer(5,20);
    assert(M.OwnerOf(5) == You && M.Land[5].Garrison == 20 && M.Power[You].Army == 40 && M.Power[0].Seat != 5 && M.Letters.back().Kind == SeatTaken);
    M.Land[5].Unrest = 0;
    const int Fair = M.Yield(5);
    M.Land[5].Tax = 2;
    assert(M.Yield(5) > Fair && M.Grumbling(5) > 60);
    const int Heavy = M.Grumbling(5);
    M.Land[5].Governor = 3;
    assert(M.Grumbling(5) < Heavy);
    assert(M.Station(5,10) && M.Land[5].Garrison == 30 && !M.Station(5,500));
    assert(M.Chapter(5)->Guild == You);
    assert(M.GiveBack(5) && M.OwnerOf(5) == 0);
    Sound(M);

    // A realm with nothing left is gone, and comes back with its first free town.
    FState X(5);
    X.Power[You].Army = 500;
    for (int I = 0; I < Places; ++I) if (X.OwnerOf(I) == 3 && I != 25) X.Conquer(I);
    X.Conquer(25,10);
    assert(!X.Power[3].Alive && !X.Holds(3));
    Sound(X);
    assert(X.GiveBack(25) && X.Power[3].Alive && X.Power[3].Seat == 25 && X.Standing(3,You) > -40);
    Sound(X);

    // Raids: at least two days' notice, harsh when lost, and never the hall itself.
    FState Q(9);
    G = {800,300,4,10,12,12,true,true};
    Q.Remember(2,You,Insulted,-60);
    Q.Met[2] = 1;
    const int Id = Q.Threaten(2,Hall,Home,G);
    const auto* Raid = Q.FindRaid(Id);
    assert(Raid && Raid->Due-Q.Time >= 2*Day && Raid->Troops >= 5 && Raid->Level <= 15 && Q.Letters.back().Kind == RaidWarning);
    int Sum = 0;
    for (const auto& V : FState::Waves(*Raid)) Sum += V.Size();
    assert(Sum == Raid->Troops);
    const int Alone = Q.Hope(*Raid,G);
    Q.Sign(1,You,Alliance);
    assert(Q.Promise(1) >= 2 && Q.Hope(*Q.FindRaid(Id),G) >= Alone);
    int Arrived = 0;
    while (!Arrived) Arrived = Q.Tick(G).Arrived;
    assert(Arrived == Id && Q.FindRaid(Id)->Here);
    Briar::FState V;
    V.Stock[Briar::Farm] = 100;
    V.Site[0] = {Briar::House,2};
    V.Site[1] = {Briar::Farm,2};
    V.Site[2] = {Briar::Smithy,1};
    V.Site[Briar::Guild].Level = 4;
    V.Recruit();
    int Purse = 800;
    const auto Loss = Q.Finish(Id,G,20,2,100,-1);
    assert(!Loss.Won && Loss.Lost >= 1 && Loss.GoldShare > 20 && Loss.Burned == 2 && !Q.FindRaid(Id));
    const auto Harm = Apply(Loss,V,Purse,5,{1});
    assert(Purse < 640 && Harm.Gold+Purse == 800 && Harm.Sites.size() == 2 && Harm.Sites[0] == 1 && V.Site[1].Level == 1 && V.Site[Briar::Guild].Level == 4);
    assert(V.Stock[Briar::Farm] < 80 && V.Beds() >= V.Size);
    const int Second = Q.Threaten(2,Hall,Home,G);
    const auto Win = Q.Finish(Second,G,100,0,0,0);
    assert(Win.Won && !Win.Lost && Win.Booty > 0);
    Apply(Win,V,Purse,5);

    // A post lost to a raid can be won back.
    Q.Power[You].Army = 40;
    Q.Conquer(22,5);
    const int Third = Q.Threaten(2,Post,22,G);
    Q.Finish(Third,G,10,0,0,-1);
    assert(Q.OwnerOf(22) == 2);
    Q.Conquer(22,5);
    assert(Q.OwnerOf(22) == You);
    // Paying them off ends it.
    const int Fourth = Q.Threaten(2,Hall,Home,G);
    const auto Warning = std::find_if(Q.Letters.begin(),Q.Letters.end(),[&](const FLetter& L) { return L.Kind == RaidWarning && L.Other == Fourth; });
    assert(Q.Reply(Warning->Id,0,G) && !Q.FindRaid(Fourth) && G.Gold < 800);

    // City halls.
    FState C(21);
    G = {500,200,2,6,8,9,true,false};
    assert(C.Favour(5,FState::Supper,G).Agreed && G.Gold == 480 && C.Chapter(5)->Toward > 0 && !C.Favour(5,FState::Supper,G).Done);
    C.Credit(5,5000);
    assert(C.League(5)[0].Guild == You && C.Letters.back().Kind == Overtaken);

    // Everything survives a save.
    FTape Tape;
    for (int T = 0; T < 90*Day; ++T) Q.Tick(G);
    Q.Pack(Tape);
    FState Copy(1);
    Tape.Reading = true;
    Copy.Pack(Tape);
    assert(Tape.At == Tape.Data.size() && Copy == Q);
    for (int T = 0; T < 20*Day; ++T) { FGuild A = G, B = G; Q.Tick(A); Copy.Tick(B); }
    assert(Copy == Q);
    std::printf("Rules passed. A save holds %zu numbers\n",Tape.Data.size());
}
}

int main()
{
    Rules();
    constexpr int Seeds = 24, Days = 500;
    constexpr const char* Manners[] = {"keeps to itself","makes friends","picks fights"};
    std::vector<FRun> Runs(Seeds*3);
    std::vector<std::thread> Crew;
    for (int T = 0; T < 4; ++T)
        Crew.emplace_back([&,T] { for (int I = T; I < int(Runs.size()); I += 4) Runs[I] = Live(1000+I%Seeds,Days,I/Seeds); });
    for (auto& T : Crew) T.join();
    double Total = 0;
    long Turns = 0;
    int Fallen = 0;
    for (int M = 0; M < 3; ++M)
    {
        FRun S;
        int Fewest = 11;
        for (int I = 0; I < Seeds; ++I)
        {
            const auto& R = Runs[M*Seeds+I];
            // Nobody may swallow the world, and it may not empty out.
            assert(R.Peak <= FState::AllHeld()*2/5 && R.Alive >= 6);
            Fewest = std::min(Fewest,R.Alive);
            S.Peak = std::max(S.Peak,R.Peak);
            S.Wars += R.Wars; S.Taken += R.Taken; S.Seats += R.Seats; S.Wiped += R.Wiped; S.Back += R.Back;
            S.Raids += R.Raids; S.Beaten += R.Beaten; S.Dead += R.Dead; S.Letters += R.Letters;
            Total += R.Total;
            Turns += R.Turns;
        }
        const auto Mean = [](int N) { return double(N)/Seeds; };
        std::printf("%-16s most held %d of %d, fewest alive %d. Per world in %d days: %.0f wars, %.0f places taken, %.1f capitals fallen, %.1f realms lost, "
            "%.1f restored, %.1f raids on you (%.0f%% beaten, %.0f dead), %.0f letters\n",Manners[M],S.Peak,FState::AllHeld(),Fewest,Days,Mean(S.Wars),
            Mean(S.Taken),Mean(S.Seats),Mean(S.Wiped),Mean(S.Back),Mean(S.Raids),S.Raids ? 100.*S.Beaten/S.Raids : 0,Mean(S.Dead),Mean(S.Letters));
        // A live world: wars happen, borders move, capitals sometimes fall.
        assert(Mean(S.Wars) > 8 && Mean(S.Taken) > 10);
        Fallen += S.Seats;
        // Even a quiet guild gets a visit now and then, and a loud one gets more.
        assert(Mean(S.Raids) > (M == 2 ? 10 : M == 0 ? 3 : -1) && Mean(S.Raids) < 60);
    }
    std::printf("A turn costs %.4f ms\n",Total/Turns);
    assert(Fallen > Seeds && Total/Turns < 1);
    std::puts("Realms passed");
}
