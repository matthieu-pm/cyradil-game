#include "Monster.h"

#include "EngineUtils.h"
#include "Voxel.h"
#include "VoxelMotion.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
constexpr double BossLeash = 3200;
/** How long somebody it is fighting can stay out of sight. The vale's own creatures give up at once. */
float Patience(int32 Id) { return Id<Beast::Burrdog ? 0 : Beast::Species[Id].Rank==Beast::Boss ? 8 : 2.5f; }

TSharedPtr<const FVoxelMotion> MotionFor(int32 Id)
{
    static TSharedPtr<const FVoxelMotion> Loaded[Beast::SpeciesCount];
    if (!Loaded[Id])
    {
        const auto& Kind = Beast::Species[Id];
        const FString Name = FString(UTF8_TO_TCHAR(Kind.Folder))/UTF8_TO_TCHAR(Kind.Name);
        auto Motion = MakeShared<FVoxelMotion>();
        if (!FCStringAnsi::Strcmp(Kind.Folder,"Goblins") || !FCStringAnsi::Strcmp(Kind.Folder,"Skeletons") ? Motion->LoadGoblin(Name) : Motion->Load(Name)) Loaded[Id] = Motion;
        else UE_LOG(LogTemp,Error,TEXT("Could not load the movements of %s"),*Name);
    }
    return Loaded[Id];
}
}

AMonster::AMonster()
{
    GetCapsuleComponent()->InitCapsuleSize(50,76);
    Model = CreateDefaultSubobject<USceneComponent>(TEXT("Model"));
    Model->SetupAttachment(GetRootComponent());
    Model->SetRelativeRotation(FRotator(0,180,0));
    auto* Move = GetCharacterMovement();
    Move->bRunPhysicsWithNoController = true;
    Move->BrakingDecelerationWalking = 2800;
    Move->MaxStepHeight = 20;
}

bool AMonster::Init(int32 InSpecies, int32 Level)
{
    Species = InSpecies;
    Animation = MotionFor(Species);
    if (!Animation) return false;
    Combat = Beast::FCombat(Species,Level);
    Ritual = Beast::FRitual(Species);
    if (Kind().Rank==Beast::Boss && Species>=Beast::Burrdog)
    {
        Leash = BossLeash;
        GetCharacterMovement()->MaxStepHeight = 70;
    }
    GetCapsuleComponent()->SetCapsuleSize(Kind().Radius,Kind().Half);
    Model->SetRelativeLocation(FVector(0,0,-Kind().Half));
    Model->SetRelativeScale3D(FVector(Kind().Scale));
    GetCharacterMovement()->MaxWalkSpeed = Kind().Speed;
    const FString Folder = UTF8_TO_TCHAR(Kind().Folder);
    for (const FString& Name : Animation->Names) Parts.Add(Voxel::Add(Model,Folder/Name));
    GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Home = GetActorLocation();
    Time = FMath::FRandRange(0.f,2.f);
    Animate(0);
    if (Species>=Beast::Burrdog)
        for (const auto& Part : Parts)
            Top = FMath::Max<float>(Top,Part->CalcBounds(Part->GetComponentTransform()).GetBox().Max.Z-Home.Z);
    return true;
}

FString AMonster::Title() const
{
    return UTF8_TO_TCHAR(Kind().Label);
}

float AMonster::Height() const
{
    return FMath::Max(Top+16,Kind().Half+34);
}

void AMonster::Animate(float Delta)
{
    using Clip = FVoxelMotion;
    Time += Delta;
    auto Id = Clip::Idle;
    float Seconds = Time;
    if (!Combat.Health)
    {
        Id = Clip::Death;
        Seconds = Combat.Dead;
    }
    else if (const auto* Rite = Ritual.Announced())
    {
        // Rears back and holds, then strikes on the very moment the mark fills.
        Id = Clip::Attack;
        Seconds = Ritual.Left<Kind().Contact-.34f ? Kind().Contact-Ritual.Left : FMath::Min(.34f,(Rite->Warn-Ritual.Left)*.7f);
    }
    else if (Running > 0)
    {
        Id = Clip::Run;
        Seconds = Time*2.2f;
    }
    else if (Follow > 0)
    {
        Id = Clip::Attack;
        Seconds = Beast::SwingSeconds-Follow;
    }
    else if (Combat.Swing > 0)
    {
        Id = Clip::Attack;
        Seconds = Beast::SwingSeconds-Combat.Swing;
    }
    else if (Combat.Hurt > 0)
    {
        Id = Clip::Hit;
        Seconds = (1-Combat.Hurt/Beast::FlinchSeconds)*(Animation->Frames[Id]-1)/Animation->Fps;
    }
    else if (GetVelocity().Size2D() > 10)
    {
        Id = Clip::Run;
        Seconds = Time*(Kind().Rank==Beast::Boss && Species>=Beast::Burrdog ? .8f : 1.4f);
    }
    if (Delta>0 && !WasRecentlyRendered(.3f)) return;
    const float End = Animation->Frames[Id]-1;
    const float Frame = Seconds*Animation->Fps;
    const float Sample = Id==Clip::Idle || Id==Clip::Run ? FMath::Fmod(Frame,End) : FMath::Min(Frame,End);
    Animation->Apply(Parts,Id,Sample);
}

bool AMonster::CanSee(const AActor* Player) const
{
    FCollisionQueryParams Query;
    Query.AddIgnoredActor(this);
    Query.AddIgnoredActor(Player);
    FHitResult Hit;
    return !GetWorld()->LineTraceSingleByChannel(Hit,GetActorLocation(),Player->GetActorLocation(),ECC_Visibility,Query) ||
        Cast<AMonster>(Hit.GetActor());
}

void AMonster::Disengage()
{
    if (bRaider) return;
    Ailments = {};
    Threat.Reset();
    Prey = nullptr;
    ClearMark();
    for (auto& Shot : Thrown)
        if (Shot.Body.IsValid()) Shot.Body->DestroyComponent();
    Thrown.Reset();
    if (!Combat.Engaged) return;
    Combat = Beast::FCombat(Species,Combat.Stats.Level);
    Ritual = Beast::FRitual(Species);
    Follow = Running = 0;
    GetCharacterMovement()->StopMovementImmediately();
    ConsumeMovementInputVector();
    if (!bMarching) SetActorLocationAndRotation(Home,FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    Animate(0);
}

void AMonster::March(const FVector& Where, double InLeash)
{
    Home = Where;
    Leash = InLeash;
    bMarching = true;
}

int32 AMonster::Strike(int32 Damage, const AActor* From, int32 Pull)
{
    if (From && Damage>0) Threat.FindOrAdd(From) += Damage*Pull;
    const int32 Reward = Combat.Strike(Damage);
    if (Reward)
    {
        ClearMark();
        GetCharacterMovement()->DisableMovement();
        SetActorEnableCollision(false);
    }
    return Reward;
}

int32 AMonster::Obey(float Delta, FVector Goal, const AActor* Target)
{
    if (!Combat.Health)
    {
        Combat.Tick(Delta,false);
        if (Combat.Dead < 3) Animate(Delta);
        else SetActorHiddenInGame(true);
        return 0;
    }
    if (Ailments.Remaining[Spells::Stun] > 0)
    {
        GetCharacterMovement()->StopMovementImmediately();
        Combat.Swing = 0;
        return 0;
    }
    if (Target) Goal = Target->GetActorLocation();
    const FVector Way = Goal-GetActorLocation();
    const double Distance = Way.Size2D();
    const bool Close = Target && Distance <= Kind().Reach;
    Combat.Engaged = true;
    const int32 Damage = Combat.Tick(Delta,Close);
    if (Distance > 1) SetActorRotation(FMath::RInterpTo(GetActorRotation(),Way.GetSafeNormal2D().Rotation(),Delta,12));
    if (Distance > (Target ? Kind().Reach*.92 : 30) && Combat.Swing <= 0 && Combat.Hurt <= 0)
        AddMovementInput(Way.GetSafeNormal2D(),1.f-.01f*Ailments.Amount[Spells::Slow],true);
    else GetCharacterMovement()->StopMovementImmediately();
    Animate(Delta);
    return Damage;
}

AActor* AMonster::Hunt(float Delta, TConstArrayView<AActor*> Targets)
{
    const FVector Here = GetActorLocation();
    if (!Combat.Engaged)
    {
        AActor* Nearest = nullptr;
        double Best = Kind().Sight;
        for (auto* Who : Targets)
        {
            const FVector At = Who->GetActorLocation();
            const double Distance = FVector::Dist2D(At,Here);
            if (Distance>=Best || FMath::Abs(At.Z-Here.Z)>=260 || !CanSee(Who)) continue;
            Best = Distance;
            Nearest = Who;
        }
        if (Nearest)
        {
            Combat.Engaged = true;
            Combat.Cooldown = .6f;
            Prey = Nearest;
        }
        return Nearest;
    }
    const auto Near=[&](const AActor* Who) { return FVector::Dist2D(Who->GetActorLocation(),Home)<=Leash+Kind().Sight; };
    auto* Now = Prey.Get();
    if (Now && (!Targets.Contains(Now) || !Near(Now))) Now = nullptr;
    if (Now)
    {
        Unseen = CanSee(Now) ? 0 : Unseen+Delta;
        if (Unseen>0 && Unseen>=Patience(Species)) Now = nullptr;
    }
    if (Now && ((Weigh -= Delta)>0 || Targets.Num()==1)) return Now;
    // Looking at everybody costs a trace each, so it only does so now and then.
    Weigh = FMath::FRandRange(.4f,.7f);
    TArray<Beast::FFoe,TInlineAllocator<16>> Foes;
    TArray<AActor*,TInlineAllocator<16>> Who;
    for (auto* Each : Targets)
    {
        if (Each!=Now && (!Near(Each) || !CanSee(Each))) continue;
        const auto* Anger = Threat.Find(Each);
        Foes.Add({float(FVector::Dist2D(Each->GetActorLocation(),Here)),Anger ? *Anger : 0,Each==Now});
        Who.Add(Each);
    }
    const int32 Pick = Beast::Choose(Foes.GetData(),Foes.Num());
    if (Pick>=0 && Who[Pick]!=Now) Unseen = 0;
    Prey = Pick<0 ? nullptr : Who[Pick];
    return Prey.Get();
}

FVector AMonster::Path(const FVector& Goal) const
{
    const FVector Here = GetActorLocation();
    const FVector Ahead = (Goal-Here).GetSafeNormal2D();
    const double Left = FVector::Dist2D(Goal,Here);
    FVector Room = FVector::ZeroVector;
    for (TActorIterator<AMonster> It(GetWorld()); It; ++It)
    {
        if (*It==this || !It->Combat.Health || !It->Combat.Engaged) continue;
        const FVector There = It->GetActorLocation();
        // Only those behind give way, or the front would be pushed off its prey.
        if (FMath::Abs(There.Z-Here.Z)>200 || FVector::Dist2D(Goal,There)>=Left) continue;
        const double Bodies = Kind().Radius+It->Kind().Radius;
        const double Wanted = 60+Bodies*.8;
        const double Gap = FVector::Dist2D(There,Here)-Bodies;
        if (Gap<Wanted) Room += (Here-There).GetSafeNormal2D()*(1-FMath::Max(Gap,0.)/Wanted)*1.4;
    }
    const FVector Way = Ahead+Room;
    return Way.SizeSquared2D()<.09 ? FVector::ZeroVector : Way.GetClampedToMaxSize2D(1);
}

TArray<FBlow> AMonster::Update(float Delta, TConstArrayView<AActor*> Targets)
{
    TArray<FBlow> Blows;
    if (bRaider) return Blows;
    Fly(Delta,Targets,Blows);
    if (!Combat.Health)
    {
        Combat.Tick(Delta,false);
        if (Combat.Dead < 3) Animate(Delta);
        else SetActorHiddenInGame(true);
        return Blows;
    }
    auto* Move = GetCharacterMovement();
    const FVector Here = GetActorLocation();
    if (bMarching && !Combat.Engaged && FVector::Dist2D(Here,Home)>140)
    {
        const FVector Way = (Home-Here).GetSafeNormal2D();
        SetActorRotation(Way.Rotation());
        AddMovementInput(Way,1,true);
    }
    if (Targets.IsEmpty())
    {
        if (bMarching) Animate(Delta);
        return Blows;
    }
    const bool Calm = !Combat.Engaged;
    auto* Player = Hunt(Delta,Targets);
    if (!Player)
    {
        if (!Calm)
        {
            Disengage();
            return Blows;
        }
        for (const auto* Who : Targets)
            if (FVector::Dist2D(Who->GetActorLocation(),Here) < 3600)
            {
                Animate(Delta);
                break;
            }
        return Blows;
    }
    const FVector Goal = Player->GetActorLocation();
    const double Distance = FVector::Dist2D(Goal,Here);
    if (Ailments.Remaining[Spells::Stun] > 0)
    {
        Move->StopMovementImmediately();
        Combat.Swing = 0;
        return Blows;
    }
    if (Perform(Delta,Player,Targets,Blows))
    {
        Animate(Delta);
        return Blows;
    }
    const FVector Direction = (Goal-Here).GetSafeNormal2D();
    SetActorRotation(Direction.Rotation());
    if (const int32 Damage = Combat.Tick(Delta,Distance <= Kind().Reach))
    {
        if (Kind().Shot!=Beast::NoShot) Throw(Player);
        else Blows.Add({Player,Damage});
    }
    if (Distance > Kind().Reach*.92 && Combat.Swing <= 0 && Combat.Hurt <= 0)
        AddMovementInput(Path(Goal),1.f-.01f*Ailments.Amount[Spells::Slow],true);
    else Move->StopMovementImmediately();
    Animate(Delta);
    return Blows;
}

void AMonster::Throw(const AActor* At)
{
    const auto& Shot = Beast::Shots[Kind().Shot];
    const FVector Aim = At->GetActorLocation();
    const FVector From = GetActorLocation()+(Aim-GetActorLocation()).GetSafeNormal2D()*(Kind().Radius+12)+FVector(0,0,Kind().Half*.15);
    const float A[]{float(From.X),float(From.Y),float(From.Z)}, B[]{float(Aim.X),float(Aim.Y),float(Aim.Z)};
    auto& Made = Thrown.AddDefaulted_GetRef();
    Made.Bolt = Beast::FBolt::Loose(A,B,Shot.Speed,Kind().Reach,Combat.Stats.Damage);
    auto* Body = Voxel::Add(GetRootComponent(),FString(TEXT("Props/Shot"))+UTF8_TO_TCHAR(Shot.Name));
    Body->SetUsingAbsoluteLocation(true);
    Body->SetUsingAbsoluteRotation(true);
    Body->SetUsingAbsoluteScale(true);
    Body->SetWorldTransform(FTransform((Aim-From).Rotation(),From,FVector(Kind().Rank==Beast::Common ? 1.25 : 1.9)));
    Body->SetCastShadow(false);
    if (Shot.Glows) Body->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow")));
    Made.Body = Body;
}

void AMonster::Fly(float Delta, TConstArrayView<AActor*> Targets, TArray<FBlow>& Blows)
{
    for (int32 I=Thrown.Num()-1; I>=0; --I)
    {
        auto& Shot = Thrown[I];
        auto& Bolt = Shot.Bolt;
        const FVector From(Bolt.At[0],Bolt.At[1],Bolt.At[2]);
        Bolt.Step(Delta);
        const FVector To(Bolt.At[0],Bolt.At[1],Bolt.At[2]);
        AActor* Struck = nullptr;
        for (auto* Who : Targets)
        {
            const FVector At = Who->GetActorLocation();
            const float Body[]{float(At.X),float(At.Y),float(At.Z)};
            if (!Bolt.Meets(Body,48,100,Delta)) continue;
            Struck = Who;
            break;
        }
        FCollisionQueryParams Query;
        Query.AddIgnoredActor(this);
        for (const auto* Who : Targets) Query.AddIgnoredActor(Who);
        FHitResult Hit;
        const bool Wall = GetWorld()->LineTraceSingleByChannel(Hit,From,Struck ? Struck->GetActorLocation() : To,ECC_Visibility,Query) &&
            !Cast<ACharacter>(Hit.GetActor());
        if (Struck && !Wall) Blows.Add({Struck,Bolt.Damage});
        if (Struck || Wall || Bolt.Life<=0)
        {
            if (Shot.Body.IsValid()) Shot.Body->DestroyComponent();
            Thrown.RemoveAt(I);
        }
        else if (Shot.Body.IsValid()) Shot.Body->SetWorldLocation(To);
    }
}
