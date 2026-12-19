#include "Cyradil.h"
#include "Components/SphereComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

namespace
{
constexpr float Reach = 135;
constexpr float StopDistance = 108;
constexpr float BodyRadius = 34;
}

ACyradilController::FHallGoblin::FHallGoblin(Goblin::EKind Kind, const TCHAR* Label, FVector Position)
    : Fighter(Kind, Goblin::Minimum(Kind)), Name(Label), Home(Position) {}

void ACyradilController::FHallGoblin::Reset(bool Reroll)
{
    Ailments = {};
    const auto Kind = Fighter.Kind;
    const int32 Level = Reroll ? FMath::RandRange(Goblin::Minimum(Kind), Goblin::Maximum(Kind)) : Fighter.Attributes.Level;
    Fighter = Goblin::FFighter(Kind,Level);
    Phase = FMath::FRandRange(0.f,2.f);
    Model.Pivot->SetWorldLocationAndRotation(Home, FRotator(0,Home.Y < -400 ? -75 : -20,0));
    Model.Pose(EGoblinMotion::Idle, Phase*30);
}

FString ACyradilController::FHallGoblin::Status() const
{
    const FString Label = Fighter.Kind == Goblin::EKind::Knuckle ? TEXT("Elite  ·  ")+Name : Name;
    if (!Fighter.Health)
        return FString::Printf(TEXT("%s    ·    Respawn in %d s"),*Label,FMath::CeilToInt(Goblin::RespawnSeconds-Fighter.Dead));
    return FString::Printf(TEXT("%s    Lv. %d    ·    %d / %d HP"),*Label,Fighter.Attributes.Level,Fighter.Health,Fighter.Attributes.Health);
}

void ACyradilController::BuildGoblins(USceneComponent* Root)
{
    using Goblin::EKind;
    Goblins.Emplace(EKind::Thorn, TEXT("Thorn"), FVector(175,-355,0));
    Goblins.Emplace(EKind::Bog, TEXT("Bog"), FVector(-116,-485,0));
    Goblins.Emplace(EKind::Knuckle, TEXT("Knuckle"), FVector(390,-165,0));
    for (auto& Enemy : Goblins)
    {
        if (!Enemy.Model.Load(Enemy.Name,Root))
        {
            UE_LOG(LogTemp,Error,TEXT("Failed to load %s in the guild hall"),*Enemy.Name);
            continue;
        }
        Enemy.Body = NewObject<USphereComponent>(Root->GetOwner());
        Enemy.Body->SetupAttachment(Enemy.Model.Pivot);
        Enemy.Body->SetRelativeLocation(FVector(0,0,60));
        Enemy.Body->InitSphereRadius(BodyRadius);
        Enemy.Body->SetCollisionResponseToAllChannels(ECR_Ignore);
        Enemy.Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
        Enemy.Body->SetGenerateOverlapEvents(false);
        Enemy.Body->RegisterComponent();
        Enemy.Reset(true);
    }
    Goblins.RemoveAll([](const FHallGoblin& Enemy) { return !Enemy.Body; });
}

void ACyradilController::ResetGoblins()
{
    AttackId = INDEX_NONE;
    NoticeTime = 0;
    for (auto& Enemy : Goblins)
    {
        if (Enemy.Fighter.Health) Enemy.Reset(false);
        const bool Active = !Hero->bCreating && RoomIndex == 0 && Enemy.Fighter.Health;
        Enemy.Model.Pivot->SetVisibility(Active,true);
        Enemy.Body->SetCollisionEnabled(Active ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
    }
}

bool ACyradilController::ClearStrike(const FVector& Position) const
{
    return !GetWorld()->LineTraceTestByChannel(Hero->GetActorLocation(),Position+FVector(0,0,70),
        ECC_Visibility,FCollisionQueryParams(NAME_None,false,Hero));
}

void ACyradilController::HitGoblin(int32 Id, const Training::FSkill& Skill)
{
    auto& Enemy = Goblins[Id];
    const int32 Form = Training::Form(Look->Held);
    const bool Melee = Form == Training::Longsword || Form == Training::Dirk;
    if (!ClearStrike(Enemy.Position()) || (Melee && FVector::Dist2D(Hero->GetActorLocation(),Enemy.Position()) > Skill.Reach))
    {
        Target.Flash = 0;
        return;
    }
    DamageGoblin(Id,Skill.Damage*(100+Enemy.Ailments.Amount[Spells::Mark])/100);
}

void ACyradilController::DamageGoblin(int32 Id, int32 Damage)
{
    auto& Enemy = Goblins[Id];
    const int32 Reward = Enemy.Fighter.Hit(Damage);
    if (!Reward) return;
    Enemy.Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    DropLoot(Enemy.Fighter.Kind == Goblin::EKind::Knuckle ? Loot::ESource::EliteGoblin : Loot::ESource::Goblin,
        Enemy.Fighter.Attributes.Level,Enemy.Position());
    const int32 Previous = Look->Level;
    Training::GainXp(Look->Level,Look->Xp,Reward);
    Notice = Enemy.Name + TEXT(" defeated");
    if (Previous < Training::MaxLevel) Notice += FString::Printf(TEXT("    +%d XP"),Reward);
    if (Look->Level != Previous)
    {
        Notice += FString::Printf(TEXT("    Level %d reached"),Look->Level);
        if (!Busy()) SetOverlay(Hud());
    }
    if (!UGameplayStatics::SaveGameToSlot(Look,Slot,0)) Notice += TEXT("    Save failed");
    NoticeTime = 3;
}

void ACyradilController::TickGoblins(float Delta)
{
    const bool InHall = !Hero->bCreating && RoomIndex == 0;
    const FVector Here = Hero->GetActorLocation();
    for (auto& Enemy : Goblins)
    {
        auto& State = Enemy.Fighter;
        auto& Model = Enemy.Model;
        if (!State.Health)
        {
            State.Dead += Delta;
            if (State.Dead >= Goblin::RespawnSeconds)
            {
                Enemy.Reset(true);
                const FVector Offset = Enemy.Home-Here;
                if (InHall && Offset.Size2D() < 90)
                {
                    FVector SpawnPoint = Enemy.Home;
                    SpawnPoint.Y += Offset.Y < 0 && SpawnPoint.Y > -400 ? -100 : 100;
                    if (FVector::Dist2D(SpawnPoint,Here) < 90) SpawnPoint.X += Offset.X < 0 ? -100 : 100;
                    Model.Pivot->SetWorldLocation(SpawnPoint);
                }
                Model.Pivot->SetVisibility(InHall,true);
                Enemy.Body->SetCollisionEnabled(InHall ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
            }
            else if (InHall && State.Dead < 2)
                Model.Pose(EGoblinMotion::Death,State.Dead*30);
            else if (Model.Pivot->IsVisible())
                Model.Pivot->SetVisibility(false,true);
            continue;
        }
        if (!InHall) continue;
        if (Enemy.Ailments.Remaining[Spells::Stun] > 0)
        {
            State.Swing = 0;
            Model.Pose(EGoblinMotion::Hit,6);
            continue;
        }
        const FVector Gap = Here-Enemy.Position();
        const double Distance = Gap.Size2D();
        const auto Direction = Gap.GetSafeNormal2D();
        const bool InRange = State.Engaged && Distance <= Reach && ClearStrike(Enemy.Position());
        bool Walking = false;
        if (State.Engaged)
        {
            Model.Pivot->SetWorldRotation((-Direction).Rotation());
            if (Distance > Reach && State.Swing <= 0 && State.Hurt <= 0)
            {
                const double Speed = (State.Kind == Goblin::EKind::Knuckle ? 155 : 205)*(1.-.01*Enemy.Ailments.Amount[Spells::Slow]);
                const FVector Step = Direction*FMath::Min(Speed*Delta,Distance-StopDistance);
                const FVector From = Enemy.Body->GetComponentLocation();
                FHitResult Hit;
                FVector Move = Step;
                const FCollisionQueryParams Query(NAME_None,false,Hero);
                const auto Shape = FCollisionShape::MakeSphere(BodyRadius);
                if (GetWorld()->SweepSingleByChannel(Hit,From,From+Step,FQuat::Identity,ECC_Visibility,Shape,Query))
                    Move = FVector::VectorPlaneProject(Step,Hit.Normal);
                if (!GetWorld()->SweepTestByChannel(From,From+Move,FQuat::Identity,ECC_Visibility,Shape,Query))
                {
                    FVector Next = Enemy.Position()+Move;
                    Next.Z = FMath::Abs(Next.Y)<145 && Next.X<425 && Next.X>-700 ? 3 : 0;
                    Model.Pivot->SetWorldLocation(Next);
                    Walking = !Move.IsNearlyZero();
                }
            }
        }
        const int32 Damage = Boons.Incoming(State.TickSwing(Delta,InRange && Dying <= 0),Enemy.Ailments.Amount[Spells::Weaken]);
        if (Damage)
        {
            Health = FMath::Max(0,Health-Damage);
            Notice = FString::Printf(TEXT("%s hit you    −%d HP"),*Enemy.Name,Damage);
            NoticeTime = 1;
            if (Health == 0)
            {
                Collapse();
                return;
            }
            Hero->Flinch();
        }
        Enemy.Phase = FMath::Fmod(Enemy.Phase+Delta,2.f);
        if (State.Swing > 0) Model.Pose(EGoblinMotion::Attack,(1.2f-State.Swing)*30);
        else if (State.Hurt > 0) Model.Pose(EGoblinMotion::Hit,(.6f-State.Hurt)*30);
        else if (Walking) Model.Pose(EGoblinMotion::Walk,FMath::Frac(Enemy.Phase)*30);
        else Model.Pose(EGoblinMotion::Idle,Enemy.Phase*30);
    }
}
