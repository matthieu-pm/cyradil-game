// Draws the baked land for checking: view <Content/World> <out.ppm> [east north metres-across pixels]
#include "../../Source/Cyradil/Town.h"
#include <cstdio>
#include <fstream>
#include <iterator>
using namespace Terra;

std::string Load(const std::string& Path)
{
    std::ifstream In(Path,std::ios::binary);
    return {std::istreambuf_iterator<char>(In),{}};
}
int main(int Count, char** Args)
{
    const std::string Folder = Args[1];
    FWorld World;
    const auto Land = Load(Folder+"/land.bin");
    if (!World.ReadLand(reinterpret_cast<const std::uint8_t*>(Land.data()),Land.size())) return 1;
    for (const char* Name : {"/rim.txt","/places.txt","/ways.txt"}) World.ReadText(Load(Folder+Name));
    World.Finish();
    // A place's name in place of a position draws its plan.
    std::vector<Burg::FPlan> Plans;
    Burg::FKit Sites = Burg::ReadKit(Load(Folder+"/../Voxels/World/Sites/kit.txt")), Kits[Burg::RealmCount];
    for (int R = 0; R < Burg::RealmCount; ++R) Kits[R] = Burg::ReadKit(Load(Folder+"/../Voxels/World/"+Burg::Realms[R]+"/kit.txt"));
    if (Count >= 7)
        for (int I = 0; I < int(World.Places.size()); ++I)
        {
            const auto& P = World.Places[I];
            if (std::hypot(P.X-std::atof(Args[3]),P.Y-std::atof(Args[4])) > std::atof(Args[5])) continue;
            Plans.push_back(Burg::Lay(World,I,Kits[P.Realm],Sites));
        }
    for (const auto& Plan : Plans)
        for (const auto& R : Plan.Ways) World.Ways.push_back(R);
    World.Finish();
    const bool Whole = Count < 7;
    const double Span = Whole ? World.Width*World.Cell : std::atof(Args[5]);
    const int W = Whole ? World.Width : std::atoi(Args[6]), H = Whole ? World.Depth : W*2/3;
    const double Step = Span/W, X0 = Whole ? World.X0 : std::atof(Args[3])-Span/2, Y0 = Whole ? World.Y0 : std::atof(Args[4])-Step*H/2;
    static const int Tint[BiomeCount] = {0x839b4d,0x8fae4a,0x5d7a3c,0xc2b259,0x6f8f7a,0xdfe8ee,0xbfd9ea,0xa3a24e,0x8fa79a,0xb8683f,0xdcb878,0x9fb35a,0x4f8061,0xc79a4d,0x7fb6b0,0x74965a,0x5d5552,0x9a7f9a,0xd9cfa0};
    static const int Paint[WayCount] = {0xc79a62,0xa9743c,0x8d8478,0x988f82,0x5b3020,0x2f86a8,0x2f86a8};
    std::ofstream Out(Args[2],std::ios::binary);
    Out << "P6\n" << W << ' ' << H << "\n255\n";
    for (int J = H-1; J >= 0; --J)
        for (int I = 0; I < W; ++I)
        {
            const double X = X0+(I+.5)*Step, Y = Y0+(J+.5)*Step;
            const auto S = World.At(X,Y,!Whole);
            const double Shade = std::clamp(1+(World.Height(X-Step,Y+Step)-S.Height)/Step*-.9,.45,1.4);
            int C = Tint[World.BiomeAt(X,Y)];
            double L = Shade;
            if (S.Height < Water) C = 0x3f9db0, L = std::clamp(1.1+(S.Height-Water)*.05,.5,1.1);
            else if (S.Height < Water+1.2 && S.Bank > 20) C = 0xead9a4;
            if (InVale(X,Y)) C = 0x5f7f3a;
            if (S.Gap < (Whole ? 9 : 0) && S.Way >= 0) C = Paint[S.Way], L = 1;
            if (S.Bank < (Whole ? 8 : -99)) C = Paint[River], L = 1;
            if (S.Place >= 0 && S.Rim < 1)
            {
                const int K = World.Places[S.Place].Kind;
                if (Whole) C = K == Capital ? 0xff3030 : K == Town ? 0xff8030 : K == Port ? 0x3050ff : K == Village ? 0xffe060 : K == Boss ? 0x000000 : 0xb040c0, L = 1;
                else if (S.Rim > .97) C = 0xff4040, L = 1;
            }
            for (const auto& Plan : Plans)
            {
                for (const auto& B : Plan.Pieces)
                {
                    if (std::abs(B.X-X)+std::abs(B.Y-Y) > 50) continue;
                    int Realm = 0;
                    double Low = 1e18;
                    for (const auto& P : World.Places)
                        if (const double L2 = std::hypot(P.X-B.X,P.Y-B.Y); L2 < Low) Low = L2, Realm = P.Realm;
                    const auto& Part = Burg::Find(B.Sites ? Sites : Kits[Realm],B.Name);
                    const double A = B.Yaw/57.29578, DX = X-B.X, DY = Y-B.Y;
                    const double U = DX*std::cos(A)-DY*std::sin(A), V = DX*std::sin(A)+DY*std::cos(A);
                    if (std::abs(U) > Part.Wide/2 || std::abs(V) > Part.Deep/2) continue;
                    const char F = B.Name[0];
                    C = B.Name.rfind("House",0) == 0 ? 0xc8574a : F == 'S' && B.Name[1] == 'h' ? 0xe8b040 : F == 'C' ? 0x8030b0 : F == 'H' ? 0x3048c0 : F == 'I' ? 0xe07020 : F == 'L' ? 0xfff080 : F == 'W' ? 0x504840 : F == 'P' ? 0x80a0a0 : 0xd0d0d0;
                    L = V < -Part.Deep/2+.8 ? .6 : 1;
                }
                for (const auto& M : Plan.Marks)
                    if (std::abs(M.X-X)+std::abs(M.Y-Y) < Step*1.6) C = M.Kind == "den" || M.Kind == "elite" || M.Kind == "boss" ? 0xff0000 : M.Kind == "guard" ? 0x0000ff : 0x101010, L = 1;
            }
            for (int B : {16,8,0}) Out.put(char(std::clamp(int(((C>>B)&255)*L),0,255)));
        }
}
