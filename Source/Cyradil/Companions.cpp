#include "Cyradil.h"
#include "WildWolf.h"
#include "GameFramework/CharacterMovementComponent.h"

int32 ACyradilController::NearbyRecruit() const
{
    int Best=INDEX_NONE;
    double Distance=211;
    for (int I=0; I<WalkerIds.Num(); ++I)
    {
        const int Id=WalkerIds[I];
        if (Id>=Look->Village.State.Size || Look->Village.State.People[Id].Job) continue;
        const FVector At=Walkers[I]->GetActorLocation();
        const FVector Offset=At-Hero->GetActorLocation();
        const double Gap=Offset.Size();
        if (Look->Party.Contains(Id) && FVector::DotProduct(Offset,Hero->GetActorForwardVector())<0) continue;
        if (Gap<Distance && !GetWorld()->LineTraceTestByChannel(Hero->GetActorLocation(),At,
            ECC_Visibility,FCollisionQueryParams(NAME_None,false,Hero)))
        {
            Distance=Gap;
            Best=I;
        }
    }
    return Best;
}

FString ACyradilController::Reply() const
{
    if (RecruitSpeaker<0) return Line==2 ? TEXT("E   Say goodbye") : TEXT("E   Continue      Esc   Leave");
    if (Look->Party.Contains(RecruitSpeaker)) return TEXT("E   Return to patrol      Esc   Stay with me");
    return Look->Party.Num()<3 ? TEXT("E   Follow me      Esc   Maybe later") : TEXT("E   Say goodbye");
}

void ACyradilController::Follow(int32 Id,AHeir* Person,float Delta)
{
    const int SlotIndex=Look->Party.Find(Id);
    const FVector Leader=Hero->GetActorLocation();
    const FVector Here=Person->GetActorLocation();
    const FCollisionQueryParams Query(NAME_None,false,Hero);
    FVector Goal=Trail[FMath::Max(0,Trail.Num()-1-5*(SlotIndex+1))];
    if (Trail.Num()<=5*(SlotIndex+1))
    {
        const FVector Offset=FRotator(0,111+69*SlotIndex,0).Vector()*175;
        for (double Scale : {1.,.65})
        {
            const FVector Candidate=Leader+Offset*Scale;
            if (GetWorld()->LineTraceTestByChannel(Leader,Candidate,ECC_Visibility,Query)) continue;
            Goal=Candidate;
            break;
        }
    }
    auto& Swing=Swings.FindOrAdd(Id);
    constexpr Training::FSkill Slash={"Slash",10,176,.3f,1.18f,0};
    int Enemy=INDEX_NONE;
    double Best=650;
    auto Consider=[&](int I,FVector At) {
        const double Distance=FVector::Dist2D(At,Here);
        if (Distance>=Best || FVector::Dist2D(At,Leader)>680 ||
            GetWorld()->LineTraceTestByChannel(Here,At,ECC_Visibility,Query)) return;
        Enemy=I;
        Best=Distance;
        Goal=At;
    };
    if (!Busy() && Dying<=0)
    {
        if (RoomIndex==0)
            for (int I=0; I<Goblins.Num(); ++I)
            {
                const auto& Foe=Goblins[I];
                if (Foe.Fighter.Health && Foe.Fighter.Engaged) Consider(I,Foe.Position()+FVector(0,0,100));
            }
        if (RoomIndex==INDEX_NONE)
            for (int I=0; I<Pack.Num(); ++I)
                if (Pack[I]->Combat.Health && Pack[I]->Combat.Engaged)
                    Consider(I,Pack[I]->GetActorLocation());
    }
    const FVector Direction=(Goal-Here).GetSafeNormal2D();
    if (Enemy>=0)
    {
        if (Best<=Slash.Reach && Swing.Attack(Slash,Best)) Person->DrawWeapon(FMath::RandHelper(Training::AttackCount));
        const FVector Flank=Goal-(Goal-Leader).GetSafeNormal2D().RotateAngleAxis(
            55.*(SlotIndex-1),FVector::UpVector)*133;
        Goal=GetWorld()->LineTraceTestByChannel(Here,Flank,ECC_Visibility,Query) ? Goal-Direction*125 : Flank;
        Goal.Z=Leader.Z;
    }
    if (Swing.Advance(Delta) && Enemy>=0 && Best<=Slash.Reach)
    {
        if (RoomIndex==0) DamageGoblin(Enemy,Slash.Damage);
        else DamageWolf(Pack[Enemy],Slash.Damage);
    }
    FVector Next=FMath::VInterpConstantTo(Here,Goal,Delta,560);
    const bool CatchUp=FVector::Dist(Here,Leader)>950;
    if (CatchUp) Next=Goal;
    else if (GetWorld()->LineTraceTestByChannel(Here,Next,ECC_Visibility,Query)) Next=Here;
    auto* Move=Person->GetCharacterMovement();
    Move->Velocity=CatchUp || Delta<=0 ? FVector::ZeroVector : (Next-Here)/Delta;
    Person->SetActorLocationAndRotation(Next,(Direction.IsNearlyZero() ? Leader-Here : Direction).GetSafeNormal2D().Rotation());
    Person->Work=NAME_None;
    Person->Animate(Delta,Swing.MotionPhase(Slash,Training::Longsword));
}
