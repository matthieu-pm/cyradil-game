#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "WolfCombat.h"
#include "Spells.h"
#include "WildWolf.generated.h"

struct FVoxelMotion;

UCLASS()
class AWildWolf : public ACharacter
{
    GENERATED_BODY()

public:
    AWildWolf();
    void Init(Wolves::ERank InRank, int32 Level, TSharedPtr<const FVoxelMotion> InAnimation);
    void Disengage();
    int32 Update(float Delta, const AActor* Player);
    int32 Strike(int32 Damage);
    bool CanSee(const AActor* Player) const;

    Spells::FStatus Ailments;
    Wolves::ERank Rank = Wolves::ERank::Base;
    Wolves::FCombat Combat{Wolves::Stats(Wolves::ERank::Base,1)};

private:
    FVector Home;
    TSharedPtr<const FVoxelMotion> Animation;
    UPROPERTY() TObjectPtr<USceneComponent> Model;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Parts;
    float Time = 0;
    void Animate(float Delta);
};
