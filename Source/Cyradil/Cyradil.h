#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SaveGame.h"
#include "Training.h"
#include "Spells.h"
#include "GoblinCombat.h"
#include "GoblinModel.h"
#include "Loot.h"
#include "Briarwell.h"
#include "Cyradil.generated.h"

class AWildWolf;
class UInstancedStaticMeshComponent;
class UPointLightComponent;
class USphereComponent;
class UMaterialInstanceDynamic;
class UProceduralMeshComponent;
struct FVellmoor;

/** A carried item. Gear is one per entry; materials and potions stack. */
USTRUCT()
struct FHeirItem
{
    GENERATED_BODY()

    UPROPERTY() int32 Kind = Loot::Gear;
    /** Slot for gear, Loot::EMaterial or Loot::EPotion otherwise. */
    UPROPERTY() int32 Type = 0;
    UPROPERTY() int32 Base = 0;
    UPROPERTY() int32 Rarity = Loot::Common;
    /** Bonus points per Training::EStat while worn. */
    UPROPERTY() TArray<int32> Bonus;
    UPROPERTY() int32 Count = 1;
    UPROPERTY() bool bWorn = false;
    UPROPERTY() int32 Outfit = 0;
    UPROPERTY() bool bEmberPiece = false; // Read saves from before Ash.
    UPROPERTY(Transient) bool bCatalogPreview = false;

    Loot::FItem Rule() const;
    static FHeirItem From(const Loot::FItem& Item);
    /** Display name without the stack count, such as "Rare Longsword". */
    FString Name() const;
    /** Affixes for gear ("+3 Strength  +1 Luck"), the heal for potions. */
    FString Details() const;
};

struct FGearChoice
{
    FHeirItem Item;
    int32 Owned = INDEX_NONE;
};

FLinearColor RarityColor(int32 Rarity);

USTRUCT()
struct FBriarwellSave
{
    GENERATED_BODY()

    Briar::FState State;
    bool operator==(const FBriarwellSave&) const = default;
    bool Serialize(FArchive& Ar)
    {
        auto& G=State;
        // Older saves start directly with the first (nonnegative) building kind.
        int Header=-1;
        Ar << Header;
        if (Header<0) Ar << G.Supplies;
        for (auto& Site : G.Site)
        {
            if (Header>=0 && &Site==G.Site) Site.Kind=Header;
            else Ar << Site.Kind;
            Ar << Site.Level << Site.Style << Site.Work;
        }
        for (auto& Member : G.People) Ar << Member.Home << Member.Job;
        for (auto& Value : G.Stock) Ar << Value;
        Ar << G.Size << G.Reputation << G.Time << G.Kills << G.Orders << G.Funded;
        if (Header>=0) G.Kills=-1;
        return true;
    }
};

template<> struct TStructOpsTypeTraits<FBriarwellSave> : public TStructOpsTypeTraitsBase2<FBriarwellSave>
{
    enum { WithSerializer=true, WithIdenticalViaEquality=true };
};

UCLASS()
class UHeirSave : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY() FBriarwellSave Village;
    UPROPERTY() TArray<int32> Party;
    UPROPERTY() FString HeirName = TEXT("Rowan");
    UPROPERTY() int32 Appearance = 0;
    UPROPERTY() int32 EmberCostume = 0;
    UPROPERTY() int32 AshCostume = 0;
    struct FCostume
    {
        const TCHAR* Label;
        const TCHAR* Model;
    };
    static const TArray<FCostume> EmberCostumes;
    static const TArray<FCostume> AshCostumes;
    UPROPERTY() bool bTriedEmber = false;
    UPROPERTY() bool bTriedAsh = false;
    UPROPERTY() bool bTriedHuman = false;
    UPROPERTY() bool bTriedElf = false;
    static const TArray<FString> Appearances;
    bool HasOutfit() const { return Appearance >= 1 && Appearance <= Appearances.Num(); }
    bool IsEmber() const { return Appearance == 1; }
    bool IsAsh() const { return Appearance == 2; }
    bool IsHuman() const { return Appearance == 3; }
    bool IsElf() const { return Appearance == 4; }
    bool HasBodyVariants() const { return IsHuman() || IsElf(); }
    bool HasOriginalCape() const { return IsEmber() || IsAsh(); }
    const TArray<FCostume>& Costumes() const { return IsAsh() ? AshCostumes : EmberCostumes; }
    int32 CostumeIndex() const { return IsAsh() ? AshCostume : EmberCostume; }
    void CycleCostume(int32 Step);
    FString ModelForAppearance(int32 Id) const;
    FString OutfitModel() const { return ModelForAppearance(Appearance); }
    const FString& AppearanceName() const { return Appearances[Appearance-1]; }
    bool& TriedOutfit() { return IsElf() ? bTriedElf : IsHuman() ? bTriedHuman : IsAsh() ? bTriedAsh : bTriedEmber; }
    void SelectAppearance(int32 Next);
    UPROPERTY() int32 Body = 0;
    /** Used only to migrate Custom saves. */
    UPROPERTY() int32 Race = 1;
    UPROPERTY() int32 Job = 4;
    UPROPERTY() int32 Hood = 0;
    UPROPERTY() int32 Cloak = 0;
    UPROPERTY() int32 Coat = 0;
    UPROPERTY() int32 Gloves = 0;
    UPROPERTY() int32 Boots = 0;
    UPROPERTY() int32 Held = 4;
    UPROPERTY() int32 Level = 1;
    /** Progress toward the next level. */
    UPROPERTY() int32 Xp = 0;
    /** Points in each Training::EStat, in enum order. */
    UPROPERTY() TArray<int32> Stats;
    /** 0 for saves made before the inventory, which get their worn gear as items. */
    UPROPERTY() int32 Version = 0;
    UPROPERTY() int32 Gold = 0;
    /** Everything carried, worn items included. Hood to Held mirror the worn bases. */
    UPROPERTY() TArray<FHeirItem> Items;

    /** Spent stat points only. */
    Training::FStats Attributes() const
    {
        Training::FStats Result;
        for (int32 I = 0; I < FMath::Min<int32>(Stats.Num(),Training::StatCount); ++I) Result.Value[I] = Stats[I];
        return Result;
    }

    /** Spent points plus the affixes on worn gear. These may exceed the stat cap. */
    Training::FStats Effective() const;

    Training::FLoadout Gear() const
    {
        return {Job,Hood,Cloak,Coat,Gloves,Boots,Held,Effective()};
    }

    UPROPERTY() TArray<int32> SpellCasts;
    UPROPERTY() TArray<int32> SpellSlots;
    int32 CastCount(int32 Id) const { return SpellCasts[Job*Spells::Count+Id]; }
    int32 BoundSpell(int32 Key) const { return SpellSlots[Job*Spells::Slots+Key]; }
    void FitSpells();
    void BindSpell(int32 Key, int32 Id);
    void Validate();
    /** Replaces the inventory with the new-heir kit: the class's default weapon and plain torso, hands and feet. */
    void StartKit();
    /** Fills required slots, drops weapons the class can't use and mirrors worn bases into Hood to Held. */
    void Refit();
    int32 Worn(int32 Slot) const;
    bool OriginalPiece(int32 Slot) const;
    void RestoreOutfit();
    void EquipOriginal(int32 Slot);
    TArray<FGearChoice> GearChoices(int32 Slot) const;
    void ChooseGear(FGearChoice Choice);
    void CycleGear(int32 Slot, int32 Direction);
    void ChangeClass(int32 NewJob);
    void Wear(int32 Index);
    void TakeOff(int32 Slot);
    /** Wears an owned Common copy of Base, granting one if needed. The empty Head or Cloak base takes it off. */
    void Outfit(int32 Slot, int32 Base);
    void Add(const FHeirItem& Item);
    /** Removes an unworn item or stack and returns it. */
    FHeirItem Remove(int32 Index);
    int32 Count(int32 Kind, int32 Type) const;
    /** Total weight in tenths of a kilogram, gold excluded. */
    int32 Carried() const;
    int32 Capacity() const { return Loot::Capacity(Effective().Value[Training::Strength]); }
    bool Burdened() const { return Carried() > Capacity(); }
};

UCLASS()
class ACyradilGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACyradilGameMode();
};

UCLASS()
class AHeir : public ACharacter
{
    GENERATED_BODY()
public:
    AHeir();
    void Dress(const UHeirSave& Look, const FString& ToolMesh = FString());
    void InitAttackEffects(USceneComponent* Root);
    void ToggleWeapon();
    void DrawWeapon(int32 Variant);
    void StartAttack(const Training::FSkill& Skill, int32 SpellIndex = INDEX_NONE);
    void AnimateAttack(float Delta, const Training::FAttack& Attack, const Training::FSkill& Skill,
                       FVector AimPoint = FVector::ZeroVector, int32 SpellIndex = INDEX_NONE);
    FVector WeaponPoint() const;
    FVector Sole(int32 Leg) const
    {
        return Feet[Leg]->GetComponentTransform().TransformPosition(FVector(0,0,-11));
    }
    void Animate(float Delta, float AttackPhase, int32 SpellIndex = INDEX_NONE);
    bool IsWeaponStowed() const;
    /** Plays a short hit reaction over the current motion. */
    void Flinch();
    /** Collapses until Rise. */
    void Fall();
    void Rise();
    bool HasFallen() const { return FallTime >= 0; }
    /** Nods once while listening. */
    void Nod();
    void CalcCamera(float DeltaTime, FMinimalViewInfo& View) override;
    void ZoomBy(float Steps, float MaxDistance, float MinDistance = 230.f);
    enum class EAllegiance { Villager, Recruitable, Recruited };
    EAllegiance Allegiance = EAllegiance::Villager;
    bool bCreating = true;
    bool bOutside = false;
    bool bTalking = false;
    /** Gestures while talking instead of listening, for townsfolk without a village chore. */
    bool bTalksBack = false;
    int32 Chore = INDEX_NONE;
    bool bReturning = false;
    float WorkTime = 0;
    /** Clip a villager works through while standing still, or NAME_None. */
    FName Work;
    float Distance = 1060;
    float PreviewYaw = 18;

private:
    void PoseOutfit();
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> OutfitMesh;
    UPROPERTY() TObjectPtr<USceneComponent> Model;
    UPROPERTY() TObjectPtr<USceneComponent> Hips;
    UPROPERTY() TObjectPtr<USceneComponent> Torso;
    UPROPERTY() TObjectPtr<USceneComponent> Head;
    UPROPERTY() TObjectPtr<USceneComponent> Tool;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Arms;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Forearms;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Shins;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Feet;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Legs;
    UPROPERTY() TObjectPtr<USceneComponent> Weapon;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Panels;
    UPROPERTY() TObjectPtr<USceneComponent> CapeTrain;
    FTransform StowedPose;
    int32 WeaponId = 0;
    int32 WeaponKind = 0;
    /** Height of a legendary sword's tip above the grip, from its mesh. */
    double TipHeight = 0;
    float DrawAmount = 0;
    float DrawRemaining = 0;
    bool bKeepDrawn = false;
    bool bSunstrike = false;
    FVector Origin;
    bool bReleased = false;
    UPROPERTY() TObjectPtr<UPointLightComponent> Effect;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Bolt;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Arrow;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Strings;
    int32 AttackVariant = 0;
    FVector Hand(int32 Side) const;
    FTransform TorsoInModel() const;
    void Reach(int32 Side, const FVector& Goal, float Weight);
    void PoseWeapon(const FTransform& Ready, float AttackPhase);
    float Clock = 0;
    float Stride = 0;
    float Gait = 0;
    float Motion = 0;
    float Sprint = 0;
    float TalkWeight = 0;
    float WorkWeight = 0;
    float WorkClock = 0;
    FName LastWork;
    float FlinchTime = -1;
    FName FlinchClip;
    float FallTime = -1;
    float NodTime = -1;
    float CurrentDistance = 1060;
};

UCLASS()
class ACyradilController : public APlayerController
{
    GENERATED_BODY()

public:
    void BeginPlay() override;
    void SetupInputComponent() override;
    void PlayerTick(float Delta) override;
    void EndPlay(const EEndPlayReason::Type Reason) override;

private:
    UPROPERTY() TObjectPtr<UHeirSave> Look;
    UPROPERTY() TObjectPtr<UHeirSave> PreviousHeir;
    bool bNewDraft = false;
    bool bConfirmReplacement = false;
    bool bCloseup = false;
    int32 PackFilter = 0;
    int32 PackPage = 0;
    int32 SelectedItem = INDEX_NONE;
    float InventoryYaw = 18;
    void StartHeir();
    void CancelCreator();
    void ResumeHall();
    FString ResidentName(int32 Id) const;
    friend class SGuildMarkers;
    UPROPERTY() TObjectPtr<AHeir> Hero;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Dummy;
    TSharedPtr<SWidget> Overlay;
    struct FHallGoblin
    {
        FGoblinModel Model;
        USphereComponent* Body = nullptr;
        Goblin::FFighter Fighter;
        Spells::FStatus Ailments;
        FString Name;
        FVector Home;
        float Phase = 0;

        FHallGoblin(Goblin::EKind Kind, const TCHAR* Label, FVector Position);
        void Reset(bool Reroll);
        FVector Position() const { return Model.Pivot->GetComponentLocation(); }
        FString Status() const;
    };
    TArray<FHallGoblin> Goblins;
    struct FLootBag
    {
        FVector Position = FVector::ZeroVector;
        TArray<FHeirItem> Items;
        int32 Gold = 0;
        float Age = 0;
        UProceduralMeshComponent* Mesh = nullptr;
        UPointLightComponent* Glow = nullptr;
    };
    TArray<FLootBag> Bags;
    UPROPERTY() TObjectPtr<USceneComponent> Stage;
    int32 OpenBag = INDEX_NONE;
    bool bInventory = false;
    bool bWorldMap = false;
    void ToggleWorldMap();
    void ShowWorldMap(int32 Selected);
    float PotionTime = 0;
    bool Busy() const
    {
        return bPlanning || Speaker != INDEX_NONE || bInventory || bSpellbook || bWorldMap || OpenBag != INDEX_NONE || Shop != INDEX_NONE || bBoard;
    }
    void DropLoot(Loot::ESource Source, int32 Level, FVector Where);
    int32 PlaceBag(FVector Where);
    void RemoveBag(int32 Id);
    void LightBag(FLootBag& Bag);
    int32 NearbyBag() const;
    void OpenLoot(int32 Id);
    void TakeLoot(int32 Item);
    void DropItem(int32 Index);
    void UndoDrop();
    int32 LastBag = INDEX_NONE;
    int32 LastStack = INDEX_NONE;
    int32 LastCount = 0;
    void EquipItem(int32 Index);
    void Unequip(int32 Part);
    void Drink(int32 Potion);
    void QuickDrink();
    void ToggleInventory();
    void ClosePanels();
    void Back();
    void Changed();
    bool Save();
    void TickBags(float Delta);
    void ShowPanel(TSharedRef<SWidget> Panel);
    TSharedRef<SWidget> Inventory();
    TSharedRef<SWidget> LootWindow();
    bool bSpellbook = false;
    int32 SelectedSpell = 0;
    int32 Casting = INDEX_NONE;
    int32 CastRank = 0;
    Spells::FResources Resources;
    Spells::FStatus Boons;
    Spells::FStatus DummyEffects;
    Training::FSkill CastSkill{};
    FVector SpellPoint = FVector::ZeroVector;
    /** The spell effect on screen. It outlives its cast so the impact can play out. */
    struct FShownSpell
    {
        int32 Job = 0;
        int32 Id = INDEX_NONE;
        int32 Rank = 0;
        /** Seconds since the cast began. */
        float Clock = 0;
        bool bAnchored = false;
        FVector Origin = FVector::ZeroVector, Tip = FVector::ZeroVector, Direction = FVector::ForwardVector, Hit = FVector::ZeroVector;
    } Shown;
    /** Frames the spell materials have been warmed up in view. */
    int32 WarmFrames = 0;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> SpellMesh;
    void ToggleSpellbook();
    void PrepareSpell(int32 Key);
    void CastSlot(int32 Key);
    void ResolveSpell();
    void TickSpells(float Delta);
    void ResetSpells();
    void RenderSpell();
    void DamageWolf(AWildWolf* Wolf, int32 Damage);
    void DamageGoblin(int32 Id, int32 Damage);
    void DamageDummy(int32 Damage);
    void SmokeSpells(float Delta);
    TSharedRef<SWidget> Spellbook();
    TSharedRef<SWidget> Hotbar();
    int32 AttackId = INDEX_NONE;
    float NoticeTime = 0;
    FString Notice;
    void BuildGoblins(USceneComponent* Root);
    void ResetGoblins();
    void Revive();
    /** Plays the heir's fall, then revives them in the hall. */
    void Collapse();
    /** Seconds left in the heir's fall before they wake in the hall. */
    float Dying = 0;
    void TickGoblins(float Delta);
    void HitGoblin(int32 Id, const Training::FSkill& Skill);
    int32 ClosestTarget() const;
    bool ClearStrike(const FVector& Position) const;
    void SmokeCombat(float Delta);
    Training::FTarget Target;
    FString Error;
    FString Slot = TEXT("GuildHeir");
    float SmokeTime = 0;
    int32 SmokeStep = 0;
    TWeakObjectPtr<class ACyradilPackFx> SmokePack;
    void Smoke(float Delta);
    void SmokeWolves(float Delta);
    void SmokeLoot(float Delta);
    void SmokeGuildkeeper(float Delta);
    void SmokeCostumes(float Delta);
    enum ETab { EquipmentTab, StatsTab };
    ETab Tab = StatsTab;
    int32 Health = Training::BaseHealth;
    bool bHasSave = false;
    void Forward(float Value);
    void Right(float Value);
    void Zoom(float Value);
    UPROPERTY() TArray<TObjectPtr<AHeir>> Family;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Buildings;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Canopies;
    UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Crowns;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Water;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Droplets;
    TMap<int32, FVector2D> Banks;
    float WaterLevel = 0;
    bool bWet[2] = {};
    struct FSplash
    {
        FVector Origin = FVector::ZeroVector;
        float Start = -100;
    };
    FSplash Splashes[4];
    int32 SplashCount = 0;
    void BuildRiver(USceneComponent* Root);
    void TickRiver();
    static const FVector Square;
    static FVector Inside(int32 Id);
    TArray<FBox> Plots;
    UPROPERTY() TObjectPtr<USceneComponent> VillageRoot;
    UPROPERTY() TArray<TObjectPtr<AHeir>> Walkers;
    TArray<int32> WalkerIds;
    TArray<FVector> Trail;
    TMap<int32,Training::FAttack> Swings;
    int32 NearbyRecruit() const;
    int32 RecruitSpeaker = INDEX_NONE;
    FString Reply() const;
    void Follow(int32 Id,AHeir* Person,float Delta);
    TMap<int32,USceneComponent*> Facades;
    USceneComponent* Suite = nullptr;
    USceneComponent* HallDetails = nullptr;
    USceneComponent* HallInterior = nullptr;
    bool bRestored = false;
    static constexpr int32 FirstFloor = 6+Briar::Sites;
    int32 Upstairs() const { return FMath::Max(0,RoomIndex-FirstFloor+1); }
    void SetHallInterior(bool Restored);
    void FurnishFloor(int32 Floor);
    bool AtStairs() const;
    bool AtBed() const;
    FString FloorName(int32 Floor) const;
    int32 SuiteSite = -1;
    float VillageClock = 0;
    bool bPlanning = false;
    int32 LedgerTab = 0, Selection = 0, BlueprintKind = 1, Design = 0, Worker = 0, Moving = -1;
    bool bRemoving = false;
    FString Report;
    FString SiteName(int32 Id) const;
    FString WorkerName(int32 Id) const;
    FVector Front(int32 Id) const;
    void ReadSites();
    void UpdateSite(int32 Id);
    void UpdateHall();
    void Furnish(int32 Id);
    void TickSettlement(float Delta);
    void WalkVillage(float Delta);
    void OpenLedger();
    void Ledger();
    void Record(bool Success);
    bool AtTable() const;
    bool InAnnex() const;
    int32 AnnexSite() const;
    void VisitAnnex(int32 Id);
    void UseService();
    void SmokeBriarwell(float Delta);

    int32 CurrentPlot() const;
    int32 RoomIndex = 0;
    int32 Speaker = INDEX_NONE;
    int32 Line = 0;
    UPROPERTY() TArray<TObjectPtr<AWildWolf>> Pack;
    UPROPERTY() TObjectPtr<AWildWolf> WolfTarget;
    FString CombatNote;
    float NoteTime = 0;
    void BuildPack();
    void ClearCombat();
    AWildWolf* NearestWolf() const;
    void ResolveWolfAttack(const Training::FSkill& Skill);
    void TickPack(float Delta);
    void BuildVillage();
    void TickVillage(float Delta);
    int32 NearbyDoor() const;
    bool NearMissionBoard() const;
    int32 Poster = INDEX_NONE;
    void Missions(int32 Selected=INDEX_NONE);
    int32 NearbyVillager() const;
    void Use();
    void LeaveConversation();
    void Travel(int32 Destination);
    FString PlaceName() const;
    FString Prompt() const;
    FString Dialogue() const;
    FString SpeakerName() const;
    void ToggleWeapon();
    void Attack();
    void EnterHall();
    void Edit();
    void SetOverlay(TSharedRef<SWidget> Widget);
    TSharedRef<SWidget> Creator();
    TSharedRef<SWidget> GearMenu(int32 Part);
    TSharedRef<SWidget> Hud();

    // Vellmoor, the walled harbour city opened with -Vellmoor. Its heir is temporary and never saved.
    friend struct FVellmoor;
    TSharedPtr<FVellmoor> Town;
    int32 Shop = INDEX_NONE;
    bool bBoard = false;
    void BeginVellmoor();
    void TickVellmoor(float Delta);
    bool UseVellmoor();
    void TravelVellmoor(int32 Door);
    void ReviveVellmoor();
    int32 TownDoor() const;
    int32 TownFolk() const;
    bool NearTownBoard() const;
    bool NameVisible(int32 Id) const;
    FString TownPrompt() const;
    FString TownName(int32 Id) const;
    FString TownLine() const;
    void OpenShop(int32 Id);
    void Buy(int32 Offer);
    void Sell(int32 Index);
    TSharedRef<SWidget> ShopWindow();
    TSharedRef<SWidget> BoardWindow();
#if !UE_BUILD_SHIPPING
    void SmokeVellmoor(float Delta);
#endif
};
