#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SaveGame.h"
#include "Training.h"
#include "Spells.h"
#include "Loot.h"
#include "Briarwell.h"
#include "Quests.h"
#include "Recruits.h"
#include "Contracts.h"
#include "Crafting.h"
#include "Company.h"
#include "Realms.h"
#include "Cyradil.generated.h"

class AMonster;
namespace Guild { struct FLayout; }
class UInstancedStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;
class UProceduralMeshComponent;
struct FVellmoor;
struct FWideWorld;
namespace Guild { struct FLayout; }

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
    /** One more than the Loot::EInlay set in a piece of gear, or 0. */
    UPROPERTY() int32 Inlay = 0;
    UPROPERTY(Transient) bool bCatalogPreview = false;

    Loot::FItem Rule() const;
    static FHeirItem From(const Loot::FItem& Item);
    /** Display name without the stack count, such as "Rare Longsword". */
    FString Name() const;
    /** Affixes for gear ("+3 Strength  +1 Luck"), what anything else is good for. */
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
    Quest::FBoard Board;
    Recruit::FState Band;
    /** One bit for every chest already emptied. */
    uint32 Opened = 0;
    bool operator==(const FBriarwellSave&) const = default;
    bool Serialize(FArchive& Ar)
    {
        auto& G=State;
        int32 Version=1;
        Ar << Version;
        for (auto& Site : G.Site) Ar << Site.Kind << Site.Level << Site.Style << Site.Work;
        for (auto& Member : G.People) Ar << Member.Home << Member.Job;
        for (auto& Value : G.Stock) Ar << Value;
        Ar << G.Size << G.Reputation << G.Time << G.Funded;
        for (auto& Q : Board.Slot)
            Ar << Q.Kind << Q.Target << Q.Need << Q.Have << Q.Level << Q.Giver << Q.State << Q.Gold << Q.Fame << Q.Xp;
        for (auto& Wait : Board.Wait) Ar << Wait;
        Ar << Board.Seed << Board.Done;
        for (int32 I=0; I<Recruit::Count; ++I) Ar << Band.Met[I] << Band.Joined[I] << Band.Have[I];
        Ar << Opened;
        return true;
    }
};

template<> struct TStructOpsTypeTraits<FBriarwellSave> : public TStructOpsTypeTraitsBase2<FBriarwellSave>
{
    enum { WithSerializer=true, WithIdenticalViaEquality=true };
};

USTRUCT()
struct FWideSave
{
    GENERATED_BODY()

    Contract::FState State;
    bool operator==(const FWideSave&) const = default;
    bool Serialize(FArchive& Ar)
    {
        auto& S=State;
        int32 Version=1;
        Ar << Version;
        for (auto& J : S.Held) Ar << J.Kind << J.From << J.To << J.Item << J.Need << J.Have << J.Level << J.Gold << J.Xp << J.Fame;
        Ar << S.Done << S.Clock << S.SignedDay << S.X << S.Y << S.Out << S.Horse;
        int32 Seen=int32(S.Seen.size()), Signed=int32(S.Signed.size()), Emptied=int32(S.Emptied.size());
        Ar << Seen << Signed << Emptied;
        if (Ar.IsLoading())
        {
            S.Seen.assign(FMath::Clamp(Seen,0,1000),0);
            S.Signed.assign(FMath::Clamp(Signed,0,1000),0);
            S.Emptied.clear();
            for (auto& V : S.Seen) Ar << V;
            for (auto& V : S.Signed) Ar << V;
            for (int32 I=0; I<Emptied && !Ar.IsError(); ++I)
            {
                int32 Key=0;
                double When=0;
                Ar << Key << When;
                S.Emptied[Key]=When;
            }
            return true;
        }
        for (auto& V : S.Seen) Ar << V;
        for (auto& V : S.Signed) Ar << V;
        for (const auto& Pair : S.Emptied)
        {
            int32 Key=Pair.first;
            double When=Pair.second;
            Ar << Key << When;
        }
        return true;
    }
};

template<> struct TStructOpsTypeTraits<FWideSave> : public TStructOpsTypeTraitsBase2<FWideSave>
{
    enum { WithSerializer=true, WithIdenticalViaEquality=true };
};

USTRUCT()
struct FRealmsSave
{
    GENERATED_BODY()

    Realms::FState State;
    bool operator==(const FRealmsSave&) const = default;
    bool Serialize(FArchive& Ar)
    {
        int32 Version=1;
        Ar << Version;
        State.Pack(Ar);
        return true;
    }
};

template<> struct TStructOpsTypeTraits<FRealmsSave> : public TStructOpsTypeTraitsBase2<FRealmsSave>
{
    enum { WithSerializer=true, WithIdenticalViaEquality=true };
};

UCLASS()
class UHeirSave : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY() FBriarwellSave Village;
    UPROPERTY() FWideSave Wide;
    UPROPERTY() FMembersSave Company;
    UPROPERTY() FRealmsSave Realms;
    /** Look of a villager or recruit, used instead of the heir's outfits. */
    UPROPERTY(Transient) FString Folk;
    UPROPERTY(Transient) bool bUnarmed = false;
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
        return Worked({Job,Hood,Cloak,Coat,Gloves,Boots,Held,Effective()});
    }

    // What the trades add: skills, stores and orders, and the meals, brews, gems and runes at work on the heir.
    UPROPERTY() FTradeSave Craft;
    int32 Skill(int32 Trade) const { return Craft.State.Hero[Trade].Level; }
    /** Points from set gems, a meal and a brew. */
    int32 Boost(int32 Stat) const;
    /** Adds runes, brews and loaded arrows to a loadout. */
    Training::FLoadout Worked(Training::FLoadout Base) const;
    /** The best grade of a Loot::ETool carried, or -1. */
    int32 ToolGrade(int32 Tool) const;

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
    /** Swings into the saddle of a horse of this coat, or down again without one. */
    void Mount(const FString& Coat);
    bool IsRiding() const { return Steed != nullptr; }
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
    /** Puts the weapon away and a tool from Content/Voxels in the weapon hand, or nothing. */
    void Hold(const FString& Mesh, bool bCast = false);
    float Distance = 1060;
    float PreviewYaw = 18;

private:
    void PoseOutfit();
    UPROPERTY() TObjectPtr<class UPoseableMeshComponent> OutfitMesh;
    UPROPERTY() TObjectPtr<USceneComponent> Model;
    UPROPERTY() TObjectPtr<USceneComponent> Steed;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> SteedParts;
    TSharedPtr<const struct FVoxelMotion> SteedMotion;
    int32 Saddle = INDEX_NONE;
    float Canter = 0, Hoof = 0, HoofIdle = 0;
    void PoseSteed(float Delta, struct FHeirPose& Pose);
    UPROPERTY() TObjectPtr<USceneComponent> Hips;
    UPROPERTY() TObjectPtr<USceneComponent> Torso;
    UPROPERTY() TObjectPtr<USceneComponent> Head;
    UPROPERTY() TObjectPtr<USceneComponent> Tool;
    FQuat ToolTurn = FQuat::Identity;
    bool bCastRod = false;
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
    /** On the way somewhere, behind a black screen. */
    bool bAway = false;
    void ToggleHorse();
    void TickHorse();
    void ToggleWorldMap();
    void ShowValeMap(int32 Selected);
    float PotionTime = 0;
    bool Busy() const
    {
        return bAway || Station != INDEX_NONE || bTrades || bGuild || bCourt || bPlanning || Speaker != INDEX_NONE || bInventory || bSpellbook || bWorldMap || OpenBag != INDEX_NONE || Shop != INDEX_NONE || bBoard;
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
    /** From is whoever struck, or the heir. It decides whom the beast turns on. */
    void DamageFoe(AMonster* Beast, int32 Damage, const AActor* From = nullptr, int32 Pull = 1);
    void CallHelpers(AMonster* Caller);
    void SmokeBeasts(float Delta);
    void DamageDummy(int32 Damage);
    void SmokeSpells(float Delta);
    TSharedRef<SWidget> Spellbook();
    TSharedRef<SWidget> Hotbar();
    float NoticeTime = 0;
    FString Notice;
    void Revive();
    /** Plays the heir's fall, then revives them in the hall. */
    void Collapse();
    /** Seconds left in the heir's fall before they wake in the hall. */
    float Dying = 0;
    void SmokeCombat(float Delta);
    Training::FTarget Target;
    FString Error;
    /** Heirs from before the vale was rebuilt stay untouched under "GuildHeir". */
    FString Slot = TEXT("ValeHeir");
    float SmokeTime = 0;
    int32 SmokeStep = 0;
    TWeakObjectPtr<class ACyradilPackFx> SmokePack;
    void Smoke(float Delta);
    void SmokeVale(float Delta);
    void SmokeLight(float Delta);
    void SmokeOven(float Delta);
    void SmokeWide(float Delta);
    void SmokeRooms(float Delta);
    void SmokeDelve(float Delta);
    void SmokeTravel(float Delta);
    /** Empties every den and puts one beast at a spot instead. */
    AMonster* Summon(int32 Species, int32 Level, FVector Where);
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
    /** Trees shrunk out of the camera's way, with the pose to give back. */
    TArray<TMap<int32,FTransform>> Felled;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Water;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Droplets;
    struct FBank
    {
        double West = 0, WestHalf = 0, East = 0, EastHalf = 0;
        /** Metres from the middle of the nearer channel, or beyond 100 on dry land. */
        double Across(double Y) const
        {
            const bool Near = FMath::Abs(Y-West)-WestHalf <= FMath::Abs(Y-East)-EastHalf;
            const double Gap = Y-(Near ? West : East);
            return FMath::Abs(Gap) <= (Near ? WestHalf : EastHalf)+1 ? Gap*.01 : 1000;
        }
    };
    TMap<int32,FBank> Banks;
    struct FPool { FVector At; double Radius = 0; };
    TArray<FPool> Pools;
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
    /** Where the village's interiors stand, far from the open country. */
    static const FVector Rooms;
    UPROPERTY() TObjectPtr<USceneComponent> RoomsRoot;
    FVector Inside(int32 Id) const;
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
    /** Class of a guild member or named recruit. */
    int32 Calling(int32 Id) const;
    bool CanJoin(int32 Who) const;
    void Enlist(int32 Who);
    /** Takes Count of a material out of the pack, from as many stacks as needed. */
    bool SpendMaterial(int32 Type, int32 Count);
    TMap<int32,USceneComponent*> Facades;
    USceneComponent* Suite = nullptr;
    USceneComponent* HallDetails = nullptr;
    USceneComponent* HallInterior = nullptr;
    bool bRestored = false;
    static constexpr int32 FirstFloor = 6+Briar::Sites;
    int32 Upstairs() const { return InOven() || RoomIndex>=WideRoom ? 0 : FMath::Max(0,RoomIndex-FirstFloor+1); }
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
    /** Direct skips the bench of a workshop and takes what its workers put by. */
    void UseService(bool Direct = false);
    void SmokeBriarwell(float Delta);

    int32 CurrentPlot() const;
    int32 RoomIndex = 0;
    int32 Speaker = INDEX_NONE;
    int32 Line = 0;
    UPROPERTY() TArray<TObjectPtr<AMonster>> Pack;
    UPROPERTY() TObjectPtr<AMonster> Foe;
    FString CombatNote;
    float NoteTime = 0;
    void ClearCombat();
    AMonster* NearestFoe() const;
    void ResolveAttack(const Training::FSkill& Skill);
    void TickPack(float Delta);
    void GainXp(int32 Amount);

    // The vale: what the region's files say stands, lives and grows where.
    struct FSpot
    {
        FString Kind, Name;
        FVector At;
        float Yaw = 0;
        double Tag = 0;
    };
    TArray<FSpot> Spots;
    static TArray<FSpot> ReadSpots(const TCHAR* File);
    const FSpot* FindSpot(const TCHAR* Kind, const FString& Name) const;
    TArray<FVector> Doorsteps;
    TArray<FVector> Landmarks;
    FVector OvenDoor = FVector::ZeroVector;
    static const TCHAR* LostName(int32 Spot);
    struct FPlace
    {
        FString Name, Levels;
        FVector At;
        double Radius = 0;
    };
    TArray<FPlace> Places;
    int32 LastPlace = INDEX_NONE;
    void ReadRegion();
    void BuildRegion(AActor* Settlement);
    void TickRegion(float Delta);
    int32 PlaceAt(FVector Here) const;

    struct FDen
    {
        int32 Species = 0;
        int32 Level = 1;
        FVector At;
        bool bInside = false;
        /** Vanishes for good once beaten. */
        bool bOnce = false;
        float Empty = 0;
        /** Place of the wide world it belongs to. Leaders count for bounties. */
        int32 Place = INDEX_NONE;
        bool bLeader = false;
        /** Down in a mine or dungeon of the wide world. */
        bool bDelve = false;
        /** A soldier of whoever rules the place. They come back only with a new garrison. */
        bool bTroop = false;
        TWeakObjectPtr<AMonster> Beast;
    };
    TArray<FDen> Dens;
    void AddDen(const FSpot& Spot, FVector Origin, bool Inside, bool Once = false);
    void TickDens(float Delta);
    bool InTheWild() const { return RoomIndex == INDEX_NONE || InOven() || RoomIndex == DelveRoom; }

    struct FTrove
    {
        FString Kind;
        FVector At;
        int32 Level = 0;
        bool bInside = false;
        float Empty = 0;
        USceneComponent* Full = nullptr;
        USceneComponent* Spent = nullptr;
    };
    TArray<FTrove> Nodes, Chests;
    void AddTrove(TArray<FTrove>& List, const FSpot& Spot, USceneComponent* Root, FVector Origin, bool Inside);
    void ShowChests();
    void GatherNode(int32 Id);
    void OpenChest(int32 Id);

    /** Whatever E would do here besides doors, people and bags. */
    struct FReach
    {
        enum EKind { None, Node, Chest, Furnace, Stones, Shrine, Lost, Grave, Memorial, Fallen } Kind = None;
        int32 Id = INDEX_NONE;
    };
    FReach Within() const;
    bool UseReach();
    FString ReachPrompt(const FReach& Reach) const;

    struct FGlow
    {
        UPointLightComponent* Light = nullptr;
        bool bStreet = false;
        bool bInside = false;
    };
    TArray<FGlow> Glows;
    void AddGlow(USceneComponent* Root, FVector At, bool Street, bool Inside);
    float GlowTime = 0;
    USceneComponent* MillWheel = nullptr;
    USceneComponent* Cage = nullptr;
    TArray<USceneComponent*> Swallows;

    // The roads as a graph, so everyone walks round the river until its bridges stand.
    struct FLink { int32 To; double Length; int32 Gate; };
    TArray<FVector> Crossings;
    TArray<TArray<FLink>> Links;
    struct FRoute { uint32 Key = 0; TArray<FVector> Path; double Length = 0; };
    TMap<int32,FRoute> Routes;
    void ReadWays();
    const FRoute& Route(int32 Id, int32 Home, int32 Place);
    bool FindWay(FVector From, FVector To, TArray<FVector>& Path) const;
    /** Drops At onto whatever lies beneath it, looking from Up above. */
    void Ground(FVector& At, double Up = 320) const;
    void March(AHeir* Person, FVector Goal, FVector Facing, float Speed, float Delta);

    // Missions.
    float BoardClock = 0;
    int32 BoardSeconds = 0;
    FString QuestTitle(const Quest::FQuest& Q) const;
    FString QuestGoal(const Quest::FQuest& Q) const;
    FString QuestHint(const Quest::FQuest& Q) const;
    FString GiverName(int32 Giver) const;
    int32 QuestCount(const Quest::FQuest& Q) const;
    bool QuestReady(const Quest::FQuest& Q) const;
    bool QuestPoint(const Quest::FQuest& Q, FVector& At) const;
    void TickBoard(float Delta);
    void ClaimQuest(int32 Id);
    /** Lost villagers walking behind the heir. */
    TSet<int32> Escorted;
    static constexpr int32 LostFolk = 2000;
    void WalkHome(int32 Lost, AHeir* Person, float Delta);

    // The Buried Oven.
    static constexpr int32 OvenRoom = 6+Briar::Sites+16;
    static const FVector OvenOrigin;
    bool InOven() const { return RoomIndex == OvenRoom; }
    UPROPERTY() TObjectPtr<USceneComponent> OvenRoot;
    TArray<FSpot> Furnaces;
    TArray<USceneComponent*> Fires;
    USceneComponent* OvenGate = nullptr;
    int32 Burning = 0;
    void BuildOven();
    void ResetOven();
    void LightFurnace(int32 Id);
    void OpenOvenGate(bool Open);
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

    // The wide world beyond the vale: its land, places, people and ways across it.
    friend struct FWideWorld;
    TSharedPtr<FWideWorld> Wide;
    static constexpr int32 WideRoom = 900, DelveRoom = 901;
    /** Speaker while somebody of the wide world is talking. */
    static constexpr int32 WideSpeaker = 9000;
    /** Shop while a counter of the wide world is open. */
    static constexpr int32 WideShop = 100;
    // The trades. World nodes call GatherResource, workshops and city shops OpenBench.
public:
    /** Starts gathering a resource by its contract name on land of a level. Done runs once it has been taken. */
    bool GatherResource(const FString& Name, int32 Level, FVector At, bool Glint = false, TFunction<void()> Done = {});
    bool GatherResource(const FString& Name, int32 Level) { return GatherResource(Name,Level,Hero->GetActorLocation()+Hero->GetActorForwardVector()*90); }
    /** What E would do at such a node: the resource, the level it takes and whether it glints. */
    FString GatherPrompt(const FString& Name, bool Glint = false) const;
    /** Whether a fresh node should glint, and the sparkle to put over it. */
    static bool RollGlint();
    static USceneComponent* AddGlint(USceneComponent* Root, FVector At);
    /** Opens the bench of a trade, numbered from Trades::FirstCraft. A home bench also draws on the village stores. */
    void OpenBench(int32 Bench, bool Home = false);
    void ToggleTrades();

private:
    friend class SWorkRing;
    friend class SStrikeBar;
    struct FGathering
    {
        enum EPhase { Work, Wait, Bite, Reel } Phase = Work;
        int32 Resource = INDEX_NONE;
        int32 Level = 1;
        FVector At = FVector::ZeroVector;
        bool bGlint = false;
        /** Seconds into the phase, and how long it lasts. */
        float Clock = 0, Length = 0;
        /** Where on the ring a well-timed swing falls, and how that went: 1 clean, -1 missed. */
        float Notch = 0;
        int32 Swing = 0;
        int32 Escapes = 0;
        Trades::FTiming Line;
        TFunction<void()> Done;
    } Gathering;
    static constexpr float NotchHalf = .065f;
    /** Whether the village stores are within reach. */
    bool AtHome() const;
    /** The bench of the room the heir stands in, or INDEX_NONE. */
    int32 RoomBench() const;
    bool AtWork() const { return Gathering.Resource != INDEX_NONE; }
    void StopGathering();
    void FinishGathering(bool Clean);
    void TickGathering(float Delta);
    void TickTrades(float Delta);
    /** Spends a press of E, Space or the mouse on the work in hand. */
    bool StrikeWork();
    void Learn(int32 Trade, int32 Xp);
    /** Dresses a beast: more hide, sometimes sinew, and Hunting. */
    void Skin(Loot::ESource Source, int32 Level, FLootBag& Bag);
    struct FGlint { bool bRolled = false, bRich = false; USceneComponent* Spark = nullptr; };
    TArray<FGlint> Glints;

    int32 Station = INDEX_NONE;
    bool bHomeBench = false, bTrades = false, bTiming = false;
    int32 BenchFilter = 0, BenchPage = 0, Recipe = INDEX_NONE, Pattern = 0, BatchSize = 5;
    Trades::FTiming Timing;
    /** Seconds the finished bar stays up, and since the last strike. */
    float Settle = 0, SinceStrike = 1;
    FString BenchNote;
    FHeirItem LastMade;
    int32 TradesTab = 0, TradesPage = 0, Apprentice = 0;
    int32 Holding(int32 Id) const;
    bool Affordable(const Trades::FRecipe& R, int32 Times = 1) const;
    bool TakeMaterials(const Trades::FRecipe& R);
    void BeginCraft();
    void CraftMany(int32 Times);
    FHeirItem FinishCraft(double Score);
    void ShowBench();
    void TimingPanel();
    void TradesWindow();
    TSharedRef<SWidget> WorkRing();
    /** Uses a meal, brew, tool, inlay or ware from the pack. */
    void UseGood(int32 Index);
    void SetInlay(int32 Index, int32 Part);
    void DrinkBrew(int32 Potion);
    /** Takes Count of anything stackable out of the pack: gifts for envoys, antidotes for the wounded. */
    bool SpendItem(int32 Kind, int32 Type, int32 Count);
    /** Members off with the heir do no work. Anything else that takes them away belongs here too. */
    /** Whether somebody is with the hero, out on a mission, raiding or wounded, and so not at their trade. */
    bool AwayFromWork(int32 Id) const;
    /** The village's own work on the orders, once per thirty-second cycle. */
    void WorkOrders();
#if !UE_BUILD_SHIPPING
    void SmokeTrades(float Delta);
#endif
    // Guild members. Guildfolk.cpp keeps their lives, GuildPanel.cpp the G window, Raid.cpp the fights.
public:
    void OpenGuildPanel();
    /** Musters the plan's members around the hero and marches on Where, a point in the world. */
    void StartRaid(const FRaidPlan& Plan, FVector Where);
    /** Who waits at a raid's target: the beasts that live there, or the soldiers of whoever holds it. */
    std::vector<Members::FFoe> HostFor(const FRaidPlan& Plan, int32 Fighters) const;
    /** Kinds of siege supplies in the pack, 0 to 3. */
    int32 SiegeKinds() const;
    void EndRaid(bool Won);
    /** Kills members who are at home, for good, and returns how many died. */
    int32 LoseMembers(int32 Count, const FString& Cause);
    int32 GuildStrength() const;
    /** Stands a member on the ground near At, anywhere in the world, until RetireMember. */
    void SpawnMember(int32 Id, FVector At);
    void RetireMember(int32 Id);
    /** From the muster until the spoils are shared out. */
    bool Raiding() const { return Raid.Stage != Members::NoRaid; }

private:
    friend class SSquadBar;
    bool bGuild = false;
    std::vector<Members::FPlace> Atlas;
    Members::FState& Crew() const { return Look->Company.State; }
    void TickMembers(float Delta);
    void SyncMembers();
    void AdvanceMembers(float Seconds, bool Offline = false);
    void Unpack(const Members::FHaul& Haul);
    /** Drops everyone from the party who can no longer walk with the hero. */
    void ThinParty();
    void ResetMembers();
    float FolkClock = 0;
    TMap<int32,FVector> Stationed;
    /** Destroys a member's body, so the next one is dressed afresh. */
    void DropBody(int32 Id);
    void DismissMember(int32 Id);
    void GiveItem(int32 Id, int32 Item);

    USceneComponent* Yard = nullptr;
    TArray<USceneComponent*> Headstones;
    /** Graves shown, or INDEX_NONE before the yard is laid out. */
    int32 ShownGraves = INDEX_NONE;
    static FVector GravePlot(int32 Id);
    void TendGraves();
    void NearGraves(TFunctionRef<void(int32 Kind,int32 Id,FVector At,double Bonus)> Try) const;
    FString MemberPrompt(const FReach& Reach) const;
    void UseMemberReach(const FReach& Reach);

    int32 GuildTab = 0, Sorting = 0, RosterPage = 0, HandPage = 0, ChosenMember = 0, Told = 0, Contract = INDEX_NONE, ReportPage = 0, GravePage = 0, Quarry = 0, GiftPage = 0;
    bool bRising = false, bConfirm = false, bFood = false, bPotions = false, bGiving = false;
    std::vector<int> Picked;
    TArray<int32> Roster() const;
    void ChooseQuarry(int32 Id);
    /** Vale fields first, then every world place FieldOf knows. */
    bool QuarryAt(int32 Id, FRaidPlan& Plan, FVector& Where) const;
    FRaidPlan Draft;
    FString GuildNote;
    void ShowGuildPanel();
    void MembersTab(Guild::FLayout& UI);
    void MissionsTab(Guild::FLayout& UI);
    void RaidTab(Guild::FLayout& UI);
    void ReportsTab(Guild::FLayout& UI);
    void MemorialTab(Guild::FLayout& UI);

    Members::FRaid Raid;
    FVector Battlefield = FVector::ZeroVector;
    struct FSquad { int32 Order = Squad::Follow; FVector At = FVector::ZeroVector; float Age = 100; };
    FSquad Ranks[Members::Squads];
    /** Squad under orders, or INDEX_NONE for all of them. */
    int32 Commanded = INDEX_NONE;
    /** The way the band is marching. */
    FVector Heading = FVector::ForwardVector;
    float Aftermath = 0;
    TArray<TPair<int32,int32>> Arrivals;
    UPROPERTY() TArray<TObjectPtr<AMonster>> Host;
    TArray<USceneComponent*> Rings;
    UPROPERTY() TArray<TObjectPtr<AHeir>> Bodies;
    float BodyTime = 0;
    TMap<int32,Members::FFighter> Beside;
    TMap<int32,FFighterMind> Minds;
    int32 Striker = INDEX_NONE;
    FFighterMind& Mind(int32 Id) { return Minds.FindOrAdd(Id); }
    /** Health of somebody at the hero's side, or null for everyone else. */
    Members::FFighter* Fighter(int32 Id);
    const Members::FFighter* Fighter(int32 Id) const { return const_cast<ACyradilController*>(this)->Fighter(Id); }
    void BindMemberKeys();
    void Order(int32 What);
    void NextSquad();
    /** World position of a raid's field, or false while there is no way there. */
    bool FieldOf(int32 Place, FVector& Where) const;
    static TConstArrayView<FQuarry> Quarries();
    void TickRaid(float Delta);
    void ReceiveHost();
    void ShowOrders(float Delta);
    /** Where somebody belongs under their squad's orders. */
    FVector PostOf(const Members::FFighter& F) const;
    /** Their station, or the hero's side if a wall is in the way. */
    FVector MusterPoint(const Members::FFighter& F) const;
    AMonster* ChooseEnemy(int32 Id, const Members::FFighter& F, FVector Here) const;
    void Advance(int32 Id, AHeir* Person, FVector Goal, FVector Facing, float Speed, float Delta);
    bool Tend(int32 Id, FVector Here, FVector& Goal, float Delta);
    void HurtMember(int32 Id, int32 Damage);
    void BuryMember(int32 Id, const FString& Cause);
    void ShareKill(int32 Xp);
    TSharedRef<SWidget> SquadBar();
    void SmokeMembers(float Delta);

    // The realms: rival guilds, letters and raids. Rules in Realms.h.
public:
    /** Opens the realms window, on one realm's page if given. */
    void OpenDiplomacy(int32 Realm = INDEX_NONE);
    /** Opens the page of the guild hall in a city. */
    void OpenChapter(int32 Place);
    /** Realm that rules a place, 11 for the player's guild, or INDEX_NONE for nobody. */
    int32 RealmOwner(int32 Place) const;
    /** What a realm thinks of the player's guild, -100 to 100. */
    int32 Standing(int32 Realm) const;
    bool AtWarWith(int32 Realm) const;
    /** What shops in a place ask, in percent of the usual price. */
    int32 Markup(int32 Place) const;
    void TickRealms(float Delta);
    /** The hero took a place in person, and leaves Garrison of the guild's soldiers there. */
    void TakePlace(int32 Place, int32 Garrison = 0);
    /** The guild finished work for a city. */
    void CreditCity(int32 Place, int32 Fame);
    /** Raiders are in the village. */
    bool Besieged() const;
    /** A building on fire, or INDEX_NONE. */
    int32 BurningSite() const;
    /** Members die for good, those who fell in the last raid before anyone else. Returns how many. */
    int32 LoseFallen(int32 Count, const FString& Cause);
    /** Members who fell in the last raid, worst hurt first. */
    TArray<int32> FallenMembers;
private:
    friend class SRealmHerald;
    friend struct FRaidFight;
    struct FCourt
    {
        enum EPage { Overview, Realm, Letters, Holdings, Halls, Hall };
        int32 Page = 0, Id = 0, Act = 0, Place = 0, Gift = 0, Letter = 0, City = 0, Land = 0, Share = 50, First = 0;
        bool bAttack = false;
        FString Note;
    } Court;
    bool bCourt = false;
    float RealmClock = 0;
    TSharedPtr<struct FRaidFight> Siege;
    /** Seconds the raiders wait at the edge of the village for the hero to come home. */
    float Muster = 0;
    TWeakObjectPtr<AHeir> Visitor;
    int32 VisitorLetter = 0;
    void ToggleDiplomacy();
    void Diplomacy();
    void CourtRealms(Guild::FLayout& UI);
    void CourtRealm(Guild::FLayout& UI);
    void CourtLetters(Guild::FLayout& UI);
    void CourtHoldings(Guild::FLayout& UI);
    void CourtHalls(Guild::FLayout& UI);
    void CourtHall(Guild::FLayout& UI);
    /** What the rules need to know about the guild. Runs Do and takes its gold back. */
    Realms::FGuild GuildNow() const;
    bool WithGuild(TFunctionRef<bool(Realms::FGuild&)> Do);
    void TickSiege(float Delta);
    void StartSiege(int32 Id, float Delta);
    void EndSiege(const Realms::FRaidOutcome& Outcome, TArray<int32> Burned);
    void PlaceEnvoyDesk(USceneComponent* Root);
    bool AtEnvoyDesk() const;
    void TickEnvoy(float Delta);
    bool UseRealms();
    FString RealmsPrompt() const;
    TSharedRef<SWidget> Herald(TSharedRef<SWidget> Under);
    void SmokeRealms(float Delta);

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
