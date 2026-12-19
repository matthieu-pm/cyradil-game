#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "VoxelMotion.h"
#include "KingdomGallery.generated.h"

class AHeir;
class ACameraActor;

struct FKingdomExhibit
{
    FString Title;
    int32 Category = 0;
    USceneComponent* Pivot = nullptr;
    FVector Center;
    float Radius = 0;
    FVoxelMotion Motion;
    TArray<TObjectPtr<USceneComponent>> Parts;
};

UCLASS()
class AKingdomGallery : public APlayerController
{
    GENERATED_BODY()

public:
    void BeginPlay() override;
    void PlayerTick(float Delta) override;

    TArray<FKingdomExhibit> Exhibits;
    TArray<int32> First;
    TArray<FString> Categories;
    int32 Focus = 0;
    int32 Clip = 0;
    bool bInspect = false;
    bool bPaused = false;
    bool bRepeat = false;

private:
    UPROPERTY() TObjectPtr<AHeir> Visitor;
    UPROPERTY() TObjectPtr<ACameraActor> GalleryCamera;
    float Seconds = 0;
    float Yaw = 0;
    float Zoom = 1;
    float Elevation = 22;
    int32 SmokeStep = 0;
    bool Populate(USceneComponent* Stage);
    void Visit(int32 Index);
    void Smoke();
};

UCLASS()
class AKingdomHUD : public AHUD
{
    GENERATED_BODY()

public:
    void DrawHUD() override;
};
