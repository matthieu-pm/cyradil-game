#include "../Source/Cyradil/Briarwell.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace Briar;
    FState Delivery;
    int Purse=80;
    Delivery.Orders=1;
    assert(Delivery.Accept(false) && !Delivery.Contract(false,Purse));
    for (int I=0; I<4; ++I) assert(Delivery.Trade(Lumber,true,Purse));
    assert(Delivery.Progress(false)==4 && Delivery.Contract(false,Purse));
    assert(Purse==80 && Delivery.Stock[Lumber]==30 && Delivery.Reputation==15);

    FState G;
    int Gold=90;
    assert(!G.Recruit() && !G.Start(Guild,Hall,0,Gold));
    auto Finish=[&](int Id) {
        while (G.Site[Id].Work) G.Tick(Gold);
    };
    assert(G.Start(West,House,0,Gold));
    Finish(West);
    assert(G.Beds()==0 && G.Site[West].Beds()==2);
    assert(G.Start(0,House,7,Gold) && !G.Start(0,House,0,Gold) && !G.Recruit());
    Finish(0);
    assert(G.Recruit() && G.Recruit() && !G.Recruit() && !G.Remove(0));
    assert(!G.Assign(0,Farm) && G.Start(1,Farm,0,Gold));
    Finish(1);
    assert(G.Assign(0,Farm) && !G.Start(2,Farm,0,Gold));
    assert(G.Swap(0,1) && G.People[0].Home==1 && G.Site[1].Style==7);
    G.Kill();
    assert(G.Kills==-1 && !G.Contract(false,Gold));
    assert(G.Accept(false) && !G.Accept(false) && G.Progress(false)==0);
    for (int I=0; I<60; ++I) G.Tick(Gold);
    assert(G.Contract(false,Gold) && !G.Contract(true,Gold));
    assert(!G.Contract(false,Gold) && G.Accept(true));
    G.Kill();
    G.Kill();
    assert(!G.Contract(true,Gold) && !G.Accept(true));
    G.Kill();
    assert(G.Contract(true,Gold) && !G.Contract(true,Gold));
    assert(G.Start(2,House,4,Gold));
    Finish(2);
    assert(G.Remove(1) && G.Occupants(2)==2);
    assert(G.Swap(1,2));
    for (int Id=0; Id<Sites; ++Id)
    {
        auto& S=G.Site[Id];
        int Kind=S.Kind ? S.Kind : Id<=8 ? House : Id-9+Bakery;
        while (S.Level<S.Limit())
        {
            for (int T=0; !G.Start(Id,Kind,Id%8,Gold); ++T)
            {
                assert(T<6000);
                G.Tick(Gold);
                if (G.Stock[Farm]>10) G.Trade(Farm,false,Gold);
            }
            Finish(Id);
        }
        assert(!G.Start(Id,Kind,0,Gold));
    }
    assert(G.Beds()==48 && G.Rank()==10 && G.Level(Library)==3);
    while (G.Recruit()) {}
    assert(G.Size==48 && !G.Remove(1));
    for (int Job=Farm; Job<=Market; ++Job) assert(G.Assign(Job,Job));
    assert(G.Speed()==4 && G.Price()==8);
    for (int T=0; T<Day; ++T) G.Tick(Gold);
    assert(G.Stock[Enchanter] && G.Stock[Tailor] && G.Stock[Tavern]);
    std::puts("Briarwell progression passed");
}
