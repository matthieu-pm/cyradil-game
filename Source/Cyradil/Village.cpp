#include "Cyradil.h"
#include "Voxel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

const FVector ACyradilController::Square(60000,0,0);

namespace
{

struct FDoor
{
    const TCHAR* Name;
    const TCHAR* Exterior;
    const TCHAR* Interior;
    FVector Outside;
    FVector Inside;
};

const FDoor Doors[] = {
    {TEXT("Guild hall"),TEXT("Guild"),nullptr,{1422,0,0},{685,0,0}},
    {TEXT("Roofless cottage"),TEXT("West"),TEXT("Broken"),{953,-1540,0},{-31560,0,0}},
    {TEXT("Vale family cottage"),TEXT("Home"),TEXT("Hearth"),{953,1540,0},{-31560,3200,0}},
    {TEXT("Old smithy"),TEXT("Forge"),TEXT("Smithy"),{-298,-1530,0},{-31560,6400,0}},
    {TEXT("Baker's cottage"),TEXT("South"),TEXT("Bakery"),{-1390,1240,0},{-31560,9600,0}}
};

struct FResident
{
    const TCHAR* Name;
    FVector Start;
    FVector End;
    float Facing;
    const TCHAR* Lines[3];
};

const FResident Residents[] = {
    {TEXT("Tess"),{183,115,102},{744,186,102},-137,
        {TEXT("Mind the handle. The rope slips when it gets wet."),
         TEXT("Mum needs six buckets for the garden. I take the long way back so I can check the road."),
         TEXT("My brother promised he'd write when he reached the coast. Still no post.")}},
    {TEXT("Mira"),{-176,1480,102},{193,1480,102},90,
        {TEXT("Those little green shoots? The last of my mother's beans."),
         TEXT("We ate the seed potatoes in winter. I kept the beans sewn into the hem of my coat."),
         TEXT("If they flower before the first frost, the three of us will eat well.")}},
    {TEXT("Oren"),{-581,-1740,102},{-550,-1265,102},-48,
        {TEXT("I can mend a plough, but a cart wheel takes a wheelwright."),
         TEXT("My son was the last one here who knew how. He left to find work by the sea."),
         TEXT("Tess keeps asking when he'll be back. I keep that forge warm, just in case.")}}
};
}

FVector ACyradilController::Inside(int32 Id)
{
    return Doors[Id].Inside+(Id == 0 ? FVector::ZeroVector : Square);
}

void ACyradilController::BuildVillage()
{
    auto* World = GetWorld();
    auto* Town = World->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Town);
    Town->SetRootComponent(Root);
    Root->RegisterComponent();
    Town->SetActorLocation(Square);
    auto Part = [Root](const FString& Name) { return Voxel::Add(Root,TEXT("Village/")+Name); };
    for (const TCHAR* Name : {TEXT("Village/Hills"),TEXT("Village/Deck")})
        Voxel::Add(Root,Name,FVector::ZeroVector,FColor::White,true);
    Voxel::Groves(Root,Crowns);
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Village/plots.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> Fields;
        if (Row.ParseIntoArrayWS(Fields)!=5) continue;
        const FVector Center(FCString::Atod(*Fields[0]),FCString::Atod(*Fields[1]),FCString::Atod(*Fields[2]));
        const FVector Radius(FCString::Atod(*Fields[3]),FCString::Atod(*Fields[4]),0);
        Plots.Add(FBox::BuildAABB(Center,Radius));
    }
    for (const TCHAR* Name : {TEXT("Ground"),TEXT("Bridge"),TEXT("Banks"),TEXT("Survey"),TEXT("Square"),TEXT("Garden"),
                              TEXT("Well"),TEXT("Shrubs"),TEXT("Stall"),TEXT("Market"),TEXT("Anvil"),TEXT("Overgrowth")})
        Part(Name);
    BuildRiver(Root);
    for (const auto& Door : Doors)
    {
        Buildings.Add(Part(Door.Exterior));
        Part(FString(Door.Exterior)+TEXT("Base"));
        if (Door.Interior) Part(Door.Interior);
    }
    for (int32 I=0; I<8; ++I)
        Canopies.Add(Part(TEXT("Canopy")+FString::FromInt(I)));
    Voxel::Barriers(Root,TEXT("Village/collision.txt"));
    BuildPack();
    for (FVector Position : {FVector(-405,-1260,211),FVector(-31710,2693,129),FVector(-31725,5968,129)})
    {
        auto* Light = NewObject<UPointLightComponent>(Town);
        Light->SetupAttachment(Root);
        Light->SetRelativeLocation(Position);
        Light->SetIntensity(2300);
        Light->SetLightColor(FLinearColor(1.f,.31f,.08f));
        Light->SetAttenuationRadius(400);
        Light->SetCastShadows(false);
        Light->RegisterComponent();
    }
    for (int32 I=0; I<UE_ARRAY_COUNT(Residents); ++I)
    {
        const auto& Person = Residents[I];
        AHeir* Local = World->SpawnActor<AHeir>(Square+Person.Start,FRotator(0,Person.Facing,0));
        check(Local);
        Local->Chore = I;
        Local->bCreating = false;
        UHeirSave* Clothes = NewObject<UHeirSave>(Local);
        Clothes->Race = I == 2 ? 2 : 0;
        Clothes->Body = I == 2 ? 0 : 1;
        Clothes->Color = I == 0 ? 3 : I == 1 ? 1 : 4;
        Clothes->Hair = I == 0 ? 2 : I == 1 ? 3 : 0;
        Clothes->Hood = Training::NoHead;
        Clothes->Cloak = Training::NoCape;
        Clothes->Coat = I;
        Clothes->Tone = I == 2 ? 1 : 2;
        Local->Dress(*Clothes);
        auto* Move = Local->GetCharacterMovement();
        Move->bRunPhysicsWithNoController = true;
        Move->SetMovementMode(MOVE_Walking);
        Move->MaxWalkSpeed = 145;
        Move->bOrientRotationToMovement = false;
        WorkTime[I] = 2.f+I*1.1f;
        Family.Add(Local);
    }
}

int32 ACyradilController::NearbyDoor() const
{
    const auto Here = Hero->GetActorLocation();
    if (RoomIndex != INDEX_NONE)
        return FVector::Dist2D(Here,Inside(RoomIndex)) < 254 ? RoomIndex : INDEX_NONE;
    for (int32 I=0; I<UE_ARRAY_COUNT(Doors); ++I)
        if (FVector::Dist2D(Here,Square+Doors[I].Outside) < 225) return I;
    return INDEX_NONE;
}

bool ACyradilController::NearMissionBoard() const
{
    if (RoomIndex != 0) return false;
    const FVector Offset = Hero->GetActorLocation()-FVector(540,-400,0);
    return Offset.X <= 0 && Offset.X >= -190 && FMath::Abs(Offset.Y) <= 155;
}

int32 ACyradilController::NearbyVillager() const
{
    if (RoomIndex == INDEX_NONE)
        for (int32 I=0; I<Family.Num(); ++I)
            if (FVector::Dist2D(Hero->GetActorLocation(),Family[I]->GetActorLocation()) < 225) return I;
    return INDEX_NONE;
}

void ACyradilController::Travel(int32 Destination)
{
    const bool Outside = Destination == INDEX_NONE;
    if (Buildings.IsEmpty()) BuildVillage();
    const FVector Door = Outside ? Square+Doors[RoomIndex].Outside : Inside(Destination);
    const float Step = Outside ? (RoomIndex == 0 ? 205 : 155) : 235;
    auto* Move = Hero->GetCharacterMovement();
    Move->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->SetActorLocationAndRotation(Door+FVector(-Step,0,103),FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    Hero->bOutside = Outside;
    RoomIndex = Destination;
    ClearCombat();
    Hero->Dress(*Look);
    SetOverlay(Hud());
}

void ACyradilController::Use()
{
    if (!Hero || Hero->bCreating || Dying > 0) return;
    if (Speaker != INDEX_NONE)
    {
        if (++Line == 3) LeaveConversation();
        else
        {
            Hero->Nod();
            SetOverlay(Hud());
        }
        return;
    }
    if (bInventory) return;
    if (OpenBag != INDEX_NONE)
    {
        TakeLoot(INDEX_NONE);
        return;
    }
    const int32 Bag = NearbyBag();
    if (Bag != INDEX_NONE)
    {
        OpenLoot(Bag);
        return;
    }
    const int32 Door = NearbyDoor();
    if (Door != INDEX_NONE)
    {
        Travel(RoomIndex == INDEX_NONE ? Door : INDEX_NONE);
        return;
    }
    if (NearMissionBoard())
    {
        Notice = TEXT("No missions available");
        NoticeTime = 3;
        return;
    }
    Speaker = NearbyVillager();
    if (Speaker == INDEX_NONE) return;
    Line = 0;
    Hero->bTalking = true;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorRotation((Family[Speaker]->GetActorLocation()-Hero->GetActorLocation()).GetSafeNormal2D().Rotation());
    SetOverlay(Hud());
}

void ACyradilController::LeaveConversation()
{
    if (Speaker == INDEX_NONE) return;
    Speaker = INDEX_NONE;
    Hero->bTalking = false;
    SetOverlay(Hud());
}

FString ACyradilController::PlaceName() const
{
    return RoomIndex == INDEX_NONE ? TEXT("Briarwell") : Doors[RoomIndex].Name;
}

FString ACyradilController::SpeakerName() const
{
    return Residents[Speaker].Name;
}

FString ACyradilController::Dialogue() const
{
    return Residents[Speaker].Lines[Line];
}

int32 ACyradilController::CurrentPlot() const
{
    const FVector Here = Hero->GetActorLocation()-Square;
    return Plots.IndexOfByPredicate([Here](const FBox& Plot) {
        return Plot.IsInsideOrOnXY(Here);
    });
}

FString ACyradilController::Prompt() const
{
    if (NearbyBag() != INDEX_NONE) return TEXT("E   Open loot bag");
    const int32 Door = NearbyDoor();
    if (Door != INDEX_NONE)
        return RoomIndex == INDEX_NONE ? FString(TEXT("E   Enter "))+Doors[Door].Name : TEXT("E   Go outside to Briarwell");
    if (NearMissionBoard()) return TEXT("E   Inspect mission board");
    const int32 Person = NearbyVillager();
    if (Person != INDEX_NONE) return FString(TEXT("E   Talk to "))+Residents[Person].Name;
    if (RoomIndex == INDEX_NONE)
    {
        if (WolfTarget) return {};
        const int32 Id = CurrentPlot();
        if (Id == INDEX_NONE)
            return FVector::Dist2D(Hero->GetActorLocation(),Square+Doors[0].Outside)<2200 ?
                TEXT("Wolf pack   ·   Behind the guild hall to the north") : TEXT("E   Talk or enter a building nearby");
        const auto Size = Plots[Id].GetSize();
        return FString::Printf(TEXT("Building plot %03d    ·    %.0f × %.0f m"),Id+1,Size.Y/100,Size.X/100);
    }
    if (RoomIndex != 0) return TEXT("Walk up to the door to go outside");
    return {};
}

void ACyradilController::TickVillage(float Delta)
{
    const FVector Here = Hero->GetActorLocation()-Square;
    TickRiver();
    for (int32 I=0; I<Buildings.Num(); ++I)
    {
        const auto Offset = Here-Doors[I].Outside;
        const bool Behind = I==0 ? Offset.X > 950 && Offset.X < 1920 && FMath::Abs(Offset.Y)<1030 :
                                  Offset.X > 593 && Offset.X < 1260 && FMath::Abs(Offset.Y)<475;
        Buildings[I]->SetVisibility(!Behind);
    }
    for (auto& Batch : Crowns)
    {
        const FBox Search(Here-FVector(1160,280,1300),Here+FVector(250,280,1300));
        for (int32 Id : Batch->GetInstancesOverlappingBox(Search,false))
        {
            FTransform Pose;
            Batch->GetInstanceTransform(Id,Pose);
            const auto Gap = Here-Pose.GetLocation();
            const bool Hide = FMath::Abs(Gap.Y)<205 && Gap.X>-155 && Gap.X<735-Gap.Z*.8;
            if (Hide == (Pose.GetScale3D().Z<1)) continue;
            Pose.SetScale3D(Hide ? FVector(.001) : FVector::OneVector);
            Batch->UpdateInstanceTransform(Id,Pose,false,true,true);
        }
    }
    for (const auto& Part : Canopies)
    {
        const auto Box = Part->Bounds.GetBox();
        const auto Player = Hero->GetActorLocation();
        const bool Between = Player.X >= Box.Min.X && Player.X < Box.Max.X+(Box.Max.Z-60)*.86 &&
                             Player.Y >= Box.Min.Y-30 && Player.Y < Box.Max.Y+30;
        Part->SetVisibility(!Between);
    }
    for (int32 I=0; I<Family.Num(); ++I)
    {
        auto* Local = Family[I].Get();
        const auto& Person = Residents[I];
        const FVector Position = Local->GetActorLocation()-Square;
        const FVector Goal = bReturning[I] ? Person.Start : Person.End;
        const bool Nearby = FVector::Dist2D(Here,Position)<226;
        constexpr float EndFacing[] = {95,-90,0};
        FRotator Facing(0,bReturning[I] ? EndFacing[I] : Person.Facing,0);
        Local->Work = NAME_None;
        Local->bTalking = Speaker == I;
        if (Nearby)
        {
            Local->GetCharacterMovement()->StopMovementImmediately();
            Facing = (Here-Position).GetSafeNormal2D().Rotation();
        }
        else if (WorkTime[I]>0)
        {
            WorkTime[I] -= Delta;
            // Tess draws at the well and waters the beds, Mira sows and picks, Oren hammers and kneels at the forge.
            static const FName Chores[3][2] = {{TEXT("Draw"),TEXT("Water")},{TEXT("Plant"),TEXT("Harvest")},
                                               {TEXT("Hammer"),TEXT("Kneel")}};
            Local->Work = Chores[I][bReturning[I]];
        }
        else if (FVector::Dist2D(Goal,Position)<16)
        {
            Local->GetCharacterMovement()->StopMovementImmediately();
            bReturning[I] = !bReturning[I];
            WorkTime[I] = 5.f+I;
        }
        else
        {
            const FVector Direction = (Goal-Position).GetSafeNormal2D();
            Local->AddMovementInput(Direction,1,true);
            Facing = Direction.Rotation();
        }
        Local->SetActorRotation(FMath::RInterpTo(Local->GetActorRotation(),Facing,Delta,9));
        Local->Animate(Delta,2);
    }
}
