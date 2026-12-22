#pragma once

#include "CoreMinimal.h"
#include "MinePlan.h"

/** Dresses a planned mine with floors, rails, walls, lanterns and veins, for whoever is building one. */
namespace Mine
{
inline FVector Middle(int Cell)
{
    const auto P = Center(Cell);
    return FVector(P.X,P.Y,0);
}
inline FVector Way(int D) { return FVector(North[D],East[D],0); }

/** Add(Name,At,Quarter) returns what Lantern(At,Holder) can hang from. Vein(Ore,Base,Facing,Quarter) sets a deposit in a wall. */
template<typename FAdd, typename FSolid, typename FLight, typename FHang, typename FVeinSet>
void Dress(const FPlan& Plan, FAdd&& Add, FSolid&& Solid, FLight&& Light, FHang&& Lantern, FVeinSet&& Vein)
{
    const TCHAR* Floors[] = {TEXT("FloorDust"),TEXT("FloorGravel"),TEXT("FloorChalk")};
    const TCHAR* Walls[] = {TEXT("WallBasalt"),TEXT("WallBanded"),TEXT("WallSlate")};
    for (int C=0; C<Count; ++C)
    {
        const auto& Tile = Plan[C];
        if (!Tile.Mask) continue;
        const FVector P = Middle(C);
        const auto Rail = Track(Tile.Mask);
        Add(Floors[Tile.Floor],P);
        Solid(P-FVector(0,0,80),600,600,80);
        Add(UTF8_TO_TCHAR(Rail.Name),P,Rail.Turn);
        bool Furnished = false;
        for (int D=0; D<4; ++D)
        {
            const FVector N = Way(D), E = Way((D+1)%4);
            if (!Tile.Open(D) || !Tile.Open((D+1)%4))
            {
                const FVector Corner = P+(N+E)*260;
                Add(TEXT("Pier"),Corner);
                Solid(Corner,80,80,324);
            }
            if (Tile.Open(D))
            {
                if (D<2 && (C==Start || (C+D)%3==0))
                {
                    const FVector Beam = P+N*280;
                    const auto Arch = Add(TEXT("Gantry"),Beam,D);
                    for (int Side : {-1,1}) Solid(Beam+E*(188*Side),42,42,278);
                    Lantern(Beam-E*136+FVector(0,0,213),Arch);
                }
                continue;
            }
            Add(Walls[Tile.Wall[D]],P+N*260,D);
            Solid(P+N*260,440,80,340,D);
            if (D==Tile.Deposit)
            {
                const FVector Base = C==Start ? P+E*115 : P;
                Vein(Tile.Ore,Base,N,D);
                Light(Base+N*100+FVector(0,0,151),Tile.Ore==3 ? FColor(48,204,255) : FColor(255,185,109),880);
            }
            else if (!Furnished && D!=2)
            {
                Furnished = true;
                const FVector At = P+N*178;
                const int Prop = C==Start ? 0 : Tile.Prop;
                if (Prop==0)
                {
                    Add(TEXT("AssayBench"),At,D);
                    Solid(At,185,80,91,D);
                    Lantern(At+E*69+FVector(0,0,91));
                }
                else if (Prop==1)
                {
                    for (int K : {-1,1}) Add(TEXT("Crate"),At+E*(K*36),D);
                    Add(TEXT("Crate"),At-E*36+FVector(0,0,65),D);
                    Solid(At,144,70,130,D);
                    Lantern(At+E*36+FVector(0,0,65));
                }
                else if (Prop==2)
                {
                    Add(TEXT("Glowcaps"),At,D);
                    Light(At+FVector(0,0,90),FColor(45,235,215),1200);
                }
                else if (Prop==3)
                {
                    Add(TEXT("Fence"),At,D);
                    Solid(At,220,42,122,D);
                }
                else
                {
                    struct FDressing { const TCHAR* Name; int Width,Depth,Height; };
                    constexpr FDressing Props[] = {
                        {TEXT("Rockfall"),154,68,76},{TEXT("Scree"),0,0,0},
                        {TEXT("Hoist"),208,76,201},{TEXT("Barricade"),252,76,196},
                        {TEXT("Kegs"),142,68,88},{TEXT("Crystals"),154,68,148}
                    };
                    const auto& Item = Props[Prop-4];
                    Add(Item.Name,At,D);
                    if (Item.Height) Solid(At,Item.Width,Item.Depth,Item.Height,D);
                    if (Prop==9) Light(At-N*55+FVector(0,0,150),FColor(91,188,255),1600);
                }
            }
        }
    }
}
}
