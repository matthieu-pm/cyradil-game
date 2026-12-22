#pragma once

#include "CoreMinimal.h"
#include "DungeonPlan.h"

/** Dresses a planned dungeon with floors, walls, lights and furniture, for whoever is building one. */
namespace Dungeon
{
struct FStyle
{
    const TCHAR* Name;
    const TCHAR* Lamp;
    const TCHAR* Sky;
    const TCHAR* Fill;
};
inline constexpr FStyle Styles[] = {
    {TEXT("Desert"),TEXT("ffb64d"),TEXT("ffdda3"),TEXT("67e8ed")},
    {TEXT("Forest"),TEXT("b7ff68"),TEXT("83bca6"),TEXT("ffe282")},
    {TEXT("Mountain"),TEXT("ff9839"),TEXT("aecbff"),TEXT("78dfff")},
    {TEXT("Mine"),TEXT("ff8638"),TEXT("80739e"),TEXT("55cfff")},
    {TEXT("Tomb"),TEXT("43ffe1"),TEXT("876fa9"),TEXT("cb75ff")}
};

inline FVector RoomCenter(int C, int Height)
{
    return FVector(C/Width*Pitch,(C%Width-Start)*Pitch,Height);
}

inline FVector Axis(int D)
{
    return FVector(North[D],East[D],0);
}

/** Add(Name,At,Yaw,Scale,Action), Solid(Bottom,Depth,Width,Height,Quarter) and Light(At,Power,Radius,Hex) do the placing. Returns the chests set out. */
template<typename FAdd, typename FSolid, typename FLight>
int32 Dress(const FPlan& Plan, ETheme Theme, const FString& Prefix, const TCHAR* Lamp, const TCHAR* Fill, FAdd&& Add, FSolid&& Solid, FLight&& Light)
{
    auto Beacon = [&](FVector P) {
        Add(Prefix+TEXT("Beacon"),P);
        Add(Prefix+TEXT("Glow"),P,0,1,TEXT("Glow"));
        Solid(P,60,60,150);
        Light(P+FVector(0,0,180),490,535,Lamp);
    };

    Add(TEXT("Pit"),FVector(3000,0,0));
    int32 TreasureCount = 0;
    for (int C=0; C<Count; ++C)
    {
        const auto& Room = Plan[C];
        if (!Room.Mask) continue;
        const FVector P = RoomCenter(C,Room.Height);
        const int Variant = Room.Style;
        Light(P+FVector(0,0,380),980,830,Fill);
        if (Room.Pit)
        {
            for (int S : {-1,1})
            {
                Solid(P+FVector(300*S,0,-38),300,900,38);
                Solid(P+FVector(0,300*S,-38),300,300,38);
            }
            Add(Prefix+TEXT("PitRim"),P);
            Light(P-FVector(0,0,105),740,430,Lamp);
        }
        else Solid(P-FVector(0,0,38),RoomSize,RoomSize,38);
        for (int X=-375; X<=375; X+=150)
            for (int Y=-375; Y<=375; Y+=150)
            {
                if (Room.Pit && FMath::Abs(X)<150 && FMath::Abs(Y)<150) continue;
                const bool Border = FMath::Abs(X)==375 || FMath::Abs(Y)==375;
                const int Tile = Border || (X+2*Y+Variant)%7==0 ? 1 : 0;
                Add(Prefix+TEXT("Floor")+FString::FromInt(Tile),P+FVector(X,Y,0),90*((X-Y)/150%4));
            }
        for (int X=-300; X<=300; X+=300)
            for (int Y=-300; Y<=300; Y+=300)
                if (X || Y) Add(Prefix+TEXT("Foundation"),P+FVector(X,Y,-38));
        if (!Room.Pit && !Room.Trap) Add(Prefix+TEXT("Floor2"),P+FVector(0,0,3));
        for (int D=0; D<4; ++D)
        {
            const FVector N = Axis(D), E = Axis((D+1)%4);
            const FVector Edge = P+N*450;
            const FVector Corner = P+(N+E)*420;
            Add(Prefix+TEXT("Pier"),Corner);
            Solid(Corner,65,65,330);
            for (int J=-1; J<=1; ++J)
            {
                if (J==0 && Room.Open(D)) continue;
                const FVector Wall = Edge+E*(300*J);
                if ((Theme==ETheme::Mountain && (D==2 || (D+Variant)%3==0)) ||
                    (Theme==ETheme::Forest && (D==2 || (Variant+D+J)%4==0)))
                {
                    Add(Prefix+TEXT("Rail"),Wall,90*D);
                    Solid(Wall,30,300,100,D);
                    continue;
                }
                const int Type = J==0 ? 1 : (Variant+D+J+1)%3;
                Add(Prefix+TEXT("Wall")+FString::FromInt(Type),Wall,90*D);
                Solid(Wall,Type==2 ? 110 : 62,300,330,D);
            }
            if (!Room.Open(D)) continue;
            Add(Prefix+TEXT("Arch"),Edge,90*D);
            for (int S : {-1,1}) Solid(Edge+E*(125*S),65,50,300,D);
            if (D>=2) continue;
            const auto& Other = Plan[Neighbor(C,D)];
            const int Delta = Other.Height-Room.Height;
            const int Up = Delta<0 ? D+2 : D;
            const FVector Along = Axis(Up);
            const FVector Low = Delta<0 ? Edge+N*600+FVector(0,0,Delta) : Edge;
            if (Delta)
            {
                Add(Prefix+TEXT("Stairs"),Low+Along*150,90*Up);
                for (int I=0; I<10; ++I)
                    Solid(Low+Along*(15+30*I)-FVector(0,0,42),30,300,42+12*(I+1),Up);
            }
            const bool Tunnel = (Variant+D)%3==0 || Theme==ETheme::Mine;
            for (int I=Delta ? 1 : 0; I<2; ++I)
            {
                const FVector Mid = Low+Along*(150+300*I)+FVector(0,0,FMath::Abs(Delta));
                Add(Prefix+TEXT("Bridge"),Mid,90*Up);
                Solid(Mid-FVector(0,0,42),300,300,42,Up);
                for (int S : {-1,1})
                    Add(Prefix+(Tunnel ? TEXT("Wall0") : TEXT("Rail")),Mid+E*(S*140),90*(D+S));
            }
            for (int S : {-1,1}) Solid(Low+Along*300+E*(S*144),600,22,450,D);
            Light(Low+Along*300+FVector(0,0,320),520,590,Lamp);
        }
        for (int S : {-1,1})
        {
            if (Room.Pit)
            {
                Beacon(P+FVector(310*S,310,0));
                Add(Prefix+TEXT("Pier"),P+FVector(310*S,-310,0));
                Solid(P+FVector(310*S,-310,0),70,70,330);
                continue;
            }
            const int Turn = C==Start || Room.Treasure ? 0 : Variant%4;
            const FVector Side = Axis((Turn+1)%4)*S;
            Beacon(P+Axis(Turn)*287+Side*148);
            const int Prop = S<0 || Theme==ETheme::Tomb ? 0 : 1+Variant%2;
            const FVector At = P+Axis(Turn)*275+Side*290;
            Add(Prefix+TEXT("Prop")+FString::FromInt(Prop),At,90*Turn);
            Solid(At,130,110,175,Turn);
            if (Theme==ETheme::Mine || Theme==ETheme::Tomb)
                Light(At+FVector(0,0,165),210,330,Fill);
            const FVector Back = P-Axis(Turn)*280+Side*285;
            if (Theme==ETheme::Mine && S<0)
            {
                Add(TEXT("Rails1"),Back,90*Turn);
                Add(TEXT("Cart1"),Back+FVector(0,0,16),90*Turn);
            }
            else if (Room.Trap)
            {
                Add(Prefix+TEXT("Pier"),Back);
            }
            else
            {
                const int Detail = S<0 ? 1+Variant%2 : 2-Variant%2;
                Add(Prefix+TEXT("Prop")+FString::FromInt(Detail),Back,90*Turn);
            }
            Solid(Back,130,110,135,Turn);
        }
        if (Room.Treasure)
        {
            const FVector At = P+FVector(0,220,0);
            Add(TEXT("Chest90"),At);
            Add(TEXT("Lid90"),At+FVector(36,0,72*.59),0,1,TEXT("Lid"));
            Solid(At,72,90,72);
            ++TreasureCount;
        }
        if (Room.Trap)
        {
            Add(TEXT("Plate"),P+FVector(0,0,5));
            Add(TEXT("Spikes"),P+FVector(0,0,11),0,1,TEXT("Trap"));
        }
        if (C==Start)
        {
            const FVector At = P+FVector(70,-156,0);
            Add(TEXT("Rubble60"),At);
            Add(TEXT("Switch"),At+FVector(0,0,63),0,1,TEXT("Lever"));
            Solid(At,65,65,60);
        }
    }
    return TreasureCount;
}
}
