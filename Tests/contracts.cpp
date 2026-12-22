// xcrun clang++ -std=c++20 -Wall -I Source/Cyradil Tests/contracts.cpp -o /tmp/contracts && /tmp/contracts Content
#include "Contracts.h"
#include <cstdio>
#include <fstream>
#include <set>

int Bad = 0;
void Check(bool Fine, const std::string& What)
{
    if (!Fine) ++Bad, std::printf("FAIL %s\n",What.c_str());
}
std::string Load(const std::string& Path)
{
    std::ifstream In(Path,std::ios::binary);
    std::stringstream Text;
    Text << In.rdbuf();
    return Text.str();
}
int main(int Count, char** Words)
{
    using namespace Contract;
    const std::string Root = Count > 1 ? Words[1] : "Content";
    Terra::FWorld World;
    Check(World.ReadText(Load(Root+"/World/places.txt")) && World.Places.size() == 139,"places load");
    int Kinds[KindCount] = {}, Boards = 0;
    for (int P = 0; P < int(World.Places.size()); ++P)
    {
        const auto& Here = World.Places[P];
        if (!Terra::Settled(Here.Kind)) continue;
        for (int Day = 0; Day < 6; ++Day)
        {
            const auto List = Board(World,P,Day);
            ++Boards;
            Check(int(List.size()) == Offers,Here.Name+" has a full board");
            Check(List == Board(World,P,Day),Here.Name+" keeps its board all day");
            for (const auto& J : List)
            {
                ++Kinds[J.Kind];
                const auto& There = World.Places[J.To];
                Check(J.Gold > 0 && J.Xp > 0 && J.Need > 0 && J.Level > 0,Here.Name+" pays for its work");
                if (J.Kind == Cull || J.Kind == Bounty || J.Kind == Delve) Check(Hostile(There.Kind),There.Name+" is a hostile place");
                if (J.Kind == Parcel) Check(J.To != P && !Hostile(There.Kind),"parcels go to people");
                if (J.Kind == Gather) Check(J.Item >= 0 && J.Item < GrownCount && Grown[J.Item].Level <= Here.High+2,Here.Name+" asks for something that grows there");
                Check(Gap(There,Here) < 9000,Here.Name+" sends nobody across the world for "+There.Name);
            }
        }
    }
    for (int K = 1; K < KindCount; ++K) Check(Kinds[K] > Boards/8,std::string("boards ask for ")+Labels[K]);
    for (int B = 0; B < Terra::BiomeCount; ++B)
        for (int Level : {5,15,30,50,70,95})
        {
            std::set<int> Seen;
            for (int R = 0; R < 60; ++R)
            {
                const int G = Growth(B,Level,Terra::Hash(R,B)), O = Growth(B,Level,Terra::Hash(R,B),true);
                Seen.insert(G);
                Check(Grown[G].Level <= Level+2 && Grown[O].Level <= Level+2,"nothing grows beyond its land");
                Check(Grown[O].Key[0] == 'O',"mines hold ore");
            }
            Check(Level < 10 || Seen.size() > 1,std::string(Terra::BiomeNames[B])+" has more than one thing to gather");
        }
    FState S;
    const int Town = World.Find("Wickbarrow");
    const auto List = Board(World,Town,S.Day());
    Check(S.Sign(Town,0,List[0]) && !S.Sign(Town,0,List[0]) && S.HasSigned(Town,0),"a poster can be signed once a day");
    S.Clock += FState::DayLength;
    Check(!S.HasSigned(Town,0),"new work the next morning");
    S = {};
    S.Held[0] = {Cull,Town,5,0,3};
    S.Held[1] = {Bounty,Town,5};
    S.Held[2] = {Parcel,Town,7};
    Check(!S.Slay(4,true) && S.Slay(5,false) && S.Held[0].Have == 1 && !S.Held[1].Have,"only the right place counts");
    Check(S.Slay(5,true) && S.Held[1].Done(),"a leader's death ends a bounty");
    Check(S.Reach(7,Parcel) && S.Held[2].Done() && !S.Reach(7,Parcel),"parcels arrive once");
    Check(S.Settles(World,S.Held[0],Town) && !S.Settles(World,S.Held[0],World.Find("Tokai")),"boards pay within their realm");
    Check(S.See(9) && !S.See(9) && S.Knows(9) && !S.Knows(8),"places are found once");
    S.Drain(44);
    Check(S.Empty(44,100),"emptied things stay empty");
    S.Clock += 150;
    Check(!S.Empty(44,100),"and fill again");
    S.Tidy(100);
    Check(S.Emptied.empty(),"old notes are thrown out");
    std::printf("%s: %d boards, %d faults\n",Bad ? "FAIL" : "PASS",Boards,Bad);
    return Bad != 0;
}
