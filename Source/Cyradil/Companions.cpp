#include "Cyradil.h"
#include "WideWorld.h"
#include "Monster.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
/** What a companion of each class does in a fight. Their blows grow with the heir's level. */
constexpr Training::FSkill Techniques[]={
    {"Ember bolt",12,620,.42f,1.7f,0xff6935},
    {"Cleave",13,185,.3f,1.18f,0xfadca4},
    {"Sunstrike",9,540,.36f,1.6f,0xffdc56},
    {"Quick stab",9,165,.18f,.78f,0xa680ff},
    {"Loose arrow",11,680,.45f,1.45f,0xb8e07a}
};
constexpr float MercySeconds=14;
}

int32 ACyradilController::Calling(int32 Id) const
{
    return Crew().Class(Members::Slot(Id));
}

bool ACyradilController::CanJoin(int32 Who) const
{
    const auto& A=Recruit::Band[Who];
    return A.Deed==Recruit::Bring ? Look->Count(Loot::Material,A.Target)>=A.Need : Look->Village.Band.Ready(Who);
}

void ACyradilController::Enlist(int32 Who)
{
    const auto& A=Recruit::Band[Who];
    auto& Band=Look->Village.Band;
    if (A.Deed==Recruit::Bring)
    {
        SpendMaterial(A.Target,A.Need);
        Band.Have[Who]=A.Need;
    }
    if (!Band.Join(Who)) return;
    Look->Village.State.Reputation+=15;
    const int Id=Recruit::First+Who;
    const bool Room=Look->Party.Num()<Recruit::Party;
    if (Room) Look->Party.Add(Id);
    if (const int Index=WalkerIds.Find(Id); Index>=0) Walkers[Index]->Allegiance=AHeir::EAllegiance::Recruited;
    GainXp(60+20*Look->Level);
    Notice=FString(UTF8_TO_TCHAR(A.Name))+(Room ? TEXT(" joined the guild and your party    ·    +15 reputation") :
        TEXT(" joined the guild and will wait in the hall    ·    +15 reputation"));
    NoticeTime=5;
    Save();
}

int32 ACyradilController::NearbyRecruit() const
{
    int Best=INDEX_NONE;
    double Distance=211;
    for (int I=0; I<WalkerIds.Num(); ++I)
    {
        const int Id=WalkerIds[I];
        const bool Named=Id>=Recruit::First && Id<LostFolk;
        if ((!Named && (!Look->Village.State.Present(Id) || Look->Village.State.People[Id].Job)) || Raiding() || Stationed.Contains(Id)) continue;
        const FVector At=Walkers[I]->GetActorLocation();
        const FVector Offset=At-Hero->GetActorLocation();
        const double Gap=Offset.Size();
        if (Look->Party.Contains(Id) && FVector::DotProduct(Offset,Hero->GetActorForwardVector())<0) continue;
        // Sera talks through the bars of a cage.
        const bool Waiting=Named && !Look->Village.Band.Joined[Id-Recruit::First];
        if (Gap<Distance && (Waiting || !GetWorld()->LineTraceTestByChannel(Hero->GetActorLocation(),At,
            ECC_Visibility,FCollisionQueryParams(NAME_None,false,Hero))))
        {
            Distance=Gap;
            Best=I;
        }
    }
    return Best;
}

FString ACyradilController::Reply() const
{
    if (Wide && Wide->Talking()) return Wide->Reply();
    if (RecruitSpeaker<0) return Line==2 ? TEXT("E   Say goodbye") : TEXT("E   Continue      Esc   Leave");
    const int Who=RecruitSpeaker-Recruit::First;
    if (Who>=0 && !Look->Village.Band.Joined[Who])
        return CanJoin(Who) ? TEXT("E   Welcome to the guild      Esc   Not yet") :
            Line ? TEXT("E   I’ll see to it") : TEXT("E   Continue      Esc   Leave");
    if (Look->Party.Contains(RecruitSpeaker)) return TEXT("E   Return to patrol      Esc   Stay with me");
    return Look->Party.Num()<Recruit::Party ? TEXT("E   Follow me      Esc   Maybe later") : TEXT("E   Say goodbye");
}

void ACyradilController::March(AHeir* Person,FVector Goal,FVector Facing,float Speed,float Delta)
{
    const FVector Leader=Hero->GetActorLocation();
    const FVector Here=Person->GetActorLocation();
    const FCollisionQueryParams Query(NAME_None,false,Hero);
    const bool CatchUp=FVector::Dist(Here,Leader)>950;
    FVector Next=Goal;
    if (!CatchUp)
    {
        Next=FMath::VInterpConstantTo(Here,FVector(Goal.X,Goal.Y,Here.Z),Delta,Speed);
        if (GetWorld()->LineTraceTestByChannel(Here,Next,ECC_Visibility,Query)) Next=Here;
    }
    FVector Foot=Next-FVector(0,0,100);
    Ground(Foot,70);
    Next.Z=Foot.Z+100;
    auto* Move=Person->GetCharacterMovement();
    Move->Velocity=CatchUp || Delta<=0 ? FVector::ZeroVector : FVector(Next.X-Here.X,Next.Y-Here.Y,0)/Delta;
    const FVector Direction=Facing.IsNearlyZero() ? Leader-Here : Facing;
    Person->SetActorLocationAndRotation(Next,FMath::RInterpTo(Person->GetActorRotation(),
        Direction.GetSafeNormal2D().Rotation(),Delta,14));
    Person->Work=NAME_None;
}

void ACyradilController::WalkHome(int32 Lost,AHeir* Person,float Delta)
{
    const FVector Here=Hero->GetActorLocation()-Square;
    if (FMath::Abs(Here.X)<6000 && FMath::Abs(Here.Y)<14200)
    {
        Escorted.Remove(Lost);
        if (!Look->Village.Board.Reach(Quest::Rescue,Lost)) return;
        Notice=FString(LostName(Lost))+TEXT(" is home safe    ·    Return to the mission board");
        NoticeTime=5;
        Save();
        return;
    }
    const int Place=Look->Party.Num()+FMath::Max(0,Escorted.Array().Find(Lost))+1;
    const FVector Goal=Trail[FMath::Max(0,Trail.Num()-1-6*Place)];
    const FVector Gap=Goal-Person->GetActorLocation();
    March(Person,Goal,Gap.Size2D()>12 ? Gap : FVector::ZeroVector,500,Delta);
    Person->Animate(Delta,2);
}

void ACyradilController::Follow(int32 Id,AHeir* Person,float Delta)
{
    auto* F=Fighter(Id);
    if (!F || F->Dead) return;
    auto& M=Mind(Id);
    const int I=Members::Slot(Id);
    const FVector Leader=Hero->GetActorLocation();
    const FVector Here=Person->GetActorLocation();
    // Nobody misses a frame of someone who is far off.
    const double Far=FVector::Dist2D(Here,Leader);
    const int Every=Far>3600 ? 4 : Far>2000 ? 2 : 1;
    M.Skipped+=Delta;
    if ((GFrameCounter+Id)%Every) return;
    Delta=M.Skipped;
    M.Skipped=0;
    if (!F->Up())
    {
        Person->GetCharacterMovement()->Velocity=FVector::ZeroVector;
        Person->Work=NAME_None;
        Person->Animate(Delta,2);
        return;
    }
    const bool InRaid=Raiding();
    const int SlotIndex=InRaid ? Id%8 : Look->Party.Find(Id);
    const FCollisionQueryParams Query(NAME_None,false,Hero);
    FVector Goal;
    if (InRaid) Goal=PostOf(*F);
    else
    {
        Goal=Trail[FMath::Max(0,Trail.Num()-1-5*(SlotIndex+1))];
        if (Trail.Num()<=5*(SlotIndex+1))
        {
            const FVector Offset=FRotator(0,SlotIndex<3 ? 111+69*SlotIndex : 62,0).Vector()*175;
            for (double Scale : {1.,.65})
            {
                const FVector Candidate=Leader+Offset*Scale;
                if (GetWorld()->LineTraceTestByChannel(Leader,Candidate,ECC_Visibility,Query)) continue;
                Goal=Candidate;
                break;
            }
        }
    }
    const int Job=Calling(Id);
    auto Skill=Techniques[Job];
    Skill.Damage=Crew().Blow(I,Skill.Damage);
    auto& Swing=Swings.FindOrAdd(Id);
    M.Think-=Delta;
    if (M.Think<=0 || !M.Enemy.IsValid() || !M.Enemy->Combat.Health)
    {
        M.Enemy=ChooseEnemy(Id,*F,Here);
        M.Think=.25f+.02f*(Id%8);
    }
    auto* Enemy=M.Enemy.Get();
    FVector Aim=Here+Person->GetActorForwardVector()*200;
    FVector Help=Goal;
    const bool Helping=Tend(Id,Here,Help,Delta);
    if (Helping)
    {
        Goal=Help;
        Enemy=nullptr;
    }
    FVector Facing=(Goal-Here).Size2D()>12 ? Goal-Here : FVector::ZeroVector;
    double Best=0;
    if (Enemy)
    {
        const bool Rooted=InRaid && Ranks[F->Squad].Order==Squad::Hold;
        Aim=Enemy->GetActorLocation();
        Best=FVector::Dist2D(Aim,Here);
        Facing=Aim-Here;
        const double Reach=Skill.Reach+(Skill.Reach<300 ? Enemy->Kind().Radius : 0);
        if (Best<=Reach && Swing.Attack(Skill,FMath::Min(Best,double(Skill.Reach))))
            Person->StartAttack(Skill);
        if (Skill.Reach>300) Goal=Best>Skill.Reach*.85 && !Rooted ? Aim : Rooted ? Goal : Here;
        else if (InRaid) Goal=Aim-Facing.GetSafeNormal2D()*(75+Enemy->Kind().Radius);
        else
        {
            const FVector Flank=Aim-(Aim-Leader).GetSafeNormal2D().RotateAngleAxis(
                55.*(SlotIndex-1),FVector::UpVector)*(83+Enemy->Kind().Radius);
            Goal=GetWorld()->LineTraceTestByChannel(Here,FVector(Flank.X,Flank.Y,Here.Z),ECC_Visibility,Query) ?
                Aim-Facing.GetSafeNormal2D()*(75+Enemy->Kind().Radius) : Flank;
        }
    }
    else F->Mend(F->Most*.03f*Delta);
    if (InRaid && Raid.Plan.Potions && !M.bDrank && F->Health<F->Most*.35f)
    {
        M.bDrank=true;
        F->Mend(F->Most*.4f);
    }
    if ((Job==Training::Priest || Crew().People[I].Role==Members::Healer) && Dying<=0 && (M.Mercy-=Delta)<=0)
    {
        const int Most=Look->Effective().MaxHealth();
        const int Gift=14+4*Crew().People[I].Level;
        Members::FFighter* Worst=nullptr;
        float Low=.65f;
        for (int K=0; K<WalkerIds.Num(); ++K)
            if (auto* Friend=Fighter(WalkerIds[K]); Friend && Friend->Up() && Friend->Health/Friend->Most<Low &&
                FVector::Dist2D(Walkers[K]->GetActorLocation(),Here)<1000)
            {
                Worst=Friend;
                Low=Friend->Health/Friend->Most;
            }
        if (Health*5<Most*3 && float(Health)/Most<=Low+.05f && Far<1000)
        {
            const int Healed=FMath::Min(Most-Health,Gift);
            Health+=Healed;
            CombatNote=FString::Printf(TEXT("%s heals you    ·    +%d HP"),*WorkerName(Id),Healed);
            NoteTime=2.5f;
            M.Mercy=MercySeconds;
        }
        else if (Worst)
        {
            Worst->Mend(FMath::Max(float(Gift),Worst->Most*.2f));
            M.Mercy=MercySeconds*.6f;
        }
        if (M.Mercy>0) Person->DrawWeapon(2);
    }
    if (Swing.Advance(Delta) && Enemy && Best<=Skill.Reach+Enemy->Kind().Radius)
    {
        Striker=Id;
        DamageFoe(Enemy,Skill.Damage*(100+Enemy->Ailments.Amount[Spells::Mark])/100,Person,
            Crew().People[I].Role==Members::Tank ? Beast::TankPull : 1);
        Striker=INDEX_NONE;
    }
    // Nobody stands on marked ground for long, though the slower ones may still be caught.
    float Haste=1;
    FVector Safe, Onward;
    for (const auto& Beast : Pack)
    {
        const float Alert=.25f+.12f*((Id*5)%7)-(Crew().People[I].Role==Members::Tank ? .15f : 0);
        if (Beast->Menaces(Here,Alert,Safe)) { Goal=Safe; Haste=1.25f; break; }
        if (Beast->Menaces(Goal,Alert,Onward)) Goal=Here;
    }
    if (InRaid) Advance(Id,Person,Goal,Facing,580*Haste,Delta);
    else March(Person,Goal,Facing,560*Haste,Delta);
    Person->AnimateAttack(Delta,Swing,Skill,Aim);
}
