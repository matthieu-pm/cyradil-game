// Turns the atlas into the ground the game walks on: bake <atlas.txt> <Content/World>
#include "../../Source/Cyradil/Terra.h"

#include <array>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <map>
#include <queue>
#include <set>

using namespace Terra;
using FLine = std::vector<FPoint>;

constexpr double Cell = 16, X0 = -5424, Y0 = -12304;
constexpr int W = 1850, D = 1070, N = W*D;
constexpr float Far = 1e9f;

inline double CX(int I) { return X0+I*Cell; }
inline double CY(int J) { return Y0+J*Cell; }
inline int IX(double X) { return std::clamp(int(std::lround((X-X0)/Cell)),0,W-1); }
inline int IY(double Y) { return std::clamp(int(std::lround((Y-Y0)/Cell)),0,D-1); }
inline int At(double X, double Y) { return IY(Y)*W+IX(X); }

double Fractal(double X, double Y, int Salt, int Octaves)
{
    double Sum = 0, Size = 1;
    for (int I = 0; I < Octaves; ++I, Size *= .5, X *= 2.03, Y *= 2.03) Sum += Size*Noise(X,Y,Salt+I);
    return Sum;
}

/** Squared distance to the nearest zero cell, one row or column at a time. */
void Sweep(const float* F, float* Out, int Count)
{
    std::vector<int> V(Count);
    std::vector<float> Z(Count+1);
    int K = 0;
    V[0] = 0;
    Z[0] = -Far;
    Z[1] = Far;
    for (int Q = 1; Q < Count; ++Q)
    {
        auto Cross = [&](int P) { return ((F[Q]+float(Q)*Q)-(F[P]+float(P)*P))/(2.f*(Q-P)); };
        float S = Cross(V[K]);
        while (K > 0 && S <= Z[K]) S = Cross(V[--K]);
        V[++K] = Q;
        Z[K] = S;
        Z[K+1] = Far;
    }
    K = 0;
    for (int Q = 0; Q < Count; ++Q)
    {
        while (Z[K+1] < Q) ++K;
        Out[Q] = float(Q-V[K])*(Q-V[K])+F[V[K]];
    }
}
std::vector<float> Distance(const std::vector<std::uint8_t>& Mask, bool To)
{
    std::vector<float> F(N), Out(N);
    for (int I = 0; I < N; ++I) F[I] = (Mask[I] != 0) == To ? 0 : 1e7f;
    std::vector<float> A(D), B(D);
    for (int X = 0; X < W; ++X)
    {
        for (int Y = 0; Y < D; ++Y) A[Y] = F[Y*W+X];
        Sweep(A.data(),B.data(),D);
        for (int Y = 0; Y < D; ++Y) F[Y*W+X] = B[Y];
    }
    for (int Y = 0; Y < D; ++Y) Sweep(&F[Y*W],&Out[Y*W],W);
    for (float& V : Out) V = std::sqrt(V)*Cell;
    return Out;
}
void Fill(std::vector<std::uint8_t>& Mask, const FLine& Ring, std::uint8_t Value)
{
    double Low = 1e9, High = -1e9;
    for (const auto& P : Ring) Low = std::min(Low,P.Y), High = std::max(High,P.Y);
    for (int J = IY(Low); J <= IY(High); ++J)
    {
        std::vector<double> Cuts;
        for (std::size_t K = 0; K < Ring.size(); ++K)
        {
            const auto &A = Ring[K], &B = Ring[(K+1)%Ring.size()];
            if ((A.Y > CY(J)) != (B.Y > CY(J))) Cuts.push_back(A.X+(CY(J)-A.Y)/(B.Y-A.Y)*(B.X-A.X));
        }
        std::sort(Cuts.begin(),Cuts.end());
        for (std::size_t K = 0; K+1 < Cuts.size(); K += 2)
            for (int I = std::max(0,int(std::ceil((Cuts[K]-X0)/Cell))); I < W && CX(I) <= Cuts[K+1]; ++I) Mask[J*W+I] = Value;
    }
}
double Segment(double X, double Y, const FPoint& A, const FPoint& B, double* At = nullptr)
{
    const double UX = B.X-A.X, UY = B.Y-A.Y, L = UX*UX+UY*UY;
    const double T = L > 0 ? std::clamp(((X-A.X)*UX+(Y-A.Y)*UY)/L,0.,1.) : 0;
    if (At) *At = T;
    return std::hypot(X-A.X-UX*T,Y-A.Y-UY*T);
}
/** Lowers every cell near the line to its distance from it. */
void Trace(std::vector<float>& Field, const FLine& Line, double Reach)
{
    for (std::size_t K = 0; K+1 < Line.size(); ++K)
    {
        const auto &A = Line[K], &B = Line[K+1];
        for (int J = IY(std::min(A.Y,B.Y)-Reach); J <= IY(std::max(A.Y,B.Y)+Reach); ++J)
            for (int I = IX(std::min(A.X,B.X)-Reach); I <= IX(std::max(A.X,B.X)+Reach); ++I)
                Field[J*W+I] = std::min(Field[J*W+I],float(Segment(CX(I),CY(J),A,B)));
    }
}
FLine Soften(FLine Line, int Times)
{
    for (int T = 0; T < Times; ++T)
    {
        FLine Next{Line.front()};
        for (std::size_t K = 0; K+1 < Line.size(); ++K)
        {
            const auto &A = Line[K], &B = Line[K+1];
            if (K) Next.push_back({A.X*.75+B.X*.25,A.Y*.75+B.Y*.25,A.Z*.75+B.Z*.25});
            if (K+2 < Line.size()) Next.push_back({A.X*.25+B.X*.75,A.Y*.25+B.Y*.75,A.Z*.25+B.Z*.75});
        }
        Next.push_back(Line.back());
        Line = Next;
    }
    return Line;
}
FLine Resample(const FLine& Line, double Step)
{
    double Whole = 0;
    for (std::size_t K = 0; K+1 < Line.size(); ++K) Whole += std::hypot(Line[K+1].X-Line[K].X,Line[K+1].Y-Line[K].Y);
    const int Count = std::max(1,int(std::lround(Whole/Step)));
    FLine Out{Line.front()};
    double Done = 0;
    std::size_t K = 0;
    for (int I = 1; I < Count; ++I)
    {
        const double Want = Whole*I/Count;
        for (;;)
        {
            const double L = std::hypot(Line[K+1].X-Line[K].X,Line[K+1].Y-Line[K].Y);
            if (Done+L >= Want || K+2 >= Line.size())
            {
                const double T = L > 0 ? (Want-Done)/L : 0;
                Out.push_back({Line[K].X+(Line[K+1].X-Line[K].X)*T,Line[K].Y+(Line[K+1].Y-Line[K].Y)*T,Line[K].Z+(Line[K+1].Z-Line[K].Z)*T});
                break;
            }
            Done += L;
            ++K;
        }
    }
    Out.push_back(Line.back());
    return Out;
}
std::vector<std::string> Split(const std::string& Text, char Mark)
{
    std::vector<std::string> Out;
    std::stringstream In(Text);
    for (std::string Part; std::getline(In,Part,Mark);) Out.push_back(Part);
    return Out;
}

struct FSite : FPlace { double AtX, AtY; bool Water = false; };
struct FRoute { std::string Kind; std::vector<std::string> Stops; FLine Guide; };

std::vector<FLine> Lands, Lakes, Ridges, Rivers;
std::vector<FSite> Sites;
std::vector<FRoute> Routes, Links;
std::map<std::string,FPoint> Exits;
FPoint StreamNorth, StreamSouth;
FWorld World;

FLine Points(std::istream& In)
{
    FLine Out;
    for (double X, Y; In >> X >> Y;) Out.push_back({FromAtlasX(X),FromAtlasY(Y),0});
    return Out;
}
bool Read(const char* Atlas, const std::string& Folder)
{
    std::ifstream In(Atlas);
    if (!In) return false;
    for (std::string Row, Word; std::getline(In,Row);)
    {
        std::istringstream Words(Row);
        Words >> Word;
        if (Word == "land") Lands.push_back(Points(Words));
        else if (Word == "lake") Lakes.push_back(Points(Words));
        else if (Word == "ridge") Ridges.push_back(Points(Words));
        else if (Word == "river") Rivers.push_back(Points(Words));
        else if (Word == "guide") Routes.back().Guide = Points(Words);
        else if (Word == "route" || Word == "link")
        {
            FRoute R;
            Words >> R.Kind;
            std::string Rest;
            std::getline(Words >> std::ws,Rest);
            R.Stops = Split(Rest,'|');
            (Word == "route" ? Routes : Links).push_back(R);
        }
        else if (Word == "site")
        {
            FSite P;
            Words >> P.Kind >> P.Realm >> P.Biome >> P.Low >> P.High >> P.X >> P.Y >> P.Radius;
            std::getline(Words >> std::ws,P.Name);
            P.AtX = P.X;
            P.AtY = P.Y;
            Sites.push_back(P);
        }
    }
    std::ifstream Edge(Folder+"/rim.txt");
    if (!Edge) return false;
    const std::string Text((std::istreambuf_iterator<char>(Edge)),{});
    World.ReadText(Text);
    std::istringstream Rows(Text);
    for (std::string Row, Word; std::getline(Rows,Row);)
    {
        std::istringstream Words(Row);
        Words >> Word;
        if (Word == "exit")
        {
            std::string Name;
            FPoint P;
            Words >> Name >> P.X >> P.Y >> P.Z;
            Exits[Name] = P;
        }
        if (Word == "stream") Words >> StreamNorth.X >> StreamNorth.Y >> StreamSouth.X >> StreamSouth.Y;
    }
    return Exits.size() == 3;
}
int Named(const std::string& Name)
{
    for (std::size_t I = 0; I < Sites.size(); ++I)
        if (Sites[I].Name == Name) return int(I);
    return -1;
}

std::vector<std::uint8_t> Mask(N);
std::vector<float> Coast(N), Stream(N,Far), Spur(N,Far), Ground(N);

void Shorelines()
{
    for (const auto& L : Lands) Fill(Mask,L,1);
    for (const auto& L : Lakes) Fill(Mask,L,0);
    for (int J = 0; J < D; ++J)
        for (int I = 0; I < W; ++I)
            if (CX(I) > West-260 && CX(I) < East+260 && CY(J) > South-260 && CY(J) < North+260) Mask[J*W+I] = 1;
}
void Measure()
{
    const auto Out = Distance(Mask,true), In = Distance(Mask,false);
    for (int I = 0; I < N; ++I)
    {
        const double X = CX(I%W), Y = CY(I/W);
        Coast[I] = float(In[I]-Out[I]+Fractal(X/210,Y/210,20,3)*26);
    }
}
/** The Mere leaves the vale where the vale's own river ends. */
void Reroute()
{
    FLine& R = Rivers[0];
    FLine Above, Below;
    for (const auto& P : R)
    {
        if (P.Y > North+110) Above.push_back(P);
        if (P.Y < South-110) Below.push_back(P);
    }
    auto Lead = [](FPoint A, double S) { return FLine{A,{A.X,A.Y+S*12},{A.X+2,A.Y+S*30},{A.X+4,A.Y+S*60}}; };
    FLine Up = Lead(StreamNorth,1), Down = Lead(StreamSouth,-1);
    std::reverse(Up.begin(),Up.end());
    Above.insert(Above.end(),Up.begin(),Up.end());
    Down.insert(Down.end(),Below.begin(),Below.end());
    R = Above;
    Rivers.push_back(Down);
}
void Layout()
{
    auto Slope = [](const std::vector<float>& F, double X, double Y) {
        const int I = std::clamp(IX(X),1,W-2), J = std::clamp(IY(Y),1,D-2), K = J*W+I;
        FPoint G{F[K+1]-F[K-1],F[K+W]-F[K-W]};
        const double L = std::max(1e-6,std::hypot(G.X,G.Y));
        return FPoint{G.X/L,G.Y/L};
    };
    for (auto& P : Sites)
    {
        P.Water = P.Kind == Port;
        for (const auto& L : Links)
            if (L.Kind == "sea" && std::find(L.Stops.begin()+1,L.Stops.end(),P.Name) != L.Stops.end()) P.Water = true;
        // Lone islets are drawn too small to stand on.
        if (Coast[At(P.X,P.Y)] < 0 || (P.Biome == Reef && !P.Water))
            for (int J = IY(P.Y-400); J <= IY(P.Y+400); ++J)
                for (int I = IX(P.X-400); I <= IX(P.X+400); ++I)
                {
                    const double A = std::atan2(CY(J)-P.Y,CX(I)-P.X);
                    const double R = (P.Radius+55)*(1+.22*Noise(std::cos(A)*2+P.X,std::sin(A)*2,31)+.12*Noise(std::cos(A)*5,std::sin(A)*5+P.Y,32));
                    if (std::hypot(CX(I)-P.X,CY(J)-P.Y) < R) Mask[J*W+I] = 1;
                }
    }
    Measure();
    for (int Turn = 0; Turn < 400; ++Turn)
    {
        for (auto& P : Sites)
        {
            const int K = At(P.X,P.Y);
            const auto In = Slope(Coast,P.X,P.Y);
            const double Want = P.Water ? P.Radius*.62 : P.Radius+45;
            double Push = 0;
            if (P.Water) Push = std::clamp(Want-Coast[K],-14.,14.);
            else if (Coast[K] < Want) Push = std::min(10.,(Want-Coast[K])*.4);
            if (Turn < 330 || P.Water) P.X += In.X*Push, P.Y += In.Y*Push;
            const double Bank = P.Radius+26;
            if (Stream[K] < Bank)
            {
                const auto Off = Slope(Stream,P.X,P.Y);
                P.X += Off.X*std::min(12.,(Bank-Stream[K])*.5);
                P.Y += Off.Y*std::min(12.,(Bank-Stream[K])*.5);
            }
            const double Pad = P.Radius+50;
            if (P.X > West-Pad && P.X < East+Pad && P.Y > South-Pad && P.Y < North+Pad)
            {
                const double Sides[4] = {P.X-(West-Pad),East+Pad-P.X,P.Y-(South-Pad),North+Pad-P.Y};
                const int Best = int(std::min_element(Sides,Sides+4)-Sides);
                (Best < 2 ? P.X : P.Y) += (Best%2 ? 1 : -1)*std::min(20.,Sides[Best]);
            }
        }
        for (std::size_t A = 0; A < Sites.size(); ++A)
            for (std::size_t B = A+1; B < Sites.size(); ++B)
            {
                auto &P = Sites[A], &Q = Sites[B];
                const double Room = P.Radius+Q.Radius+60, L = std::max(1.,std::hypot(P.X-Q.X,P.Y-Q.Y));
                if (L >= Room) continue;
                const double S = (Room-L)*.25/L;
                P.X += (P.X-Q.X)*S;
                P.Y += (P.Y-Q.Y)*S;
                Q.X -= (P.X-Q.X)*S;
                Q.Y -= (P.Y-Q.Y)*S;
            }
    }
    for (auto& P : Sites)
    {
        P.X = std::round(P.X);
        P.Y = std::round(P.Y);
        const auto In = Slope(Coast,P.X,P.Y);
        P.Sea = std::atan2(-In.Y,-In.X);
    }
}
void Raise()
{
    for (const auto& R : Rivers) Trace(Stream,R,900);
    for (const auto& R : Ridges) Trace(Spur,R,1500);
}
/** Carries rivers that stop just short of the sea out into it. */
void Mouths()
{
    for (auto& R : Rivers)
    {
        FPoint P = R.back();
        FLine More{P};
        for (int Step = 0; Step < 45 && Coast[At(P.X,P.Y)] > -30; ++Step)
        {
            const int K = std::clamp(IY(P.Y),1,D-2)*W+std::clamp(IX(P.X),1,W-2);
            const double GX = Coast[K+1]-Coast[K-1], GY = Coast[K+W]-Coast[K-W], L = std::max(1e-6,std::hypot(GX,GY));
            P.X -= GX/L*10;
            P.Y -= GY/L*10;
            More.push_back(P);
        }
        if (Coast[At(P.X,P.Y)] > -30 || More.size() < 2) continue;
        R.insert(R.end(),More.begin()+1,More.end());
        Trace(Stream,More,900);
    }
}
void Shape()
{
    for (int J = 0; J < D; ++J)
        for (int I = 0; I < W; ++I)
        {
            const int K = J*W+I;
            const double X = CX(I), Y = CY(J), C = Coast[K];
            double H;
            if (C <= 0) H = Water-6*Ramp(-C,0,75)-7*Ramp(-C,60,420);
            else
            {
                const double Roll = 13*Fractal(X/1300,Y/1300,1,2)+10*Fractal(X/430,Y/430,3,3)+3*Fractal(X/110,Y/110,6,2);
                H = Water+.055*std::min(C,34.)+5*Ramp(C,24,220)+std::max(-4.,9+Roll)*Ramp(C,50,520);
                const double S = Spur[K]*(1+.35*Fractal(X/520,Y/520,9,2));
                if (S < 1500)
                {
                    const double Crest = 1-std::abs(Fractal(X/260,Y/260,12,3))*.75;
                    H += Ramp(C,90,520)*(92*Crest*std::exp(-(S*S)/(300.*300))+24*std::exp(-(S*S)/(720.*720)));
                }
                const double B = std::max(0.,Stream[K]-14.);
                const double Valley = .35+.085*B+.00016*B*B;
                if (H > Valley) H = Valley+(H-Valley)*Ramp(B,60,900)*.6;
                H = std::max(H,Water+.055*std::min(C,34.));
            }
            Ground[K] = float(H);
        }
}
/** No steeper than Grade as the land falls or climbs away from level ground. */
void Ease(double X, double Y, double Z, double Flat, double Grade, double Reach)
{
    for (int J = IY(Y-Reach); J <= IY(Y+Reach); ++J)
        for (int I = IX(X-Reach); I <= IX(X+Reach); ++I)
        {
            const int K = J*W+I;
            const double L = std::hypot(CX(I)-X,CY(J)-Y);
            if (L > Reach || Coast[K] < 4) continue;
            const double Room = std::max(0.,L-Flat)*Grade+(L < Flat ? 0 : 0);
            const double Shut = std::clamp(double(Ground[K]),Z-Room,Z+Room);
            Ground[K] += float((std::max(Shut,Water+.05*std::min(double(Coast[K]),30.))-Ground[K])*(1-Ramp(L,Reach*.75,Reach)));
        }
}
void Level()
{
    for (auto& P : Sites)
    {
        double Sum = 0;
        int Count = 0;
        for (int J = IY(P.Y-P.Radius*.6); J <= IY(P.Y+P.Radius*.6); ++J)
            for (int I = IX(P.X-P.Radius*.6); I <= IX(P.X+P.Radius*.6); ++I)
                if (Coast[J*W+I] > 10) Sum += Ground[J*W+I], ++Count;
        P.Z = Count ? Sum/Count : 1;
        P.Z = P.Water ? std::clamp(P.Z,1.1,2.4) : std::max(1.2,P.Z);
        // Canal towns lie just above their water.
        if (P.Realm == 6 && Settled(P.Kind)) P.Z = 1.2;
        P.Z = std::round(P.Z*10)/10;
        Ease(P.X,P.Y,P.Z,P.Radius*1.12,P.Kind == Boss || P.Kind == Wild || P.Kind == Den ? .4 : .26,P.Radius*1.12+320);
    }
}

// Roads are found over the grid, share their common stretches, then are smoothed as whole runs between crossroads.
std::vector<float> Toll;
std::map<std::pair<int,int>,int> Edges;
std::vector<std::uint8_t> Trod(N);

void Costs()
{
    Toll.assign(N,1);
    for (int K = 0; K < N; ++K)
    {
        const double X = CX(K%W), Y = CY(K/W);
        double C = 1+.35*Fractal(X/120,Y/120,40,2);
        if (Coast[K] < 14) C += 40;
        else if (Coast[K] < 60) C += 1.5;
        if (Stream[K] < 26) C += 9;
        else if (Stream[K] < 60) C += .5;
        if (X > West-24 && X < East+24 && Y > South-24 && Y < North+24) C = 1e6;
        Toll[K] = float(C);
    }
    for (const auto& P : Sites)
        for (int J = IY(P.Y-P.Radius-30); J <= IY(P.Y+P.Radius+30); ++J)
            for (int I = IX(P.X-P.Radius-30); I <= IX(P.X+P.Radius+30); ++I)
            {
                const double L = std::hypot(CX(I)-P.X,CY(J)-P.Y)/(P.Radius+20);
                if (L < 1) Toll[J*W+I] += 5;
            }
}
constexpr int DX[8] = {1,1,0,-1,-1,-1,0,1}, DY[8] = {0,1,1,1,0,-1,-1,-1};
bool Lay(int From, int To, int Kind, const std::vector<float>* Guide)
{
    std::vector<float> Best(N,Far);
    std::vector<std::int8_t> Came(N,-1);
    using FNode = std::pair<float,int>;
    std::priority_queue<FNode,std::vector<FNode>,std::greater<>> Open;
    const double EX = CX(To%W), EY = CY(To/W);
    auto Guess = [&](int K) { return float(std::hypot(CX(K%W)-EX,CY(K/W)-EY)*.3); };
    Best[From] = 0;
    Open.push({Guess(From),From});
    while (!Open.empty())
    {
        const auto [F,K] = Open.top();
        Open.pop();
        if (K == To) break;
        if (F > Best[K]+Guess(K)+.01f) continue;
        const int I = K%W, J = K/W;
        for (int Q = 0; Q < 8; ++Q)
        {
            const int A = I+DX[Q], B = J+DY[Q];
            if (A < 1 || B < 1 || A >= W-1 || B >= D-1) continue;
            const int M = B*W+A;
            const double L = Cell*(Q%2 ? 1.41421356 : 1), Steep = std::abs(Ground[M]-Ground[K])/L;
            if (Toll[M] > 1e5) continue;
            double Cost = L*(Toll[M]+Steep*Steep*130);
            if (Guide) Cost += L*std::min(1.2,double((*Guide)[M])/350);
            if (const auto Old = Edges.find({std::min(K,M),std::max(K,M)}); Old != Edges.end()) Cost = L*.32;
            else if (Trod[M] || Trod[K]) Cost += L*1.4;
            const float Sum = Best[K]+float(Cost);
            if (Sum >= Best[M]) continue;
            Best[M] = Sum;
            Came[M] = std::int8_t(Q);
            Open.push({Sum+Guess(M),M});
        }
    }
    if (Best[To] >= 4e4f && Best[To] > 40*std::hypot(CX(From%W)-EX,CY(From/W)-EY)) return false;
    for (int K = To; K != From;)
    {
        const int Q = Came[K];
        if (Q < 0) return false;
        const int M = K-DY[Q]*W-DX[Q];
        auto& Held = Edges[{std::min(K,M),std::max(K,M)}];
        Held = std::max(Held,Kind);
        Trod[K] = Trod[M] = 1;
        K = M;
    }
    return true;
}
struct FStop { int Cell = -1; int Place = -1; const char* Exit = nullptr; };
/** Vale places answer to the nearest way out of it. */
FStop Stop(const std::string& Name, const std::string& Other)
{
    if (const int Id = Named(Name); Id >= 0) return {At(Sites[Id].X,Sites[Id].Y),Id,nullptr};
    const int Far = Named(Other);
    if (Far < 0) return {};
    const auto& P = Sites[Far];
    const char* Exit = P.Y > North ? "north" : P.Y < South-60 ? "south" : "east";
    const auto E = Exits[Exit];
    const FPoint Out = Exit[0] == 'n' ? FPoint{E.X,E.Y+44} : Exit[0] == 's' ? FPoint{E.X,E.Y-44} : FPoint{E.X+44,E.Y};
    return {At(Out.X,Out.Y),-1,Exit};
}

struct FEntry { int Place; FPoint At; int Kind; };
std::vector<FWay> Ways;
std::vector<FEntry> Gates;

void Survey()
{
    Costs();
    std::set<std::string> Used;
    int Lost = 0;
    // Great roads first, so trails join them.
    for (const char* Grade : {"road","trail"})
        for (const auto& R : Routes)
        {
            if (R.Kind != Grade) continue;
            std::vector<float> Guide(N,Far);
            Trace(Guide,R.Guide,1000);
            for (std::size_t K = 1; K+1 < R.Stops.size(); ++K)
            {
                const auto A = Stop(R.Stops[K],R.Stops[K+1]), B = Stop(R.Stops[K+1],R.Stops[K]);
                if (A.Cell < 0 || B.Cell < 0 || A.Cell == B.Cell) continue;
                for (const auto& S : {A,B})
                    if (S.Exit) Used.insert(S.Exit);
                if (!Lay(A.Cell,B.Cell,R.Kind == "road" ? Road : Trail,&Guide))
                {
                    std::printf("no way %s to %s\n",R.Stops[K].c_str(),R.Stops[K+1].c_str());
                    ++Lost;
                }
            }
        }
    // Anywhere still off the network gets a trail to its nearest neighbour on it, if the land allows.
    for (std::size_t I = 0; I < Sites.size(); ++I)
    {
        if (Trod[At(Sites[I].X,Sites[I].Y)]) continue;
        std::vector<std::pair<double,int>> Order;
        for (std::size_t J = 0; J < Sites.size(); ++J)
            if (J != I && Trod[At(Sites[J].X,Sites[J].Y)]) Order.push_back({std::hypot(Sites[I].X-Sites[J].X,Sites[I].Y-Sites[J].Y),int(J)});
        std::sort(Order.begin(),Order.end());
        bool Done = false;
        for (int T = 0; T < 3 && T < int(Order.size()) && !Done; ++T)
            Done = Order[T].first < 5000 && Lay(At(Sites[I].X,Sites[I].Y),At(Sites[Order[T].second].X,Sites[Order[T].second].Y),Trail,nullptr);
        if (!Done) std::printf("off the roads: %s\n",Sites[I].Name.c_str());
    }
    std::printf("%zu road cells, %d legs without a way\n",Edges.size(),Lost);

    std::map<int,std::vector<int>> Links;
    for (const auto& [E,Kind] : Edges)
    {
        Links[E.first].push_back(E.second);
        Links[E.second].push_back(E.first);
    }
    std::map<int,const char*> Ends;
    for (const auto& Name : {"north","south","east"})
    {
        const auto E = Exits[Name];
        Ends[At(E.X+(Name[0] == 'e' ? 44 : 0),E.Y+(Name[0] == 'n' ? 44 : Name[0] == 's' ? -44 : 0))] = Name;
    }
    std::map<int,int> Hearts;
    for (std::size_t I = 0; I < Sites.size(); ++I) Hearts[At(Sites[I].X,Sites[I].Y)] = int(I);
    auto Kind = [&](int A, int B) { return Edges[{std::min(A,B),std::max(A,B)}]; };
    auto Node = [&](int K) {
        const auto& L = Links[K];
        return L.size() != 2 || Hearts.count(K) || Ends.count(K) || Kind(K,L[0]) != Kind(K,L[1]);
    };
    auto Spot = [&](int K) {
        FPoint P{CX(K%W),CY(K/W),0};
        if (const auto H = Hearts.find(K); H != Hearts.end()) P = {Sites[H->second].X,Sites[H->second].Y,Sites[H->second].Z};
        else P.Z = std::max(.4,World.Coarse(P.X,P.Y));
        return P;
    };
    std::set<std::pair<int,int>> Seen;
    for (const auto& [Start,Next] : Links)
    {
        if (!Node(Start)) continue;
        for (int Second : Next)
        {
            if (Seen.count({Start,Second})) continue;
            std::vector<int> Run{Start,Second};
            while (!Node(Run.back()))
            {
                const auto& L = Links[Run.back()];
                Run.push_back(L[0] == Run[Run.size()-2] ? L[1] : L[0]);
            }
            Seen.insert({Run[0],Run[1]});
            Seen.insert({Run[Run.size()-1],Run[Run.size()-2]});
            FLine Line;
            for (int K : Run) Line.push_back(Spot(K));
            for (int T = 0; T < 26; ++T)
            {
                auto Old = Line;
                for (std::size_t K = 1; K+1 < Line.size(); ++K)
                    Line[K].X = (Old[K-1].X+Old[K+1].X+Old[K].X*2)/4, Line[K].Y = (Old[K-1].Y+Old[K+1].Y+Old[K].Y*2)/4;
            }
            auto Lead = [&](int K, bool Front) {
                const auto E = Ends.find(K);
                if (E == Ends.end()) return;
                const auto P = Exits[E->second];
                const double OX = E->second[0] == 'e' ? 1 : 0, OY = E->second[0] == 'n' ? 1 : E->second[0] == 's' ? -1 : 0;
                auto& End = Front ? Line.front() : Line.back();
                End = {P.X+OX*44,P.Y+OY*44,P.Z};
                const FLine Pre{P,{P.X+OX*14,P.Y+OY*14,P.Z},{P.X+OX*28,P.Y+OY*28,P.Z}};
                if (Front) Line.insert(Line.begin(),Pre.begin(),Pre.end());
                else Line.insert(Line.end(),Pre.rbegin(),Pre.rend());
            };
            Lead(Run.front(),true);
            Lead(Run.back(),false);
            Line = Resample(Line,8);
            FWay Way;
            Way.Kind = Kind(Run[0],Run[1]);
            Way.Half = Way.Kind == Road ? 2.6 : 1.3;
            Way.Line = Line;
            Ways.push_back(Way);
        }
    }
}
/** Trims roads at the edge of settled places and remembers where they come in. */
void Trim()
{
    std::vector<FWay> Out;
    for (auto& R : Ways)
    {
        FWay Now;
        Now.Kind = R.Kind;
        Now.Half = R.Half;
        auto Home = [&](const FPoint& P) {
            for (std::size_t I = 0; I < Sites.size(); ++I)
            {
                const auto& S = Sites[I];
                if (std::hypot(P.X-S.X,P.Y-S.Y) < S.Radius) return int(I);
            }
            return -1;
        };
        int Was = Home(R.Line.front());
        for (const auto& P : R.Line)
        {
            const int Is = Home(P);
            if (Is < 0)
            {
                if (Now.Line.empty() && Was >= 0) Gates.push_back({Was,P,R.Kind});
                Now.Line.push_back(P);
            }
            else if (Now.Line.size())
            {
                Gates.push_back({Is,Now.Line.back(),R.Kind});
                if (Now.Line.size() > 1) Out.push_back(Now);
                Now.Line.clear();
            }
            Was = Is;
        }
        if (Now.Line.size() > 1) Out.push_back(Now);
    }
    Ways = Out;
    for (const auto& G : Gates)
        for (auto& R : Ways)
            for (auto* P : {&R.Line.front(),&R.Line.back()})
                if (std::hypot(P->X-G.At.X,P->Y-G.At.Y) < .5) P->Z = Sites[G.Place].Z;
}
double RiverGap(double X, double Y)
{
    double Best = 1e9;
    for (const auto& R : Rivers)
        for (std::size_t K = 0; K+1 < R.size(); ++K)
            if (std::abs(R[K].X-X) < 80 && std::abs(R[K].Y-Y) < 80) Best = std::min(Best,Segment(X,Y,R[K],R[K+1]));
    return Best-6;
}
/** Gives every road an easy gradient and lifts it over rivers. */
void Grade()
{
    std::vector<FWay> Out;
    int Bridges = 0;
    double Worst = 0;
    // Crossroads keep one height between all the roads that meet there.
    for (auto& R : Ways)
    {
        auto& L = R.Line;
        const int Count = int(L.size());
        std::vector<double> Want(Count), Gap(Count,99);
        std::vector<bool> Held(Count);
        for (int K = 0; K < Count; ++K)
        {
            Want[K] = std::max(.5,World.Coarse(L[K].X,L[K].Y));
            if (Stream[At(L[K].X,L[K].Y)] < 90) Gap[K] = RiverGap(L[K].X,L[K].Y);
            if (Gap[K] < 4) Want[K] = 1.5, Held[K] = true;
        }
        Held[0] = Held[Count-1] = true;
        const double A = L[0].Z, B = L[Count-1].Z;
        for (int K = 0; K < Count; ++K) L[K].Z = Held[K] ? Want[K] : Want[K];
        L[0].Z = A;
        L[Count-1].Z = B;
        for (int T = 0; T < 260; ++T)
            for (int K = 1; K+1 < Count; ++K)
                if (!Held[K]) L[K].Z = .94*(L[K-1].Z+L[K+1].Z)/2+.06*Want[K];
        for (int K = 0; K+1 < Count; ++K)
            Worst = std::max(Worst,std::abs(L[K+1].Z-L[K].Z)/std::max(1.,std::hypot(L[K+1].X-L[K].X,L[K+1].Y-L[K].Y)));
        FWay Now{R.Kind,R.Half,{}};
        for (int K = 0; K < Count;)
        {
            Now.Line.push_back(L[K]);
            int E = K;
            while (E+1 < Count && std::min(Gap[E],Gap[E+1]) < 1.5) ++E;
            if (E > K && K+1 < Count)
            {
                if (Now.Line.size() > 1) Out.push_back(Now);
                Out.push_back({Bridge,2.5,{L[K],L[E]}});
                ++Bridges;
                Now.Line.clear();
                K = E;
                if (K == Count-1) break;
                continue;
            }
            ++K;
        }
        if (Now.Line.size() > 1) Out.push_back(Now);
    }
    Ways = Out;
    double Long = 0;
    for (const auto& R : Ways)
        for (std::size_t K = 0; K+1 < R.Line.size(); ++K) Long += std::hypot(R.Line[K+1].X-R.Line[K].X,R.Line[K+1].Y-R.Line[K].Y);
    std::printf("%zu ways, %.0f km, %d bridges, steepest %.2f\n",Ways.size(),Long/1000,Bridges,Worst);
}
void Shoulders()
{
    std::vector<float> Low(N,Far), High(N,-Far);
    for (const auto& R : Ways)
        for (std::size_t K = 0; K+1 < R.Line.size(); ++K)
        {
            const auto &A = R.Line[K], &B = R.Line[K+1];
            for (int J = IY(std::min(A.Y,B.Y)-70); J <= IY(std::max(A.Y,B.Y)+70); ++J)
                for (int I = IX(std::min(A.X,B.X)-70); I <= IX(std::max(A.X,B.X)+70); ++I)
                {
                    double T;
                    const double L = Segment(CX(I),CY(J),A,B,&T);
                    if (L > 70) continue;
                    const double Z = A.Z+(B.Z-A.Z)*T, Room = std::max(0.,L-8)*.55+(L > 50 ? (L-50)*2 : 0);
                    Low[J*W+I] = std::min(Low[J*W+I],float(Z+Room));
                    High[J*W+I] = std::max(High[J*W+I],float(Z-Room));
                }
        }
    for (int K = 0; K < N; ++K)
        if (Low[K] < Far && Coast[K] > 0 && Stream[K] > 24) Ground[K] = std::clamp(Ground[K],std::min(High[K],Low[K]),std::max(High[K],Low[K]));
}
std::vector<std::uint8_t> Climate()
{
    std::vector<std::uint8_t> Out(N);
    struct FMark { double X, Y; int Biome; double Pull; };
    std::vector<FMark> Marks;
    for (const auto& P : Sites) Marks.push_back({P.X,P.Y,P.Biome,P.Radius*2.});
    for (int X = West; X <= East; X += 120)
        for (int Y : {South,60,North}) Marks.push_back({double(X),double(Y),Y == North ? Dalewood : Meadow,220});
    for (int K = 0; K < N; ++K)
    {
        const double X = CX(K%W), Y = CY(K/W);
        const double WX = X+420*Fractal(X/1100,Y/1100,50,4), WY = Y+420*Fractal(X/1100,Y/1100,55,4);
        double Best = 1e18;
        for (const auto& M : Marks)
        {
            const double L = std::hypot(WX-M.X,WY-M.Y)-M.Pull;
            if (L < Best) Best = L, Out[K] = std::uint8_t(M.Biome);
        }
    }
    // Each place keeps its own ground.
    for (const auto& P : Sites)
        for (int J = IY(P.Y-P.Radius*1.6); J <= IY(P.Y+P.Radius*1.6); ++J)
            for (int I = IX(P.X-P.Radius*1.6); I <= IX(P.X+P.Radius*1.6); ++I)
                if (std::hypot(CX(I)-P.X,CY(J)-P.Y) < P.Radius*1.5) Out[J*W+I] = std::uint8_t(P.Biome);
    return Out;
}
/** Land reachable on foot. Bridges join the banks of a river. */
std::vector<int> Shores()
{
    std::vector<int> Group(N,-1);
    int Next = 0;
    auto Dry = [](int K) { return Ground[K] >= Water+.2 || Trod[K]; };
    for (int S = 0; S < N; ++S)
    {
        if (Group[S] >= 0 || !Dry(S)) continue;
        std::vector<int> Open{S};
        Group[S] = Next;
        while (!Open.empty())
        {
            const int K = Open.back();
            Open.pop_back();
            for (int Q = 0; Q < 8; ++Q)
            {
                const int I = K%W+DX[Q], J = K/W+DY[Q], M = J*W+I;
                if (I < 0 || J < 0 || I >= W || J >= D || Group[M] >= 0 || !Dry(M)) continue;
                Group[M] = Next;
                Open.push_back(M);
            }
        }
        ++Next;
    }
    return Group;
}

int main(int Count, char** Args)
{
    if (Count < 3) return 2;
    const std::string Folder = Args[2];
    if (!Read(Args[1],Folder)) return std::puts("Could not read the atlas or the vale's edge"), 1;
    Shorelines();
    Measure();
    Reroute();
    for (auto& R : Rivers) R = Soften(R,2);
    Raise();
    Layout();
    Mouths();
    Shape();
    Level();
    World.Width = W;
    World.Depth = D;
    World.Cell = Cell;
    World.X0 = X0;
    World.Y0 = Y0;
    auto Store = [] {
        World.Heights.resize(N);
        for (int K = 0; K < N; ++K) World.Heights[K] = std::int16_t(std::lround(std::clamp(Ground[K]*100.,-32000.,32000.)));
    };
    Store();
    Survey();
    Trim();
    Grade();
    Shoulders();
    Store();
    const auto Biomes = Climate();
    const auto Group = Shores();
    std::map<int,std::vector<int>> Shared;
    for (std::size_t I = 0; I < Sites.size(); ++I) Shared[Group[At(Sites[I].X,Sites[I].Y)]].push_back(int(I));
    std::vector<std::pair<int,int>> Ferries;
    for (const auto& [G,Ids] : Shared)
    {
        bool Harbour = false;
        for (int I : Ids) Harbour |= Sites[I].Water;
        if (Harbour || G == Group[At(Exits["east"].X+60,Exits["east"].Y)]) continue;
        // The place nearest a port keeps the boat.
        std::array<double,3> Best{1e18,0,0};
        for (int I : Ids)
            for (std::size_t J = 0; J < Sites.size(); ++J)
                if (Sites[J].Water)
                    Best = std::min(Best,{std::hypot(Sites[I].X-Sites[J].X,Sites[I].Y-Sites[J].Y),double(I),double(J)});
        Sites[int(Best[1])].Island = true;
        Ferries.push_back({int(Best[1]),int(Best[2])});
    }
    {
        std::ofstream Out(Folder+"/land.bin",std::ios::binary);
        const float Head[6] = {float(W),float(D),float(Cell),float(X0),float(Y0),0};
        Out.write(reinterpret_cast<const char*>(Head),sizeof(Head));
        Out.write(reinterpret_cast<const char*>(World.Heights.data()),N*2);
        Out.write(reinterpret_cast<const char*>(Biomes.data()),N);
    }
    auto File = [&](const char* Name) { return std::fopen((Folder+"/"+Name).c_str(),"w"); };
    if (auto* Out = File("ways.txt"))
    {
        auto Row = [&](const FWay& R) {
            std::fprintf(Out,"way %d %.1f",R.Kind,R.Half);
            for (const auto& P : R.Line) std::fprintf(Out," %.1f %.1f %.2f",P.X,P.Y,P.Z);
            std::fputc('\n',Out);
        };
        for (const auto& R : Ways) Row(R);
        for (const auto& R : Rivers)
        {
            FLine L = Resample(R,14);
            for (auto& P : L) P.Z = Water;
            Row({River,6,L});
        }
        std::fclose(Out);
    }
    if (auto* Out = File("places.txt"))
    {
        for (const auto& P : Sites)
            std::fprintf(Out,"place %d %d %d %d %d %.0f %.0f %.2f %.0f %.3f %d %s\n",P.Kind,P.Realm,P.Biome,P.Low,P.High,P.X,P.Y,P.Z,P.Radius,P.Sea,P.Island,P.Name.c_str());
        for (const auto& G : Gates) std::fprintf(Out,"gate %d %.1f %.1f %d\n",G.Place,G.At.X,G.At.Y,G.Kind);
        std::fclose(Out);
    }
    if (auto* Out = File("links.txt"))
    {
        for (const auto& L : Links)
            if (Named(L.Stops[1]) >= 0 && Named(L.Stops[2]) >= 0)
                for (std::size_t K = 1; K+1 < L.Stops.size(); ++K)
                    std::fprintf(Out,"%s %d %d %s\n",L.Kind.c_str(),Named(L.Stops[K]),Named(L.Stops[K+1]),L.Stops[0].c_str());
        for (const auto& [A,B] : Ferries) std::fprintf(Out,"ferry %d %d Ferry\n",A,B);
        std::fclose(Out);
    }
    double Tallest = 0, Moved = 0;
    for (float H : Ground) Tallest = std::max(Tallest,double(H));
    for (const auto& P : Sites)
    {
        const double L = std::hypot(P.X-P.AtX,P.Y-P.AtY);
        Moved = std::max(Moved,L);
        const int K = At(P.X,P.Y);
        if (L > 330 || Stream[K] < P.Radius || (!P.Water && Coast[K] < P.Radius) || Ground[K] < Water+.6)
            std::printf("look at %s: moved %.0f, coast %.0f, river %.0f, height %.1f\n",P.Name.c_str(),L,Coast[K],Stream[K],Ground[K]);
    }
    std::printf("%zu groups of places, %zu ferries, %.0f m at the highest, furthest move %.0f m\n",Shared.size(),Ferries.size(),Tallest,Moved);
}
