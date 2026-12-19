#pragma once

#include "CoreMinimal.h"

class UProceduralMeshComponent;

/**
 * Cartoon effects in flat tones with a dark outline, after the CC0 "Earth, Water & Wind Spells"
 * sampler by SquigglyFish. Everything is rebuilt on the CPU each frame into one procedural mesh
 * with three sections: the cartoon pass (M_Spell, sorted back to front), additive light
 * (M_SpellLight) and solid rock and crystal (M_SpellSolid). Positions are world centimetres.
 */
namespace SpellFx
{
/** Shapes of the cartoon pass, matching Tools/spell.usf. */
enum EStyle : uint8
{
    Splash = 1, Swirl, Funnel, Band, Ribbon, Stroke, Leaf, Dust, Puff, Foam, Cracks, Ripple, Blob, Pool, Shard, Flame, Sigil
};
/** Shapes of the additive pass, matching Tools/spell_light.usf. */
enum ELight : uint8 { Flash = 1, Halo, GlowStroke, Glint };

/** One shape's look: its style, colour, age through its life (0..1) and two style parameters. */
struct FLook
{
    uint8 Style = Stroke;
    FLinearColor Color = FLinearColor::White;
    float Age = 0;
    float Opacity = 1;
    float Seed = 0;
    FVector2D Extra = FVector2D::ZeroVector;
};

/** Three facet tones for solid shapes, lit from above. */
struct FTones
{
    FLinearColor Light, Mid, Dark;
    static FTones Earth();
    /** Tones taken from one colour: pale lit tops, the colour itself, dark undersides. */
    static FTones From(FLinearColor Color);
};

/** A small deterministic random stream, so a frame can be redrawn identically from its seed. */
struct FRandom
{
    uint32 State;
    explicit FRandom(uint32 Seed);
    float Next();
    float Range(float Min, float Max) { return Min+(Max-Min)*Next(); }
    /** A unit vector within Spread degrees of Direction. */
    FVector Cone(const FVector& Direction, float Spread);
    /** A point in a flat ring round the Z axis. */
    FVector Annulus(float Inner, float Outer);
};

/** Where a particle is T seconds after launch, with linear damping like Godot's CPU particles. */
FVector Ballistic(const FVector& From, const FVector& Velocity, const FVector& Gravity, float Damping, float T);

/** A layer of particles: Count of them, each living Life seconds, spawned over Window seconds after Delay. */
struct FBurst
{
    int32 Count = 1;
    float Life = 1;
    float Window = 0;
    float Delay = 0;
    float Jitter = 0; // shortens each life by up to this fraction
    uint32 Seed = 1;
    bool bLoop = false;

    /** Calls Each(Index, Age 0..1, Seconds alive, Random) for every particle alive at Time. */
    template<typename F> void Run(float Time, F&& Each) const
    {
        for (int32 I=0; I<Count; ++I)
        {
            const float Born = Delay+(Count>1 ? Window*I/(Count-1) : 0.f);
            float Since = Time-Born;
            if (Since<0) continue;
            int32 Cycle = 0;
            if (bLoop)
            {
                Cycle = FMath::FloorToInt(Since/Life);
                Since -= Cycle*Life;
            }
            FRandom Random(Seed*7919u+I*104729u+Cycle*15485863u);
            const float Span = Life*(1-Jitter*Random.Next());
            if (Since>=Span) continue;
            Each(I,Since/Span,Since,Random);
        }
    }
};

struct FFxCanvas
{
    FVector Eye = FVector::ZeroVector;
    FVector Forward = FVector::ForwardVector;
    FVector Right = FVector::RightVector;
    FVector Up = FVector::UpVector;

    void View(const FVector& Camera, const FRotator& Rotation);

    /** A camera-facing quad Size wide (half width) and Size*Aspect tall, turned Roll radians on screen. */
    void Sprite(const FLook& Look, const FVector& At, float Size, float Roll = 0, float Aspect = 1);
    /** A camera-facing quad whose +Y runs along Direction as seen on screen (a speed line, a droplet). */
    void Along(const FLook& Look, const FVector& Center, const FVector& Direction, float HalfWidth, float HalfLength);
    /** A quad lying on the ground, drawn first and without the soft fade. */
    void Flat(const FLook& Look, const FVector& Center, float Size, float Yaw = 0);
    /** A quad spanned by two half axes (a standing sheet). */
    void Plane(const FLook& Look, const FVector& Center, const FVector& U, const FVector& V);
    /**
     * An open ring standing on Foot: Segments facets from Radius at the foot to Top at Height.
     * ShapeUV.x runs Shift..Shift+Span round it minus Twist times the height, ShapeUV.y 0..VTop up it.
     * Arc limits it to part of the circle, starting at Start degrees. Sway leans its top.
     */
    void Ring(const FLook& Look, const FVector& Foot, float Radius, float Top, float Height, int32 Segments,
              float Shift = 0, float Span = 1, float Twist = 0, float VTop = 1, float Start = 0, float Arc = 1,
              const FVector& Sway = FVector::ZeroVector);
    /** A ribbon along Points, Width(s) half wide, s = 0 at the first point to 1 at the last. */
    void Path(const FLook& Look, TArrayView<const FVector> Points, TFunctionRef<float(float)> Width,
              bool bLight = false, bool bFlat = false);
    /** A stroke round Center in the plane of U and V, from Start sweeping Sweep degrees, head at the end. */
    void Arc(const FLook& Look, const FVector& Center, const FVector& U, const FVector& V, float Radius,
             float Start, float Sweep, float Width, bool bFlat = false, float Drift = 0);
    /** A straight stroke from Tail to Head with a round head and a long taper. */
    void Streak(const FLook& Look, const FVector& Tail, const FVector& Head, float Width, float Bend = 0);
    /** Light: a camera-facing additive quad. */
    void Glow(const FLook& Look, const FVector& At, float Size);

    /** A lumpy low-poly rock. Spin turns it; Burn crumbles it; Heat lights its veins in Glow. */
    void Rock(const FTones& Tones, const FVector& At, float Radius, const FVector& Stretch, uint32 Seed,
              const FQuat& Spin, float Burn = 0, float Heat = 0, FLinearColor Glow = FLinearColor::Black);
    /** A jagged spike from Foot along Direction, Rise 0..1 of the way out of the ground. */
    void Spike(const FTones& Tones, const FVector& Foot, const FVector& Direction, float Height, float Radius,
               uint32 Seed, float Rise = 1, float Burn = 0, float Heat = 0, FLinearColor Glow = FLinearColor::Black,
               float Jag = .35f, float Bend = .12f, float Taper = 1.5f, float Strata = 7);
    /** A clean faceted crystal from A to B: pointed at both ends, widest at Waist (0..1). */
    void Crystal(const FTones& Tones, const FVector& A, const FVector& B, float Radius, int32 Sides = 6,
                 float Waist = .3f, float Heat = 0, FLinearColor Glow = FLinearColor::Black, float Burn = 0, uint32 Seed = 0);
    /** A faceted box. */
    void Box(const FTones& Tones, const FVector& Center, const FVector& HalfSize, const FQuat& Rotation,
             float Heat = 0, FLinearColor Glow = FLinearColor::Black);

    bool IsEmpty() const;
    /** Replaces the mesh's sections: 0 cartoon, 1 light, 2 solid. */
    void Submit(UProceduralMeshComponent* Mesh);
    /**
     * Creates a mesh that draws in world space with the three spell materials, warmed up at WarmAt.
     */
    static UProceduralMeshComponent* CreateMesh(UObject* Outer, USceneComponent* Parent, const FVector& WarmAt);
    /**
     * Replaces the mesh with one invisible triangle per material at At. A material shows as the grey
     * fallback until it has been drawn once, which would spoil the first cast, so keep these in view
     * for a moment before any effect plays.
     */
    static void Warm(UProceduralMeshComponent* Mesh, const FVector& At);

private:
    struct FLayer
    {
        TArray<FVector> Points, Normals;
        TArray<FVector2D> Shape, Style, Phase, Extra;
        TArray<FLinearColor> Colors;
        TArray<int32> Indices;
        void Vertex(const FVector& P, const FVector& N, FVector2D UV, FVector2D S, FVector2D Ph, FVector2D E, const FLinearColor& C);
        void Reset();
    };
    struct FPiece
    {
        int32 First, Count;
        double Key;
    };
    FLayer Layers[3];
    TArray<FPiece> Pieces;
    int32 Open = INDEX_NONE;

    void Begin();
    void End(const FVector& Center, bool bGround = false);
    void Quad(FLayer& Layer, const FLook& Look, const FVector Corners[4], uint8 Style, float Opacity);
    /** One flat-lit triangle of a solid shape, facing away from Center. Shade darkens it (strata). */
    void Facet(const FVector& A, const FVector& B, const FVector& C, const FVector& Center, const FTones& Tones,
               FVector2D UA, FVector2D UB, FVector2D UC, float Kind, float Seed, float Burn, float Heat,
               const FLinearColor& Glow, float Shade = 1);
};
}
