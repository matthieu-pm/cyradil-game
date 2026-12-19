#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "GoblinModel.h"
#include "ShowcaseRig.h"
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
    float ModelSpacing() const;
    FString ClipName() const;
    bool bRigged = false;
    bool bSkeletons = false;
    int32 Focus = 0;
    int32 Clip = 0;
    bool bFrozen = false;
    bool bRepeat = false;

private:
    friend class AGoblinHUD;
    TArray<FShowcasePage> Pages;
    int32 Page = 0;
    void Select(int32 NewPage, int32 NewFocus);
    int32 Count() const;
    const FShowcaseRig* ActiveRig() const;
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
