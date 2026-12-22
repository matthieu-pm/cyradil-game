#include "Cyradil.h"
#include "Voxel.h"
#include "WideWorld.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"
#include "Monster.h"

// The land runs 12 km south of the well, and the rooms wait well clear of it.
const FVector ACyradilController::Square(1400000,0,0);
const FVector ACyradilController::Rooms(60000,0,0);

namespace
{

struct FDoor
{
    const TCHAR* Name;
    const TCHAR* Exterior;
    const TCHAR* Interior;
    FVector Inside;
    float HideStart = 593;
    float HideEnd = 1260;
    float HideWidth = 475;
};

const FDoor Doors[] = {
    {TEXT("Guild hall"),TEXT("Guild"),nullptr,{685,0,0},950,1920,1030},
    {TEXT("Western cottage"),TEXT("West"),TEXT("Broken"),{-31560,0,0}},
    {TEXT("Vale family cottage"),TEXT("Home"),TEXT("Hearth"),{-31560,3200,0}},
    {TEXT("Oren's forge"),TEXT("Forge"),TEXT("Smithy"),{-31560,6400,0}},
    {TEXT("Seed pantry"),TEXT("South"),TEXT("Bakery"),{-31560,9600,0}},
    {TEXT("Town hall"),TEXT("TownHall"),TEXT("Council"),{-31560,12800,0},550,1380,640}
};

struct FResident
{
    /** Name in the region's files. The first four are the neighbours who wait for parcels. */
    const TCHAR* Key;
    const TCHAR* Name;
    const TCHAR* Lines[3];
    int32 Tool = INDEX_NONE;
    /** Where they stroll to, measured from where they start. */
    FVector Stroll = FVector::ZeroVector;
    float EndFacing = 0;
    FName Chores[2] = {};
    float Scale = 1;
};

const FResident Residents[] = {
    {TEXT("Fen"),TEXT("Fen the potter"),
        {TEXT("Third batch this week. The brambles keep stealing the kindling. I mean it, they walk."),
         TEXT("Good blue clay fires hard as bone. The seam breaks the surface right behind the kiln."),
         TEXT("Follow the road past here and you'll reach the Swallow Pit. Take company.")},
        INDEX_NONE,{300,60,0},0,{TEXT("Kneel"),TEXT("Harvest")}},
    {TEXT("Hazel"),TEXT("Hazel"),
        {TEXT("You climbed all this way? Sit. The kettle has opinions, but it will boil."),
         TEXT("The potters stamped their furnaces. One bar, two bars, three. Light them in that order or run."),
         TEXT("White Muzzle dens above the copse. Older than the trees, that one. Leave the pups be.")}},
    {TEXT("Barnaby"),TEXT("Barnaby"),
        {TEXT("Slow hands, friend. Bees read a hurry as an insult."),
         TEXT("Take a comb when the hives are full. They'll have filled another before you're back."),
         TEXT("There's a chapel up the hill. The candles burn all night, and nobody lights them.")},
        INDEX_NONE,{-40,420,0},90,{TEXT("Harvest"),TEXT("Kneel")}},
    {TEXT("Corporal"),TEXT("Corporal Dace"),
        {TEXT("Road's open. Half the hill came down on it and it took us a year to dig through. Pipfold's half an hour east."),
         TEXT("Twelve of us started digging. The coast road got the other eleven. I got the shovel, and the bar to lift."),
         TEXT("Goblins hold the old toll camp north of here. They've got somebody in a cage.")}},
    {TEXT("Tess"),TEXT("Tess"),
        {TEXT("Mind the handle. The rope slips when it gets wet."),
         TEXT("Mum needs six buckets for the garden. I take the long way back so I can check the road."),
         TEXT("My brother promised he'd write when he reached the coast. Still no post.")},
        0,{-60,560,0},95,{TEXT("Draw"),TEXT("Water")},.76f},
    {TEXT("Mira"),TEXT("Mira"),
        {TEXT("Those little green shoots? The last of my mother's beans."),
         TEXT("We ate the seed potatoes in winter. I kept the beans sewn into the hem of my coat."),
         TEXT("If they flower before the first frost, the three of us will eat well.")},
        1,{369,0,0},-90,{TEXT("Plant"),TEXT("Harvest")}},
    {TEXT("Oren"),TEXT("Oren"),
        {TEXT("I can mend a plough, but a cart wheel takes a wheelwright."),
         TEXT("My son was the last one here who knew how. He left to find work by the sea."),
         TEXT("Tess keeps asking when he'll be back. I keep that forge warm, just in case.")},
        2,{-190,330,0},0,{TEXT("Hammer"),TEXT("Kneel")}},
    {TEXT("Alden"),TEXT("Mayor Alden"),
        {TEXT("Town hall's open. Mind the last bench on the right. The roof got there first."),
         TEXT("Mend the west bridge first. Every road worth walking starts on the other side."),
         TEXT("Folk pin what they need to the board in your hall. More folk, more paper.")},
        3},
    {TEXT("Marta"),TEXT("Marta"),
        {TEXT("Finest market square in the vale! Well. Finest three crates and a blanket."),
         TEXT("Put the stalls back up and I'll buy whatever you drag home. Shells, tusks, all of it."),
         TEXT("Wax sells best. The living kind of candle is less popular.")}},
    {TEXT("Pell"),TEXT("Pell"),
        {TEXT("Boat's sound. It's the dock that's at the bottom of the river."),
         TEXT("You can wade across at the fords, upstream and down. I'd still rather have a bridge."),
         TEXT("Mirror Mere's full of trout, if you don't mind the woman who talks to it.")}},
    {TEXT("Joss"),TEXT("Joss"),
        {TEXT("Hear that? No. That's the trouble. A mill ought to groan."),
         TEXT("Wheel's cracked, race is choked, and a family of ducks holds the upper floor."),
         TEXT("Get her turning and there'll be flour enough for twice the village.")}},
    {TEXT("Linnet"),TEXT("Linnet"),
        {TEXT("I'm writing the song of the guild. So far it has one verse and a lot of humming."),
         TEXT("There are eight good people scattered out there. Lend them a hand and they'll lend a sword."),
         TEXT("Sing out if you do anything brave. Or anything that rhymes.")},
        INDEX_NONE,{-60,340,0},180},
    {TEXT("Bram"),TEXT("Bram"),
        {TEXT("Watchtower, they call it. I've been watching it fall down for six years."),
         TEXT("Give me a floor to stand on up there and I'll mark the big beasts on your map."),
         TEXT("Wolves are north. Goblins are east, past the river. Everything else is hungry too.")}},
    {TEXT("Dot"),TEXT("Dot"),
        {TEXT("I'm not lost. I'm patrolling."),
         TEXT("I saw a jug with legs once. Nobody believes me. It had a shiny handle!"),
         TEXT("When I'm big I'm going to have a hammer.")},
        INDEX_NONE,{260,520,0},40,{},.76f},
    {TEXT("Wilf"),TEXT("Wilf"),
        {TEXT("The shrine used to hum on a full moon. You could feel it in your teeth."),
         TEXT("My knees say rain. My knees also said the hall would never open again."),
         TEXT("Somebody's always going missing past the bridge. Bring them back if you find them, eh?")},
        INDEX_NONE,{-280,-120,0},200}
};
static_assert(UE_ARRAY_COUNT(Residents)==15);
}

FVector ACyradilController::Front(int32 Id) const
{
    if (Id<Briar::West) return Plots[Id].GetCenter()-FVector(330,0,0);
    if (Id>=Briar::Works) return Landmarks[Id-Briar::Works];
    constexpr int Index[]={1,0,5,2,3,4};
    return Doorsteps[Index[Id-Briar::West]];
}

FVector ACyradilController::Inside(int32 Id) const
{
    if (Id==OvenRoom) return OvenOrigin;
    if (Id==WideRoom) return Wide->Exit();
    if (Id>=6) return Rooms+FVector(-35000,0,0);
    return Doors[Id].Inside+(Id == 0 ? FVector::ZeroVector : Rooms);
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
    auto* Lodging = World->SpawnActor<AActor>();
    RoomsRoot = NewObject<USceneComponent>(Lodging);
    Lodging->SetRootComponent(RoomsRoot);
    RoomsRoot->RegisterComponent();
    Lodging->SetActorLocation(Rooms);
    auto Part = [Root](const FString& Name) { return Voxel::Add(Root,TEXT("Village/")+Name); };
    BuildRegion(Settlement);
    Voxel::Groves(Root,Crowns);
    Felled.SetNum(Crowns.Num());
    BuildRiver(Root);
    for (const auto& Door : Doors)
    {
        Buildings.Add(Part(Door.Exterior));
        Part(FString(Door.Exterior)+TEXT("Base"));
        if (Door.Interior) Voxel::Add(RoomsRoot,TEXT("Village/")+FString(Door.Interior));
    }
    Voxel::Barriers(Root,TEXT("Village/collision.txt"),[](const FVector& At) { return At.X>-30000; });
    Voxel::Barriers(RoomsRoot,TEXT("Village/collision.txt"),[](const FVector& At) { return At.X<=-30000; });
    check(Plots.Num()==Briar::West);
    for (int I=0; I<Briar::Sites; ++I) UpdateSite(I);
    for (FVector Position : {Doorsteps[3]+FVector(-107,270,211),Doorsteps[5]+FVector(-430,-512,125),Doorsteps[5]+FVector(-430,512,125),
                             FVector(-103,-177,195),FVector(-103,177,195)})
        AddGlow(Root,Position,false,false);
    for (FVector Position : {FVector(-31710,2693,129),FVector(-31725,5968,129),FVector(-31685,12317,129),FVector(-31883,13324,136)})
    {
        auto* Light = NewObject<UPointLightComponent>(Lodging);
        Light->SetupAttachment(RoomsRoot);
        Light->SetRelativeLocation(Position);
        Light->SetIntensity(2300);
        Light->SetLightColor(FLinearColor(1.f,.31f,.08f));
        Light->SetAttenuationRadius(400);
        Light->SetCastShadows(false);
        Light->RegisterComponent();
    }
    for (const auto& Person : Residents)
    {
        const auto* Spot = FindSpot(TEXT("npc"),Person.Key);
        checkf(Spot,TEXT("Nobody knows where %s lives"),Person.Key);
        FVector Start = Square+Spot->At;
        Ground(Start,150);
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        AHeir* Local = World->SpawnActor<AHeir>(Start+FVector(0,0,102),FRotator(0,Spot->Yaw,0),Params);
        check(Local);
        Local->Chore = Person.Tool;
        Local->bTalksBack = true;
        Local->bCreating = false;
        UHeirSave* Clothes = NewObject<UHeirSave>(Local);
        Clothes->Folk = Person.Key;
        Clothes->bUnarmed = true;
        Local->Dress(*Clothes);
        Local->SetActorScale3D(FVector(Person.Scale));
        auto* Move = Local->GetCharacterMovement();
        Move->bRunPhysicsWithNoController = true;
        Move->SetMovementMode(MOVE_Walking);
        Move->MaxWalkSpeed = 145;
        Move->bOrientRotationToMovement = false;
        Local->WorkTime = 2.f+Family.Num()*.7f;
        Family.Add(Local);
    }
}

int32 ACyradilController::NearbyDoor() const
{
    if (Town) return TownDoor();
    if (Wide && Wide->Abroad()) return INDEX_NONE;
    const auto Here = Hero->GetActorLocation();
    if (InOven()) return FVector::Dist2D(Here,OvenOrigin) < 254 ? OvenRoom : INDEX_NONE;
    if (RoomIndex != INDEX_NONE)
        return FVector::Dist2D(Here,Inside(RoomIndex)) < 254 ? RoomIndex : INDEX_NONE;
    int32 Best = INDEX_NONE;
    double Closest = 225;
    auto Try=[&](int32 Id, FVector At, double Bonus = 0) {
        const double Gap = FVector::Dist2D(Here,Square+At)-Bonus;
        if (Gap<Closest) { Closest = Gap; Best = Id; }
    };
    for (int I=0; I<Plots.Num(); ++I)
        if (Look->Village.State.Site[I].Level || I>=Briar::Parcels) Try(6+I,Front(I));
    for (int32 I=0; I<UE_ARRAY_COUNT(Doors); ++I) Try(I,Doorsteps[I]);
    Try(OvenRoom,OvenDoor,15);
    // Somebody standing nearer than the door gets a word first.
    for (const auto& Person : Family)
        if (FVector::Dist2D(Here,Person->GetActorLocation())<FMath::Min(Closest,180.)) return INDEX_NONE;
    return Best;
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
    if (Destination==OvenRoom) ResetOven();
    else if (Destination>=FirstFloor) FurnishFloor(Destination-FirstFloor+1);
    else if (!Outside && Destination>=6) Furnish(Destination-6);
    const FVector Door = Outside ? Square+(InOven() ? OvenDoor : RoomIndex>=6 ? Front(RoomIndex-6) : Doorsteps[RoomIndex]) : Inside(Destination);
    const bool Delving = Destination == OvenRoom;
    const float Step = Outside ? (RoomIndex == 0 ? 205 : 155) : Delving ? -235 : 235;
    auto* Move = Hero->GetCharacterMovement();
    Move->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->SetActorLocationAndRotation(Door+FVector(-Step,0,103),FRotator(0,Delving ? 0 : 180,0),false,nullptr,ETeleportType::TeleportPhysics);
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
    if (!Hero || Hero->bCreating || Dying > 0 || bAway) return;
    if (Hero->IsRiding() && !Prompt().IsEmpty()) Hero->Mount({});
    if (Wide && Wide->Talking())
    {
        Wide->Use();
        return;
    }
    if (Speaker != INDEX_NONE)
    {
        if (RecruitSpeaker!=INDEX_NONE)
        {
            const int Id=RecruitSpeaker, Who=Id-Recruit::First;
            if (Who>=0 && !Look->Village.Band.Joined[Who])
            {
                if (CanJoin(Who))
                {
                    LeaveConversation();
                    Enlist(Who);
                }
                else if (Line++) LeaveConversation();
                else
                {
                    Look->Village.Band.Met[Who]=true;
                    Save();
                    Hero->Nod();
                    SetOverlay(Hud());
                }
                return;
            }
            LeaveConversation();
            if (Look->Party.Remove(Id)) Notice=WorkerName(Id)+TEXT(" returned to patrol");
            else if (Look->Party.Num()<Recruit::Party)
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
    if (StrikeWork() || bBoard || bPlanning || bInventory || bSpellbook || bWorldMap || bTrades || bCourt || bGuild || Station != INDEX_NONE) return;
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
    if (Wide && Wide->Abroad() && Wide->Use()) return;
    if (UseRealms()) return;
    if (InTheWild() && UseReach()) return;
    if (Wide && Wide->Abroad()) return;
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
    if (InOven()) return;
    if (RoomIndex>=6) return UseService();
    if (const int32 Bench=RoomBench(); Bench!=INDEX_NONE) return OpenBench(Bench,true);
    Speaker = NearbyVillager();
    AHeir* Person=nullptr;
    if (Speaker!=INDEX_NONE)
    {
        Person=Family[Speaker];
        if (Speaker<Quest::NeighbourCount && Look->Village.Board.Reach(Quest::Deliver,Speaker))
        {
            Notice=TEXT("Parcel delivered    ·    Return to the mission board");
            NoticeTime=4;
            Save();
        }
    }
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
    if (Wide) Wide->Leave(false);
    Speaker = RecruitSpeaker = INDEX_NONE;
    Hero->bTalking = false;
    SetOverlay(Hud());
}

FString ACyradilController::PlaceName() const
{
    if (Town) return TEXT("Vellmoor");
    if (Wide && Wide->Abroad()) return Wide->PlaceName();
    if (Upstairs()) return FloorName(Upstairs());
    if (InOven()) return TEXT("The Buried Oven");
    if (RoomIndex>=6) return SiteName(RoomIndex-6);
    if (RoomIndex == INDEX_NONE && LastPlace != INDEX_NONE) return Places[LastPlace].Name;
    return RoomIndex == INDEX_NONE ? TEXT("The Vale") : Doors[RoomIndex].Name;
}

FString ACyradilController::ResidentName(int32 Id) const
{
    return Town ? TownName(Id) : Residents[Id].Name;
}

FString ACyradilController::SpeakerName() const
{
    if (Wide && Wide->Talking()) return Wide->SpeakerName();
    if (RecruitSpeaker>=0) return WorkerName(RecruitSpeaker);
    return Town ? TownName(Speaker) : Residents[Speaker].Name;
}

FString ACyradilController::Dialogue() const
{
    if (Wide && Wide->Talking()) return Wide->Dialogue();
    if (RecruitSpeaker>=0)
    {
        const int Who=RecruitSpeaker-Recruit::First;
        if (Who>=0 && !Look->Village.Band.Joined[Who])
        {
            const auto& A=Recruit::Band[Who];
            return UTF8_TO_TCHAR(CanJoin(Who) ? A.Joining : Line || Look->Village.Band.Met[Who] ? A.Asking : A.Greeting);
        }
        if (Look->Party.Contains(RecruitSpeaker)) return TEXT("I’ve got your back. Want me to return to patrol?");
        if (Look->Party.Num()>=Recruit::Party) return TEXT("You’ve got four with you already. Send someone back and I’ll join you.");
        return TEXT("My blade’s sharp and my pack’s ready. Shall I come with you?");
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
    if (Wide && Wide->Abroad())
        if (const auto Text = Wide->Prompt(); !Text.IsEmpty()) return Text;
    if (const FString Word = RealmsPrompt(); !Word.IsEmpty()) return Word;
    if (const auto Reach = Within(); Reach.Kind!=FReach::None) return ReachPrompt(Reach);
    if (Wide && Wide->Abroad()) return {};
    const int32 Door = NearbyDoor();
    if (Door != INDEX_NONE)
    {
        if (Upstairs()) return TEXT("E   Downstairs to ")+FloorName(Upstairs()-1);
        if (InOven()) return TEXT("E   Climb back out");
        if (RoomIndex==INDEX_NONE && Door==OvenRoom) return TEXT("E   Enter The Buried Oven    ·    Level 5-9");
        if (InAnnex()) return TEXT("E   Return to main room");
        if (RoomIndex!=INDEX_NONE) return TEXT("E   Go outside to Briarwell");
        return FString(TEXT("E   Enter "))+(Door>=6 ? SiteName(Door-6) : FString(Doors[Door].Name));
    }
    if (AtStairs()) return TEXT("E   Upstairs to ")+FloorName(Upstairs()+1);
    if (Upstairs()) return AtBed() ? TEXT("E   Rest") : FloorName(Upstairs())+TEXT("   ·   Return to the door to go down");
    if (NearMissionBoard()) return TEXT("E   Inspect mission board");
    if (AtTable()) return TEXT("E   Planning table");
    if (AnnexSite()>=0) return TEXT("E   Enter new wing");
    if (InOven()) return {};
    if (RoomIndex>=6)
    {
        const auto& Site=Look->Village.State.Site[RoomIndex-6];
        if (!Site.Level) return TEXT("E   Inspect ruins");
        if (Site.Kind==Briar::House) return TEXT("E   Rest");
        if (const int32 Bench=RoomBench(); Bench!=INDEX_NONE)
            return FString(TEXT("E   Work at the "))+FString(UTF8_TO_TCHAR(Trades::Stations[Bench])).ToLower();
        return TEXT("E   Visit workstation");
    }
    if (const int32 Bench=RoomBench(); Bench!=INDEX_NONE)
        return FString(TEXT("E   Work at the "))+FString(UTF8_TO_TCHAR(Trades::Stations[Bench])).ToLower();
    const int32 Person = NearbyVillager();
    if (Person != INDEX_NONE) return FString(TEXT("E   Talk to "))+Residents[Person].Name;
    const int Recruit=NearbyRecruit();
    if (Recruit>=0) return TEXT("E   Talk to ")+WorkerName(WalkerIds[Recruit]);
    if (RoomIndex == INDEX_NONE)
    {
        if (Foe) return {};
        const int32 Id = CurrentPlot();
        if (Id == INDEX_NONE) return {};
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
        const auto Offset = Here-Doorsteps[I];
        const bool Behind = Offset.X > Door.HideStart && Offset.X < Door.HideEnd && FMath::Abs(Offset.Y)<Door.HideWidth;
        const bool Replaced=(I==1 && Look->Village.State.Site[Briar::West].Level) || (I==0 && Look->Village.State.Rank());
        Buildings[I]->SetVisibility(!Behind && !Replaced);
    }
    auto Blocks = [Player=Hero->GetActorLocation()](const FBox& Box) {
        return Player.X >= Box.Min.X && Player.X < Box.Max.X+(Box.Max.Z-Player.Z)*.86 &&
            Player.Y >= Box.Min.Y-30 && Player.Y < Box.Max.Y+30;
    };
    for (const auto& Entry : Facades)
    {
        if (Entry.Key>=Briar::Works)
        {
            const int Kind=Briar::WestBridge+Entry.Key-Briar::Works;
            if (Kind!=Briar::Mill && Kind!=Briar::Watchtower && Kind!=Briar::Docks) continue;
            const bool Hide=Blocks(Entry.Value->GetChildComponent(0)->Bounds.GetBox());
            if (Entry.Value->IsVisible()==Hide) Entry.Value->SetVisibility(!Hide,true);
            continue;
        }
        const auto Offset=Here-Front(Entry.Key);
        const int Rank=Look->Village.State.Rank();
        const double Width=FMath::Abs(Offset.Y);
        const bool Hide=Entry.Key==Briar::Guild ?
            Offset.X>950 && ((Width<1060 && Offset.X<2240+Rank/3*280) ||
                (Rank>=5 && Width<1700 && Offset.X<(Rank>=7 ? 1990 : 1720))) :
            Offset.X>590 && Offset.X<1430 && Width<530;
        if (Entry.Value->IsVisible()==Hide) Entry.Value->SetVisibility(!Hide,true);
    }
    auto Shades = [Here](const FTransform& Pose) {
        const auto Gap = Here-Pose.GetLocation();
        const double Size = Pose.GetScale3D().Z;
        return FMath::Abs(Gap.Y)<205*Size && Gap.X>-155*Size && Gap.X<735*Size-Gap.Z*.8;
    };
    for (int32 I=0; I<Crowns.Num(); ++I)
    {
        auto* Batch = Crowns[I].Get();
        for (auto It = Felled[I].CreateIterator(); It; ++It)
        {
            if (Shades(It.Value())) continue;
            Batch->UpdateInstanceTransform(It.Key(),It.Value(),false,true,true);
            It.RemoveCurrent();
        }
        const FBox Search(Here-FVector(1460,380,1600),Here+FVector(320,380,1500));
        for (int32 Id : Batch->GetInstancesOverlappingBox(Search,false))
        {
            FTransform Pose;
            if (Felled[I].Contains(Id) || !Batch->GetInstanceTransform(Id,Pose) || !Shades(Pose)) continue;
            Felled[I].Add(Id,Pose);
            Pose.SetScale3D(FVector(.001));
            Batch->UpdateInstanceTransform(Id,Pose,false,true,true);
        }
    }
    for (const auto& Part : Canopies)
    {
        const bool Hide = Blocks(Part->Bounds.GetBox());
        if (Part->IsVisible()==Hide) Part->SetVisibility(!Hide);
    }
    for (int32 I=0; I<Family.Num(); ++I)
    {
        auto* Local = Family[I].Get();
        const auto& Person = Residents[I];
        const FVector Position = Local->GetActorLocation()-Square;
        const bool Far = FVector::Dist2D(Here,Position)>5500;
        Local->SetActorTickEnabled(!Far);
        Local->GetCharacterMovement()->SetComponentTickEnabled(!Far);
        if (Far) continue;
        const auto& Spot = *FindSpot(TEXT("npc"),Person.Key);
        const FVector Goal = Spot.At+(Local->bReturning ? FVector::ZeroVector : Person.Stroll);
        const bool Nearby = FVector::Dist2D(Here,Position)<226;
        FRotator Facing(0,Local->bReturning ? Person.EndFacing : Spot.Yaw,0);
        Local->Work = NAME_None;
        Local->bTalking = Speaker == I;
        if (Nearby || Person.Stroll.IsZero())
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
            Local->WorkTime = 5.f+I%5;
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
