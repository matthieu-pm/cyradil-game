#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PackFx.generated.h"

class UProceduralMeshComponent;

/** The six effects of the CC0 "Earth, Water & Wind Spells" sampler by SquigglyFish. */
UENUM(BlueprintType)
enum class EPackFx : uint8
{
    Boulder,     // a tumbling rock trailing dust and gravel (loops, follows the actor)
    StoneSpikes, // stone columns burst out of cracked ground and crumble
    WaterImpact, // a burst of water in the air
    TidalNova,   // a ring wave of water rolling out over the ground
    Tornado,     // a short-lived whirlwind with leaves
    WindAura,    // swirling wind round a character (loops, follows the actor)
};

/**
 * A standalone effect from the sampler, drawn with the spell canvas. One-shots free themselves when
 * they end. Boulder and WindAura loop and move with the actor until Stop(). Sizes follow the sampler
 * at about 85 cm per metre, times Scale.
 */
UCLASS()
class ACyradilPackFx : public AActor
{
    GENERATED_BODY()

public:
    ACyradilPackFx();

    /** Spawns Effect at Location facing Direction. A transparent Color keeps the sampler's colours. */
    static ACyradilPackFx* Play(UWorld* World, EPackFx Effect, const FVector& Location,
                                const FVector& Direction = FVector::ForwardVector, float Scale = 1,
                                FLinearColor Color = FLinearColor::Transparent);
    static bool Loops(EPackFx Effect) { return Effect==EPackFx::Boulder || Effect==EPackFx::WindAura; }
    /** Seconds a one-shot lasts. */
    static float Duration(EPackFx Effect);

    /** Ends a looping effect: nothing new spawns, what is out plays out, then the actor frees itself. */
    void Stop();
    bool IsStopped() const { return Stopped>=0; }

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Effect")
    EPackFx Effect = EPackFx::WaterImpact;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Effect")
    float Scale = 1;
    /** Body colour; transparent keeps the sampler's own. */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Effect")
    FLinearColor Color = FLinearColor::Transparent;

    virtual void Tick(float Delta) override;

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Mesh;
    float Time = 0;
    float Stopped = -1;
    /** Where the actor was and when, so trails stay where they were dropped. */
    TArray<TPair<float, FVector>> Path;

    FVector Where(float When) const;
    void Draw();
};
