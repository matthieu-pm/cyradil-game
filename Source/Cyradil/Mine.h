#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "MinePlan.h"
#include "Mine.generated.h"

class AHeir;
class UBoxComponent;
class UProceduralMeshComponent;

UCLASS()
class AMineController : public APlayerController
{
    GENERATED_BODY()

public:
    void BeginPlay() override;
    void PlayerTick(float Delta) override;
    FString Prompt;
    friend class AMineHUD;
    int32 Seed = 47;
    int32 Collected = 0;
    int32 Total = 0;

private:
    struct FVein
    {
        UProceduralMeshComponent* Mesh;
        UBoxComponent* Solid;
        int Ore;
        FVector Target;
    };
    UPROPERTY() TObjectPtr<AHeir> Hero;
    UPROPERTY() TObjectPtr<AActor> Stage;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Cart;
    UPROPERTY() TObjectPtr<UBoxComponent> Bumper;
    TArray<FVein> Veins;
    TArray<UProceduralMeshComponent*> Tall;
    Mine::FPlan Plan{};
    std::vector<Mine::FLeg> Route;
    int Station = Mine::Start;
    int Leg = 0;
    double Travel = 0;
    double Speed = 0;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Shard;
    float Pickup = 0;
    bool Riding = false;
    int Working = INDEX_NONE;
    float Swing = 0;
    void Build();
    void ResetTrip();
    void Walk(float Delta, FVector Move, bool Use);
    void Ride(float Delta, int Direction, bool Use);
    void Park();
#if !UE_BUILD_SHIPPING
    int Step = 0;
    float Elapsed = 0;
    float Next = 1;
    void Smoke();
#endif
};

UCLASS()
class AMineHUD : public AHUD
{
    GENERATED_BODY()
public:
    void DrawHUD() override;
};
