#include "Cyradil.h"
#include "Voxel.h"
#include "GoblinShowcase.h"
#include "Components/InputComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ProceduralMeshComponent.h"
#include "Framework/Application/SlateApplication.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Cyradil, "Cyradil");

namespace
{
const FVector Spawn(-240,0,103);
const FVector Post(130,320,0);
}

ACyradilGameMode::ACyradilGameMode()
{
    PlayerControllerClass = ACyradilController::StaticClass();
    DefaultPawnClass = nullptr;
    if (FParse::Param(FCommandLine::Get(), TEXT("GoblinShowcase")))
    {
        PlayerControllerClass = AGoblinShowcase::StaticClass();
        HUDClass = AGoblinHUD::StaticClass();
    }
}

void ACyradilController::BeginPlay()
{
    Super::BeginPlay();
    if (!IsLocalController()) return;
    AActor* Room = GetWorld()->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Room);
    Room->SetRootComponent(Root);
    Root->RegisterComponent();
    Voxel::BuildRoom(Root);
    Dummy = Voxel::Add(Root,TEXT("Dummy"),Post);
    BuildGoblins(Root);
    Bolt = Voxel::Add(Root,TEXT("Spell"));
    Arrow = Voxel::Add(Root,TEXT("Arrow"));
    Arrow->SetVisibility(false);
    Bolt->SetVisibility(false);
    Effect = NewObject<UPointLightComponent>(Room);
    Effect->SetupAttachment(Root);
    Effect->SetAttenuationRadius(210);
    Effect->SetIntensity(3600);
    Effect->SetCastShadows(false);
    Effect->SetVisibility(false);
    Effect->RegisterComponent();
    Hero = GetWorld()->SpawnActor<AHeir>(Spawn,FRotator::ZeroRotator);
    check(Hero);
    Possess(Hero);
    SetViewTarget(Hero);
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke"))) Slot = TEXT("CyradilSmoke");
#endif
    if (UGameplayStatics::DoesSaveGameExist(Slot,0))
        Look = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
    bHasSave = Look != nullptr;
    if (!Look) Look = NewObject<UHeirSave>(this);
    Look->Validate();
    Edit();
}

void ACyradilController::SetupInputComponent()
{
    Super::SetupInputComponent();
    InputComponent->BindAxis("Forward",this,&ACyradilController::Forward);
    InputComponent->BindAxis("Right",this,&ACyradilController::Right);
    InputComponent->BindAxis("Zoom",this,&ACyradilController::Zoom);
    InputComponent->BindKey(EKeys::LeftMouseButton,IE_Pressed,this,&ACyradilController::Attack);
    InputComponent->BindKey(EKeys::SpaceBar,IE_Pressed,this,&ACyradilController::Attack);
    InputComponent->BindKey(EKeys::E,IE_Pressed,this,&ACyradilController::Use);
    InputComponent->BindKey(EKeys::Escape,IE_Pressed,this,&ACyradilController::LeaveConversation);
    InputComponent->BindKey(EKeys::C,IE_Pressed,this,&ACyradilController::Edit);
}

void ACyradilController::Forward(float Value)
{
    if (Hero && !Hero->bCreating && Speaker == INDEX_NONE) Hero->AddMovementInput(FVector::ForwardVector,Value);
}

void ACyradilController::Right(float Value)
{
    if (Hero && !Hero->bCreating && Speaker == INDEX_NONE) Hero->AddMovementInput(FVector::RightVector,Value);
}

void ACyradilController::Zoom(float Value)
{
    if (Hero && !Hero->bCreating)
        Hero->Distance = FMath::Clamp(Hero->Distance-Value*80,690.f,1500.f);
}

int32 ACyradilController::ClosestTarget() const
{
    const FVector Here = Hero->GetActorLocation();
    double Best = Target.Reset > 0 ? MAX_dbl : FVector::DistSquared2D(Here,Post);
    int32 Id = INDEX_NONE;
    for (int32 I=0; I<Goblins.Num(); ++I)
    {
        const auto& Enemy = Goblins[I];
        const double Distance = FVector::DistSquared2D(Here,Enemy.Position());
        if (Enemy.Fighter.Health > 0 && Distance < Best && ClearStrike(Enemy.Position()))
        {
            Id = I;
            Best = Distance;
        }
    }
    return Id;
}

void ACyradilController::Attack()
{
    if (!Hero || Hero->bCreating || RoomIndex != 0) return;
    const auto Skill = Look->Gear().Skill;
    const FVector Position = Hero->GetActorLocation();
    const int32 Id = ClosestTarget();
    const FVector Goal = Id == INDEX_NONE ? Post : Goblins[Id].Position();
    if (!Target.Attack(Skill,FVector::Dist2D(Position,Goal),Id == INDEX_NONE)) return;
    AttackId = Id;
    bReleased = false;
    Hero->DrawWeapon(FMath::RandHelper(Training::AttackCount));
    Hero->SetActorRotation((Goal-Position).GetSafeNormal2D().Rotation());
    Effect->SetLightColor(FLinearColor::FromSRGBColor(FColor(Skill.Color>>16,Skill.Color>>8,Skill.Color)));
}

void ACyradilController::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!Hero) return;
#if !UE_BUILD_SHIPPING
    if (Slot == TEXT("CyradilSmoke")) Smoke(Delta);
#endif
    auto* Move = Hero->GetCharacterMovement();
    Move->MaxWalkSpeed = Look->Gear().Speed * (IsInputKeyDown(EKeys::LeftShift) ? 485 : 270);
    Move->bOrientRotationToMovement = !Hero->bCreating && Target.Impact <= 0;
    const auto Skill = Look->Gear().Skill;
    NoticeTime = FMath::Max(0.f,NoticeTime-Delta);
    if (AttackId == INDEX_NONE) Target.Tick(Skill,Delta);
    else if (Target.Advance(Delta)) HitGoblin(AttackId,Skill);
    TickGoblins(Delta);
    const bool bCasting = Target.Impact > 0;
    const float Phase = Target.MotionPhase(Skill,Look->Held);
    Hero->Animate(Delta,Phase);
    if (Hero->bCreating) return;
    if (RoomIndex == INDEX_NONE) TickVillage(Delta);
    if (RoomIndex != 0) return;
    const FVector Bullseye = AttackId == INDEX_NONE ? Post+FVector(-40,0,117) :
        Goblins[AttackId].Position()+FVector(0,0,76);
    const bool bHit = Target.Flash > 0;
    const bool DummyHit = bHit && AttackId == INDEX_NONE;
    Dummy->SetRelativeRotation(FRotator(DummyHit ? -9*Target.Flash/.22f : 0,0,0));
    Dummy->SetRelativeScale3D(FVector(1,1,Target.Reset>0 ? .32 : 1));
    const bool Bow = Look->Held == Training::Bow;
    const bool Magic = Look->Held == Training::Staff || Look->Held == Training::Scepter;
    const bool Flying = Phase >= 1.f;
    Arrow->SetVisibility(Bow && bCasting && Phase > .28f);
    Bolt->SetVisibility(Magic && bCasting);
    Effect->SetVisibility(bHit || (bCasting && (Magic || (!Bow && Phase > .65f))));
    if (bCasting)
    {
        const FVector Tip = Hero->WeaponPoint();
        if (!bReleased)
        {
            Origin = Tip;
            bReleased = Flying;
        }
        const float Travel = FMath::Clamp(1.f-Target.Impact/(.32f*Skill.Delay),0.f,1.f);
        FVector Point = Tip;
        if (Bow)
        {
            const FRotator Aim = (Bullseye-Origin).Rotation();
            Point = FMath::Lerp(Origin,Bullseye-Aim.Vector()*69,Travel);
            Arrow->SetWorldLocationAndRotation(Point,Aim);
        }
        else if (Magic)
        {
            if (Flying)
            {
                const FVector Start = Look->Job == 2 ? Bullseye+FVector(0,0,350) : Origin;
                Point = FMath::Lerp(Start,Bullseye,Travel);
            }
            Bolt->SetWorldLocationAndRotation(Point,FRotator(0,Phase*280,0));
            Bolt->SetWorldScale3D(FVector(FMath::Min(1.f,Phase)*1.3f));
        }
        Effect->SetWorldLocation(Point);
    }
    else if (bHit) Effect->SetWorldLocation(Bullseye+FVector(-50,0,0));
}

void ACyradilController::Revive()
{
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->SetActorLocationAndRotation(Spawn,FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    Health = Look->Attributes().MaxHealth();
    ResetFight();
    Notice = TEXT("Defeated    ·    Health restored    ·    XP kept");
    NoticeTime = 4;
}

void ACyradilController::Edit()
{
    if (!Hero || (Overlay.IsValid() && Hero->bCreating)) return;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorLocationAndRotation(Spawn,FRotator::ZeroRotator);
    Hero->bCreating = true;
    Hero->bOutside = false;
    Hero->bTalking = false;
    RoomIndex = 0;
    Speaker = INDEX_NONE;
    Hero->Dress(*Look);
    ResetFight();
    Dummy->SetRelativeRotation(FRotator::ZeroRotator);
    Dummy->SetRelativeScale3D(FVector::OneVector);
    Bolt->SetVisibility(false);
    Arrow->SetVisibility(false);
    Effect->SetVisibility(false);
    bShowMouseCursor = true;
    SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
    SetOverlay(Creator());
}

void ACyradilController::EnterHall()
{
    Look->Validate();
    if (Look->HeirName.IsEmpty())
    {
        Error = TEXT("Choose a name first.");
        return;
    }
    if (!UGameplayStatics::SaveGameToSlot(Look,Slot,0))
    {
        Error = TEXT("Could not save your character.");
        return;
    }
    Error.Reset();
    bHasSave = true;
    Health = Look->Attributes().MaxHealth();
    Hero->bCreating = false;
    ResetFight();
    Hero->SetActorRotation(FRotator(0,180,0));
    bShowMouseCursor = false;
    SetOverlay(Hud());
    SetInputMode(FInputModeGameOnly());
    FSlateApplication::Get().SetAllUserFocusToGameViewport();
}

void ACyradilController::SetOverlay(TSharedRef<SWidget> Widget)
{
    auto* Viewport = GetWorld()->GetGameViewport();
    if (Overlay.IsValid()) Viewport->RemoveViewportWidgetContent(Overlay.ToSharedRef());
    Overlay = Widget;
    Viewport->AddViewportWidgetContent(Widget);
}

void ACyradilController::EndPlay(const EEndPlayReason::Type Reason)
{
    if (Overlay.IsValid() && GetWorld()->GetGameViewport())
        GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Overlay.ToSharedRef());
    Overlay.Reset();
    Super::EndPlay(Reason);
}
