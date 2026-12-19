#pragma once

#include "SpellFx.h"

/**
 * Building blocks shared by the spell visuals and the standalone effects: flashes, splashes, swirls,
 * ripples, cracks, funnels, crowns, bolts and particle sprays, all timed from one clock.
 */
namespace SpellFx
{
/** FSpray style for tumbling solid rock chips. */
constexpr uint8 Chips = 0;

/**
 * A layer of particles for FFxKit::Spray. Distances are centimetres, times seconds (Start counts
 * from the release). Fill it with designated initializers in this order, such as
 * {.Style = Puff, .Count = 6, .Life = .5f, .MinSpeed = 60, .MaxSpeed = 160, .Size = 22}.
 */
struct FSpray
{
    uint8 Style = Shard;
    int32 Count = 10;
    float Start = 0;
    float Life = .6f;
    float Window = 0;   // spawn the particles over this many seconds (0 = all at once)
    float Jitter = .3f; // shortens each life by up to this fraction
    float MinSpeed = 150, MaxSpeed = 400;
    FVector Direction = FVector::UpVector;
    float Spread = 180; // degrees round Direction
    FVector Gravity = FVector(0,0,-900);
    float Damping = 0;
    float Radius = 0;   // emit from a ball this wide
    float Size = 10;    // half width
    float Aspect = 3;   // length against width for shards, droplets and streaks
    float Opacity = 1;
    bool bLoop = false;
    bool bLight = false; // Glint or Halo in the additive pass instead
    FVector2D Annulus = FVector2D::ZeroVector; // emit from a flat ring this wide (inner, outer) instead
    bool bRadial = false; // fly out from the centre, Direction added to the way out
    float Orbit = 0;      // degrees a second round the centre
    float Pull = 0;       // centimetres a second in towards the centre
};

struct FFxKit : FFxCanvas
{
    /** Salts every seed, so two effects drawn side by side differ. */
    int32 Id = 0;
    /** 0, 1 or 2: windups gather more sparks at higher ranks. */
    int32 Rank = 0;
    /** True during the windup. */
    bool Charging = false;
    /** 0..1 through the windup, 1 from the release on. */
    float Q = 1;
    /** Seconds since the release; negative during the windup. */
    float S = 0;
    /** Seconds since the effect began, for flicker and spin. */
    float Clock = 0;
    /** Flat aim direction, its flat side and up. */
    FVector D = FVector::ForwardVector, Y = FVector::RightVector, Z = FVector::UpVector;
    int32 Serial = 0;

    static FLinearColor RGB(uint32 Hex) { return FLinearColor::FromSRGBColor(FColor(Hex>>16,Hex>>8,Hex)); }
    /** A flat direction Degrees round from the aim direction. */
    FVector Rad(float Degrees) const
    {
        const float A = FMath::DegreesToRadians(Degrees);
        return D*FMath::Cos(A)+Y*FMath::Sin(A);
    }
    /** 0..1 through a stage that begins Start seconds after the release and lasts Life seconds (outside 0..1 when not playing). */
    float After(float Start, float Life) const { return (S-Start)/Life; }
    static bool Live(float Age) { return Age>=0 && Age<1; }
    /** The Start that puts a stage of Life seconds at Age right now, to pin a windup stage to Q: Swirl(P,90,C,At(Q),1). */
    float At(float Age, float Life = 1) const { return S-Age*Life; }
    /** A fresh seed for the next shape, stable from frame to frame. */
    float Seed() { return FMath::Frac(++Serial*.618034f+Id*.1379f); }
    FLook Look(uint8 Style, const FLinearColor& Color, float Age, float Opacity = 1, FVector2D Extra = {0,0})
    {
        FLook L;
        L.Style = Style;
        L.Color = Color;
        L.Age = FMath::Clamp(Age,0.f,1.f);
        L.Opacity = Opacity;
        L.Seed = Seed();
        L.Extra = Extra;
        return L;
    }
    /** Where something flying From → To is, leaving Start seconds after the release and arriving Travel seconds later. */
    FVector Fly(const FVector& From, const FVector& To, float Start, float Travel, float Arc = 0) const
    {
        const float T = FMath::Clamp(After(Start,Travel),0.f,1.f);
        return FMath::Lerp(From,To,T)+Z*(Arc*4*T*(1-T));
    }
    /** Up from a floor point: keeps decals just above the ground. */
    static FVector Lift(const FVector& Floor, float Height = 3) { return Floor+FVector(0,0,Height); }

    // Building blocks shared by every class.

    /** A star flash in the additive pass, Life seconds from Start. */
    void Flash(const FVector& At, float Size, const FLinearColor& Color, float Start = 0, float Rays = 3, float Life = .2f)
    {
        const float A = After(Start,Life);
        if (Live(A)) Glow(Look(SpellFx::Flash,Color,A,1,{Rays,.38f}),At,Size);
    }
    /** A soft glow in the additive pass. */
    void Halo(const FVector& At, float Size, const FLinearColor& Color, float Opacity = 1)
    {
        Glow(Look(SpellFx::Halo,Color,0,Opacity),At,Size);
    }
    /** The windup: strokes spiralling in, a growing glow and sparks drawn to the point. */
    void Gather(const FVector& At, float Size, const FLinearColor& Color, int32 Arms = 5)
    {
        if (!Charging) return;
        Sprite(Look(SpellFx::Swirl,Color,Q,1,{-float(Arms),.6f}),At,Size*(1.1f-.3f*Q));
        Halo(At,Size*(.4f+.5f*Q),Color,.5f+.5f*Q);
        for (int32 I=0; I<4+Rank; ++I)
        {
            const float Phase = FMath::Frac(Q*1.6f+I*.37f);
            const FVector Out = (Right*FMath::Cos(I*2.4f)+Up*FMath::Sin(I*2.4f))*(Size*1.1f*(1-Phase));
            Along(Look(Shard,Color,Phase),At+Out,-Out,Size*.07f*(1-Phase*.5f),Size*.2f*(1-Phase*.5f));
        }
    }
    /** A splash bursting out as a ring and flinging drops, Life seconds from Start. */
    void Splash(const FVector& At, float Size, const FLinearColor& Color, float Start = 0, float Life = .4f, float Fingers = 8)
    {
        const float A = After(Start,Life);
        if (Live(A)) Sprite(Look(SpellFx::Splash,Color,A,1,{Fingers,.72f}),At,Size);
    }
    /** Comet strokes spinning round a point: out as a burst (Turns > 0), on the ground if bGround. */
    void Swirl(const FVector& At, float Size, const FLinearColor& Color, float Start, float Life, int32 Arms = 6,
               float Turns = .4f, bool bGround = false, bool bCharge = false)
    {
        const float A = After(Start,Life);
        if (!Live(A)) return;
        const FLook L = Look(SpellFx::Swirl,Color,A,bGround ? .9f : 1,{bCharge ? -float(Arms) : float(Arms),Turns});
        if (bGround) Flat(L,Lift(At),Size);
        else Sprite(L,At,Size);
    }
    /** A ring running out over the floor. */
    void Ripple(const FVector& Floor, float Radius, const FLinearColor& Color, float Start = 0, float Life = .6f,
                float Ticks = 0, float Thickness = .18f)
    {
        const float A = After(Start,Life);
        if (Live(A)) Flat(Look(SpellFx::Ripple,Color,A,1,{Thickness,Ticks}),Lift(Floor,4),Radius);
    }
    /** Cracked floor with a crater, its seams glowing in Glow as they cool. */
    void Cracks(const FVector& Floor, float Radius, const FLinearColor& Glow, float Start = 0, float Life = 1.1f,
                float Count = 9, float Crater = .22f)
    {
        const float A = After(Start,Life);
        if (Live(A)) Flat(Look(SpellFx::Cracks,Glow,A,1,{Count,Crater}),Lift(Floor,2),Radius);
    }
    /** A magic circle on the floor at Age 0..1 of its life. */
    void Sigil(const FVector& Floor, float Radius, const FLinearColor& Color, float Age, float Sides = 3, float Spokes = 12,
               float Turn = 0)
    {
        if (Live(Age)) Flat(Look(SpellFx::Sigil,Color,Age,1,{Spokes,Sides}),Lift(Floor,3),Radius,Turn);
    }
    /** A puddle that spreads, fizzes and dries. */
    void Puddle(const FVector& Floor, float Radius, const FLinearColor& Color, float Start = 0, float Life = 1.1f,
                float Bubbles = 7)
    {
        const float A = After(Start,Life);
        if (Live(A)) Flat(Look(Pool,Color,A,1,{Bubbles,.65f}),Lift(Floor,2),Radius);
    }
    /** A tongue of fire Size wide at Age 0..1 of its life. */
    void Fire(const FVector& At, float Size, const FLinearColor& Color, float Age, float Lean = 0)
    {
        if (Live(Age)) Sprite(Look(Flame,Color,Age,1,{Clock*1.3f+Id,0}),At+Up*(Size*.7f),Size*(1-.25f*Age),Lean,1.6f);
    }
    /** A jagged bolt of lightning from A to B that re-forks every few frames. */
    void Bolt(const FVector& A, const FVector& B, const FLinearColor& Color, float Width, float Jag = .18f, float Opacity = 1,
              int32 Salt = 0)
    {
        const FVector Axis = B-A;
        const float Length = Axis.Size();
        if (Length<1) return;
        const FVector Side = FVector::CrossProduct(Axis/Length,Forward).GetSafeNormal();
        const int32 Steps = FMath::Clamp(int32(Length/45),4,24);
        FRandom Random(uint32(Id*977+Salt*131+FMath::FloorToInt(Clock*18)));
        TArray<FVector, TInlineAllocator<26>> Points;
        for (int32 I=0; I<=Steps; ++I)
        {
            const float T = float(I)/Steps;
            const float Swing = (I==0 || I==Steps) ? 0 : (Random.Next()-.5f)*2*Jag*Length*FMath::Min(1.f,4*T*(1-T)+.3f);
            Points.Add(A+Axis*T+Side*Swing+Z*(Random.Next()-.5f)*Jag*Length*.3f);
        }
        const FLook L = Look(Stroke,Color,0,Opacity,{.2f,0});
        Path(L,Points,[Width](float T) { return Width*(1-.5f*T); });
        FLook Soft = L;
        Soft.Style = GlowStroke;
        Path(Soft,Points,[Width](float) { return Width*3.5f; },true);
    }
    /** A speed line of air or light flying head first, at Age 0..1 of its life. */
    void Wisp(const FVector& Head, const FVector& Direction, float Length, float Width, const FLinearColor& Color, float Age,
              float Bend = 0)
    {
        if (!Live(Age)) return;
        const float Grow = FMath::SmoothStep(0.f,.25f,Age), Catch = .9f*FMath::SmoothStep(.5f,1.f,Age);
        const float Span = FMath::Max(Grow-Catch,.02f);
        FLook L = Look(Stroke,Color,Age,1-FMath::SmoothStep(.85f,1.f,Age),{1,0});
        Streak(L,Head-Direction.GetSafeNormal()*(Length*Span),Head,Width*(1-.4f*Age),Bend*Span);
    }
    /** A funnel of air (or light) spiralling up from Floor, at Age 0..1 of its life. */
    void Funnel(const FVector& Floor, float Radius, float Top, float Height, const FLinearColor& Color, float Age,
                float Bands = 3, float Twist = 1.2f, float Spin = 2.2f, float Width = .3f, float Dashes = 0, float Veil = .1f,
                float Opacity = 1, float Grow = .2f, float Unwind = .7f)
    {
        if (!Live(Age)) return;
        const float Rise = Grow>0 ? 1-FMath::Square(1-FMath::Min(1.f,Age/Grow)) : 1.f;
        const float Open = Unwind<1 ? FMath::SmoothStep(Unwind,1.f,Age) : 0.f;
        FLook L = Look(SpellFx::Funnel,Color,Age,Opacity*(1-Open),{Bands,Dashes});
        L.Seed = Width*(1-.6f*Open);
        L.Color.A = Veil;
        const float Wide = FMath::Lerp(.35f,1.f,Rise);
        const FVector Sway(FMath::Sin(Clock*2.3f)*Radius*.4f,FMath::Cos(Clock*1.7f)*Radius*.4f,0);
        Ring(L,Floor,Radius*Wide,Top*Wide*(1+Open*1.2f),Height*Rise*(1+.25f*Open),28,Clock*Spin,1,Twist,1,0,1,Sway);
    }
    /** A ring of liquid jumping up round Floor, From → To wide, flinging drops off its fingers. */
    void Crown(const FVector& Floor, float From, float To, float Height, const FLinearColor& Color, float Age,
               float Fingers = 10, float Rise = .15f, float Sink = 1)
    {
        if (!Live(Age)) return;
        const float Radius = FMath::Lerp(From,To,1-FMath::Pow(1-Age,2.5f));
        const float Up = (Rise>0 ? 1-FMath::Square(1-FMath::Min(1.f,Age/Rise)) : 1.f)*(1-FMath::SmoothStep(Sink,1.f,Age));
        const float Tall = FMath::Max(Height*Up,1.f);
        FLook L = Look(Band,Color,Age,1,{Fingers,UE_TWO_PI*Radius/Tall});
        Ring(L,Lift(Floor,1),Radius,Radius*(Fingers>0 ? 1.35f : 1.f),Tall*1.15f,28,0,1,0,1.15f);
    }

    /** A layer of particles from At, coloured Color. */
    void Spray(const FVector& At, const FLinearColor& Color, const FSpray& P)
    {
        Trail([&At](float) { return At; },Color,P);
    }
    /**
     * A layer of particles from a moving emitter: each starts where Source(Born) says the emitter was
     * Born seconds into the effect, and none are born after Until.
     */
    void Trail(TFunctionRef<FVector(float)> Source, const FLinearColor& Color, const FSpray& P, float Until = UE_BIG_NUMBER)
    {
        FBurst Burst;
        Burst.Count = P.Count;
        Burst.Life = P.Life;
        Burst.Window = P.Window;
        Burst.Delay = P.Start;
        Burst.Jitter = P.Jitter;
        Burst.Seed = uint32(Id*31+(++Serial)*7);
        Burst.bLoop = P.bLoop;
        const float Time = P.bLoop ? Clock : S;
        const FTones Tones = FTones::From(Color);
        Burst.Run(Time,[&](int32 I, float Age, float Seconds, FRandom& Random) {
            if (Time-Seconds>Until) return;
            const FVector At = Source(Time-Seconds);
            FVector Offset = P.Annulus.Y>0 ? Random.Annulus(P.Annulus.X,P.Annulus.Y) : FVector::ZeroVector;
            FVector Base = P.Direction;
            if (P.bRadial)
            {
                FVector Out = Offset.GetSafeNormal2D();
                if (Out.IsZero()) Out = Random.Annulus(1,1);
                Base = (Out+P.Direction).GetSafeNormal();
            }
            const FVector Dir = Random.Cone(Base,P.Spread);
            const FVector From = At+Offset+(P.Radius>0 ? Random.Cone(FVector::UpVector,180)*(P.Radius*Random.Next()) : FVector::ZeroVector);
            const FVector Velocity = Dir*Random.Range(P.MinSpeed,P.MaxSpeed);
            auto Where = [&](float T) {
                FVector Point = Ballistic(From,Velocity,P.Gravity,P.Damping,T);
                if (P.Orbit==0 && P.Pull==0) return Point;
                const FVector Flat = FVector(Point.X-At.X,Point.Y-At.Y,0);
                const float Reach = Flat.Size();
                const float Shrink = Reach>1 ? FMath::Max(0.f,1-P.Pull*T/Reach) : 1.f;
                const FVector Turned = Flat.RotateAngleAxis(P.Orbit*T,FVector::UpVector)*Shrink;
                return FVector(At.X+Turned.X,At.Y+Turned.Y,Point.Z);
            };
            const FVector Here = Where(Seconds);
            const FVector Heading = Where(Seconds+.03f)-Here;
            const float Scale = P.Size*Random.Range(.7f,1.3f);
            FLook L;
            L.Style = P.Style;
            L.Color = Color;
            L.Age = Age;
            L.Opacity = P.Opacity;
            L.Seed = Random.Next();
            switch (P.Style)
            {
            case Chips:
                Rock(Tones,Here,Scale*(1-FMath::SmoothStep(.8f,1.f,Age)),FVector(1,1,.8f),I*13+Serial,
                     FQuat(Dir,Seconds*6+L.Seed*6));
                break;
            case Shard:
            {
                const float Shrink = 1-Age*Age;
                Along(L,Here,Heading,Scale*Shrink,Scale*P.Aspect*Shrink);
                break;
            }
            case Blob:
                L.Extra = {-P.Aspect,1};
                Along(L,Here,Heading,Scale,Scale*P.Aspect);
                break;
            case Stroke:
                L.Extra = {1,0};
                Streak(L,Here-Heading.GetSafeNormal()*(Scale*P.Aspect*2*(1-Age)),Here,Scale*(1-.5f*Age));
                break;
            case Dust:
                Along(L,Here,Heading,Scale*FMath::Lerp(.55f,1.15f,1-FMath::Square(1-Age)),Scale*P.Aspect*.5f);
                break;
            case Puff:
                Sprite(L,Here,Scale*FMath::Lerp(.45f,1.f,1-FMath::Pow(1-Age,3)));
                break;
            case Foam:
                Sprite(L,Here,Scale*FMath::Lerp(.4f,1.f,1-FMath::Square(1-FMath::Min(1.f,Age*4))));
                break;
            case Flame:
                L.Extra = {Clock*1.3f+I,0};
                Sprite(L,Here+Up*(Scale*.6f),Scale*(1-.4f*Age),0,1.6f);
                break;
            case Leaf:
            {
                const float Flip = FMath::Cos(Seconds*Random.Range(-10,10)*1.6f+L.Seed*40);
                L.Extra = {Flip,L.Seed};
                const float Shrink = 1-FMath::SmoothStep(.75f,1.f,Age);
                Sprite(L,Here,Scale*Shrink,Seconds*Random.Range(-8,8));
                break;
            }
            default:
                if (P.bLight)
                    Glow(L,Here,Scale*(1-Age*Age));
                else
                    Sprite(L,Here,Scale);
            }
        });
    }

};
}
