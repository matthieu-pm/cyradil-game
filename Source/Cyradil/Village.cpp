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
    float HideStart = 593;
    float HideEnd = 1260;
    float HideWidth = 475;
};

const FDoor Doors[] = {
    {TEXT("Guild hall"),TEXT("Guild"),nullptr,{2422,-500,0},{685,0,0},950,1920,1030},
    {TEXT("Western cottage"),TEXT("West"),TEXT("Broken"),{1153,-1840,0},{-31560,0,0}},
    {TEXT("Vale family cottage"),TEXT("Home"),TEXT("Hearth"),{1773,1540,0},{-31560,3200,0}},
    {TEXT("Oren's forge"),TEXT("Forge"),TEXT("Smithy"),{-298,-2330,0},{-31560,6400,0}},
    {TEXT("Seed pantry"),TEXT("South"),TEXT("Bakery"),{-1390,2050,0},{-31560,9600,0}},
    {TEXT("Town hall"),TEXT("TownHall"),TEXT("Council"),{-1870,-1560,30},{-31560,12800,0},550,1380,640}
};

struct FResident
{
    const TCHAR* Name;
    FVector Start;
    float Facing;
    int32 Appearance, Body, Coat, Cloak, Hood;
    const TCHAR* Lines[3];
    FVector End = FVector::ZeroVector;
    float EndFacing = 0;
    FName Chores[2] = {};
};

const FResident Residents[] = {
    {TEXT("Tess"),{183,115,102},-137,3,1,0,Training::NoCape,Training::NoHead,
        {TEXT("Mind the handle. The rope slips when it gets wet."),
         TEXT("Mum needs six buckets for the garden. I take the long way back so I can check the road."),
         TEXT("My brother promised he'd write when he reached the coast. Still no post.")},
        {744,186,102},95,{TEXT("Draw"),TEXT("Water")}},
    {TEXT("Mira"),{-176,1480,102},90,4,1,1,Training::NoCape,Training::NoHead,
        {TEXT("Those little green shoots? The last of my mother's beans."),
         TEXT("We ate the seed potatoes in winter. I kept the beans sewn into the hem of my coat."),
         TEXT("If they flower before the first frost, the three of us will eat well.")},
        {193,1480,102},-90,{TEXT("Plant"),TEXT("Harvest")}},
    {TEXT("Oren"),{-581,-2540,102},-48,3,0,2,Training::NoCape,Training::NoHead,
        {TEXT("I can mend a plough, but a cart wheel takes a wheelwright."),
         TEXT("My son was the last one here who knew how. He left to find work by the sea."),
         TEXT("Tess keeps asking when he'll be back. I keep that forge warm, just in case.")},
        {-550,-2065,102},0,{TEXT("Hammer"),TEXT("Kneel")}},
    {TEXT("Mayor Alden"),{-1990,-1870,133},155,3,0,13,2,17,
        {TEXT("Town hall's open. Mind the last bench on the right. The roof got there first."),
         TEXT("Mira Vale paid rent in beans. I marked her paid and slipped them back."),
         TEXT("When that letter comes from the coast, I'll ring the bell for Tess.")}}
};
}

FVector ACyradilController::Front(int32 Id) const
{
    if (Id<Briar::West) return Plots[Id].GetCenter()-FVector(330,0,0);
    constexpr int Index[]={1,0,5,2,3,4};
    return Doors[Index[Id-Briar::West]].Outside;
}

FVector ACyradilController::Inside(int32 Id)
{
    if (Id>=6) return Square+FVector(-35000,0,0);
    return Doors[Id].Inside+(Id == 0 ? FVector::ZeroVector : Square);
}

void ACyradilController::ReadSites()
{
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
    check(Plots.Num()==Briar::West);
}

void ACyradilController::BuildVillage()
{
    auto* World = GetWorld();
    auto* Settlement = World->SpawnActor<AActor>();
    auto* Root = NewObject<USceneComponent>(Settlement);
    VillageRoot=Root;
    Settlement->SetRootComponent(Root);
    Root->RegisterComponent();
    Settlement->SetActorLocation(Square);
    auto Part = [Root](const FString& Name) { return Voxel::Add(Root,TEXT("Village/")+Name); };
    for (const TCHAR* Name : {TEXT("Village/Hills"),TEXT("Village/Deck")})
        Voxel::Add(Root,Name,FVector::ZeroVector,FColor::White,true);
    Voxel::Groves(Root,Crowns);
    for (const TCHAR* Name : {TEXT("Ground"),TEXT("Bridge"),TEXT("Banks"),TEXT("Survey"),TEXT("Lanes"),TEXT("Court"),TEXT("Square"),TEXT("Commons"),TEXT("Garden"),
                              TEXT("Well"),TEXT("Shrubs"),TEXT("Stall"),TEXT("Market"),TEXT("Anvil"),TEXT("Overgrowth")})
        Part(Name);
    BuildRiver(Root);
    for (const auto& Door : Doors)
    {
        Buildings.Add(Part(Door.Exterior));
        Part(FString(Door.Exterior)+TEXT("Base"));
        if (Door.Interior) Part(Door.Interior);
    }
    for (int32 I=0; I<17; ++I)
        Canopies.Add(Part(TEXT("Canopy")+FString::FromInt(I)));
    Voxel::Barriers(Root,TEXT("Village/collision.txt"));
    check(Plots.Num()==Briar::West);
    for (int I=0; I<Briar::Sites; ++I) UpdateSite(I);
    BuildPack();
    for (FVector Position : {FVector(-405,-2060,211),FVector(-31710,2693,129),FVector(-31725,5968,129),
                             FVector(-31685,12317,129),FVector(-31883,13324,136),
                             FVector(-103,-177,195),FVector(-103,177,195),FVector(-1228,-224,165),
                             FVector(-2300,-2072,155),FVector(-2300,-1048,155)})
    {
        auto* Light = NewObject<UPointLightComponent>(Settlement);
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
        Clothes->Appearance = Person.Appearance;
        Clothes->Body = Person.Body;
        Clothes->Hood = Person.Hood;
        Clothes->Cloak = Person.Cloak;
        Clothes->Coat = Person.Coat;
        Local->Dress(*Clothes);
        auto* Move = Local->GetCharacterMovement();
        Move->bRunPhysicsWithNoController = true;
        Move->SetMovementMode(MOVE_Walking);
        Move->MaxWalkSpeed = 145;
        Move->bOrientRotationToMovement = false;
        Local->WorkTime = 2.f+I*1.1f;
        Family.Add(Local);
    }
}

int32 ACyradilController::NearbyDoor() const
{
    if (Town) return TownDoor();
    const auto Here = Hero->GetActorLocation();
    if (RoomIndex != INDEX_NONE)
        return FVector::Dist2D(Here,Inside(RoomIndex)) < 254 ? RoomIndex : INDEX_NONE;
    for (int I=0; I<Plots.Num(); ++I)
    {
        const auto& S=Look->Village.State.Site[I];
        if ((S.Level || I>=Briar::Parcels) && FVector::Dist2D(Here,Square+Front(I))<225) return 6+I;
    }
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
    if (Town) return TownFolk();
    if (RoomIndex == INDEX_NONE)
        for (int32 I=0; I<Family.Num(); ++I)
            if (FVector::Dist2D(Hero->GetActorLocation(),Family[I]->GetActorLocation()) < 225) return I;
    return INDEX_NONE;
}

void ACyradilController::Travel(int32 Destination)
{
    const bool Outside = Destination == INDEX_NONE;
    if (Buildings.IsEmpty()) BuildVillage();
    if (Outside && Upstairs())
    {
        const int Lower=Upstairs()-1;
        Travel(Lower ? FirstFloor+Lower-1 : 0);
        Hero->SetActorLocation(Lower ? Inside(6)+FVector(-570,291,103) : FVector(-634,790,103));
        return;
    }
    if (Outside && InAnnex())
    {
        VisitAnnex(-1);
        return;
    }
    if (Destination>=FirstFloor) FurnishFloor(Destination-FirstFloor+1);
    else if (!Outside && Destination>=6) Furnish(Destination-6);
    const FVector Door = Outside ? Square+(RoomIndex>=6 ? Front(RoomIndex-6) : Doors[RoomIndex].Outside) : Inside(Destination);
    const float Step = Outside ? (RoomIndex == 0 ? 205 : 155) : 235;
    auto* Move = Hero->GetCharacterMovement();
    Move->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->SetActorLocationAndRotation(Door+FVector(-Step,0,103),FRotator(0,180,0),false,nullptr,ETeleportType::TeleportPhysics);
    Hero->bOutside = Outside;
    RoomIndex = Destination;
    Trail.Reset();
    Swings.Reset();
    ClearCombat();
    Hero->Dress(*Look);
    SetOverlay(Hud());
}

void ACyradilController::Use()
{
    if (!Hero || Hero->bCreating || Dying > 0) return;
    if (Speaker != INDEX_NONE)
    {
        if (RecruitSpeaker!=INDEX_NONE)
        {
            const int Id=RecruitSpeaker;
            LeaveConversation();
            if (Look->Party.Remove(Id)) Notice=WorkerName(Id)+TEXT(" returned to patrol");
            else if (Look->Party.Num()<3)
            {
                Look->Party.Add(Id);
                Notice=WorkerName(Id)+TEXT(" joined your party");
            }
            else return;
            Swings.Remove(Id);
            NoticeTime=3;
            Save();
            return;
        }
        if (++Line == 3) LeaveConversation();
        else
        {
            Hero->Nod();
            SetOverlay(Hud());
        }
        return;
    }
    if (bBoard || bPlanning || bInventory || bSpellbook || bWorldMap) return;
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
    if (Town)
    {
        if (!Busy()) UseVellmoor();
        return;
    }
    const int32 Door = NearbyDoor();
    if (Door != INDEX_NONE)
    {
        Travel(RoomIndex == INDEX_NONE ? Door : INDEX_NONE);
        return;
    }
    if (AtStairs()) return Travel(FirstFloor+Upstairs());
    if (Upstairs())
    {
        if (AtBed())
        {
            Health=Look->Effective().MaxHealth();
            Notice=TEXT("Rested    ·    Health restored");
            NoticeTime=3;
        }
        return;
    }
    if (NearMissionBoard())
    {
        bBoard=true;
        Hero->GetCharacterMovement()->StopMovementImmediately();
        return Missions();
    }
    if (AtTable()) return OpenLedger();
    if (AnnexSite()>=0) return VisitAnnex(AnnexSite());
    if (RoomIndex>=6) return UseService();
    Speaker = NearbyVillager();
    AHeir* Person=nullptr;
    if (Speaker!=INDEX_NONE) Person=Family[Speaker];
    else
    {
        const int Index=NearbyRecruit();
        if (Index==INDEX_NONE) return;
        Person=Walkers[Index];
        RecruitSpeaker=WalkerIds[Index];
        Speaker=Family.Num()+RecruitSpeaker;
    }
    Line = 0;
    Hero->bTalking = true;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorRotation((Person->GetActorLocation()-Hero->GetActorLocation()).GetSafeNormal2D().Rotation());
    SetOverlay(Hud());
}

void ACyradilController::LeaveConversation()
{
    if (Speaker == INDEX_NONE) return;
    Speaker = RecruitSpeaker = INDEX_NONE;
    Hero->bTalking = false;
    SetOverlay(Hud());
}

FString ACyradilController::PlaceName() const
{
    if (Town) return TEXT("Vellmoor");
    if (Upstairs()) return FloorName(Upstairs());
    if (RoomIndex>=6) return SiteName(RoomIndex-6);
    return RoomIndex == INDEX_NONE ? TEXT("Briarwell") : Doors[RoomIndex].Name;
}

FString ACyradilController::ResidentName(int32 Id) const
{
    return Town ? TownName(Id) : Residents[Id].Name;
}

FString ACyradilController::SpeakerName() const
{
    if (RecruitSpeaker>=0) return WorkerName(RecruitSpeaker);
    return Town ? TownName(Speaker) : Residents[Speaker].Name;
}

FString ACyradilController::Dialogue() const
{
    if (RecruitSpeaker>=0)
    {
        if (Look->Party.Contains(RecruitSpeaker)) return TEXT("I’ve got your back. Want me to return to patrol?");
        if (Look->Party.Num()>=3) return TEXT("You’ve got three with you already. Send someone back and I’ll join you.");
        return Look->Village.State.Kills>=0 ? TEXT("I know where the pack hunts. Want another blade?") :
            TEXT("My sword’s sharp and my pack’s ready. Shall I come with you?");
    }
    return Town ? TownLine() : Residents[Speaker].Lines[Line];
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
    if (Town) return TownPrompt();
    const int32 Door = NearbyDoor();
    if (Door != INDEX_NONE)
    {
        if (Upstairs()) return TEXT("E   Downstairs to ")+FloorName(Upstairs()-1);
        if (InAnnex()) return TEXT("E   Return to main room");
        if (RoomIndex!=INDEX_NONE) return TEXT("E   Go outside to Briarwell");
        return FString(TEXT("E   Enter "))+(Door>=6 ? SiteName(Door-6) : FString(Doors[Door].Name));
    }
    if (AtStairs()) return TEXT("E   Upstairs to ")+FloorName(Upstairs()+1);
    if (Upstairs()) return AtBed() ? TEXT("E   Rest") : FloorName(Upstairs())+TEXT("   ·   Return to the door to go down");
    if (NearMissionBoard()) return TEXT("E   Inspect mission board");
    if (AtTable()) return TEXT("E   Planning table");
    if (AnnexSite()>=0) return TEXT("E   Enter new wing");
    if (RoomIndex>=6)
    {
        const auto& Site=Look->Village.State.Site[RoomIndex-6];
        if (!Site.Level) return TEXT("E   Inspect ruins");
        if (Site.Kind==Briar::House) return TEXT("E   Rest");
        if (Site.Kind==Briar::Apothecary) return TEXT("E   Bottle a potion");
        if (Site.Kind==Briar::Tavern || Site.Kind==Briar::Bakery) return TEXT("E   Share a meal");
        return TEXT("E   Visit workstation");
    }
    const int32 Person = NearbyVillager();
    if (Person != INDEX_NONE) return FString(TEXT("E   Talk to "))+Residents[Person].Name;
    const int Recruit=NearbyRecruit();
    if (Recruit>=0) return TEXT("E   Talk to ")+WorkerName(WalkerIds[Recruit]);
    if (RoomIndex == INDEX_NONE)
    {
        if (WolfTarget) return {};
        const int32 Id = CurrentPlot();
        if (Id == INDEX_NONE)
            return FVector::Dist2D(Hero->GetActorLocation(),Square+Doors[0].Outside)<2200 ?
                TEXT("Wolf pack   ·   Behind the guild hall to the north") : TEXT("E   Talk or enter a building nearby");
        if (Look->Village.State.Site[Id].Kind) return TEXT("Building plot   ·   ")+SiteName(Id);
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
        const auto& Door = Doors[I];
        const auto Offset = Here-Door.Outside;
        const bool Behind = Offset.X > Door.HideStart && Offset.X < Door.HideEnd && FMath::Abs(Offset.Y)<Door.HideWidth;
        const bool Replaced=(I==1 && Look->Village.State.Site[Briar::West].Level) || (I==0 && Look->Village.State.Rank());
        Buildings[I]->SetVisibility(!Behind && !Replaced);
    }
    for (const auto& Entry : Facades)
    {
        const auto Offset=Here-Front(Entry.Key);
        const int Rank=Look->Village.State.Rank();
        const double Width=FMath::Abs(Offset.Y);
        const bool Hide=Entry.Key==Briar::Guild ?
            Offset.X>950 && ((Width<1060 && Offset.X<2240+Rank/3*280) ||
                (Rank>=5 && Width<1700 && Offset.X<(Rank>=7 ? 1990 : 1720))) :
            Offset.X>590 && Offset.X<1430 && Width<530;
        if (Entry.Value->IsVisible()==Hide) Entry.Value->SetVisibility(!Hide,true);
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
        const FVector Goal = Local->bReturning ? Person.Start : Person.End;
        const bool Nearby = FVector::Dist2D(Here,Position)<226;
        FRotator Facing(0,Local->bReturning ? Person.EndFacing : Person.Facing,0);
        Local->Work = NAME_None;
        Local->bTalking = Speaker == I;
        if (Nearby || Person.Chores[0].IsNone())
        {
            Local->GetCharacterMovement()->StopMovementImmediately();
            if (Nearby) Facing = (Here-Position).GetSafeNormal2D().Rotation();
        }
        else if (Local->WorkTime>0)
        {
            Local->WorkTime -= Delta;
            Local->Work = Person.Chores[Local->bReturning];
        }
        else if (FVector::Dist2D(Goal,Position)<16)
        {
            Local->GetCharacterMovement()->StopMovementImmediately();
            Local->bReturning = !Local->bReturning;
            Local->WorkTime = 5.f+I;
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
