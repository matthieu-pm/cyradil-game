#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "GoblinModel.h"
#include "GoblinShowcase.generated.h"

class ACameraActor;

UCLASS()
class AGoblinShowcase : public APlayerController
{
    GENERATED_BODY()

public:
    void BeginPlay() override;
    void PlayerTick(float Delta) override;
    float LineupWidth() const;
    bool bSkeletons = false;
    int32 Focus = 0;
    int32 Clip = 0;
    bool bFrozen = false;
    bool bRepeat = false;

private:
    TArray<FGoblinModel> Models;
    TArray<int32> Lengths;
    UPROPERTY() TObjectPtr<ACameraActor> StudioCamera;
    float Time = 0;
    int32 SmokeStep = 0;
    void Smoke();
    void FrameLineup();
};

UCLASS()
class AGoblinHUD : public AHUD
{
    GENERATED_BODY()

public:
    void DrawHUD() override;
};
