#include "Town.h"

#include <cstdio>
#include <fstream>
#include <iterator>
#include <queue>

// Every place outside the vale can be planned, fits its ground and can be walked: town <Content>
int Bad = 0;
void Check(bool Good, const std::string& Text)
{
    if (!Good && ++Bad < 40) std::printf("FAIL %s\n",Text.c_str());
}
std::string Load(const std::string& Path)
{
    std::ifstream In(Path,std::ios::binary);
    return {std::istreambuf_iterator<char>(In),{}};
}

int main(int Count, char** Args)
{
    using namespace Terra;
    const std::string Content = Count > 1 ? Args[1] : "Content";
    FWorld World;
    const auto Land = Load(Content+"/World/land.bin");
    Check(World.ReadLand(reinterpret_cast<const std::uint8_t*>(Land.data()),Land.size()),"land.bin reads");
    for (const char* Name : {"rim","places","ways"}) Check(World.ReadText(Load(Content+"/World/"+Name+".txt")),std::string(Name)+" reads");
    World.Finish();
    Check(World.Places.size() == 139,"139 places");
    Burg::FKit Kits[Burg::RealmCount], Sites = Burg::ReadKit(Load(Content+"/Voxels/World/Sites/kit.txt"));
    for (int R = 0; R < Burg::RealmCount; ++R) Kits[R] = Burg::ReadKit(Load(Content+"/Voxels/World/"+Burg::Realms[R]+"/kit.txt"));
    int Pieces = 0, Doors = 0, Shut = 0, Soaked = 0;
    for (int Id = 0; Id < int(World.Places.size()); ++Id)
    {
        const auto& P = World.Places[Id];
        const auto Plan = Burg::Lay(World,Id,Kits[P.Realm],Sites);
        const auto Again = Burg::Lay(World,Id,Kits[P.Realm],Sites);
        Check(Plan.Pieces.size() == Again.Pieces.size() && Plan.Marks.size() == Again.Marks.size(),P.Name+" plans the same twice");
        Pieces += int(Plan.Pieces.size());
        int Houses = 0, Shops = 0;
        for (const auto& B : Plan.Pieces)
        {
            Houses += B.Name.rfind("House",0) == 0;
            Shops += B.Name.rfind("Shop",0) == 0;
            Check(std::hypot(B.X-P.X,B.Y-P.Y) < P.Radius*2+70,P.Name+" keeps "+B.Name+" close");
        }
        auto Has = [&](const char* Kind) { return std::any_of(Plan.Marks.begin(),Plan.Marks.end(),[&](const Burg::FMark& M) { return M.Kind == Kind; }); };
        if (P.Kind == Capital) Check(Houses >= 45 && Shops >= 8 && Has("court") && Has("hall") && Has("inn"),P.Name+" is a capital ("+std::to_string(Houses)+" houses)");
        if (P.Kind == Town || P.Kind == Port) Check(Houses >= 18 && Shops >= 4 && Has("hall") && Has("inn"),P.Name+" is a town ("+std::to_string(Houses)+" houses, "+std::to_string(Shops)+" shops, hall "+std::to_string(Has("hall"))+", inn "+std::to_string(Has("inn"))+")");
        if (P.Kind == Port) Check(Has("dock"),P.Name+" has a dock");
        if (P.Kind == Village) Check(Houses >= 5 && Has("inn"),P.Name+" is a village ("+std::to_string(Houses)+" houses)");
        if (P.Kind == Mine || P.Kind == Dungeon || P.Kind == Secret) Check(Has("enter"),P.Name+" has a way in");
        if (P.Kind == Den || P.Kind == Boss) Check(Has("den"),P.Name+" has dens");
        // Flood the place on a half-metre grid from its first road.
        const double R = P.Radius*1.5+20;
        const int N = int(R*4);
        std::vector<std::uint8_t> Solid(N*N);
        for (const auto& B : Plan.Pieces)
        {
            if (B.Name == "Bridge" || B.Name == "Dock" || B.Name == "Gate" || B.Name == "PassGate" || B.Name == "Lamp") continue;
            if (B.Name == "Landmark" && P.Realm == 2) continue;
            const auto& Part = Burg::Find(B.Sites ? Sites : Kits[P.Realm],B.Name);
            const double A = B.Yaw/57.29578, C = std::cos(A), S = std::sin(A), Reach = std::hypot(Part.Wide,Part.Deep)/2;
            for (int J = int((B.Y-P.Y-Reach+R)*2); J <= int((B.Y-P.Y+Reach+R)*2); ++J)
                for (int I = int((B.X-P.X-Reach+R)*2); I <= int((B.X-P.X+Reach+R)*2); ++I)
                {
                    if (I < 0 || J < 0 || I >= N || J >= N) continue;
                    const double DX = I*.5-R-(B.X-P.X), DY = J*.5-R-(B.Y-P.Y);
                    const double E = DX*C-DY*S, U = DX*S+DY*C;
                    if (Part.Solids.empty() && std::abs(E) < Part.Wide/2+.2 && std::abs(U) < Part.Deep/2+.2) Solid[J*N+I] = 1;
                    // Low boxes are steps, high ones are beams.
                    for (const auto& B2 : Part.Solids)
                        if (std::abs(E-B2.E) < B2.HalfE+.3 && std::abs(U-B2.N) < B2.HalfN+.3 && B2.Up+B2.HalfUp > .46 && B2.Up-B2.HalfUp < 1.7) Solid[J*N+I] = 1;
                }
        }
        // Deep water stops a walker as surely as a wall.
        for (int J = 0; J < N; J += 2)
            for (int I = 0; I < N; I += 2)
            {
                const auto S = World.At(I*.5-R+P.X,J*.5-R+P.Y,false);
                if (S.Height > Water-.75 || (S.Way == Bridge && S.Gap < .3)) continue;
                for (int K : {J*N+I,J*N+I+1,(J+1)*N+I,(J+1)*N+I+1})
                    if (K < N*N) Solid[K] = 1;
            }
        int Wet = 0;
        for (const auto& W : Plan.Ways)
        {
            if (W.Kind > Alley) continue;
            for (std::size_t K = 1; K < W.Line.size(); ++K)
                for (int T = 0; T < 4; ++T)
                {
                    const double X = W.Line[K-1].X+(W.Line[K].X-W.Line[K-1].X)*T/4, Y = W.Line[K-1].Y+(W.Line[K].Y-W.Line[K-1].Y)*T/4;
                    if (const auto S = World.At(X,Y); S.Height < Water && S.Way != Bridge) { if (!Wet++) std::printf("  wet street in %s at %.1f %.1f (%.1f of %.0f)\n",P.Name.c_str(),X-P.X,Y-P.Y,std::hypot(X-P.X,Y-P.Y),P.Radius); }
                }
        }
        Soaked += Wet;
        const FGate* Way = nullptr;
        for (const auto& G : World.Gates)
            if (G.Place == Id) { Way = &G; break; }
        if (!Way) { Check(P.Kind == Secret,P.Name+" has a road"); continue; }
        std::vector<int> Open{int((Way->Y-P.Y+R)*2)*N+int((Way->X-P.X+R)*2)};
        Solid[Open[0]] = 2;
        while (!Open.empty())
        {
            const int K = Open.back();
            Open.pop_back();
            for (int M : {K-1,K+1,K-N,K+N})
                if (M >= 0 && M < N*N && !Solid[M]) Solid[M] = 2, Open.push_back(M);
        }
        for (const auto& M : Plan.Marks)
        {
            if (M.Kind == "ship" || M.Kind == "dock" || M.Kind == "stall" || M.Kind == "node") continue;
            ++Doors;
            const int I = int((M.X-P.X+R)*2), J = int((M.Y-P.Y+R)*2);
            bool Found = false;
            for (int A = -2; A <= 2; ++A)
                for (int B = -2; B <= 2; ++B)
                    if (I+A >= 0 && J+B >= 0 && I+A < N && J+B < N) Found |= Solid[(J+B)*N+I+A] == 2;
            Shut += !Found;
            if (M.Kind != "door" && M.Kind != "folk") Check(Found,P.Name+" can reach "+M.Kind);
        }
    }
    Check(Soaked < 12,"streets stay dry ("+std::to_string(Soaked)+" wet)");
    Check(Shut*50 < Doors,"nearly every door can be reached ("+std::to_string(Shut)+" of "+std::to_string(Doors)+" shut)");
    std::printf("%s: %d pieces, %d spots checked, %d out of reach, %d faults\n",Bad ? "FAIL" : "PASS",Pieces,Doors,Shut,Bad);
    return Bad != 0;
}
