#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Rites.h"
#include "Spells.h"
#include "Monster.generated.h"

class UProceduralMeshComponent;
struct FVoxelMotion;

/** A creature's blow that landed. */
struct FBlow
{
    AActor* Who = nullptr;
    int32 Damage = 0;
};

/** Any beast or armed human. Its species decides how it looks, moves and fights. */
UCLASS()
class AMonster : public ACharacter
{
    GENERATED_BODY()

public:
    AMonster();
    /** Loads the species' model, or returns false if its files are missing. */
    bool Init(int32 InSpecies, int32 Level);
    void Disengage();
    /** Stands at ease, for soldiers nobody is fighting. */
    void Idle(float Delta) { Animate(Delta); }
    /** Fights whoever of Targets it likes best, or idles. Targets are everybody it may hurt and still stands. Returns who was hit this frame. */
    TArray<FBlow> Update(float Delta, TConstArrayView<AActor*> Targets);
    /** From draws its anger, so it may turn on them. */
    /** Pull is how many times the damage counts towards whom it attacks. */
    int32 Strike(int32 Damage, const AActor* From = nullptr, int32 Pull = 1);
    int32 Anger(const AActor* Who) const { const auto* Found = Threat.Find(Who); return Found ? *Found : 0; }
    /** Gives it a new place to guard. It walks there, fighting whatever it meets, and never leaps back. */
    void March(const FVector& Where, double InLeash = 1700);
    /** Raiders take orders from the raid instead of guarding a den. Walks to Goal and swings when Target is within reach. */
    int32 Obey(float Delta, FVector Goal, const AActor* Target);
    bool bRaider = false;
    bool CanSee(const AActor* Player) const;
    FString Title() const;
    float Height() const;
    const Beast::FSpecies& Kind() const { return Beast::Species[Species]; }
    /** The big blow it is announcing, or null. */
    const Beast::FRite* Omen() const { return Ritual.Announced(); }
    /** Whether somebody standing at Here is about to be caught by it, and the nearest spot that is not. Alert 0 to 1: how soon they notice. */
    bool Menaces(const FVector& Here, float Alert, FVector& Safe) const;

    Spells::FStatus Ailments;
    int32 Species = 0;
    Beast::FCombat Combat{0,1};
    /** Set once the boss has called for help. */
    bool bRallied = false;
    /** Helpers it has called for. Whoever ticks the pack places them and resets the count. */
    int32 Helper = INDEX_NONE;
    int32 Helpers = 0;

private:
    FVector Home;
    double Leash = 1700;
    bool bMarching = false;
    TSharedPtr<const FVoxelMotion> Animation;
    UPROPERTY() TObjectPtr<USceneComponent> Model;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
    float Time = 0;
    float Top = 0;
    void Animate(float Delta);

    TMap<TObjectKey<AActor>,int32> Threat;
    TWeakObjectPtr<AActor> Prey;
    /** Seconds until it looks for a better target, and since it last saw this one. */
    float Weigh = 0;
    float Unseen = 0;
    AActor* Hunt(float Delta, TConstArrayView<AActor*> Targets);

    /** The way to Goal that leaves room for whoever stands nearer to it. Zero means wait. */
    FVector Path(const FVector& Goal) const;

    struct FThrown
    {
        Beast::FBolt Bolt;
        TWeakObjectPtr<USceneComponent> Body;
    };
    TArray<FThrown> Thrown;
    void Throw(const AActor* At);
    void Fly(float Delta, TConstArrayView<AActor*> Targets, TArray<FBlow>& Blows);

    // Rites: the mark on the ground, the blow and the run down the lane.
    Beast::FRitual Ritual;
    FVector RiteAt, RiteWay;
    float RiteLength = 0;
    const Beast::FRite* Doing = nullptr;
    float Follow = 0;
    float Running = 0;
    TArray<TWeakObjectPtr<AActor>> Trampled;
    struct FTile
    {
        FVector Corner[4];
        /** Share of the warning after which it lights up. The outline is always lit. */
        float Lit = 0;
    };
    TArray<FTile> Tiles;
    int32 Shown = 0;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Mark;
    /** Returns true while it is busy with one and should do nothing else. */
    bool Perform(float Delta, const AActor* Goal, TConstArrayView<AActor*> Targets, TArray<FBlow>& Blows);
    void Announce(const Beast::FRite& Rite, const FVector& Goal);
    void Tread(const Beast::FRite& Rite, TConstArrayView<AActor*> Targets, TArray<FBlow>& Blows);
    void LayMark(const Beast::FRite& Rite);
    void DrawMark(float Progress);
    void ClearMark();
};
