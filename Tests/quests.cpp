#include "Quests.h"
#include "Recruits.h"
#include <cassert>
#include <cstdio>
#include <set>

int main()
{
    using namespace Quest;
    static_assert(Posters(0)==2 && Posters(5)==2 && Posters(6)==3 && Posters(60)==12 && Posters(500)==12);
    FBoard B;
    assert(B.Tick(4,1,1,false));
    auto Count=[](const FBoard& Board) { int N=0; for (const auto& Q : Board.Slot) N+=Q.Kind!=None; return N; };
    assert(Count(B)==2 && !B.Tick(4,1,2,false));
    B.Tick(60,1,3,false);
    assert(Count(B)>=10);

    // Every kind turns up, never twice at once, and never far beyond the heir.
    std::set<int> Kinds;
    for (int Level=1; Level<=9; ++Level)
        for (int Run=0; Run<300; ++Run)
        {
            FBoard Day;
            Day.Seed=1+Run*7919+Level;
            Day.Tick(72,Level,1,false);
            std::set<std::pair<int,int>> Seen;
            for (const auto& Q : Day.Slot)
            {
                if (!Q.Kind) continue;
                Kinds.insert(Q.Kind);
                assert(Seen.insert({Q.Kind,Q.Target}).second);
                assert(Q.Need>=1 && Q.Have==0 && Q.State==Open && Q.Level<=Level+2 && Q.Gold>8 && Q.Fame>4 && Q.Xp>20);
                assert(Q.Giver>=0 && Q.Giver<72);
            }
        }
    assert(int(Kinds.size())==KindCount-1);

    // Taking, the limit of five, and dropping.
    int Taken_=0;
    for (int I=0; I<Slots; ++I) Taken_+=B.Take(I);
    assert(Taken_==Hold && B.Held()==Hold);
    assert(!B.Take(0) || B.Slot[0].State==Open);
    int First=0;
    while (B.Slot[First].State!=Taken) ++First;
    assert(B.Drop(First) && !B.Drop(First) && B.Held()==Hold-1 && !B.Slot[First].Kind);
    for (int T=0; T<RefillSeconds; ++T) B.Tick(60,1,T+4,true);
    assert(!B.Slot[First].Kind);
    B.Tick(60,1,130,true);
    assert(B.Slot[First].Kind && B.Slot[First].State==Open);

    // A new morning swaps unread posters but keeps accepted ones, and waits for readers.
    const auto Before=B;
    B.Tick(60,1,240,true);
    assert(B==Before);
    B.Tick(60,1,240,false);
    int Kept=0, Changed=0;
    for (int I=0; I<Slots; ++I)
        if (Before.Slot[I].State!=Open) Kept+=B.Slot[I]==Before.Slot[I];
        else Changed+=!(B.Slot[I]==Before.Slot[I]);
    assert(Kept==Hold-1 && Changed>=4);

    // Progress by kind.
    FBoard P;
    P.Slot[0]={Hunt,Beast::Wolves,2};
    P.Slot[1]={Elite,Beast::Knuckle,1};
    P.Slot[2]={Dungeon,ClearOven,3};
    P.Slot[3]={Dungeon,SlayKeeper,1};
    P.Slot[4]={Rescue,3,1};
    P.Slot[5]={Deliver,Hazel,1};
    assert(!P.Slay(Beast::Wolf,false) && !P.Reach(Rescue,3));
    for (int I=0; I<5; ++I) assert(P.Take(I));
    assert(!P.Take(5));
    assert(P.Slay(Beast::Wolf,false) && P.Slot[0].Have==1 && !P.Claim(0).Kind);
    assert(P.Slay(Beast::WhiteMuzzle,false) && P.Slot[0].State==Ready && !P.Slay(Beast::Wolf,false));
    assert(!P.Slay(Beast::Thorn,false) && P.Slay(Beast::Knuckle,false) && P.Slot[1].State==Ready);
    assert(!P.Slay(Beast::Cinderling,false) && P.Slay(Beast::Cinderling,true) && P.Slot[2].Have==1);
    assert(P.Slay(Beast::OvenKeeper,true) && P.Slot[2].Have==2 && P.Slot[3].State==Ready);
    assert(!P.Reach(Rescue,4) && P.Reach(Rescue,3) && P.Find(Rescue,3)->State==Ready);
    assert(P.Claim(0).Target==Beast::Wolves && P.Done==1 && !P.Slot[0].Kind && !P.Claim(0).Kind && P.Held()==4);
    assert(P.Take(5) && P.Reach(Deliver,Hazel) && P.Claim(5).Kind==Deliver);

    // Recruits.
    Recruit::FState R;
    assert(!R.Join(Recruit::Sera) && !R.Slay(Beast::Wolf) && !R.Have[Recruit::Juniper]);
    assert(!R.Slay(Beast::Knuckle) && R.Ready(Recruit::Sera) && R.Join(Recruit::Sera) && !R.Join(Recruit::Sera));
    R.Met[Recruit::Juniper]=true;
    for (int I=0; I<3; ++I) assert(R.Slay(Beast::Wolf));
    assert(!R.Slay(Beast::AlphaWolf) && R.Join(Recruit::Juniper));
    for (const auto& A : Recruit::Band) assert(A.Need>0 && Training::CanWield(A.Job,A.Held));
    std::puts("Mission board, refills, progress, rewards and recruits passed");
}
