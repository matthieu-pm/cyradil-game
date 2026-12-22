#pragma once

#include "Terra.h"

#include <functional>
#include <map>

/** Lays out every place outside the vale from its realm's building kit. Metres east (X) and north (Y). */
namespace Burg
{
using namespace Terra;

inline constexpr const char* Realms[] = {"Vale","Rime","Osric","Toll","Enshu","Ur","Kai","Amat","Nai","Sula","Keld"};
constexpr int RealmCount = 11;

struct FSolid { double N = 0, E = 0, Up = 0, HalfN = 0, HalfE = 0, HalfUp = 0; };
struct FPart
{
    double Deep = 8, Wide = 9, High = 6, DoorN = -4, DoorE = 0;
    /** What stops a walker, from the kit; empty means the whole piece. */
    std::vector<FSolid> Solids = {};
};
using FKit = std::map<std::string,FPart>;

/** A piece of a realm's kit, or of the shared set of camps, mines and ruins when Sites is set. Yaw turns north towards east. */
struct FPiece { std::string Name; double X = 0, Y = 0, Yaw = 0; bool Sites = false; };
/** Somewhere for a person, creature or thing: door, folk, guard, den, elite, boss, chest, node, enter, giver, dock, board. */
struct FMark { std::string Kind; double X = 0, Y = 0, Yaw = 0; int Tag = 0; };
struct FPlan
{
    std::vector<FPiece> Pieces;
    std::vector<FWay> Ways;
    std::vector<FMark> Marks;
    double Plaza = 0;
};

inline FKit ReadKit(const std::string& Text)
{
    FKit Kit;
    std::istringstream In(Text);
    for (std::string Row, Word, Name; std::getline(In,Row);)
    {
        std::istringstream Words(Row);
        FPart P;
        if (!(Words >> Word >> Name)) continue;
        if (Word == "box")
        {
            FSolid S;
            Words >> S.N >> S.E >> S.Up >> S.HalfN >> S.HalfE >> S.HalfUp;
            for (double* V : {&S.N,&S.E,&S.Up,&S.HalfN,&S.HalfE,&S.HalfUp}) *V *= .01;
            Kit[Name].Solids.push_back(S);
        }
        if (Word != "piece" || !(Words >> P.Deep >> P.Wide >> P.High)) continue;
        Words >> P.DoorN >> P.DoorE;
        for (double* V : {&P.Deep,&P.Wide,&P.High,&P.DoorN,&P.DoorE}) *V *= .01;
        P.Solids = std::move(Kit[Name].Solids);
        Kit[Name] = P;
    }
    return Kit;
}

/** The size of a piece, or a fair guess for one its kit leaves out. */
inline const FPart& Find(const FKit& Kit, const std::string& Name)
{
    if (const auto Found = Kit.find(Name); Found != Kit.end()) return Found->second;
    static const std::vector<std::pair<const char*,FPart>> Guess = {
        {"WallTower",{4,4,7}},{"Wall",{1.2,8,4}},{"Gate",{3,8,7}},{"Lamp",{.5,.5,3}},{"Fence",{.3,4,1}},{"Prop",{1.6,1.6,1.5}},{"Stall",{2.4,3,3}},
        {"Court",{28,38,18,-14}},{"Hall",{16,22,12,-8}},{"Landmark",{9,9,16}},{"Tower",{7,7,14,-3.5}},{"Well",{3,3,3}},{"Inn",{10,14,9,-5}},{"Dock",{8,4,2}},
        {"Bridge",{5,10,1}},{"House",{8,9,6,-4}},{"Shop",{8,9,6,-4}},{"Tent",{4,4,3}},{"Campfire",{1.6,1.6,1}},{"MineMouth",{6,10,6,-3}},{"MineRig",{5,5,9}},
        {"Dungeon",{7,11,8,-3.5}},{"Outpost",{8,10,7,-4}},{"Banner",{.8,.8,5}},{"Hatch",{2,2,.5}},{"Column",{1,1,4}},{"Stele",{1,1.5,3}},{"StandingStone",{1.6,1.6,4}},
        {"Statue",{2,2,4}},{"Ruin",{6,7,5}},{"Rubble",{2.5,2.5,1}},{"Shrine",{4,4,4}},{"PassGate",{2,8,6}},{"Lookout",{4,4,8}},{"Nest",{5,5,2}},{"Aqueduct",{3,10,9}},
        {"SaltPan",{6,6,.3}},{"Wreck",{8,20,6}},{"Noon",{10,14,12}},{"Fell",{10,14,14}},{"Rain",{10,14,14}},{"Mile",{10,14,14}},{"Break",{10,14,10}},{"",{1.8,1.8,1.5}}
    };
    for (const auto& [Word,Part] : Guess)
        if (Name.rfind(Word,0) == 0) return Part;
    return Guess.back().second;
}

struct FStyle
{
    /** Distance between lanes, gap between neighbours and half a lane's breadth. */
    double Pitch, Gap, Half;
    int Lane, Main;
    bool Walled;
};
inline constexpr FStyle Styles[RealmCount] = {
    {20,2.6,1.9,Road,Paved,true},{22,1.2,1.8,Road,Paved,true},{22,2,1.8,Alley,Paved,true},{19,1.6,1.8,Alley,Paved,true},
    {23,5,1.7,Road,Paved,true},{17,.8,1.3,Alley,Paved,true},{19,1,1.9,Paved,Paved,true},{22,4,1.5,Trail,Road,false},
    {24,3,2,Road,Road,false},{19,1.4,1.6,Alley,Paved,true},{21,4.5,1.4,Trail,Road,false}
};

class FPlanner
{
public:
    FPlanner(const FWorld& InWorld, int InPlace, const FKit& InKit, const FKit& InSites)
        : World(InWorld), Place(InWorld.Places[InPlace]), Kit(InKit), Sites(InSites), Id(InPlace), Style(Styles[Place.Realm]), State(Hash(InPlace,Place.Realm,909)|1u)
    {
    }
    FPlan Build()
    {
        if (Place.Radius <= 0) return Plan;
        if (Settled(Place.Kind)) Settle();
        else Wilds();
        for (auto& P : Plan.Pieces) P.X += Place.X, P.Y += Place.Y;
        for (auto& M : Plan.Marks) M.X += Place.X, M.Y += Place.Y;
        for (auto& W : Plan.Ways)
            for (auto& P : W.Line) P.X += Place.X, P.Y += Place.Y, P.Z = Wet(W.Kind) ? Water : Place.Z;
        return Plan;
    }

private:
    const FWorld& World;
    const FPlace& Place;
    const FKit &Kit, &Sites;
    const int Id;
    const FStyle Style;
    std::uint32_t State;
    FPlan Plan;
    struct FRect { double X, Y, W, D, Wide = 0, Deep = 0, Turn = 0; };
    std::vector<FRect> Taken;
    struct FDot { double X, Y, Half, Slope; int Way; };
    std::vector<FDot> Dots;
    double Limit = 0, Tilt = 0;

    double Dice()
    {
        State ^= State<<13;
        State ^= State>>17;
        State ^= State<<5;
        return State/4294967296.;
    }
    double Dice(double A, double B) { return A+(B-A)*Dice(); }
    int Pick(int Count) { return std::min(Count-1,int(Dice()*Count)); }

    const FPart& Part(const std::string& Name, bool Shared = false) const
    {
        return Find(Shared ? Sites : Kit,Name);
    }
    bool Has(const std::string& Name) const { return Kit.empty() || Kit.count(Name); }
    bool Dry(double X, double Y, double Lip = .5) const
    {
        return World.At(Place.X+X,Place.Y+Y,false).Height > Lip;
    }
    /** How far the place reaches in a direction. Few towns are round. */
    double Rim(double A) const
    {
        const double C = std::cos(A), S = std::sin(A);
        if (!Settled(Place.Kind) || Place.Realm == 2) return Limit;
        if (Place.Realm == 6) return Limit*std::min(1.,.8/std::max(std::abs(C),std::abs(S)));
        return Limit*(.9+.1*Noise(C*1.7+Id*3.1,S*1.7,61)+.035*Noise(C*4+Id,S*4,62));
    }
    bool Inside(double X, double Y, double Pad = 0) const { return std::hypot(X,Y)+Pad < Rim(std::atan2(Y,X)); }
    static FRect Bounds(double X, double Y, double Wide, double Deep, double Yaw)
    {
        const double A = Yaw/57.29578, C = std::abs(std::cos(A)), S = std::abs(std::sin(A));
        // Neighbours along a tilted lane may nestle a little.
        const double Nestle = S < .35 ? .45 : 1;
        return {X,Y,Wide*C+Deep*S*Nestle,Deep*C+Wide*S*Nestle,Wide,Deep,A};
    }
    bool Free(const FRect& R, double Pad = .4, bool Streets = true) const
    {
        const double HW = R.W/2+Pad, HD = R.D/2+Pad;
        for (int S : {-1,1})
            for (int T : {-1,1})
                if (!Inside(R.X+S*HW,R.Y+T*HD)) return false;
        for (const auto& T : Taken)
            if (std::abs(R.X-T.X) < HW+T.W/2 && std::abs(R.Y-T.Y) < HD+T.D/2) return false;
        if (Streets)
        {
            const double C = std::cos(R.Turn), S = std::sin(R.Turn), Wide = (R.Wide > 0 ? R.Wide : R.W)/2+.2, Deep = (R.Deep > 0 ? R.Deep : R.D)/2+.2;
            for (const auto& D : Dots)
            {
                const double DX = D.X-R.X, DY = D.Y-R.Y;
                if (std::abs(DX)+std::abs(DY) > Wide+Deep+D.Half*3) continue;
                if (std::abs(DX*C-DY*S) < Wide+D.Half && std::abs(DX*S+DY*C) < Deep+D.Half) return false;
            }
        }
        for (double S : {-1.,0.,1.})
            for (double T : {-1.,0.,1.})
                if (!Dry(R.X+S*R.W/2,R.Y+T*R.D/2,Place.Kind == Port ? .7 : .5)) return false;
        return true;
    }
    void Put(const std::string& Name, double X, double Y, double Yaw = 0, bool Shared = false, bool Reserve = true)
    {
        Plan.Pieces.push_back({Name,X,Y,Yaw,Shared});
        if (!Reserve) return;
        const auto& P = Part(Name,Shared);
        Taken.push_back(Bounds(X,Y,P.Wide,P.Deep,Yaw));
    }
    bool Try(const std::string& Name, double X, double Y, double Yaw = 0, bool Shared = false, double Pad = .4)
    {
        const auto& P = Part(Name,Shared);
        if (!Free(Bounds(X,Y,P.Wide,P.Deep,Yaw),Pad)) return false;
        Put(Name,X,Y,Yaw,Shared);
        return true;
    }
    /** Drops a piece at the free spot nearest the wanted one. */
    bool Near(const std::string& Name, double X, double Y, double Reach, double Yaw = 0, bool Shared = false, double Pad = .4)
    {
        for (double R = 0; R <= Reach; R += 2)
            for (int K = 0, N = std::max(1,int(R*2)); K < N; ++K)
            {
                const double A = 6.2831853*K/N;
                if (Try(Name,X+R*std::cos(A),Y+R*std::sin(A),Yaw,Shared,Pad)) return true;
            }
        return false;
    }
    void Mark(const char* Kind, double X, double Y, double Yaw = 180, int Tag = 0) { Plan.Marks.push_back({Kind,X,Y,Yaw,Tag}); }

    bool Blocked(double X, double Y, double Pad) const
    {
        for (const auto& T : Taken)
            if (std::abs(X-T.X) < T.W/2+Pad && std::abs(Y-T.Y) < T.D/2+Pad) return true;
        return false;
    }
    void Street(int Kind, double Half, const std::vector<FPoint>& Line, bool Clip = true)
    {
        FWay Now{Kind,Half,{}};
        auto Flush = [&] {
            if (Now.Line.size() > 1)
            {
                const int Way = int(Plan.Ways.size());
                for (std::size_t K = 0; K+1 < Now.Line.size(); ++K)
                {
                    const auto &A = Now.Line[K], &B = Now.Line[K+1];
                    const double L = std::hypot(B.X-A.X,B.Y-A.Y);
                    const int N = std::max(1,int(L/1.5));
                    for (int S = 0; S <= N; ++S)
                        Dots.push_back({A.X+(B.X-A.X)*S/N,A.Y+(B.Y-A.Y)*S/N,Half,(B.Y-A.Y)/std::max(.1,std::abs(B.X-A.X))*(B.X < A.X ? -1 : 1),Way});
                }
                Plan.Ways.push_back(Now);
            }
            Now.Line.clear();
        };
        for (std::size_t K = 0; K < Line.size(); ++K)
        {
            const int Steps = K+1 < Line.size() ? std::max(1,int(std::hypot(Line[K+1].X-Line[K].X,Line[K+1].Y-Line[K].Y)/3)) : 1;
            for (int S = 0; S < Steps; ++S)
            {
                FPoint P = Line[K];
                if (S) P.X += (Line[K+1].X-P.X)*S/Steps, P.Y += (Line[K+1].Y-P.Y)*S/Steps;
                const bool Open = !Clip || (Inside(P.X,P.Y,3) && !Blocked(P.X,P.Y,Half+.5) && (Wet(Kind) || Dry(P.X,P.Y,.9)));
                if (Open) Now.Line.push_back(P);
                else Flush();
            }
        }
        Flush();
    }
    double Bend(double X, double B) const
    {
        const double R = Limit;
        switch (Place.Realm)
        {
        case 0: return 3*std::sin(X/31+B*.05)+1.6*std::sin(X/13-B*.09);
        case 1: return (B > 0 ? -1 : 1)*.0011*X*X*std::min(1.,std::abs(B)/40);
        case 2: return B*(std::sqrt(std::max(.05,1-X*X/(R*R*1.15)))-1);
        case 3: return X*Tilt+1.5*std::sin(X/41);
        case 4: return X*Tilt;
        case 5: return 2.6*std::sin(X/15+B*.21)+1.8*std::sin(X/7.3-B*.13);
        case 8: return 11*std::sin(X/52+.4)*(1-.3*B/R);
        case 9: return .0016*X*X-3;
        default: return 1.2*std::sin(X/25+B);
        }
    }
    const FDot* Closest(double X, double Y, double Skip = -1) const
    {
        const FDot* Best = nullptr;
        double Low = 1e18;
        for (const auto& D : Dots)
            if (!Wet(Plan.Ways[D.Way].Kind))
                if (const double L = std::hypot(D.X-X,D.Y-Y); L < Low && L > Skip) Low = L, Best = &D;
        return Best;
    }

    void Clusters(double Around, double Room)
    {
        // Families build round a shared yard, and the yards hang off a ring path.
        std::vector<FPoint> Hearts;
        for (int T = 0; T < 900; ++T)
        {
            const double A = Dice(0,6.2831853), R = Around+Room+(Limit-Around-Room*2)*std::sqrt(Dice());
            const FPoint P{R*std::cos(A),R*std::sin(A)};
            if (!Inside(P.X,P.Y,Room) || Blocked(P.X,P.Y,Room*.7) || !Dry(P.X,P.Y,.9)) continue;
            if (std::none_of(Hearts.begin(),Hearts.end(),[&](const FPoint& Q) { return std::hypot(P.X-Q.X,P.Y-Q.Y) < Room*2+3; })) Hearts.push_back(P);
        }
        for (const auto& P : Hearts)
        {
            const double L = std::hypot(P.X,P.Y);
            std::vector<FPoint> Path{P};
            const double Side = Dice(-.5,.5);
            for (int K = 1; K <= 5; ++K)
            {
                const double R = L+(Around-1-L)*K/5, A = std::atan2(P.Y,P.X)+Side*std::sin(K*.628);
                Path.push_back({R*std::cos(A),R*std::sin(A)});
            }
            Street(Style.Lane,Style.Half,Path);
        }
        Yards = Hearts;
        YardRoom = Room;
    }
    std::vector<FPoint> Yards;
    double YardRoom = 0;

    void Settle()
    {
        const bool Big = Place.Kind == Capital, Small = Place.Kind == Village, Harbour = Place.Kind == Port;
        const int R = Place.Realm;
        const bool Ring = Style.Walled && (Big || (Place.Kind == Town && Place.Radius > 80));
        Limit = Place.Radius-(Ring ? 6 : 3);
        double Lean = std::fmod(Place.Sea+3.14159265*2,3.14159265)-1.5707963;
        Tilt = R == 3 ? std::clamp(Lean,-.3,.3) : Dice(-.16,.16);
        double Plaza = Big ? 17 : Small ? 9 : 13;
        const auto &Court = Part("Court"), &Hall = Part("Hall"), &Mark0 = Part("Landmark");
        // The middle of a port sits back from the water.
        const double CX = 0, CY = 0;
        const bool Crossing = R == 2 && !Small && Has("Landmark");
        if (Crossing) Plaza = std::max(Plaza,Mark0.Wide/2+4);
        Plan.Plaza = Plaza;
        Taken.push_back({CX,CY,Plaza*1.7,Plaza*1.7});
        if (Big) Put("Court",CX,CY+Plaza+Court.Deep/2+1.5);
        const double HallX = Plaza+Hall.Wide/2+2.5;
        if (!Small) Put("Hall",CX-HallX,CY+(Big ? 2 : 4));
        if (Crossing) Plan.Pieces.push_back({"Landmark",CX,CY,0,false});
        else if (!Small || Id%2 == 0)
        {
            if (Mark0.Wide > 30)
            {
                if (!Near("Landmark",CX,CY-Plaza-Mark0.Deep/2-9,40)) Near("Landmark",CX,CY+Plaza+20,70);
            }
            else Near("Landmark",CX+Plaza+Mark0.Wide/2+3,CY+3,30);
        }
        // Canals first, since streets must bridge them.
        std::vector<double> Cuts;
        if (R == 6)
        {
            Cuts = Small ? std::vector<double>{-Plaza-9} : std::vector<double>{-Plaza-11,Plaza+(Big ? Court.Deep+10 : Hall.Deep)};
            for (double Y : Cuts)
                Street(Canal,3.1,{{-Limit*.79,Y},{0,Y},{Limit*.79,Y}},false);
        }
        // Around the square.
        std::vector<FPoint> Loop;
        for (int K = 0; K <= 24; ++K) Loop.push_back({CX+(Plaza-1.8)*std::cos(K*.2617994),CY+(Plaza-1.8)*std::sin(K*.2617994)});
        Street(Style.Main,2.2,Loop,false);
        const bool Clustered = R == 7 || R == 10;
        if (Clustered) Clusters(Plaza+1,R == 7 ? 15.5 : 16.5);
        else
        {
            const double Pitch = Style.Pitch+(Small ? 2 : 0);
            for (int S : {1,-1})
                for (double B = S > 0 ? 0 : -Pitch; std::abs(B) < Limit; B += S*Pitch)
                {
                    std::vector<FPoint> Line;
                    for (double X = -Limit; X <= Limit; X += 4)
                    {
                        double Y = B+Bend(X,B)-6;
                        // A street beside a canal keeps to the quay.
                        for (double Cut : Cuts)
                            if (const double Off = 3.1+Style.Half+1.4; std::abs(Y-Cut) < Off) Y = Cut+(B-6 < Cut ? -Off : Off);
                        if (std::hypot(X-CX,Y-CY) > Plaza+1) Line.push_back({X,Y});
                        else if (Line.size())
                        {
                            Street(B == 0 ? Style.Main : Style.Lane,B == 0 ? Style.Half+.5 : Style.Half,Line);
                            Line.clear();
                        }
                    }
                    Street(B == 0 ? Style.Main : Style.Lane,B == 0 ? Style.Half+.5 : Style.Half,Line);
                }
            // Cross streets tie the lanes together.
            const double Step = R == 6 ? 38 : 47;
            for (int C = -int(Limit/Step); C <= int(Limit/Step); ++C)
            {
                std::vector<FPoint> Low, High;
                for (double Y = -Limit; Y <= Limit; Y += 4)
                {
                    const double X = C*Step+(R == 6 ? 0 : 4*std::sin(Y/23+C*2));
                    if (C == 0 && std::abs(Y-CY) < Plaza+.5) continue;
                    (Y < CY ? Low : High).push_back({X,Y});
                }
                const int Kind = C == 0 ? Style.Main : Style.Lane;
                for (const auto& L : {Low,High})
                    if (L.size() > 1) Street(Kind,C == 0 ? 2.4 : Style.Half,L);
            }
        }
        // Roads from outside run on to the nearest street.
        std::vector<FGate> Doors;
        for (const auto& G : World.Gates)
            if (G.Place == Id && std::none_of(Doors.begin(),Doors.end(),[&](const FGate& D) { return std::hypot(D.X-G.X,D.Y-G.Y) < 16; })) Doors.push_back(G);
        for (const auto& G : Doors)
        {
            const double GX = G.X-Place.X, GY = G.Y-Place.Y, L = std::max(1.,std::hypot(GX,GY));
            const double Edge = Rim(std::atan2(GY,GX));
            const FPoint In{GX/L*(Edge-9),GY/L*(Edge-9)};
            const auto* D = Closest(In.X,In.Y);
            std::vector<FPoint> Line{{GX,GY},{GX/L*Edge,GY/L*Edge},In};
            if (D) Line.push_back({D->X,D->Y});
            Street(G.Kind == Trail ? Road : Style.Main,2.4,Line,false);
        }
        if (Harbour) Quay();
        for (double Y : Cuts) Cross(Y);
        if (Ring) Walls(Doors);
        Services(Plaza,Big,Small);
        Houses(Small,Big);
        Dressing(Plaza,Doors);
    }
    /** Sets a bridge wherever a street meets the canal at Y. */
    void Cross(double Y)
    {
        std::vector<double> Done;
        for (std::size_t W = 0; W < Plan.Ways.size(); ++W)
        {
            const auto Way = Plan.Ways[W];
            if (Wet(Way.Kind) || Way.Kind == Bridge) continue;
            for (std::size_t K = 0; K+1 < Way.Line.size(); ++K)
            {
                const auto &A = Way.Line[K], &B = Way.Line[K+1];
                if ((A.Y > Y) == (B.Y > Y)) continue;
                const double X = A.X+(Y-A.Y)/(B.Y-A.Y)*(B.X-A.X);
                if (std::any_of(Done.begin(),Done.end(),[&](double D) { return std::abs(D-X) < 7; })) continue;
                Done.push_back(X);
                Plan.Pieces.push_back({"Bridge",X,Y,90,false});
                Plan.Ways.push_back({Bridge,2.2,{{X,Y-4.6},{X,Y+4.6}}});
            }
        }
    }
    void Quay()
    {
        const double SX = std::cos(Place.Sea), SY = std::sin(Place.Sea);
        const double Yaw = std::atan2(SX,SY)*57.29578;
        int Pier = 0;
        for (double Side : {-24.,24.,0.})
        {
            const double BX = -SY*Side, BY = SX*Side;
            double L = 0;
            while (L < Place.Radius*1.8 && World.At(Place.X+BX+SX*L,Place.Y+BY+SY*L,false).Height > .35) L += .5;
            if (L >= Place.Radius*1.8) continue;
            const int Long = Side == 0 ? 6 : 4;
            for (int K = 0; K < Long; ++K)
                Plan.Pieces.push_back({"Dock",BX+SX*(L+3+K*8),BY+SY*(L+3+K*8),Yaw,false});
            const double Tip = L+Long*8-6;
            if (Side == 0) Mark("dock",BX+SX*(L+2),BY+SY*(L+2),Yaw+180,Pier);
            const double OX = -SY*(Side < 0 ? -1 : 1), OY = SX*(Side < 0 ? -1 : 1);
            const char* Hulls[] = {Place.Realm == 6 || Place.Realm == 4 ? "Junk" : "Ship","Ferry","RowBoat"};
            const int Hull = Side == 0 ? 0 : 1+(Pier+Id)%2;
            Mark("ship",BX+SX*(Tip-4)+OX*(Hull == 0 ? 7.5 : 4.6),BY+SY*(Tip-4)+OY*(Hull == 0 ? 7.5 : 4.6),Yaw,Hull);
            Plan.Pieces.push_back({Hulls[Hull],Plan.Marks.back().X,Plan.Marks.back().Y,Yaw,true});
            const double In = std::max(6.,L-7);
            const FPoint Shore{BX+SX*(L-1),BY+SY*(L-1)};
            if (const auto* D = Closest(BX+SX*In,BY+SY*In)) Street(Style.Main,2.2,{Shore,{BX+SX*In,BY+SY*In},{D->X,D->Y}},false);
            ++Pier;
        }
    }
    void Walls(const std::vector<FGate>& Doors)
    {
        // The wall follows the rim in even runs.
        std::vector<FPoint> Ring;
        for (int K = 0; K <= 360; ++K)
        {
            const double A = K/57.29578, R = Rim(A)+2.5;
            Ring.push_back({R*std::cos(A),R*std::sin(A)});
        }
        double Whole = 0;
        for (std::size_t K = 0; K+1 < Ring.size(); ++K) Whole += std::hypot(Ring[K+1].X-Ring[K].X,Ring[K+1].Y-Ring[K].Y);
        const int Count = int(std::lround(Whole/7.6));
        std::vector<FPoint> At;
        double Done = 0;
        for (std::size_t K = 0; K+1 < Ring.size(); ++K)
        {
            const double L = std::hypot(Ring[K+1].X-Ring[K].X,Ring[K+1].Y-Ring[K].Y);
            while (int(At.size()) < Count && Whole*At.size()/Count < Done+L)
            {
                const double T = (Whole*At.size()/Count-Done)/L;
                At.push_back({Ring[K].X+(Ring[K+1].X-Ring[K].X)*T,Ring[K].Y+(Ring[K+1].Y-Ring[K].Y)*T});
            }
            Done += L;
        }
        std::vector<bool> Door(Count);
        for (const auto& G : Doors)
        {
            const double A = std::atan2(G.Y-Place.Y,G.X-Place.X);
            int Best = 0;
            for (int K = 1; K < Count; ++K)
                if (std::cos(std::atan2(At[K].Y,At[K].X)-A) > std::cos(std::atan2(At[Best].Y,At[Best].X)-A)) Best = K;
            Door[Best] = true;
            // The gate stands square on its road.
            const double R = std::hypot(At[Best].X,At[Best].Y);
            At[Best] = {R*std::cos(A),R*std::sin(A)};
        }
        for (int K = 0; K < Count; ++K)
        {
            const auto &P = At[K], &Next = At[(K+1)%Count], &Last = At[(K+Count-1)%Count];
            if (!Dry(P.X,P.Y,.9) || World.At(Place.X+P.X,Place.Y+P.Y,false).Bank < 2) continue;
            const double A = Door[K] ? std::atan2(P.Y,P.X) : std::atan2(Last.X-Next.X,Next.Y-Last.Y);
            const double Yaw = std::atan2(-std::cos(A),-std::sin(A))*57.29578;
            const bool Beside = Door[(K+1)%Count] || Door[(K+Count-1)%Count];
            Plan.Pieces.push_back({Door[K] ? "Gate" : Beside || K%6 == 0 ? "WallTower" : "Wall",P.X,P.Y,Yaw,false});
            if (Door[K])
                for (int S : {-1,1})
                {
                    const double In = 1-6.5/std::hypot(P.X,P.Y);
                    Mark("guard",P.X*In-std::sin(A)*S*4.4,P.Y*In+std::cos(A)*S*4.4,Yaw+180,S > 0);
                }
        }
    }
    /** The best frontage near a wanted point: just north of a street, facing it. */
    bool Seat(const std::string& Name, double X, double Y, double Pad = .4)
    {
        const auto& P = Part(Name);
        std::vector<std::pair<double,int>> Order;
        for (int I = 0; I < int(Dots.size()); I += 2)
            if (std::abs(Dots[I].Slope) < .7 && !Wet(Plan.Ways[Dots[I].Way].Kind)) Order.push_back({std::hypot(Dots[I].X-X,Dots[I].Y-Y),I});
        std::sort(Order.begin(),Order.end());
        for (const auto& [L,I] : Order)
        {
            const auto D = Dots[I];
            const double Yaw = Facing(D.Slope);
            const double Lift = (D.Half+.7+P.Deep/2)*std::hypot(1,D.Slope);
            if (Try(Name,D.X,D.Y+Lift,Yaw,false,Pad)) return true;
        }
        return false;
    }
    double Facing(double Slope) const
    {
        return std::abs(Slope) < .04 || Place.Realm == 6 ? 0 : -std::clamp(std::atan(Slope)*57.29578,-22.,22.);
    }
    void Door(const char* Kind, int Tag = 0)
    {
        const auto& P = Plan.Pieces.back();
        const auto& D = Part(P.Name);
        const double A = P.Yaw/57.29578, N = D.DoorN-1.1, E = D.DoorE;
        Mark(Kind,P.X+E*std::cos(A)+N*std::sin(A),P.Y+N*std::cos(A)-E*std::sin(A),P.Yaw+180,Tag);
    }
    void Services(double Plaza, bool Big, bool Small)
    {
        for (std::size_t K = 0; K < Plan.Pieces.size(); ++K)
            for (const char* Name : {"Court","Hall"})
                if (Plan.Pieces[K].Name == Name)
                {
                    std::swap(Plan.Pieces[K],Plan.Pieces.back());
                    Door(Name[0] == 'C' ? "court" : "hall");
                    std::swap(Plan.Pieces[K],Plan.Pieces.back());
                }
        for (int K = 0; K < (Big ? 3 : Small ? 1 : 2); ++K)
        {
            const double A = K*2.1+.4;
            const double X = K ? Limit*.6*std::cos(A) : Plaza+8, Y = K ? Limit*.6*std::sin(A) : 0;
            bool Placed = Seat("Inn",X,Y) || Near("Inn",X,Y,60);
            // A town must have somewhere to sleep, even at its edge.
            for (int T = 0; !K && !Placed && T < 8; ++T) Placed = Near("Inn",Limit*.75*std::cos(T*.785),Limit*.75*std::sin(T*.785),50);
            if (Placed) Door("inn",K);
        }
        for (int K = 0; K < (Big ? 11 : Small ? 2 : 6); ++K)
        {
            const double A = K*2.4;
            const std::string Name = "Shop"+std::to_string(K%3);
            const double X = (Plaza+K*2)*std::cos(A), Y = (Plaza+K*2)*std::sin(A);
            if (Seat(Name,X,Y) || Near(Name,X*1.3,Y*1.3,40)) Door("shop",K);
        }
    }
    void Houses(bool Small, bool Big)
    {
        int Number = 0;
        auto House = [&](double X, double Y, double Yaw, double Half, double Stretch) {
            for (int T = 0; T < 3; ++T)
            {
                const std::string Name = "House"+std::to_string((Pick(5)+T)%5);
                const auto& P = Part(Name);
                if (!Try(Name,X,Y+(Half+.8+P.Deep/2)*Stretch,Yaw)) continue;
                Door("door",Number++);
                return P.Wide;
            }
            return 0.;
        };
        if (Yards.size())
        {
            for (const auto& Y : Yards)
            {
                const int Count = Place.Realm == 7 ? 7 : 6;
                for (int K = 0; K < Count; ++K)
                {
                    const double A = 6.2831853*(K+.5*(Number%2))/Count;
                    const std::string Name = "House"+std::to_string(Pick(5));
                    const auto& P = Part(Name);
                    const double R = YardRoom-std::max(P.Wide,P.Deep)/2;
                    for (double Out : {0.,2.,4.})
                        if (Try(Name,Y.X+(R+Out)*std::cos(A),Y.Y+(R+Out)*std::sin(A),Dice(-10,10)))
                        {
                            Door("door",Number++);
                            break;
                        }
                }
                Near("Prop"+std::to_string(Pick(6)),Y.X,Y.Y,4);
                Mark("folk",Y.X+Dice(-3,3),Y.Y+Dice(-3,3),Dice(0,360),Pick(100));
            }
            return;
        }
        const double Loose = Small ? 5 : Place.Kind == Town ? 1.2 : 0;
        for (std::size_t W = 0; W < Plan.Ways.size(); ++W)
        {
            const auto Way = Plan.Ways[W];
            if (Wet(Way.Kind) || Way.Kind == Bridge) continue;
            double Skip = Dice(0,3);
            for (std::size_t K = 0; K+1 < Way.Line.size(); ++K)
            {
                const auto &A = Way.Line[K], &B = Way.Line[K+1];
                const double L = std::hypot(B.X-A.X,B.Y-A.Y), Slope = (B.Y-A.Y)/std::max(.1,std::abs(B.X-A.X))*(B.X < A.X ? -1 : 1);
                if (std::abs(Slope) > .7) continue;
                for (double T = 0; T < L; T += 1)
                {
                    if (Skip > 0)
                    {
                        Skip -= 1;
                        continue;
                    }
                    // Gardens and gaps thin the edges of town.
                    const double X = A.X+(B.X-A.X)*T/L, Y = A.Y+(B.Y-A.Y)*T/L, Out = std::hypot(X,Y)/Limit;
                    if (Dice() < (Big ? .02 : .05)+.1*Out*Out)
                    {
                        Skip = Dice(4,9);
                        continue;
                    }
                    const double Wide = House(X,Y,Facing(Slope),Way.Half,std::hypot(1,Slope));
                    if (Wide > 0) Skip = Wide*.5+Style.Gap+Loose*Dice(.4,1.6)+3;
                }
            }
        }
    }
    void Dressing(double Plaza, const std::vector<FGate>& Doors)
    {
        const bool Big = Place.Kind == Capital, Small = Place.Kind == Village;
        // The square itself is open ground again for its own furniture.
        Taken.erase(Taken.begin());
        auto Open = [&](const std::string& Name, double X, double Y, double Yaw = 0) {
            const auto& P = Part(Name);
            const auto R = Bounds(X,Y,P.Wide,P.Deep,Yaw);
            if (!Free(R,.5,false)) return false;
            Put(Name,X,Y,Yaw);
            return true;
        };
        const bool Crossing = Place.Realm == 2 && !Small;
        if (Crossing) Taken.push_back({0,0,Part("Landmark").Wide,Part("Landmark").Deep});
        if (Crossing) Near("Well",Plaza+Part("Well").Wide/2+3,-Plaza,30);
        else Open("Well",0,0);
        for (int K = 0, N = Big ? 8 : Small ? 2 : 5; K < N; ++K)
        {
            const double A = .35+K*(6.2831853-.7)/N+(K%2)*.12, R = Plaza-(Crossing ? 1 : 6);
            const std::string Name = "Stall"+std::to_string(K%2);
            if (Open(Name,R*std::cos(A),R*std::sin(A)*.85))
            {
                const auto& P = Plan.Pieces.back();
                Mark("stall",P.X,P.Y+Part(Name).Deep*.1,180,K);
            }
        }
        Mark("board",-Plaza*.45,Plaza*.62,180);
        const int Lamps = Big ? 60 : Small ? 10 : 30;
        for (int K = 0, Seen = 0, Done = 0; K < int(Dots.size()) && Done < Lamps; ++K)
        {
            const auto D = Dots[K];
            if (Wet(Plan.Ways[D.Way].Kind) || ++Seen%(Big ? 9 : 11)) continue;
            const double S = Done%2 ? 1 : -1, N = std::hypot(1,D.Slope);
            const double Off = D.Half+.8;
            if (Try("Lamp",D.X-S*D.Slope/N*Off,D.Y+S*Off/N,0,false,.1)) ++Done;
        }
        for (int K = 0, N = Big ? 46 : Small ? 12 : 26; K < N; ++K)
        {
            const auto& D = Dots[Pick(int(Dots.size()))];
            if (Wet(Plan.Ways[D.Way].Kind)) continue;
            Near("Prop"+std::to_string(Pick(6)),D.X+Dice(-7,7),D.Y-D.Half-Dice(1.5,5),5,0,false,.3);
        }
        if (Has("Fence") && Style.Gap > 2)
            for (int K = 0, N = Small ? 16 : 22; K < N; ++K)
            {
                const auto& D = Dots[Pick(int(Dots.size()))];
                if (std::abs(D.Slope) < .3 && !Wet(Plan.Ways[D.Way].Kind)) Try("Fence",D.X,D.Y-D.Half-.9,Facing(D.Slope),false,.05);
            }
        for (int K = 0, N = Big ? 34 : Small ? 9 : 19; K < N; ++K)
        {
            const auto& D = Dots[Pick(int(Dots.size()))];
            if (Wet(Plan.Ways[D.Way].Kind) || Blocked(D.X,D.Y,.8)) continue;
            Mark("folk",D.X,D.Y,Dice(0,360),Pick(100));
        }
        if (Doors.size() && !(Style.Walled && Big))
            for (const auto& G : Doors) Mark("guard",(G.X-Place.X)*.86+2.8,(G.Y-Place.Y)*.86,180,1);
        for (int K = 0; K < 3; ++K) Mark("node",Dice(-.9,.9)*Limit,Dice(-.9,.9)*Limit,0,K);
    }

    // Everything below is for places nobody would call a town.
    bool Shared(const std::string& Name, double X, double Y, double Yaw = 0, double Pad = .3) { return Try(Name,X,Y,Yaw,true,Pad); }
    void Around(const std::string& Name, int Kinds, int Count, double Low, double High, double Turn = 360)
    {
        for (int K = 0; K < Count; ++K)
            for (int T = 0; T < 14; ++T)
            {
                const double A = Dice(0,6.2831853), R = Dice(Low,High);
                if (Shared(Kinds ? Name+std::to_string(Pick(Kinds)) : Name,R*std::cos(A),R*std::sin(A),Dice(-.5,.5)*Turn)) break;
            }
    }
    void Marks(const char* Kind, int Count, double Low, double High)
    {
        for (int K = 0; K < Count; ++K)
            for (int T = 0; T < 24; ++T)
            {
                const double A = 6.2831853*(K+Dice(-.3,.3))/Count, R = Dice(Low,High);
                const double X = R*std::cos(A), Y = R*std::sin(A);
                if (Blocked(X,Y,1.2) || !Dry(X,Y,.2)) continue;
                Mark(Kind,X,Y,Dice(0,360),K);
                break;
            }
    }
    static std::vector<FPoint> Soft(std::vector<FPoint> Line)
    {
        for (int T = 0; T < 2; ++T)
        {
            std::vector<FPoint> Next{Line.front()};
            for (std::size_t K = 0; K+1 < Line.size(); ++K)
            {
                const auto &A = Line[K], &B = Line[K+1];
                Next.push_back({A.X*.75+B.X*.25,A.Y*.75+B.Y*.25});
                Next.push_back({A.X*.25+B.X*.75,A.Y*.25+B.Y*.75});
            }
            Next.push_back(Line.back());
            Line = Next;
        }
        return Line;
    }
    /** Trails carry on from the edge of the place to its middle. */
    void Lead(double X, double Y, double Half = 1.4)
    {
        for (const auto& G : World.Gates)
            if (G.Place == Id)
            {
                const double GX = G.X-Place.X, GY = G.Y-Place.Y;
                std::vector<FPoint> Line{{GX,GY}};
                // Whatever stands at the north faces south, so roads from behind come round the side.
                if (GY > Place.Radius*.15)
                {
                    const double S = GX < 0 ? -1 : 1, R = Place.Radius;
                    Line.push_back({S*std::max(std::abs(GX)*.9,R*.78),R*.42});
                    Line.push_back({S*R*.66,0});
                    Line.push_back({S*R*.36,-R*.26});
                }
                else Line.push_back({(GX+X)/2+Dice(-3,3),(GY+Y)/2+Dice(-3,3)});
                Line.push_back({X,Y});
                Street(G.Kind == Road ? Road : Trail,Half,Soft(Line),false);
            }
    }
    bool Named(const char* Word) const { return Place.Name.find(Word) != std::string::npos; }
    int Ground() const
    {
        switch (Place.Biome)
        {
        case Desert: case Oasis: case Savanna: case Steppe: case Reef: return 1;
        case Moss: case Volcanic: case Mangrove: case Cedar: case Maple: return 2;
        default: return 0;
        }
    }
    void Ruins(int Count, double Low, double High)
    {
        for (int K = 0; K < Count; ++K)
            for (int T = 0; T < 14; ++T)
            {
                const double A = Dice(0,6.2831853), R = Dice(Low,High);
                if (Shared("Ruin"+std::to_string(Ground()*3+Pick(3)),R*std::cos(A),R*std::sin(A),Dice(-25,25),1)) break;
            }
        Around("Rubble",3,Count,Low,High);
    }
    const char* Mouth() const
    {
        switch (Place.Biome)
        {
        case Snow: case Ice: return "DungeonIce";
        case Desert: case Savanna: case Oasis: return "DungeonDesert";
        case Dalewood: case Cedar: case Maple: case Mangrove: case Glasswood: return "DungeonForest";
        case Moss: case Heath: return "DungeonTomb";
        default: return "DungeonMountain";
        }
    }
    void Wilds()
    {
        const double R = Place.Radius;
        Limit = R;
        const std::string Flag = "Banner"+std::to_string(Place.Realm);
        switch (Place.Kind)
        {
        case Fort:
        {
            Taken.push_back({0,-4,9,9});
            Lead(0,-6,2);
            Limit = R-5;
            Seated("Tower",0,R*.42);
            Seated("House1",-R*.45,R*.3);
            Seated("House3",R*.45,R*.3);
            Seated("Shop0",-R*.5,-R*.12);
            Around("Tent",4,4,14,R-10,20);
            Around("WeaponRack",0,4,8,R-9,30);
            Around("Crates",0,4,10,R-9);
            Shared("Campfire",5,-9);
            Shared(Flag,-7,8);
            Shared(Flag,7,8);
            std::vector<FGate> Doors;
            for (const auto& G : World.Gates)
                if (G.Place == Id) Doors.push_back(G);
            Limit = R-3;
            Walls(Doors);
            Marks("soldier",10,8,R-10);
            Mark("captain",0,R*.42-9,180);
            Mark("giver",-3.5,6,180);
            Mark("chest",R*.3,R*.42,180,1);
            break;
        }
        case Terra::Guild:
            Taken.push_back({0,-3,8,8});
            Lead(0,-5,1.8);
            Shared("Outpost",0,10);
            Shared(Flag,-8,4);
            Shared(Flag,8,4);
            Around("Tent",4,3,14,R-6,20);
            Around("Crates",0,3,8,R-5);
            Around("Barrels",0,2,8,R-5);
            Shared("Campfire",4,-8);
            Shared("Lookout",-R*.55,R*.4);
            Marks("member",6,7,R-6);
            Mark("master",0,1.5,180);
            Mark("giver",3.5,1.5,180);
            break;
        case QuestCamp:
            Taken.push_back({0,0,5,5});
            Lead(0,-4);
            Plan.Pieces.push_back({"Campfire",0,0,0,true});
            for (int K = 0; K < 3; ++K)
            {
                const double A = 1.57+(K-1)*1.15;
                Shared("Tent"+std::to_string((Id+K)%4),11*std::cos(A),10*std::sin(A),(1-K)*-18);
            }
            Shared("Cart",-12,-3,20);
            Shared("Cookpot",4,2);
            Around("Crates",0,2,7,16);
            Around("Barrels",0,2,7,16);
            Around("Bedroll",0,3,4,9);
            Shared("Signpost",5,-10);
            Marks("folk",4,3.5,9);
            Mark("giver",-3,1.5,150);
            Marks("den",3,R*.8,R*1.05);
            break;
        case Mine:
            Taken.push_back({0,2,7,20});
            Lead(0,-6);
            Plan.Pieces.push_back({"MineMouth",0,R*.55,0,true});
            Taken.push_back(Bounds(0,R*.55,Part("MineMouth",true).Wide,Part("MineMouth",true).Deep,0));
            Mark("enter",0,R*.55-Part("MineMouth",true).Deep/2-1.6,180,1);
            Shared("MineRig",-13,5);
            Around("OreCart",0,3,6,R-6,60);
            Around("SpoilHeap",0,4,9,R-4);
            Around("Woodpile",0,2,8,R-6);
            Shared("Lookout",R*.6,-4);
            Marks("ore",7,9,R-2);
            Marks("den",4,R*.55,R);
            Mark("giver",4,-6,200);
            break;
        case Dungeon:
        {
            const std::string Name = Mouth();
            const auto& P = Part(Name,true);
            Taken.push_back({0,0,7,18});
            Lead(0,-5);
            Plan.Pieces.push_back({Name,0,R*.5,0,true});
            Taken.push_back(Bounds(0,R*.5,P.Wide,P.Deep,0));
            Mark("enter",0,R*.5-P.Deep/2-1.6,180,0);
            for (int S : {-1,1}) Shared("Column",S*6.5,-2), Shared("Column",S*6.5,-8);
            Ruins(4,11,R-4);
            Around("Statue",3,2,9,R-4,20);
            Marks("den",4,10,R);
            Mark("elite",0,3,180);
            Feature();
            break;
        }
        case Den:
            Taken.push_back({0,0,6,6});
            Lead(0,-4);
            Around("Nest",3,5,8,R-10,40);
            Around("BoneHeap",0,5,5,R-6);
            Around("ClawedRock",0,6,8,R-4);
            Marks("den",9,8,R);
            Mark("elite",0,R*.3,180);
            Mark("chest",2,R*.45,180,1);
            Marks("node",5,10,R);
            Feature();
            break;
        case Boss:
        {
            const char* Sets[] = {"Noon","Fell","Rain","Mile","Break"};
            const int Set = Place.Realm == 1 ? 0 : Place.Realm == 2 ? 1 : Place.Realm == 6 ? 2 : Place.Realm == 8 ? 3 : 4;
            Taken.push_back({0,0,52,52});
            Lead(0,-22,2);
            const std::string Name = std::string(Sets[Set])+"0";
            Limit = R*1.4;
            Plan.Pieces.push_back({Name,0,30+Part(Name,true).Deep/2,0,true});
            Taken.push_back(Bounds(0,30+Part(Name,true).Deep/2,Part(Name,true).Wide,Part(Name,true).Deep,0));
            for (int K = 0; K < 12; ++K)
            {
                const double A = 6.2831853*K/12+.26;
                if (std::abs(std::sin(A)+1) < .12) continue;
                Shared(std::string(Sets[Set])+std::to_string(1+K%2),34*std::cos(A),34*std::sin(A),0,.2);
            }
            Mark("boss",0,8,180);
            Mark("chest",0,27,180,2);
            Marks("den",4,R*.85,R*1.2);
            break;
        }
        case Ruin:
            Taken.push_back({0,0,8,8});
            Lead(0,-4);
            Ruins(8,9,R-4);
            Around("Column",0,5,6,R-5,20);
            Around("Statue",3,2,6,R-8,20);
            Shared("Stele",0,4.8);
            Mark("lore",0,3,180);
            Marks("den",5,8,R);
            Mark("chest",R*.4,R*.45,180,1);
            Marks("node",2,10,R);
            Feature();
            break;
        case Shrine:
            Taken.push_back({0,-2,6,8});
            Lead(0,-4);
            Shared("Shrine"+std::to_string(Id%4),0,7);
            for (int K = 0; K < 6; ++K)
            {
                const double A = 6.2831853*K/6+.52;
                Shared("StandingStone"+std::to_string(K%3),15*std::cos(A),4+13*std::sin(A));
            }
            Around("Statue",3,2,10,R-4,20);
            Mark("altar",0,2.6,0);
            Mark("folk",3,0,300,Pick(100));
            Marks("node",3,10,R);
            Feature();
            break;
        case Secret:
            Ruins(3,8,R-5);
            Around("StandingStone",3,3,6,R-6);
            Taken.push_back({0,0,4,4});
            Plan.Pieces.push_back({"Hatch",0,0,0,true});
            Mark("enter",0,-2.2,180,2);
            Mark("chest",-R*.4,R*.4,150,2);
            Marks("den",4,8,R);
            Mark("elite",4,R*.4,180);
            Marks("node",4,8,R);
            Feature();
            break;
        case Pass:
        {
            double A = 1.5707963;
            for (const auto& G : World.Gates)
                if (G.Place == Id)
                {
                    A = std::atan2(G.Y-Place.Y,G.X-Place.X);
                    break;
                }
            Lead(0,0,1.8);
            Plan.Pieces.push_back({"PassGate",0,0,90-A*57.29578,true});
            Taken.push_back({0,0,12,12});
            Shared("Beacon",-11,9);
            Shared("House0",10,11);
            Around("Rubble",3,5,9,R);
            Shared("Milestone",5,-9);
            Marks("soldier",3,7,12);
            Mark("giver",7.5,-2,270);
            Marks("den",2,R,R*1.4);
            Feature();
            break;
        }
        default:
            Lead(0,0);
            Taken.push_back({0,0,5,5});
            Around("StandingStone",3,3,10,R-6);
            Shared("Stele",0,6);
            Mark("lore",0,4,180);
            Marks("den",6,12,R);
            Marks("node",8,8,R);
            Mark("chest",R*.4,-R*.3,200,1);
            Feature();
        }
    }
    /** A building from the realm's own kit, wherever it fits near the wanted point. */
    void Seated(const std::string& Name, double X, double Y)
    {
        if (Near(Name,X,Y,14)) Door("door",90);
    }
    /** The one thing each named place is known for. */
    void Feature()
    {
        struct FOne { const char* Word; const char* Piece; int Count; };
        static constexpr FOne List[] = {
            {"Aqueduct","Aqueduct",5},{"Kiln","Kiln",3},{"Wreck","Wreck",1},{"Twinwake","Wreck",2},{"Anchorage","Wreck",1},{"Salt","SaltPan",5},
            {"Flats","SaltPan",6},{"Granary","Haystack",5},{"Husk","Haystack",6},{"Ricks","Haystack",5},{"Swarm","Beehive",6},{"Comb","Beehive",7},
            {"Amber","Beehive",6},{"Quarries","SpoilHeap",7},{"Quarry","SpoilHeap",6},{"Pocket","SpoilHeap",4},{"Lode","SpoilHeap",5},{"Seam","SpoilHeap",5},
            {"Ferry","RowBoat",0},{"Yard","Haystack",3},{"Windfalls","Barrels",6},{"Backfall","Aqueduct",3},{"Lock","Aqueduct",3},{"Press","Barrels",6},
            {"Desks","Crates",6},{"Wood","ClawedRock",3},{"Stamping","Crates",5},{"Tomb","Statue0",4},{"Masks","Statue1",6},{"Eyries","Lookout",3},
            {"Theatre","Column",10},{"Choir","StandingStone0",6},{"Choir","StandingStone1",5},{"Weights","Milestone",6},{"Bath","Column",6},{"Spoon","Cookpot",3},
            {"Leashes","Column",6},{"Sound","StandingStone2",8},{"Pumice","ClawedRock",5},{"Acre","Scarecrow",3},{"Garden","ClawedRock",4}
        };
        for (const auto& F : List)
            if (Named(F.Word)) Around(F.Piece,0,F.Count,9,Place.Radius-4,F.Piece[0] == 'A' || F.Piece[0] == 'S' ? 0 : 60);
    }
};

inline FPlan Lay(const FWorld& World, int Place, const FKit& Kit, const FKit& Sites)
{
    return FPlanner(World,Place,Kit,Sites).Build();
}
}
