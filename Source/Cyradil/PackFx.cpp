#include "PackFx.h"
#include "SpellKit.h"
#include "ProceduralMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

using namespace SpellFx;

namespace
{
/** Seconds a stopped loop keeps drawing while what it threw out plays out. */
constexpr float Tail = 1.6f;
/** Centimetres per metre of the sampler. */
constexpr float Metre = 85;

FLinearColor Hex(uint32 Value) { return FFxKit::RGB(Value); }
}

ACyradilPackFx::ACyradilPackFx()
{
    PrimaryActorTick.bCanEverTick = true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

ACyradilPackFx* ACyradilPackFx::Play(UWorld* World, EPackFx Effect, const FVector& Location, const FVector& Direction,
                                     float Scale, FLinearColor Color)
{
    if (!World) return nullptr;
    const FRotator Facing = Direction.GetSafeNormal2D().IsZero() ? FRotator::ZeroRotator : Direction.GetSafeNormal2D().Rotation();
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    Params.bDeferConstruction = true;
    auto* Fx = World->SpawnActor<ACyradilPackFx>(Location,Facing,Params);
    if (!Fx) return nullptr;
    Fx->Effect = Effect;
    Fx->Scale = Scale;
    Fx->Color = Color;
    Fx->FinishSpawning(FTransform(Facing,Location));
    return Fx;
}

float ACyradilPackFx::Duration(EPackFx Effect)
{
    switch (Effect)
    {
    case EPackFx::StoneSpikes: return 1.3f;
    case EPackFx::WaterImpact: return .65f;
    case EPackFx::TidalNova: return .9f;
    case EPackFx::Tornado: return 1.1f;
    default: return UE_BIG_NUMBER;
    }
}

void ACyradilPackFx::BeginPlay()
{
    Super::BeginPlay();
    Mesh = FFxCanvas::CreateMesh(this,GetRootComponent(),GetActorLocation());
    Path.Add({0.f,GetActorLocation()});
    Draw();
}

void ACyradilPackFx::Stop()
{
    if (Stopped<0) Stopped = Time;
}

void ACyradilPackFx::Tick(float Delta)
{
    Super::Tick(Delta);
    Time += Delta;
    Path.Add({Time,GetActorLocation()});
    while (Path.Num()>2 && Path[1].Key<Time-Tail) Path.RemoveAt(0);
    const float End = Loops(Effect) ? (Stopped<0 ? UE_BIG_NUMBER : Stopped+Tail) : Duration(Effect);
    if (Time>=End)
    {
        Destroy();
        return;
    }
    Draw();
}

FVector ACyradilPackFx::Where(float When) const
{
    if (When<=Path[0].Key) return Path[0].Value;
    for (int32 I=1; I<Path.Num(); ++I)
        if (When<=Path[I].Key)
        {
            const float Span = Path[I].Key-Path[I-1].Key;
            return FMath::Lerp(Path[I-1].Value,Path[I].Value,Span>0 ? (When-Path[I-1].Key)/Span : 1.f);
        }
    return Path.Last().Value;
}

void ACyradilPackFx::Draw()
{
    const APlayerController* Player = GetWorld()->GetFirstPlayerController();
    if (!Player || !Mesh) return;
    FVector Camera;
    FRotator Rotation;
    Player->GetPlayerViewPoint(Camera,Rotation);
    FFxKit Fx;
    Fx.View(Camera,Rotation);
    Fx.Id = int32(GetUniqueID()%997);
    Fx.S = Fx.Clock = Time;
    Fx.D = GetActorForwardVector().GetSafeNormal2D();
    if (Fx.D.IsZero()) Fx.D = FVector::ForwardVector;
    Fx.Y = FVector::CrossProduct(FVector::UpVector,Fx.D);
    const FVector Z = FVector::UpVector;
    const float M = Metre*Scale;
    const FVector At = GetActorLocation();
    const float Until = Stopped<0 ? UE_BIG_NUMBER : Stopped;
    const bool bOwn = Color.A<=0;
    auto Trail = [&](const FVector& Offset, const FLinearColor& Tint, const FSpray& P) {
        Fx.Trail([&](float Born) { return Where(Born)+Offset; },Tint,P,Loops(Effect) ? Until : UE_BIG_NUMBER);
    };
    auto Local = [&](float X, float Y, float Up) { return At+Fx.D*(X*M)+Fx.Y*(Y*M)+Z*(Up*M); };

    switch (Effect)
    {
    case EPackFx::Boulder:
    {
        const FTones Rock = bOwn ? FTones::Earth() : FTones::From(Color);
        const FLinearColor Sand = bOwn ? Hex(0xc9a77c) : FLinearColor::LerpUsingHSV(Color,FLinearColor::White,.45f);
        const FVector Velocity = (Where(Time)-Where(Time-.1f))/.1f;
        const FVector Axis = Velocity.SizeSquared2D()>1 ? FVector::CrossProduct(Z,Velocity.GetSafeNormal2D()) : Fx.Y;
        const float Burn = Stopped<0 ? 0.f : FMath::Clamp((Time-Stopped)/.25f,0.f,1.f);
        if (Burn<1)
        {
            const FQuat Spin(Axis,Time*7);
            Fx.Rock(Rock,At,.32f*M,FVector(1,1,.9f),7,Spin,Burn);
            Fx.Rock(Rock,At+Spin.RotateVector(FVector(.12f,.08f,.1f)*M),.22f*M,FVector(1),19,Spin,Burn);
            Fx.Halo(At,.6f*M,Sand,.35f*(1-Burn));
        }
        Trail(FVector::ZeroVector,Sand,{.Style = Puff,.Count = 14,.Life = .7f,.Jitter = 0,.MinSpeed = .1f*M,.MaxSpeed = .5f*M,
                                         .Spread = 60,.Gravity = Z*(.3f*M),.Damping = 1.5f*M,.Radius = .15f*M,.Size = .17f*M,
                                         .Opacity = .85f,.bLoop = true});
        Trail(FVector::ZeroVector,Rock.Mid,{.Style = Chips,.Count = 12,.Life = .5f,.MinSpeed = .4f*M,.MaxSpeed = 1.5f*M,
                                            .Gravity = Z*(-6*M),.Radius = .2f*M,.Size = .05f*M,.bLoop = true});
        Trail(FVector::ZeroVector,Rock.Dark,{.Style = Shard,.Count = 10,.Life = .4f,.Jitter = .4f,.MinSpeed = .5f*M,.MaxSpeed = 2*M,
                                             .Gravity = Z*(-4*M),.Radius = .2f*M,.Size = .025f*M,.Aspect = 2.5f,.bLoop = true});
        const FVector Launch = Where(0);
        Fx.Flash(Launch,.7f*M,Sand,0,3,.14f);
        Fx.Splash(Launch,.6f*M,Sand,0,.25f,7);
        Fx.Spray(Launch,Sand,{.Style = Puff,.Count = 6,.Life = .45f,.MinSpeed = M,.MaxSpeed = 2.2f*M,.Gravity = Z*(.2f*M),
                              .Damping = 4*M,.Size = .2f*M});
        break;
    }
    case EPackFx::StoneSpikes:
    {
        const FTones Rock = bOwn ? FTones::Earth() : FTones::From(Color);
        const FLinearColor Sand = bOwn ? Hex(0xc9a77c) : FLinearColor::LerpUsingHSV(Color,FLinearColor::White,.45f);
        const float A = Time/1.1f;
        Fx.Cracks(At,1.15f*M,bOwn ? Hex(0xb07a48) : Color,0,1.3f,9,.2f);
        FRandom Random(uint32(Fx.Id*131+5));
        for (int32 I=0; I<25; ++I)
        {
            const bool bLip = I>=14;
            const FVector Spot = Random.Annulus(bLip ? .85f*M : .1f*M,bLip ? 1.1f*M : .75f*M);
            const float Size = Random.Range(bLip ? .07f : .09f,bLip ? .12f : .16f)*M;
            const float Up = FMath::Min(1.f,Time/.1f);
            if (A<1)
                Fx.Rock(Rock,At+Spot-Z*(Size*(1.1f-Up)),Size,FVector(1,1,.6f),uint32(I*3+1),FQuat(Z,Random.Next()*6),
                        FMath::SmoothStep(.85f,1.f,A));
        }
        struct FColumn { float X, Y, Lean, Side, Tall, Wide; };
        static constexpr FColumn Pillars[] = {{-.1f,-.1f,.25f,-.05f,1.5f,.22f},{.35f,.05f,.5f,.1f,1.1f,.17f},
                                              {-.45f,.2f,-.2f,.2f,1.f,.16f},{.1f,.4f,.3f,.55f,.9f,.14f},
                                              {-.15f,-.5f,-.25f,-.45f,.8f,.13f}};
        for (int32 I=0; I<5; ++I)
        {
            const FColumn& Column = Pillars[I];
            const float Age = (Time-I*.03f)/1.1f;
            if (!FFxKit::Live(Age)) continue;
            Fx.Spike(Rock,Local(Column.X,Column.Y,-.05f),Fx.D*Column.Lean+Z+Fx.Y*Column.Side,Column.Tall*M,Column.Wide*M,
                     uint32(I*7+3),Age/.11f,FMath::SmoothStep(.72f,1.f,Age));
        }
        Fx.Flash(At+Z*(.4f*M),.9f*M,Sand,0,4,.14f);
        Fx.Spray(At+Z*(.1f*M),Rock.Mid,{.Style = Chips,.Count = 16,.Life = .75f,.MinSpeed = 2.5f*M,.MaxSpeed = 6.5f*M,
                                        .Direction = Z,.Spread = 55,.Gravity = Z*(-10*M),.Damping = M,.Size = .045f*M,
                                        .Annulus = {.15f*M,.6f*M}});
        Fx.Spray(At+Z*(.1f*M),Rock.Light,{.Style = Chips,.Count = 16,.Life = 1.25f,.MinSpeed = 4.2f*M,.MaxSpeed = 7*M,
                                          .Direction = Z,.Spread = 6,.Gravity = Z*(-12*M),.Size = .035f*M,
                                          .Annulus = {0,.5f*M}});
        Fx.Spray(At+Z*(.25f*M),Sand,{.Style = Puff,.Count = 12,.Life = .9f,.Jitter = .2f,.MinSpeed = 1.5f*M,.MaxSpeed = 2.4f*M,
                                     .Direction = Z*.05f,.Spread = 5,.Gravity = Z*(.3f*M),.Damping = 1.2f*M,.Size = .22f*M,
                                     .Opacity = .9f,.Annulus = {.37f*M,.45f*M},.bRadial = true});
        Fx.Spray(At+Z*M,Rock.Dark,{.Style = Chips,.Count = 8,.Start = .05f,.Life = .75f,.MinSpeed = .6f*M,.MaxSpeed = 1.8f*M,
                                   .Direction = Z,.Spread = 75,.Gravity = Z*(-9*M),.Radius = .35f*M,.Size = .04f*M});
        Fx.Spray(At+Z*(.8f*M),Sand,{.Style = Puff,.Count = 10,.Start = .75f,.Life = .55f,.MinSpeed = .2f*M,.MaxSpeed = .6f*M,
                                    .Direction = Z,.Spread = 60,.Gravity = Z*(-.3f*M),.Damping = M,.Radius = .6f*M,
                                    .Size = .2f*M,.Opacity = .8f});
        break;
    }
    case EPackFx::WaterImpact:
    {
        const FLinearColor Water = bOwn ? Hex(0x3fa9f5) : Color;
        const FLinearColor Froth = FLinearColor::LerpUsingHSV(Water,FLinearColor::White,.8f);
        Fx.Flash(At,.8f*M,Froth,0,4,.14f);
        Fx.Splash(At,.75f*M,Water,0,.36f,9);
        Fx.Spray(At,Froth,{.Style = Puff,.Count = 4,.Life = .55f,.MinSpeed = M,.MaxSpeed = 2.6f*M,.Gravity = Z*(.2f*M),
                          .Damping = 5*M,.Size = .25f*M,.Opacity = .8f});
        Fx.Spray(At,Water,{.Style = Blob,.Count = 8,.Life = .5f,.MinSpeed = 1.5f*M,.MaxSpeed = 4*M,.Gravity = Z*(-7*M),
                           .Damping = 5*M,.Size = .09f*M,.Aspect = 1.6f});
        Fx.Spray(At,Water,{.Style = Blob,.Count = 26,.Life = .6f,.MinSpeed = 3*M,.MaxSpeed = 8*M,.Gravity = Z*(-10*M),
                           .Damping = 4*M,.Size = .035f*M,.Aspect = 2.5f});
        Fx.Spray(At,Froth,{.Style = Foam,.Count = 7,.Life = .6f,.MinSpeed = M,.MaxSpeed = 2.8f*M,.Gravity = Z*(-1.5f*M),
                          .Damping = 5*M,.Size = .14f*M});
        break;
    }
    case EPackFx::TidalNova:
    {
        const FLinearColor Water = bOwn ? Hex(0x3fa9f5) : Color;
        const FLinearColor Froth = FLinearColor::LerpUsingHSV(Water,FLinearColor::White,.8f);
        Fx.Puddle(At,1.5f*M,Water,0,.9f,6);
        Fx.Ripple(At,1.9f*M,Froth,0,.6f,0,.12f);
        if (FFxKit::Live(Time/.32f))
            Fx.Flat(Fx.Look(SpellFx::Splash,Water,Time/.32f,1,{10,.72f}),FFxKit::Lift(At,5),1.1f*M);
        Fx.Crown(At,.3f*M,2*M,.55f*M,Water,Time/.6f,14,.2f,.6f);
        Fx.Crown(At,.2f*M,.7f*M,.8f*M,Froth,Time/.4f,10,.15f,.5f);
        Fx.Flash(At+Z*(.3f*M),1.1f*M,Froth,0,4,.14f);
        Fx.Spray(At+Z*(.4f*M),Water,{.Style = Blob,.Count = 26,.Life = .55f,.MinSpeed = 3*M,.MaxSpeed = 4.2f*M,.Direction = Z*.35f,
                                     .Spread = 8,.Gravity = Z*(-9*M),.Size = .05f*M,.Aspect = 2.2f,.bRadial = true});
        Fx.Spray(At+Z*(.5f*M),Froth,{.Style = Foam,.Count = 18,.Life = .55f,.MinSpeed = 3.2f*M,.MaxSpeed = 4.2f*M,.Direction = Z*.1f,
                                    .Spread = 6,.Gravity = FVector::ZeroVector,.Damping = 4*M,.Size = .12f*M,.bRadial = true});
        Fx.Spray(At+Z*(.45f*M),Froth,{.Style = Puff,.Count = 8,.Life = .6f,.MinSpeed = 2.8f*M,.MaxSpeed = 3.8f*M,.Direction = Z*.15f,
                                     .Spread = 10,.Gravity = Z*(.5f*M),.Damping = 3*M,.Size = .2f*M,.Opacity = .7f,.bRadial = true});
        break;
    }
    case EPackFx::Tornado:
    {
        const FLinearColor Wind = bOwn ? Hex(0xbff5e0) : Color;
        const FLinearColor Pale = FLinearColor::LerpUsingHSV(Wind,FLinearColor::White,.6f);
        const FLinearColor Green = bOwn ? Hex(0x7cc85a) : Wind;
        Fx.Swirl(At,1.1f*M,Wind,0,1.1f,6,.4f,true);
        Fx.Flash(At+Z*(.4f*M),.8f*M,Pale,0,3,.14f);
        Fx.Funnel(At,.35f*M,1.1f*M,2.6f*M,Wind,Time/1.1f);
        Fx.Funnel(At,.15f*M,.45f*M,2.2f*M,Pale,Time/1.05f,2,1.6f,3.2f,.22f,4,.05f,.8f);
        Fx.Spray(At+Z*(.25f*M),Wind,{.Style = Dust,.Count = 18,.Life = .8f,.MinSpeed = 0,.MaxSpeed = 0,.Spread = 0,
                                     .Gravity = Z*(.6f*M),.Size = .16f*M,.Annulus = {.25f*M,.6f*M},.Orbit = 300,.Pull = .5f*M});
        Fx.Spray(At+Z*(.3f*M),Pale,{.Style = Stroke,.Count = 16,.Life = .5f,.MinSpeed = M,.MaxSpeed = 2*M,.Spread = 20,
                                    .Gravity = Z*(4*M),.Size = .05f*M,.Aspect = 4,.Annulus = {.3f*M,.55f*M},.Orbit = 600,
                                    .Pull = .3f*M});
        Fx.Spray(At+Z*(.2f*M),Green,{.Style = SpellFx::Leaf,.Count = 18,.Life = .9f,.MinSpeed = .5f*M,.MaxSpeed = 1.5f*M,.Spread = 20,
                                    .Gravity = Z*(3*M),.Size = .07f*M,.Annulus = {.4f*M,.95f*M},.Orbit = 450,.Pull = .4f*M});
        break;
    }
    case EPackFx::WindAura:
    {
        const FLinearColor Wind = bOwn ? Hex(0xbff5e0) : Color;
        const FLinearColor Pale = FLinearColor::LerpUsingHSV(Wind,FLinearColor::White,.6f);
        const FLinearColor Green = bOwn ? Hex(0x7cc85a) : Wind;
        Fx.Ripple(At,M,Wind,0,.4f,0,.2f);
        Fx.Flash(At+Z*(.3f*M),.7f*M,Pale,0,3,.14f);
        for (int32 I=0; I<2; ++I)
        {
            const float Cycle = (Time+I*.6f)/1.2f;
            const float Age = FMath::Frac(Cycle);
            if (Time-Age*1.2f>Until) continue;
            Fx.Flat(Fx.Look(SpellFx::Swirl,Wind,Age,FMath::Min(1.f,1.6f*FMath::Sin(Age*PI)),{6,.4f}),FFxKit::Lift(At),M,Cycle*2.5f);
        }
        const float Fade = Stopped<0 ? FMath::Min(1.f,Time/.3f) : FMath::Max(0.f,1-(Time-Stopped)/.4f);
        if (Fade>0)
            for (int32 I=0; I<3; ++I)
            {
                FLook L = Fx.Look(Stroke,I%2 ? Pale : Wind,0,Fade,{1,0});
                Fx.Arc(L,At+Z*((.45f+.35f*I)*M),Fx.D,Fx.Y,(.68f-.06f*I)*M,Time*(260+40*I)+I*120,150,.08f*M);
            }
        Trail(Z*(.15f*M),Pale,{.Style = Stroke,.Count = 10,.Life = 1,.MinSpeed = .3f*M,.MaxSpeed = .6f*M,.Spread = 10,
                               .Gravity = Z*(.8f*M),.Size = .06f*M,.Aspect = 4,.bLoop = true,.Annulus = {.3f*M,.65f*M},
                               .Orbit = 160,.Pull = .1f*M});
        Trail(Z*(.2f*M),Green,{.Style = SpellFx::Leaf,.Count = 10,.Life = 1.2f,.MinSpeed = .3f*M,.MaxSpeed = .8f*M,.Spread = 15,
                              .Gravity = Z*(.8f*M),.Size = .06f*M,.bLoop = true,.Annulus = {.45f*M,.62f*M},.Orbit = 280,
                              .Pull = .15f*M});
        Trail(Z*(.1f*M),Wind,{.Style = Stroke,.Count = 8,.Life = .6f,.MinSpeed = 1.2f*M,.MaxSpeed = 2.2f*M,.Spread = 10,
                              .Gravity = FVector::ZeroVector,.Size = .03f*M,.Aspect = 5,.bLoop = true,
                              .Annulus = {.3f*M,.62f*M}});
        Fx.Spray(Where(0)+Z*(.15f*M),Green,{.Style = SpellFx::Leaf,.Count = 10,.Life = .6f,.MinSpeed = 2*M,.MaxSpeed = 3.5f*M,
                                           .Direction = Z*.6f,.Spread = 25,.Gravity = Z*(-3*M),.Damping = 2*M,.Size = .06f*M,
                                           .Annulus = {.4f*M,.62f*M},.bRadial = true});
        break;
    }
    }
    Fx.Submit(Mesh);
}
