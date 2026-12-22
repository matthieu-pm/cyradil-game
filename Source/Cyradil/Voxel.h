#pragma once

#include "CoreMinimal.h"

class UProceduralMeshComponent;
class USceneComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UStaticMesh;

namespace Voxel
{
    struct FMeshFaceRecord
    {
        float Coordinates[9];
        uint8 Color[4];
    };
    static_assert(sizeof(FMeshFaceRecord) == 40);

    TArray<uint8> LoadFaces(const FString& Name);
    /** What M_Ground draws on a square metre. */
    enum ESurface { Wild, Trail, DirtRoad, Paved, Alley, Beach, Snow, Farmland };
    /** Roads and fields around the village, sampled once per metre. */
    struct FLand
    {
        void Read();
        /** Metres past the edge of the nearest road. Negative on the road. */
        float Edge(int32 North, int32 East) const { return Inside(North,East) ? Gaps[Slot(North,East)] : Far; }
        uint8 Surface(int32 North, int32 East) const { return Inside(North,East) ? Kinds[Slot(North,East)] : uint8(Wild); }
        /** Fills UV0 and UV1 as M_Ground expects, and swaps the old road squares for the ground beside them. */
        void Dress(const TArray<FVector>& Vertices, TArray<FLinearColor>& Colors, TArray<FVector2D>& Meters, TArray<FVector2D>& Kind,
            TArray<FVector2D>& Base) const;

        static constexpr float Far = 99;
        static constexpr int32 South = -260, West = -500, Rows = 580, Columns = 760;
    private:
        static bool Inside(int32 N, int32 E) { return N>=South && E>=West && N<South+Rows && E<West+Columns; }
        static int32 Slot(int32 N, int32 E) { return (N-South)*Columns+E-West; }
        void Pave(FVector2D From, FVector2D To, float Half, uint8 Kind);
        TArray<float> Gaps;
        TArray<uint8> Kinds;
        TArray<FBox2D> Fields;
    };
    /** With Land the part is drawn as ground and roads instead of plain blocks. */
    UProceduralMeshComponent* Add(USceneComponent* Parent, const FString& Name,
        FVector Offset = FVector::ZeroVector, FColor Tint = FColor::White, bool bWalkable = false, const FLand* Land = nullptr);
    UMaterialInterface* Material(const TCHAR* Name);
    /** A mesh for instancing, built from a .vxm the first time and shared after that. Null for a "<Name>Glow" that doesn't exist. */
    UStaticMesh* Asset(UObject* Owner, const FString& Name, UMaterialInterface* Material, bool SimpleCollision);
    /** True for plants that should wear M_Leaf. Stones, ores, logs, ice and anything with a glowing part stand still in M_Voxel. */
    bool Sways(const FString& Name);
    void Barriers(USceneComponent* Parent, const FString& File, TFunctionRef<bool(const FVector&)> Keep = [](const FVector&) { return true; });
    /** Instances the trees listed in Folder/groves.txt: name, position, then optionally yaw and scale. */
    void Groves(USceneComponent* Parent, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Crowns,
        const FString& Folder = TEXT("Village"));
    /** Every room and delve lies south of this and gets no cloud shadows. The open world starts at 168800. */
    constexpr double CloudEdge = 150000;
    void BuildRoom(USceneComponent* Parent);
    /** Spends the sun's shadow detail on what a camera this far from the heir can see. Call every frame. */
    void FitSun(double Distance);
}
