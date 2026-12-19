#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "Dungeon.generated.h"

class AHeir;
class ACameraActor;
class UBoxComponent;
class UProceduralMeshComponent;

UCLASS()
class ADungeonController : public APlayerController
{
    GENERATED_BODY()

public:
    void BeginPlay() override;
    void PlayerTick(float Delta) override;
    FString Prompt;

private:
    struct FMechanism
    {
        UProceduralMeshComponent* Mesh;
        UBoxComponent* Barrier;
        FName Action;
        FVector Pivot;
        FVector Handle;
        float Yaw;
        float Amount = 0;
        bool Open = false;
    };

    UPROPERTY() TObjectPtr<AHeir> Hero;
    UPROPERTY() TObjectPtr<ACameraActor> Vista;
    TArray<FMechanism> Mechanisms;
    TArray<UProceduralMeshComponent*> Occluders;
    bool bScenic = true;
    bool bArmed = true;
    float Elapsed = 0;
    float Recovery = 0;
    void ResetHero();
    void Interact(float Delta, bool Use);
#if !UE_BUILD_SHIPPING
    int32 Step = 0;
    float Next = 1;
    void Smoke();
#endif
};

UCLASS()
class ADungeonHUD : public AHUD
{
    GENERATED_BODY()
public:
    void DrawHUD() override;
};
