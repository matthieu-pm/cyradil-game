#include "Cyradil.h"
#include "Voxel.h"
#include "WildWolf.h"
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
const FVector Bullseye = Post + FVector(-40,0,117);

}

ACyradilGameMode::ACyradilGameMode()
{
    PlayerControllerClass = ACyradilController::StaticClass();
    DefaultPawnClass = nullptr;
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

void ACyradilController::Attack()
{
    if (!Hero || Hero->bCreating || RoomIndex > 0 || Speaker != INDEX_NONE || Target.Recovery>0) return;
    const auto Skill = Look->Gear().Skill;
    const FVector Position = Hero->GetActorLocation();
    if (RoomIndex == INDEX_NONE)
    {
        WolfTarget = NearestWolf();
        if (!WolfTarget) return;
    }
    const FVector Aim = WolfTarget ? WolfTarget->GetActorLocation() : Post;
    if (!Target.Attack(Skill,FVector::Dist2D(Position,Aim))) return;
    bReleased = false;
    Hero->DrawWeapon(FMath::RandHelper(Training::AttackCount));
    Hero->SetActorRotation((Aim-Position).GetSafeNormal2D().Rotation());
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
    NoteTime = FMath::Max(0.f,NoteTime-Delta);
    if (RoomIndex == INDEX_NONE)
    {
        if (Target.Advance(Delta)) ResolveWolfAttack(Skill);
        if (Target.Impact<=0 && Target.Flash<=0) WolfTarget = NearestWolf();
    }
    else Target.Tick(Skill,Delta);
    TickPack(Delta);
    const bool bCasting = Target.Impact > 0;
    const float Phase = Target.MotionPhase(Skill,Look->Held);
    Hero->Animate(Delta,Phase);
    if (Hero->bCreating) return;
    if (RoomIndex == INDEX_NONE) TickVillage(Delta);
    if (RoomIndex > 0) return;
    const bool bHit = Target.Flash > 0;
    if (RoomIndex == 0)
    {
        Dummy->SetRelativeRotation(FRotator(bHit ? -9*Target.Flash/.22f : 0,0,0));
        Dummy->SetRelativeScale3D(FVector(1,1,Target.Reset>0 ? .32 : 1));
    }
    const FVector AimPoint = WolfTarget ? WolfTarget->GetActorLocation() : Bullseye;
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
            const FRotator Aim = (AimPoint-Origin).Rotation();
            Point = FMath::Lerp(Origin,AimPoint-Aim.Vector()*69,Travel);
            Arrow->SetWorldLocationAndRotation(Point,Aim);
        }
        else if (Magic)
        {
            if (Flying)
            {
                const FVector Start = Look->Job == 2 ? AimPoint+FVector(0,0,350) : Origin;
                Point = FMath::Lerp(Start,AimPoint,Travel);
            }
            Bolt->SetWorldLocationAndRotation(Point,FRotator(0,Phase*280,0));
            Bolt->SetWorldScale3D(FVector(FMath::Min(1.f,Phase)*1.3f));
        }
        Effect->SetWorldLocation(Point);
    }
    else if (bHit) Effect->SetWorldLocation(AimPoint+FVector(-50,0,0));
}

void ACyradilController::ClearCombat()
{
    WolfTarget = nullptr;
    NoteTime = 0;
    for (auto& Wolf : Pack) Wolf->Disengage();
    Target = {};
    Dummy->SetRelativeRotation(FRotator::ZeroRotator);
    Dummy->SetRelativeScale3D(FVector::OneVector);
    Bolt->SetVisibility(false);
    Arrow->SetVisibility(false);
    Effect->SetVisibility(false);
}

void ACyradilController::ResolveWolfAttack(const Training::FSkill& Skill)
{
    if (!WolfTarget || !WolfTarget->Combat.Health || !WolfTarget->CanSee(Hero) ||
        FVector::Dist2D(Hero->GetActorLocation(),WolfTarget->GetActorLocation())>Skill.Reach)
    {
        Target.Flash = 0;
        return;
    }
    const int32 Xp = WolfTarget->Strike(Skill.Damage);
    if (!Xp) return;
    const int32 Previous = Look->Level;
    Training::GainXp(Look->Level,Look->Xp,Xp);
    CombatNote = Previous == Training::MaxLevel ? TEXT("Max level") : FString::Printf(TEXT("+%d XP"),Xp);
    if (Look->Level>Previous)
        CombatNote += FString::Printf(TEXT("    ·    Level %d"),Look->Level);
    if (!UGameplayStatics::SaveGameToSlot(Look,Slot,0))
        CombatNote += TEXT("    ·    Could not save progress");
    NoteTime = 3;
}

void ACyradilController::TickPack(float Delta)
{
    for (auto& Wolf : Pack)
    {
        const int32 Damage = Wolf->Update(Delta,RoomIndex==INDEX_NONE ? Hero.Get() : nullptr);
        if (Damage<=0) continue;
        Health = FMath::Max(0, Health-Damage);
        if (Health == 0)
        {
            Travel(0);
            Health = Look->Attributes().MaxHealth();
            CombatNote = TEXT("Defeated    ·    HP restored");
            NoteTime = 4;
            return;
        }
    }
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
    ClearCombat();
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
