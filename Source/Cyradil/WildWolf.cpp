#include "WildWolf.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

struct FWolfAnimation
{
    enum EClip { Idle, Run, Attack, Hit, Death, Count };
    int32 Fps = 0;
    int32 Start[Count] = {};
    int32 Frames[Count] = {};
    TArray<FString> Names;
    TArray<FTransform> Poses;

    bool Load(const FString& Name)
    {
        const FString Path = FPaths::ProjectContentDir()/TEXT("Voxels/Wolves")/Name;
        if (!FFileHelper::LoadFileToStringArray(Names,*(Path+TEXT(".txt"))) || Names.Num()<2) return false;
        TArray<FString> Header;
        if (Names[0].ParseIntoArrayWS(Header)!=Count+1) return false;
        Names.RemoveAt(0);
        Fps = FCString::Atoi(*Header[0]);
        int32 Total = 0;
        for (int32 I=0; I<Count; ++I)
        {
            Start[I] = Total;
            Frames[I] = FCString::Atoi(*Header[I+1]);
            if (Frames[I]<2 || Frames[I]>10000) return false;
            Total += Frames[I];
        }
        TArray<uint8> Bytes;
        if (Fps<=0 || !FFileHelper::LoadFileToArray(Bytes,*(Path+TEXT(".poses"))) ||
            Bytes.Num()!=int64(Total)*Names.Num()*10*sizeof(float)) return false;
        Poses.Reserve(Total*Names.Num());
        for (int32 I=0; I<Total*Names.Num(); ++I)
        {
            float P[10];
            FMemory::Memcpy(P,Bytes.GetData()+I*sizeof(P),sizeof(P));
            Poses.Emplace(FQuat(P[3],P[4],P[5],P[6]).GetNormalized(),
                FVector(P[0],P[1],P[2]),FVector(P[7],P[8],P[9]));
        }
        return true;
    }
};

AWildWolf::AWildWolf()
{
    GetCapsuleComponent()->InitCapsuleSize(50,76);
    Model = CreateDefaultSubobject<USceneComponent>(TEXT("Model"));
    Model->SetupAttachment(GetRootComponent());
    Model->SetRelativeLocation(FVector(0,0,-76));
    Model->SetRelativeRotation(FRotator(0,180,0));
    auto* Move = GetCharacterMovement();
    Move->bRunPhysicsWithNoController = true;
    Move->MaxWalkSpeed = 360;
    Move->BrakingDecelerationWalking = 2800;
    Move->MaxStepHeight = 16;
}

void AWildWolf::Init(Wolves::ERank InRank, int32 Level, TSharedPtr<const FWolfAnimation> InAnimation)
{
    Home = GetActorLocation();
    Rank = InRank;
    Combat = Wolves::FCombat(Wolves::Stats(Rank,Level));
    Animation = InAnimation;
    for (const FString& Name : Animation->Names)
        Parts.Add(Voxel::Add(Model,TEXT("Wolves/")+Name));
    GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    Animate(0);
}

void AWildWolf::Animate(float Delta)
{
    using Clip = FWolfAnimation;
    Time += Delta;
    auto Id = Clip::Idle;
    float Seconds = Time;
    if (!Combat.Health)
    {
        Id = Clip::Death;
        Seconds = Combat.Dead;
    }
    else if (Combat.Bite>0)
    {
        Id = Clip::Attack;
        Seconds = Wolves::BiteDuration-Combat.Bite;
    }
    else if (Combat.Hit>0)
    {
        Id = Clip::Hit;
        Seconds = (1-Combat.Hit/Wolves::HitDuration)*(Animation->Frames[Id]-1)/Animation->Fps;
    }
    else if (GetVelocity().Size2D()>10)
    {
        Id = Clip::Run;
        Seconds = Time*1.4f;
    }
    const float End = Animation->Frames[Id]-1;
    const float Frame = Seconds*Animation->Fps;
    const float Sample = Id==Clip::Idle || Id==Clip::Run ? FMath::Fmod(Frame,End) : FMath::Min(Frame,End);
    const int32 First = FMath::Min(FMath::FloorToInt(Sample),Animation->Frames[Id]-2);
    const int32 Offset = (Animation->Start[Id]+First)*Parts.Num();
    for (int32 I=0; I<Parts.Num(); ++I)
    {
        FTransform Pose;
        Pose.Blend(Animation->Poses[Offset+I],Animation->Poses[Offset+Parts.Num()+I],Sample-First);
        Parts[I]->SetRelativeTransform(Pose);
    }
}

bool AWildWolf::CanSee(const AActor* Player) const
{
    FCollisionQueryParams Query;
    Query.AddIgnoredActor(this);
    Query.AddIgnoredActor(Player);
    return !GetWorld()->LineTraceTestByChannel(GetActorLocation(),Player->GetActorLocation(),ECC_Visibility,Query);
}

void AWildWolf::Disengage()
{
    if (!Combat.Engaged) return;
    Combat = Wolves::FCombat(Combat.Stats);
    GetCharacterMovement()->StopMovementImmediately();
    ConsumeMovementInputVector();
    SetActorLocationAndRotation(Home,FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    Animate(0);
}

int32 AWildWolf::Strike(int32 Damage)
{
    const int32 Reward = Combat.Strike(Damage);
    if (Reward)
    {
        GetCharacterMovement()->DisableMovement();
        SetActorEnableCollision(false);
    }
    return Reward;
}

int32 AWildWolf::Update(float Delta, const AActor* Player)
{
    const FVector Here = GetActorLocation();
    if (!Combat.Health)
    {
        Combat.Tick(Delta,false);
        if (Combat.Dead >= Wolves::RespawnSeconds)
        {
            const int32 Level = FMath::RandRange(Wolves::MinLevel(Rank),Wolves::MaxLevel(Rank));
            Combat = Wolves::FCombat(Wolves::Stats(Rank,Level));
            SetActorLocationAndRotation(Home,FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
            SetActorEnableCollision(true);
            GetCharacterMovement()->SetMovementMode(MOVE_Walking);
            SetActorHiddenInGame(false);
            Animate(0);
        }
        else if (Combat.Dead>3) SetActorHiddenInGame(true);
        else Animate(Delta);
        return 0;
    }
    if (!Player) return 0;
    const auto Goal = Player->GetActorLocation();
    const double Distance = FVector::Dist2D(Goal,Here);
    if (!Combat.Engaged)
    {
        if (Distance<2800) Animate(Delta);
        return 0;
    }
    if (FVector::Dist2D(Goal,Home)>1500 || !CanSee(Player))
    {
        Disengage();
        return 0;
    }
    const FVector Direction = (Goal-Here).GetSafeNormal2D();
    SetActorRotation(Direction.Rotation());
    const int32 Damage = Combat.Tick(Delta,Distance<=Wolves::BiteRange);
    if (Distance>Wolves::BiteRange && Combat.Bite<=0 && Combat.Hit<=0)
        AddMovementInput(Direction,1,true);
    else GetCharacterMovement()->StopMovementImmediately();
    Animate(Delta);
    return Damage;
}

void ACyradilController::BuildPack()
{
    auto Timber = MakeShared<FWolfAnimation>();
    auto Brindle = MakeShared<FWolfAnimation>();
    if (!Timber->Load(TEXT("Timber")) || !Brindle->Load(TEXT("Brindle")))
    {
        UE_LOG(LogTemp,Error,TEXT("Could not load wolf animations"));
        return;
    }
    auto SpawnWolf = [this,&Timber,&Brindle](int32 North, int32 East, Wolves::ERank Rank, int32 Level) {
        const FVector Point = Square+FVector(North,East,0);
        FHitResult Ground;
        if (!GetWorld()->LineTraceSingleByChannel(Ground,Point+FVector(0,0,2000),Point-FVector(0,0,100),ECC_Visibility))
            return;
        auto* Wolf = GetWorld()->SpawnActor<AWildWolf>(Ground.Location+FVector(0,0,79),FRotator(0,180,0));
        if (!Wolf) return;
        Wolf->Init(Rank,Level,Rank==Wolves::ERank::Elite ? Brindle : Timber);
        Pack.Add(Wolf);
    };
    SpawnWolf(3300,-1000,Wolves::ERank::Base,1);
    SpawnWolf(3300,1000,Wolves::ERank::Base,3);
    SpawnWolf(3900,0,Wolves::ERank::Elite,4);
}

AWildWolf* ACyradilController::NearestWolf() const
{
    AWildWolf* Nearest = nullptr;
    double Best = 1150;
    for (const auto& Wolf : Pack)
    {
        const double Distance = FVector::Dist2D(Hero->GetActorLocation(),Wolf->GetActorLocation());
        if (Wolf->Combat.Health && Distance<Best && Wolf->CanSee(Hero))
        {
            Best = Distance;
            Nearest = Wolf;
        }
    }
    return Nearest;
}
