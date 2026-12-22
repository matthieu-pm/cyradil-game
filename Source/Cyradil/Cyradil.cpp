#include "Cyradil.h"
#include "Voxel.h"
#include "WideWorld.h"
#include "GoblinShowcase.h"
#include "KingdomGallery.h"
#include "Dungeon.h"
#include "Mine.h"
#include "MedievalMap.h"
#include "Monster.h"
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
    ReadRegion();
    Wide = MakeShared<FWideWorld>(*this);
    Voxel::BuildRoom(Root);
    SetHallInterior(false);
    Voxel::Add(Root,TEXT("Village/Plan"),FVector(316,-732,94));
    Dummy = Voxel::Add(Root,TEXT("Dummy"),Post);
    Hero = GetWorld()->SpawnActor<AHeir>(Spawn,FRotator::ZeroRotator);
    check(Hero);
    Hero->InitAttackEffects(Root);
    SpellMesh = SpellFx::FFxCanvas::CreateMesh(Room,Root,Hero->GetActorLocation());
    Possess(Hero);
    SetViewTarget(Hero);
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke")))
    {
        // Runs side by side need a save each.
        FString Run;
        FParse::Value(FCommandLine::Get(),TEXT("SmokeRun="),Run);
        Slot = TEXT("CyradilSmoke")+Run;
    }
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
    InputComponent->BindKey(EKeys::H,IE_Pressed,this,&ACyradilController::ToggleHorse);
    InputComponent->BindKey(EKeys::K,IE_Pressed,this,&ACyradilController::ToggleSpellbook);
    InputComponent->BindKey(EKeys::B,IE_Pressed,this,&ACyradilController::ToggleTrades);
    InputComponent->BindKey(EKeys::N,IE_Pressed,this,&ACyradilController::ToggleDiplomacy);
    const FKey Keys[] = {EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five};
    for (int32 Key = 0; Key < Spells::Slots; ++Key)
        InputComponent->KeyBindings.Emplace_GetRef(FInputChord(Keys[Key]),IE_Pressed).KeyDelegate.GetDelegateForManualSet().BindLambda([this,Key] {
            if (bSpellbook) PrepareSpell(Key);
            else CastSlot(Key);
        });
    InputComponent->BindKey(EKeys::Q,IE_Pressed,this,&ACyradilController::QuickDrink);
    InputComponent->BindKey(EKeys::C,IE_Pressed,this,&ACyradilController::Edit);
    BindMemberKeys();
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

void ACyradilController::ToggleWeapon()
{
    if (Hero && !Hero->bCreating && !Busy() && Dying<=0 && Target.Impact<=0)
        Hero->ToggleWeapon();
}

void ACyradilController::Attack()
{
    if (StrikeWork()) return;
    if (!Hero || Hero->bCreating || Busy() || Target.Recovery>0 || Dying>0) return;
    if (Hero->IsRiding()) return Hero->Mount({});
    Casting = INDEX_NONE;
    const auto Skill = Look->Gear().Skill;
    const FVector Position = Hero->GetActorLocation();
    Foe = InTheWild() ? NearestFoe() : nullptr;
    const bool IsDummy = RoomIndex == 0 && Target.Reset <= 0;
    std::optional<double> Distance;
    FVector Aim = FVector::ZeroVector;
    if (Foe || IsDummy)
    {
        Aim = Foe ? Foe->GetActorLocation() : Post;
        Distance = FMath::Max(0.,FVector::Dist2D(Position,Aim)-(Foe ? Foe->Kind().Radius-50 : 0));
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
    if (Slot.StartsWith(TEXT("CyradilSmoke"))) Town ? SmokeVellmoor(Delta) : Smoke(Delta);
#endif
    if (Dying > 0 && (Dying -= Delta) <= 0)
    {
        Dying = 0;
        Resources = {};
        Hero->Rise();
        if (Town) ReviveVellmoor();
        else if (InTheWild())
        {
            Escorted.Reset();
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
        !Hero->IsRiding() && IsInputKeyDown(EKeys::LeftShift) && !Hero->GetPendingMovementInputVector().IsNearlyZero() &&
        Hero->GetVelocity().Size2D() > 1);
    Move->MaxWalkSpeed = (1.f+Boons.Amount[Spells::Haste]*.01f)*Look->Gear().Speed * (Running ? 485 : 270) *
        (Look->Burdened() ? Loot::BurdenSpeed : 1.f);
    TickHorse();
    Move->bOrientRotationToMovement = !Hero->bCreating && Target.Impact <= 0;
    auto Skill = Casting != INDEX_NONE ? CastSkill : Look->Gear().Skill;
    if (Casting == INDEX_NONE) Skill.Damage = Skill.Damage*(100+Boons.Amount[Spells::Empower])/100;
    NoticeTime = FMath::Max(0.f,NoticeTime-Delta);
    NoteTime = FMath::Max(0.f,NoteTime-Delta);
    TickTrades(Delta);
    if (Target.Advance(Delta))
    {
        if (Casting != INDEX_NONE) ResolveSpell();
        else if (InTheWild()) ResolveAttack(Skill);
        else DamageDummy(Skill.Damage*(100+DummyEffects.Amount[Spells::Mark])/100);
    }
    if (InTheWild() && Target.Impact<=0 && Target.Flash<=0) Foe = NearestFoe();
    TickPack(Delta);
    TickBags(Delta);
    FVector AimPoint = FVector::ZeroVector;
    if (Target.HasTarget)
    {
        if (Foe) AimPoint = Foe->GetActorLocation();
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
        TickBoard(Delta);
        TickMembers(Delta);
        TickRealms(Delta);
        if (VillageRoot) TickRegion(Delta);
        WalkVillage(Delta);
        Wide->Tick(Delta);
    }
    if (Town) TickVellmoor(Delta);
    else if (RoomIndex == INDEX_NONE) TickVillage(Delta);
    const bool bHit = Target.Flash > 0;
    if (RoomIndex == 0)
    {
        const bool DummyHit = bHit && !Personal;
        Dummy->SetRelativeRotation(FRotator(DummyHit ? -9*Target.Flash/.22f : 0,0,0));
        Dummy->SetRelativeScale3D(FVector(1,1,Target.Reset>0 ? .32 : 1));
    }
}

void ACyradilController::ClearCombat()
{
    ClosePanels();
    StopGathering();
    Foe = nullptr;
    NoteTime = 0;
    for (auto& Beast : Pack) Beast->Disengage();
    Target = {};
    ResetSpells();
    if (!Dummy) return;
    Dummy->SetRelativeRotation(FRotator::ZeroRotator);
    Dummy->SetRelativeScale3D(FVector::OneVector);
}

AMonster* ACyradilController::NearestFoe() const
{
    AMonster* Nearest = nullptr;
    double Best = 1150;
    for (const auto& Beast : Pack)
    {
        // Something already fighting back matters more than a boar minding its own business.
        const double Distance = FVector::Dist2D(Hero->GetActorLocation(),Beast->GetActorLocation())+(Beast->Combat.Engaged ? 0 : 250);
        if (Beast->Combat.Health && Distance<Best && Beast->CanSee(Hero))
        {
            Best = Distance;
            Nearest = Beast;
        }
    }
    return Nearest;
}

void ACyradilController::ResolveAttack(const Training::FSkill& Skill)
{
    if (!Foe || !Foe->Combat.Health || !Foe->CanSee(Hero) ||
        FVector::Dist2D(Hero->GetActorLocation(),Foe->GetActorLocation())>Skill.Reach+Foe->Kind().Radius)
    {
        Target.Flash = 0;
        return;
    }
    Look->Craft.State.Loose(Training::Form(Look->Held)==Training::Bow);
    DamageFoe(Foe,Skill.Damage*(100+Foe->Ailments.Amount[Spells::Mark])/100);
}

void ACyradilController::GainXp(int32 Amount)
{
    const int32 Previous = Look->Level;
    Training::GainXp(Look->Level,Look->Xp,Amount);
    CombatNote = Previous == Training::MaxLevel ? TEXT("Max level") : FString::Printf(TEXT("+%d XP"),Amount);
    if (Look->Level>Previous) CombatNote += FString::Printf(TEXT("    ·    Level %d"),Look->Level);
    NoteTime = 3;
}

void ACyradilController::DamageFoe(AMonster* Beast, int32 Damage, const AActor* From, int32 Pull)
{
    const int32 Xp = Beast->Strike(Damage,From ? From : Hero.Get(),Pull);
    if (!Xp) return;
    const auto& Kind = Beast->Kind();
    DropLoot(Kind.Source,Beast->Combat.Stats.Level,Beast->GetActorLocation());
    auto& Village = Look->Village;
    const bool Wanted = Village.Board.Slay(Beast->Species,InOven());
    const bool Deed = Village.Band.Slay(Beast->Species);
    GainXp(Xp);
    for (const auto& Den : Dens)
        if (Den.Beast==Beast && Den.Place!=INDEX_NONE) Wide->Slain(Den.Place,Den.bLeader);
    if (Wide && Raiding() && Raid.Plan.Place>=0 && Host.Contains(Beast)) Wide->Slain(Raid.Plan.Place,Beast->Species==Raid.Plan.Foes.front().Species);
    ShareKill(Xp);
    if (Kind.Rank != Beast::Common) CombatNote = Beast->Title()+TEXT(" defeated    ·    ")+CombatNote;
    for (const auto& Q : Village.Board.Slot)
        if (Wanted && Q.State == Quest::Ready && (Q.Kind == Quest::Hunt || Q.Kind == Quest::Elite || Q.Kind == Quest::Dungeon))
            CombatNote += TEXT("    ·    Mission complete");
    for (int32 I = 0; I < Recruit::Count; ++I)
    {
        const auto& A = Recruit::Band[I];
        if (!Deed || !Village.Band.Met[I] || Village.Band.Joined[I] || !Village.Band.Ready(I) || A.Deed == Recruit::Bring) continue;
        Notice = FString(UTF8_TO_TCHAR(A.Name))+TEXT(" is ready to join    ·    ")+UTF8_TO_TCHAR(A.Where);
        NoticeTime = 5;
    }
    if (!UGameplayStatics::SaveGameToSlot(Look,Slot,0)) CombatNote += TEXT("    ·    Could not save progress");
}

void ACyradilController::TickPack(float Delta)
{
    TArray<AActor*,TInlineAllocator<16>> Targets;
    TArray<int32,TInlineAllocator<16>> Who;
    if (InTheWild())
    {
        // A hero who has just fallen is left alone while anyone else still stands.
        if (Dying<=0)
        {
            Targets.Add(Hero);
            Who.Add(INDEX_NONE);
        }
        for (int32 K=0; K<WalkerIds.Num(); ++K)
            if (const auto* F = Fighter(WalkerIds[K]); F && F->Up())
            {
                Targets.Add(Walkers[K]);
                Who.Add(WalkerIds[K]);
            }
    }
    for (auto& Beast : Pack)
    {
        const auto* Before = Beast->Omen();
        const auto Blows = Beast->Update(Delta,Targets);
        if (const auto* Omen = Beast->Omen(); Omen && Omen!=Before)
        {
            Notice = Beast->Title()+TEXT("    ·    ")+UTF8_TO_TCHAR(Omen->Name);
            NoticeTime = Omen->Warn;
        }
        if (Beast->Helpers) CallHelpers(Beast);
        for (const auto& Blow : Blows)
        {
            const int32 At = Targets.IndexOfByKey(Blow.Who), Weak = Beast->Ailments.Amount[Spells::Weaken];
            if (At==INDEX_NONE || Blow.Damage<=0) continue;
            if (Who[At]!=INDEX_NONE)
            {
                HurtMember(Who[At],Blow.Damage*(100-Weak)/100);
                continue;
            }
            const int32 Damage = Boons.Incoming(Blow.Damage,FMath::Min(90,Weak+Look->Craft.State.Brewed(Loot::Stoneskin)));
            if (Damage<=0 || Dying>0) continue;
            Health = FMath::Max(0,Health-Damage);
            if (!Health)
            {
                Collapse();
                return;
            }
            Hero->Flinch();
            StopGathering();
        }
    }
}

void ACyradilController::CallHelpers(AMonster* Caller)
{
    int32 Awake = 0, Coming = 0;
    for (const auto& Beast : Pack) Awake += Beast->Combat.Health>0;
    for (const auto& Den : Dens) Coming += Den.bOnce && !Den.Beast.IsValid();
    const int32 Count = FMath::Min(Caller->Helpers,Beast::MostAwake-Awake-Coming);
    Caller->Helpers = 0;
    const float Turn = FMath::FRandRange(0.f,360.f);
    for (int32 I=0; I<Count; ++I)
    {
        auto& Den = Dens.AddDefaulted_GetRef();
        Den.Species = Caller->Helper;
        Den.Level = FMath::Max(1,Caller->Combat.Stats.Level-Beast::HelperGap);
        Den.At = Caller->GetActorLocation()+FRotator(0,Turn+I*360.f/Count,0).Vector()*(Caller->Kind().Radius+260);
        Den.bInside = InOven();
        Den.bDelve = RoomIndex==DelveRoom;
        Den.bOnce = true;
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
    Health = Look->Effective().MaxHealth();
    if (Wide->Abroad() && Wide->Rescue()) return ClearCombat();
    Hero->SetActorLocationAndRotation(Spawn,FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    ClearCombat();
    Notice = TEXT("Defeated    ·    Health restored    ·    XP kept");
    NoticeTime = 4;
}

void ACyradilController::Edit()
{
    if (!Hero || Town || Busy() || Raiding() || Besieged() || (Overlay.IsValid() && Hero->bCreating)) return;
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
    Speaker = RecruitSpeaker = INDEX_NONE;
    Escorted.Reset();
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
    BoardClock=1;
    BoardSeconds=0;
    ResetMembers();
    UpdateHall();
    if (VillageRoot)
    {
        for (int I=0; I<Briar::Sites; ++I) UpdateSite(I);
        ShowChests();
    }
    Resources = {};
    Health = Look->Effective().MaxHealth();
    Hero->bCreating = false;
    ClearCombat();
    Hero->SetActorRotation(FRotator(0,180,0));
    bShowMouseCursor = false;
    SetOverlay(Hud());
    SetInputMode(FInputModeGameOnly());
    FSlateApplication::Get().SetAllUserFocusToGameViewport();
    if (Wide) Wide->Return();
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
    if (!Town && Look && Hero && !Hero->bCreating && Look->Village.State.Funded && !Slot.StartsWith(TEXT("CyradilSmoke"))) Save();
    Super::EndPlay(Reason);
}
