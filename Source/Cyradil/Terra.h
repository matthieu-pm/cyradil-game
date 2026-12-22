#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

/** The land outside the vale. Everything is in metres east (X) and north (Y) of Briarwell's well. */
namespace Terra
{
constexpr double Unit = 19;
constexpr double Water = -.78;
/** Tiles match the vale's own, so the two grids meet along its edge. */
constexpr int Tile = 48;
constexpr int West = -480, East = 240, South = -240, North = 288;
constexpr bool InVale(double X, double Y) { return X > West && X < East && Y > South && Y < North; }
constexpr double FromAtlasX(double A) { return (A-295)*Unit; }
constexpr double FromAtlasY(double A) { return (261-A)*Unit; }

enum EBiome {
    Meadow, Orchard, Dalewood, Steppe, Taiga, Snow, Ice, Vineyard, Cedar, Maple, Desert, Oasis, Mangrove,
    Savanna, Glasswood, Moss, Volcanic, Heath, Reef, BiomeCount
};
inline constexpr const char* BiomeNames[BiomeCount] = {
    "Meadow","Orchard","Dalewood","Steppe","Taiga","Snow","Ice","Vineyard","Cedar","Maple","Desert","Oasis","Mangrove",
    "Savanna","Glasswood","Moss","Volcanic","Heath","Reef"
};
enum EKind {
    Home, Capital, Town, Port, Village, Fort, Guild, QuestCamp, Mine, Dungeon, Den, Boss, Ruin, Shrine, Secret, Pass, Wild, KindCount
};
inline constexpr const char* KindNames[KindCount] = {
    "home","capital","town","port","village","fort","guild","quest","mine","dungeon","monster","boss","ruin","shrine","secret","pass","wild"
};
constexpr bool Settled(int Kind) { return Kind == Capital || Kind == Town || Kind == Port || Kind == Village; }
enum EWay { Trail, Road, Paved, Alley, Bridge, River, Canal, WayCount };
constexpr bool Wet(int Way) { return Way == River || Way == Canal; }

inline double Ramp(double V, double A, double B)
{
    const double T = std::clamp((V-A)/(B-A),0.,1.);
    return T*T*(3-2*T);
}
constexpr std::uint32_t Hash(int X, int Y, int Salt = 0)
{
    std::uint32_t H = std::uint32_t(X)*374761393u+std::uint32_t(Y)*668265263u+std::uint32_t(Salt)*2246822519u;
    H = (H^(H>>13))*1274126177u;
    return H^(H>>16);
}
constexpr double Chance(int X, int Y, int Salt = 0) { return Hash(X,Y,Salt)/4294967296.; }
/** Smooth noise from -1 to 1. */
inline double Noise(double X, double Y, int Salt = 0)
{
    const double FX = std::floor(X), FY = std::floor(Y);
    const int I = int(FX), J = int(FY);
    const double U = Ramp(X-FX,0,1), V = Ramp(Y-FY,0,1);
    const double A = Chance(I,J,Salt), B = Chance(I+1,J,Salt), C = Chance(I,J+1,Salt), D = Chance(I+1,J+1,Salt);
    return 2*(A+(B-A)*U+(C-A)*V+(A-B-C+D)*U*V)-1;
}

struct FPoint { double X = 0, Y = 0, Z = 0; };
struct FWay
{
    int Kind = Road;
    /** Half its breadth. */
    double Half = 2;
    std::vector<FPoint> Line;
};
struct FPlace
{
    std::string Name;
    int Kind = 0, Realm = 0, Biome = 0, Low = 1, High = 1;
    double X = 0, Y = 0, Z = 0, Radius = 0;
    /** Bearing of open water from a port, in radians from east. */
    double Sea = 0;
    /** Reached only by boat. */
    bool Island = false;
};
/** Where a road comes in at the edge of a place. */
struct FGate { int Place = 0; double X = 0, Y = 0; int Kind = Road; };
struct FSample
{
    double Height = 0;
    /** Metres past the edge of the nearest road, up to 99. */
    double Gap = 99;
    int Way = -1;
    double Bank = 99;
    /** Along the nearest river and across it from its middle, in metres. */
    double Along = 0, Across = 0;
    int Place = -1;
    /** 0 at a place's heart, 1 at its rim and beyond. */
    double Rim = 1;
};

struct FWorld
{
    int Width = 0, Depth = 0;
    double Cell = 16, X0 = 0, Y0 = 0;
    std::vector<std::int16_t> Heights;
    std::vector<std::uint8_t> Biomes;
    std::vector<FPlace> Places;
    std::vector<FWay> Ways;
    std::vector<FGate> Gates;
    std::vector<double> Rim[4];

    struct FPiece { int Way, At; };
    static constexpr int Bucket = 32, Reach = 24;
    std::unordered_map<std::int64_t,std::vector<FPiece>> Buckets;
    std::unordered_map<std::int64_t,std::vector<int>> Near;
    static std::int64_t Key(int X, int Y) { return (std::int64_t(X)<<32)^std::uint32_t(Y); }
    static int Slot(double V, int Size) { return int(std::floor(V/Size)); }

    void Index(int Id)
    {
        const auto& W = Ways[Id];
        const double Pad = W.Half+(W.Kind == River ? 60 : Reach);
        for (int I = 0; I+1 < int(W.Line.size()); ++I)
        {
            const auto &A = W.Line[I], &B = W.Line[I+1];
            for (int X = Slot(std::min(A.X,B.X)-Pad,Bucket); X <= Slot(std::max(A.X,B.X)+Pad,Bucket); ++X)
                for (int Y = Slot(std::min(A.Y,B.Y)-Pad,Bucket); Y <= Slot(std::max(A.Y,B.Y)+Pad,Bucket); ++Y)
                    Buckets[Key(X,Y)].push_back({Id,I});
        }
    }
    void IndexPlaces()
    {
        Near.clear();
        for (int I = 0; I < int(Places.size()); ++I)
        {
            const auto& P = Places[I];
            if (P.Radius <= 0) continue;
            const double Pad = P.Radius*1.7+30;
            for (int X = Slot(P.X-Pad,256); X <= Slot(P.X+Pad,256); ++X)
                for (int Y = Slot(P.Y-Pad,256); Y <= Slot(P.Y+Pad,256); ++Y) Near[Key(X,Y)].push_back(I);
        }
    }

    double Raw(int I, int J) const
    {
        return Heights[std::clamp(J,0,Depth-1)*Width+std::clamp(I,0,Width-1)]*.01;
    }
    /** The coarse map, smoothed so its cells never show. */
    double Coarse(double X, double Y) const
    {
        const double U = (X-X0)/Cell, V = (Y-Y0)/Cell;
        const int I = int(std::floor(U)), J = int(std::floor(V));
        auto Weights = [](double T, double (&W)[4]) {
            W[0] = (1-T)*(1-T)*(1-T)/6;
            W[1] = (3*T*T*T-6*T*T+4)/6;
            W[2] = (-3*T*T*T+3*T*T+3*T+1)/6;
            W[3] = T*T*T/6;
        };
        double A[4], B[4], Sum = 0;
        Weights(U-I,A);
        Weights(V-J,B);
        for (int M = 0; M < 4; ++M)
            for (int N = 0; N < 4; ++N) Sum += A[N]*B[M]*Raw(I+N-1,J+M-1);
        return Sum;
    }
    int BiomeAt(double X, double Y) const
    {
        const double Wide = 14;
        const int I = std::clamp(int((X+Noise(X/9,Y/9,71)*Wide-X0)/Cell),0,Width-1);
        const int J = std::clamp(int((Y+Noise(X/9,Y/9,72)*Wide-Y0)/Cell),0,Depth-1);
        return Biomes.empty() ? 0 : Biomes[J*Width+I];
    }
    /** Height of the vale's edge nearest a point outside it, and how far away it is. */
    double Edge(double X, double Y, double& Away) const
    {
        const double CX = std::clamp(X,double(West),double(East)), CY = std::clamp(Y,double(South),double(North));
        Away = std::hypot(X-CX,Y-CY);
        if (Rim[0].empty()) return 0;
        const bool Sides = CX == West || CX == East;
        const int Side = CY == South ? 0 : CY == North ? 1 : CX == West ? 2 : 3;
        const double T = (Side < 2 ? CX-West : CY-South)/2;
        (void)Sides;
        const auto& Row = Rim[Side];
        const int I = std::clamp(int(T),0,int(Row.size())-2);
        return Row[I]+(Row[I+1]-Row[I])*(T-I);
    }

    /** Ground height with rivers cut, roads graded and places levelled. */
    FSample At(double X, double Y, bool Detail = true) const
    {
        FSample S;
        double H = Coarse(X,Y), Level = 0, Flat = 0;
        if (const auto Found = Near.find(Key(Slot(X,256),Slot(Y,256))); Found != Near.end())
            for (int Id : Found->second)
            {
                const auto& P = Places[Id];
                const double D = std::hypot(X-P.X,Y-P.Y)/P.Radius;
                if (D < S.Rim || (S.Place < 0 && D < 1.7))
                {
                    S.Rim = std::min(1.,D);
                    S.Place = Id;
                }
                const bool Loose = P.Kind == Den || P.Kind == Wild || P.Kind == Boss;
                const double Wide = P.Kind == Port ? 1.25 : 1.7;
                const double Hold = (1-Ramp(D,1,Wide))*(Loose ? .75 : 1);
                if (Hold > Flat)
                {
                    Flat = Hold;
                    Level = P.Z;
                }
            }
        // A port's seaward half keeps its shore.
        if (S.Place >= 0 && Places[S.Place].Kind == Port && H < Water+1.4)
            Flat *= Ramp(H,Water+.2,Water+1.4);
        H += (Level-H)*Flat;
        double Stream = 99, Cut = 99, Grade = 0, Road = 99;
        if (const auto Found = Buckets.find(Key(Slot(X,Bucket),Slot(Y,Bucket))); Found != Buckets.end())
            for (const auto& Piece : Found->second)
            {
                const auto& W = Ways[Piece.Way];
                const auto &A = W.Line[Piece.At], &B = W.Line[Piece.At+1];
                const double UX = B.X-A.X, UY = B.Y-A.Y, L = UX*UX+UY*UY;
                const double T = L > 0 ? std::clamp(((X-A.X)*UX+(Y-A.Y)*UY)/L,0.,1.) : 0;
                const double Gap = std::hypot(X-A.X-UX*T,Y-A.Y-UY*T)-W.Half;
                if (W.Kind == River)
                {
                    if (Gap >= Stream) continue;
                    Stream = Gap;
                    S.Along = Piece.At*14+T*std::sqrt(L);
                    S.Across = (UX*(Y-A.Y)-UY*(X-A.X) < 0 ? -1 : 1)*(Gap+W.Half);
                }
                else if (W.Kind == Canal) Cut = std::min(Cut,Gap);
                else if (Gap < Road)
                {
                    Road = Gap;
                    S.Way = W.Kind;
                    Grade = A.Z+(B.Z-A.Z)*T;
                }
            }
        if (S.Way >= 0 && S.Way != Bridge && Road < 30 && X > West-30 && X < East+30 && Y > South-30 && Y < North+30)
        {
            // Roads narrow to the vale's own breadth where they enter it.
            const double Off = std::hypot(X-std::clamp(X,double(West),double(East)),Y-std::clamp(Y,double(South),double(North)));
            Road += .7*(1-Ramp(Off,0,28));
        }
        S.Gap = Road;
        S.Bank = std::min(Stream,Cut);
        if (Cut < Stream) S.Across = 0;
        if (Detail)
        {
            double Rough = (1-Flat)*Ramp(Road,0,18)*Ramp(Stream,2,30)*Ramp(H,Water+.6,Water+4);
            if (Rough > 0) H += Rough*(1.1*Noise(X/31,Y/31,5)+.5*Noise(X/12,Y/12,6)+Ramp(H,30,90)*3.2*Noise(X/23,Y/23,7));
        }
        double Away;
        const double Rise = Edge(X,Y,Away);
        if (Away < 90) H = Rise+(H-Rise)*Ramp(Away,0,90);
        if (S.Way >= 0 && S.Way != Bridge)
        {
            const double Shoulder = 5+std::abs(H-Grade)*1.5;
            H += (Grade-H)*(1-Ramp(Road,.3,std::min(double(Reach)-1,Shoulder)));
        }
        if (Stream < 60)
        {
            const double Lip = Water+.75;
            if (H > Lip) H = Lip+(H-Lip)*Ramp(Stream,-1,S.Way == Bridge && Road < 6 ? 5 : 26);
            H -= 2.1*Ramp(-Stream,-1.6,3.4);
        }
        if (Cut < .5) H += (Water-1.6-H)*Ramp(-Cut,-.4,.4);
        // Rivers and roads carry on to the very edge, where the two grounds must match.
        if (Away < 10) H = Rise+(H-Rise)*Ramp(Away,0,10);
        S.Height = H;
        return S;
    }
    double Height(double X, double Y) const { return At(X,Y).Height; }

    /** Reads land.bin: a header of six floats, then heights in centimetres and one biome per cell. */
    bool ReadLand(const std::uint8_t* Data, std::size_t Size)
    {
        float Head[6];
        if (Size < sizeof(Head)) return false;
        std::memcpy(Head,Data,sizeof(Head));
        Width = int(Head[0]);
        Depth = int(Head[1]);
        Cell = Head[2];
        X0 = Head[3];
        Y0 = Head[4];
        const std::size_t N = std::size_t(Width)*Depth;
        if (Width < 4 || Depth < 4 || Size != sizeof(Head)+N*3) return false;
        Heights.resize(N);
        Biomes.resize(N);
        std::memcpy(Heights.data(),Data+sizeof(Head),N*2);
        std::memcpy(Biomes.data(),Data+sizeof(Head)+N*2,N);
        return true;
    }
    /** Reads places, ways and the vale's edge from text. Later files add to earlier ones. */
    bool ReadText(const std::string& Text)
    {
        std::istringstream In(Text);
        std::string Row, Word;
        while (std::getline(In,Row))
        {
            std::istringstream Words(Row);
            if (!(Words >> Word)) continue;
            if (Word == "place")
            {
                FPlace P;
                Words >> P.Kind >> P.Realm >> P.Biome >> P.Low >> P.High >> P.X >> P.Y >> P.Z >> P.Radius >> P.Sea >> P.Island;
                std::getline(Words >> std::ws,P.Name);
                Places.push_back(P);
            }
            else if (Word == "way")
            {
                FWay W;
                Words >> W.Kind >> W.Half;
                for (FPoint P; Words >> P.X >> P.Y >> P.Z;) W.Line.push_back(P);
                if (W.Line.size() < 2) return false;
                Ways.push_back(W);
            }
            else if (Word == "gate")
            {
                FGate G;
                Words >> G.Place >> G.X >> G.Y >> G.Kind;
                Gates.push_back(G);
            }
            else if (Word == "rim")
            {
                int Side;
                Words >> Side;
                Rim[Side].clear();
                for (double V; Words >> V;) Rim[Side].push_back(V);
            }
        }
        return true;
    }
    void Finish()
    {
        Buckets.clear();
        for (int I = 0; I < int(Ways.size()); ++I) Index(I);
        IndexPlaces();
    }
    int Find(const std::string& Name) const
    {
        for (int I = 0; I < int(Places.size()); ++I)
            if (Places[I].Name == Name) return I;
        return -1;
    }
};
}
