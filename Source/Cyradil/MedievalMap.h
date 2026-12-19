#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "Training.h"
#include "MedievalMap.generated.h"

class ACameraActor;
class AHeir;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class UProceduralMeshComponent;
class UPointLightComponent;

USTRUCT()
struct FMedievalRoom
{
    GENERATED_BODY()

    FString Name, Title, Action, Undo;
    FVector Door, Center, Station;
    FRotator Facing;
    TArray<FVector> Beds;
    int32 Level = 0;
    bool bActive = false;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Mesh;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Glow;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Result;
    bool bSwitchableFire = false;
    UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Flames;
    UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Firelights;
    UPROPERTY() TObjectPtr<USceneComponent> Lantern;
};

UCLASS()
class AMedievalMap : public APlayerController
{
    GENERATED_BODY()

public:
    void BeginPlay() override;
    void PlayerTick(float Delta) override;
    bool bFlight = false;
    bool bHelp = true;
    FString Prompt() const;
    bool Indoors() const { return RoomIndex != INDEX_NONE && !bFlight; }

private:
    UPROPERTY() TObjectPtr<AHeir> Walker;
    Training::FAttack Attack;
    Training::FSkill Skill{};
    UPROPERTY() TObjectPtr<ACameraActor> MapCamera;
    UPROPERTY() TObjectPtr<UDirectionalLightComponent> Sun;
    UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Sky;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Lights;
    UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Scenery;
    UPROPERTY() TArray<FMedievalRoom> Rooms;
    TArray<FVector> FlameSource, FlameFrame;
    void AnimateFire();
    int32 RoomIndex = INDEX_NONE;
    void CheckStairs();
    float RoomZoom = 1;
    void LoadRooms(USceneComponent* Root, UMaterialInterface* Glow);
    void ShowRoom();
    int32 NearbyDoor() const;
    bool AtStation() const;
    bool AtBed() const;
    void Use();
    void Travel(FVector Position, FRotator Facing);
    FRotator Orbit = FRotator(-42,0,0);
    float Distance = 2050;
    bool bNight = false;
    void SetNight(bool bDark);
    void UpdateView(float Delta);
    void Smoke();
    int32 Step = 0;
};

UCLASS()
class AMedievalHUD : public AHUD
{
    GENERATED_BODY()

public:
    void DrawHUD() override;
};
