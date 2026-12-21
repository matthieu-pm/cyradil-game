#include "Cyradil.h"
#include "Voxel.h"
#include "GoblinShowcase.h"
#include "KingdomGallery.h"
#include "Dungeon.h"
#include "Mine.h"
#include "MedievalMap.h"
#include "WildWolf.h"
#include "SpellFx.h"
#include "Components/InputComponent.h"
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
    if (FParse::Param(FCommandLine::Get(), TEXT("Mine")))
    {
        PlayerControllerClass = AMineController::StaticClass();
        HUDClass = AMineHUD::StaticClass();
    }
    else if (FParse::Param(FCommandLine::Get(), TEXT("Dungeon")))
    {
        PlayerControllerClass = ADungeonController::StaticClass();
        HUDClass = ADungeonHUD::StaticClass();
    }
    else if (FParse::Param(FCommandLine::Get(), TEXT("MedievalMap")))
    {
        PlayerControllerClass = AMedievalMap::StaticClass();
        HUDClass = AMedievalHUD::StaticClass();
    }
    else if (FParse::Param(FCommandLine::Get(), TEXT("KingdomGallery")))
    {
        PlayerControllerClass = AKingdomGallery::StaticClass();
        HUDClass = AKingdomHUD::StaticClass();
    }
    else if (FParse::Param(FCommandLine::Get(), TEXT("GoblinShowcase"))
          || FParse::Param(FCommandLine::Get(), TEXT("ModelShowcase"))
          || FParse::Param(FCommandLine::Get(), TEXT("SkeletonShowcase")))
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
    Stage = Root;
    if (FParse::Param(FCommandLine::Get(),TEXT("Vellmoor")))
    {
        BeginVellmoor();
        return;
    }
    ReadSites();
    Voxel::BuildRoom(Root);
    SetHallInterior(false);
    Voxel::Add(Root,TEXT("Village/Plan"),FVector(316,-732,94));
    Dummy = Voxel::Add(Root,TEXT("Dummy"),Post);
    BuildGoblins(Root);
    Hero = GetWorld()->SpawnActor<AHeir>(Spawn,FRotator::ZeroRotator);
    check(Hero);
    Hero->InitAttackEffects(Root);
    SpellMesh = SpellFx::FFxCanvas::CreateMesh(Room,Root,Hero->GetActorLocation());
    Possess(Hero);
    SetViewTarget(Hero);
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke"))) Slot = TEXT("CyradilSmoke");
#endif
    if (UGameplayStatics::DoesSaveGameExist(Slot,0))
        Look = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
    bHasSave = Look != nullptr;
    if (!Look)
    {
        Look = NewObject<UHeirSave>(this);
        Look->StartKit();
        for (auto& Piece : Look->Items) Piece.bCatalogPreview = true;
    }
    Look->Validate();
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("Equipment"))) Tab = EquipmentTab;
    const bool AshEquipment = FParse::Param(FCommandLine::Get(),TEXT("AshEquipment"));
    if (FParse::Param(FCommandLine::Get(),TEXT("Elf")))
        Look->SelectAppearance(4);
    else if (FParse::Param(FCommandLine::Get(),TEXT("Human")))
        Look->SelectAppearance(3);
    else if (AshEquipment || FParse::Param(FCommandLine::Get(),TEXT("EmberEquipment")))
    {
        Look->SelectAppearance(AshEquipment ? 2 : 1);
        Tab = EquipmentTab;
    }
#endif
    Look->SelectAppearance(Look->Appearance);
    Edit();
}

void ACyradilController::SetupInputComponent()
{
    Super::SetupInputComponent();
    InputComponent->BindAxis("Forward",this,&ACyradilController::Forward);
    InputComponent->BindAxis("Right",this,&ACyradilController::Right);
    InputComponent->BindAxis("Zoom",this,&ACyradilController::Zoom);
    InputComponent->BindKey(EKeys::LeftMouseButton,IE_Pressed,this,&ACyradilController::Attack);
    InputComponent->BindKey(EKeys::R,IE_Pressed,this,&ACyradilController::ToggleWeapon);
    InputComponent->BindKey(EKeys::SpaceBar,IE_Pressed,this,&ACyradilController::Attack);
    InputComponent->BindKey(EKeys::E,IE_Pressed,this,&ACyradilController::Use);
    InputComponent->BindKey(EKeys::Escape,IE_Pressed,this,&ACyradilController::Back);
    InputComponent->BindKey(EKeys::I,IE_Pressed,this,&ACyradilController::ToggleInventory);
    InputComponent->BindKey(EKeys::M,IE_Pressed,this,&ACyradilController::ToggleWorldMap);
    InputComponent->BindKey(EKeys::K,IE_Pressed,this,&ACyradilController::ToggleSpellbook);
    const FKey Keys[] = {EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five};
    for (int32 Key = 0; Key < Spells::Slots; ++Key)
        InputComponent->KeyBindings.Emplace_GetRef(FInputChord(Keys[Key]),IE_Pressed).KeyDelegate.GetDelegateForManualSet().BindLambda([this,Key] {
            if (bSpellbook) PrepareSpell(Key);
            else CastSlot(Key);
        });
    InputComponent->BindKey(EKeys::Q,IE_Pressed,this,&ACyradilController::QuickDrink);
    InputComponent->BindKey(EKeys::C,IE_Pressed,this,&ACyradilController::Edit);
}

void ACyradilController::Forward(float Value)
{
    if (Hero && !Hero->bCreating && !Busy() && Dying <= 0) Hero->AddMovementInput(FVector::ForwardVector,Value);
}

void ACyradilController::Right(float Value)
{
    if (Hero && !Hero->bCreating && !Busy() && Dying <= 0) Hero->AddMovementInput(FVector::RightVector,Value);
}

void ACyradilController::Zoom(float Value)
{
    if (Hero && !Hero->bCreating)
        Hero->ZoomBy(Value,Hero->bOutside && !Town ? 9300.f : 4500.f);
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

void ACyradilController::ToggleWeapon()
{
    if (Hero && !Hero->bCreating && !Busy() && Dying<=0 && Target.Impact<=0)
        Hero->ToggleWeapon();
}

void ACyradilController::Attack()
{
    if (!Hero || Hero->bCreating || Busy() || Target.Recovery>0 || Dying>0) return;
    Casting = INDEX_NONE;
    const auto Skill = Look->Gear().Skill;
    const FVector Position = Hero->GetActorLocation();
    WolfTarget = RoomIndex == INDEX_NONE ? NearestWolf() : nullptr;
    AttackId = RoomIndex == 0 ? ClosestTarget() : INDEX_NONE;
    const bool IsDummy = RoomIndex == 0 && AttackId == INDEX_NONE;
    std::optional<double> Distance;
    FVector Aim = FVector::ZeroVector;
    if (WolfTarget || RoomIndex == 0)
    {
        Aim = WolfTarget ? WolfTarget->GetActorLocation() : IsDummy ? Post : Goblins[AttackId].Position();
        Distance = FVector::Dist2D(Position,Aim);
    }
    if (!Resources.Ready(Look->Held))
    {
        Notice = Training::FResources::Magical(Look->Held) ? TEXT("Not enough mana") : TEXT("Not enough stamina");
        NoticeTime = 1;
        return;
    }
    if (!Resources.Attack(Target,Skill,Look->Held,Distance,IsDummy)) return;
    if (Target.HasTarget) Hero->SetActorRotation((Aim-Position).GetSafeNormal2D().Rotation());
    Hero->StartAttack(Skill);
}

void ACyradilController::PlayerTick(float Delta)
{
    Super::PlayerTick(Delta);
    if (!Hero) return;
#if !UE_BUILD_SHIPPING
    if (Slot == TEXT("CyradilSmoke")) Town ? SmokeVellmoor(Delta) : Smoke(Delta);
#endif
    if (Dying > 0 && (Dying -= Delta) <= 0)
    {
        Dying = 0;
        Resources = {};
        Hero->Rise();
        if (Town) ReviveVellmoor();
        else if (RoomIndex == INDEX_NONE)
        {
            Travel(0);
            Health = Look->Effective().MaxHealth();
            CombatNote = TEXT("Defeated    ·    HP restored");
            NoteTime = 4;
        }
        else Revive();
    }
    TickSpells(Delta);
    auto* Move = Hero->GetCharacterMovement();
    const bool Running = Resources.Tick(Delta,!Hero->bCreating && !Busy() && Dying<=0 &&
        IsInputKeyDown(EKeys::LeftShift) && !Hero->GetPendingMovementInputVector().IsNearlyZero() &&
        Hero->GetVelocity().Size2D() > 1);
    Move->MaxWalkSpeed = (1.f+Boons.Amount[Spells::Haste]*.01f)*Look->Gear().Speed * (Running ? 485 : 270) *
        (Look->Burdened() ? Loot::BurdenSpeed : 1.f);
    Move->bOrientRotationToMovement = !Hero->bCreating && Target.Impact <= 0;
    auto Skill = Casting != INDEX_NONE ? CastSkill : Look->Gear().Skill;
    if (Casting == INDEX_NONE) Skill.Damage = Skill.Damage*(100+Boons.Amount[Spells::Empower])/100;
    NoticeTime = FMath::Max(0.f,NoticeTime-Delta);
    NoteTime = FMath::Max(0.f,NoteTime-Delta);
    if (Target.Advance(Delta))
    {
        if (Casting != INDEX_NONE) ResolveSpell();
        else if (RoomIndex == INDEX_NONE) ResolveWolfAttack(Skill);
        else if (AttackId == INDEX_NONE) DamageDummy(Skill.Damage*(100+DummyEffects.Amount[Spells::Mark])/100);
        else HitGoblin(AttackId,Skill);
    }
    if (RoomIndex == INDEX_NONE && Target.Impact<=0 && Target.Flash<=0) WolfTarget = NearestWolf();
    TickGoblins(Delta);
    TickPack(Delta);
    TickBags(Delta);
    FVector AimPoint = FVector::ZeroVector;
    if (Target.HasTarget)
    {
        if (WolfTarget) AimPoint = WolfTarget->GetActorLocation();
        else if (AttackId != INDEX_NONE) AimPoint = Goblins[AttackId].Position()+FVector(0,0,76);
        else AimPoint = Post+FVector(-40,0,117);
    }
    const bool Personal = Casting != INDEX_NONE && Spells::Book[Look->Job][Casting].Ranks[CastRank].Shape==Spells::Self;
    if (Personal) AimPoint = Hero->GetActorLocation();
    Hero->AnimateAttack(Delta,Target,Skill,AimPoint,Casting==INDEX_NONE ? INDEX_NONE : Look->Job*Spells::Count+Casting);
    if (Shown.Id != INDEX_NONE)
    {
        Shown.Clock += Delta;
        RenderSpell();
    }
    else if (SpellMesh && WarmFrames < 120)
    {
        ++WarmFrames;
        FVector Camera;
        FRotator Rotation;
        GetPlayerViewPoint(Camera,Rotation);
        SpellFx::FFxCanvas::Warm(SpellMesh,Camera+Rotation.Vector()*300);
    }
    if (Casting != INDEX_NONE && Target.Recovery <= 0) Casting = INDEX_NONE;
    if (Hero->bCreating) return;
    if (!Town)
    {
        TickSettlement(Delta);
        WalkVillage(Delta);
    }
    if (Town) TickVellmoor(Delta);
    else if (RoomIndex == INDEX_NONE) TickVillage(Delta);
    const bool bHit = Target.Flash > 0;
    if (RoomIndex == 0)
    {
        const bool DummyHit = bHit && AttackId == INDEX_NONE && !Personal;
        Dummy->SetRelativeRotation(FRotator(DummyHit ? -9*Target.Flash/.22f : 0,0,0));
        Dummy->SetRelativeScale3D(FVector(1,1,Target.Reset>0 ? .32 : 1));
    }
}

void ACyradilController::ClearCombat()
{
    ClosePanels();
    WolfTarget = nullptr;
    NoteTime = 0;
    for (auto& Wolf : Pack) Wolf->Disengage();
    Target = {};
    ResetSpells();
    ResetGoblins();
    if (!Dummy) return;
    Dummy->SetRelativeRotation(FRotator::ZeroRotator);
    Dummy->SetRelativeScale3D(FVector::OneVector);
}

void ACyradilController::ResolveWolfAttack(const Training::FSkill& Skill)
{
    if (!WolfTarget || !WolfTarget->Combat.Health || !WolfTarget->CanSee(Hero) ||
        FVector::Dist2D(Hero->GetActorLocation(),WolfTarget->GetActorLocation())>Skill.Reach)
    {
        Target.Flash = 0;
        return;
    }
    DamageWolf(WolfTarget,Skill.Damage*(100+WolfTarget->Ailments.Amount[Spells::Mark])/100);
}

void ACyradilController::DamageWolf(AWildWolf* Wolf, int32 Damage)
{
    const int32 Xp = Wolf->Strike(Damage);
    if (!Xp) return;
    DropLoot(Wolf->Rank == Wolves::ERank::Elite ? Loot::ESource::AlphaWolf : Loot::ESource::Wolf,
        Wolf->Combat.Stats.Level,Wolf->GetActorLocation());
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
        const int32 Damage = Boons.Incoming(Wolf->Update(Delta,RoomIndex==INDEX_NONE ? Hero.Get() : nullptr),
            Wolf->Ailments.Amount[Spells::Weaken]);
        if (Damage<=0 || Dying>0) continue;
        Health = FMath::Max(0, Health-Damage);
        if (Health == 0)
        {
            Collapse();
            return;
        }
        Hero->Flinch();
    }
}

void ACyradilController::Collapse()
{
    LeaveConversation();
    Dying = 2;
    Target.Impact = Target.Recovery = Target.Flash = 0;
    ResetSpells();
    ClosePanels();
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->Fall();
}

void ACyradilController::Revive()
{
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->SetActorLocationAndRotation(Spawn,FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    Health = Look->Effective().MaxHealth();
    ClearCombat();
    Notice = TEXT("Defeated    ·    Health restored    ·    XP kept");
    NoticeTime = 4;
}

void ACyradilController::Edit()
{
    if (!Hero || Town || Busy() || (Overlay.IsValid() && Hero->bCreating)) return;
    PreviousHeir = bHasSave ? Look : nullptr;
    if (PreviousHeir) Look = DuplicateObject<UHeirSave>(PreviousHeir,this);
    bNewDraft = !bHasSave;
    bConfirmReplacement = bCloseup = false;
    Hero->PreviewYaw = 18;
    if (Overlay.IsValid()) Tab = StatsTab;
    Error.Reset();
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorLocationAndRotation(Spawn,FRotator::ZeroRotator);
    for (auto Person : Walkers) Person->Destroy();
    Walkers.Reset();
    WalkerIds.Reset();
    Trail.Reset();
    Swings.Reset();
    Hero->bCreating = true;
    Hero->bOutside = false;
    Hero->bTalking = false;
    Dying = 0;
    RoomIndex = 0;
    Speaker = INDEX_NONE;
    Hero->Dress(*Look);
    ClearCombat();
    bShowMouseCursor = true;
    SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
    SetOverlay(Creator());
}

void ACyradilController::StartHeir()
{
    Look = NewObject<UHeirSave>(this);
    Look->StartKit();
    for (auto& Piece : Look->Items) Piece.bCatalogPreview = true;
    Look->Validate();
    Look->SelectAppearance(Look->Appearance);
    bNewDraft = true;
    bConfirmReplacement = bCloseup = false;
    Hero->PreviewYaw = 18;
    Tab = StatsTab;
    Error.Reset();
    Hero->Dress(*Look);
    SetOverlay(Creator());
}

void ACyradilController::CancelCreator()
{
    if (bConfirmReplacement)
    {
        bConfirmReplacement = false;
        SetOverlay(Creator());
        return;
    }
    if (!PreviousHeir) return;
    Look = PreviousHeir;
    PreviousHeir = nullptr;
    Hero->Dress(*Look);
    ResumeHall();
}

void ACyradilController::EnterHall()
{
    if (Look->HeirName.Len() > 24)
    {
        Error = TEXT("Use up to 24 characters.");
        return;
    }
    Look->Validate();
    if (Look->HeirName.IsEmpty())
    {
        Error = TEXT("Choose a name first.");
        return;
    }
    if (bNewDraft && !bConfirmReplacement && UGameplayStatics::DoesSaveGameExist(Slot,0))
    {
        bConfirmReplacement = true;
        SetOverlay(Creator());
        return;
    }
    if (!UGameplayStatics::SaveGameToSlot(Look,Slot,0))
    {
        bConfirmReplacement = false;
        SetOverlay(Creator());
        Error = TEXT("Could not save your character.");
        return;
    }
    Error.Reset();
    if (bNewDraft)
    {
        while (!Bags.IsEmpty()) RemoveBag(Bags.Num()-1);
        PotionTime = 0;
    }
    PreviousHeir = nullptr;
    for (auto& Item : Look->Items) Item.bCatalogPreview = false;
    bHasSave = true;
    ResumeHall();
}

void ACyradilController::ResumeHall()
{
    bConfirmReplacement = bNewDraft = false;
    Selection=Worker=LedgerTab=0;
    VillageClock=0;
    UpdateHall();
    if (VillageRoot)
        for (int I=0; I<Briar::Sites; ++I) UpdateSite(I);
    Resources = {};
    Health = Look->Effective().MaxHealth();
    Hero->bCreating = false;
    ClearCombat();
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
    if (!Town && Look && Hero && !Hero->bCreating && Look->Village.State.Funded && Slot!=TEXT("CyradilSmoke")) Save();
    Super::EndPlay(Reason);
}
