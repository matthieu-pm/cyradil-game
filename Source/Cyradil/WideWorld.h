#pragma once

#include "CoreMinimal.h"
#include "Materials/MaterialParameterCollection.h"
#include "Tasks/Task.h"
#include "UObject/StrongObjectPtr.h"
#include "Contracts.h"
#include "Town.h"
#include "Trade.h"

class ACyradilController;
class AHeir;
class AMonster;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UPointLightComponent;
class UProceduralMeshComponent;
class UStaticMesh;
struct FHeirItem;

/** What grows, and on what colours, from Nature's table. */
struct FNature
{
    enum EKind { Tree, Bush, Cover, Rock, Node };
    struct FPlant { FString Name; int32 Kind = Cover; double Trunk = 0, Height = 0; bool bGlow = false; };
    struct FGrowth { int32 Plant = 0; double Each = 0, Clump = 0; };
    TArray<FPlant> Plants;
    TArray<FGrowth> Growth[Terra::BiomeCount];
    TArray<FColor> Ground[Terra::BiomeCount], Cliff[Terra::BiomeCount], Shore[Terra::BiomeCount];
    void Read();
};

/** One 48 m square of land, shaped on a worker and shown by the game. */
struct FLandTile
{
    FIntPoint Key = FIntPoint::ZeroValue;
    TArray<FVector> Vertices, Normals;
    TArray<int32> Triangles;
    TArray<FVector2D> Meters, Surface;
    /** Multiples of 16 m kept apart from the rest, since meshes store coordinates in half precision. */
    TArray<FVector2D> Base, WetBase;
    TArray<FColor> Colors;
    TArray<FVector> Wet;
    TArray<int32> WetTriangles;
    TArray<FVector2D> Flow, Stream;
    TArray<TPair<int32,TArray<FTransform>>> Plants;
    TArray<FTransform> Trunks;
    uint64 Shape = 0;
    UE::Tasks::FTask Work;
};

struct FWideWorld
{
    explicit FWideWorld(ACyradilController& InOwner);
    ~FWideWorld();

    /** Follows the hero: shows land and places near them, hides the rest. */
    void Tick(float Delta);
    /** Finishes everything around a spot at once, for arrivals. */
    void Settle(FVector At);

    double Height(FVector At) const;
    /** Metres east and north of the well, from an Unreal position. */
    static FVector2D Meters(FVector At);
    static FVector Spot(double East, double North, double Up);
    /** The place a position belongs to, or INDEX_NONE in open country. */
    int32 PlaceAt(FVector At) const;
    bool InVale(FVector At) const;
    FVector Exit() const { return Door; }

    // What the controller asks whenever the heir is out here, or in one of these rooms.
    bool Abroad() const;
    bool Use();
    FString Prompt() const;
    FString PlaceName() const;
    bool Talking() const { return Talker!=INDEX_NONE; }
    FString SpeakerName() const;
    FString Dialogue() const;
    FString Reply() const;
    /** Ends a conversation. Business opens whatever the talk was leading to. */
    void Leave(bool Business = true);
    /** Forgets the room and people when the heir is put somewhere else. */
    void StepOutside(bool Move);
    void ShowBoard();
    FString Title(int32 Place) const;
    static const TCHAR* RealmName(int32 Realm);
    static const TCHAR* GuildName(int32 Realm);
    Contract::FState& Look() const;
    void Say(const FString& Text, float Seconds = 4);
    /** Counts a kill for the contracts that wanted it. */
    void Slain(int32 Place, bool Leader);
    /** Brings a beaten heir to a town. False when Briarwell should have them. */
    bool Rescue();
    /** Moves the whole world's clocks on, for sleep and journeys. */
    void PassTime(double Seconds);
    /** Shows the map of the world, which visited places can be reached from. */
    void ShowChart();
    /** Puts the heir back where the game was left. */
    void Return();

    Terra::FWorld Land;
    Burg::FKit Kits[Burg::RealmCount], Sites;
    TArray<Burg::FPlan> Plans;
    FNature Nature;

private:
    friend class ACyradilController;
    friend class SWorldChart;
    friend class SGuildMarkers;
    ACyradilController& Owner;
    AActor* Actor = nullptr;
    USceneComponent* Root = nullptr;
    FVector Door = FVector::ZeroVector;

    struct FBox3 { FVector At, Half; };
    struct FRoomSpot { FString Kind; FVector At; float Yaw = 0; };
    struct FPieceInfo { TArray<FBox3> Boxes; TArray<TPair<FVector,FColor>> Lights; TArray<FRoomSpot> Spots; };
    struct FShown
    {
        TSharedPtr<FLandTile> Data;
        UProceduralMeshComponent* Ground = nullptr;
        UProceduralMeshComponent* Water = nullptr;
        TArray<UInstancedStaticMeshComponent*> Plants;
    };
    TMap<FIntPoint,FShown> Tiles;
    TMap<FIntPoint,TSharedPtr<FLandTile>> Coming;
    /** Ground kept clear of plants, in metres: buildings, yards and squares. */
    struct FClear { double X, Y, W, D, Turn; };
    TMap<FIntPoint,TArray<FClear>> Clear;
    struct FField { double X, Y, W, D, Turn; int32 Crop; };
    TMap<FIntPoint,TArray<FField>> Fields;

    TMap<FString,FPieceInfo> Info;
    struct FStanding
    {
        TArray<TPair<FString,TArray<FTransform>>> Waiting;
        TArray<UInstancedStaticMeshComponent*> Parts;
        TArray<TPair<FVector,FColor>> Lights;
        /** Who rules here, and whether their soldiers fight the heir on sight. */
        int32 Ruler = INDEX_NONE;
        bool bFoe = false;
        int32 Troops = 0;
    };
    TMap<int32,FStanding> Standing;
    TArray<UPointLightComponent*> Lamps;
    float LampClock = 0;
    bool bSwimming = false;

    void ReadKits();
    void Reserve();
    static void Shape(const FWideWorld& World, FLandTile& Tile);
    void Show(TSharedPtr<FLandTile> Tile, bool Now);
    void Hide(FShown& Tile);
    void Request(FIntPoint Key);
    void Raise(int32 Place);
    bool Build(int32 Id, FStanding& Place);
    void Raze(FStanding& Place);
    void TickLamps(float Delta);
    void Swim(float Delta);
    void Begin();
    // Towns: people, doors, rooms and boards.
    struct FPerson
    {
        enum ERole { Folk0, Trader, Giver, Member, Master, Keeper, Host, Ruler, Guard } Role = Folk0;
        int32 Place = INDEX_NONE, Mark = 0;
        FString Folk, Name;
        FVector At = FVector::ZeroVector;
        float Yaw = 0;
        bool bRoom = false;
        FName Work;
        float Clock = 0, Pace = 100, Side = .7f, Turn = 1;
        /** Street they walk, and how far along it in metres. */
        int32 Way = INDEX_NONE;
        double Along = 0;
        TArray<FString> Lines;
        TWeakObjectPtr<AHeir> Body;
        /** Soldiers wear their realm's arms, so they are borrowed from the beasts. */
        int32 Species = INDEX_NONE;
        TWeakObjectPtr<AMonster> Trooper;
        bool Here() const { return Body.IsValid() || Trooper.IsValid(); }
    };
    TArray<FPerson> People;
    /** Bodies nobody is using, kept dressed. */
    TMap<FString,TArray<TWeakObjectPtr<AHeir>>> Bodies;
    TMap<FString,float> Sizes;
    TArray<TArray<FString>> Notes;
    int32 Talker = INDEX_NONE, Lore = 0, Around = INDEX_NONE, BoardPlace = INDEX_NONE;
    FString BoardNote;
    float NoteClock = 0;
    struct FVisit
    {
        enum EKind { House, Shop, Inn, Hall, Court } Kind = House;
        int32 Place = INDEX_NONE, Mark = 0, Tag = 0;
        FVector Outside = FVector::ZeroVector;
        TArray<FRoomSpot> Spots;
        TArray<UInstancedStaticMeshComponent*> Parts;
        TArray<UPointLightComponent*> Lights;
    } Visit;
    struct FAct
    {
        enum EKind { None, Door, Leave, Board, Altar, Lore, Chest, Enter, Dock, Bed, Bench, Tunnel, Person, Climb, Casket, Gather } Kind = None;
        int32 Place = INDEX_NONE, Id = 0;
        FVector At = FVector::ZeroVector;
    };
    static constexpr double ChestRegrow = 12*Contract::FState::DayLength;
    static int32 ChestKey(int32 Place, int32 Id) { return Place*1024+Id; }
    FAct Find() const;
    void Populate(int32 Place);
    AHeir* Embody(const FPerson& Who);
    void Dismiss(FPerson& Who);
    void TickPeople(float Delta);
    void Greet(int32 Id);
    void Enter(int32 Place, int32 Mark);
    void StepOut();
    void Arrive(FVector At, float Yaw);
    void Note(float Delta);
    void Rest(int32 Place);
    int32 RoomPrice(int32 Place) const;
    FString ShopTitle(int32 Place, int32 Tag) const;
    void OpenChest(int32 Place, int32 Id);
    void OpenBoard(int32 Place);
    FString JobTitle(const Contract::FJob& J) const;
    FString JobRoad(const Contract::FJob& J) const;
    void Settle(int32 Slot);
    // What the towns hand on to the trades, the realms, the depths and the roads.
    int32 Holding(const Contract::FJob& J) const;
    bool Deliver(const Contract::FJob& J);
    void Credit(int32 Place, int32 Fame);
    void OpenShop();
    struct FStore { int32 Place = INDEX_NONE, Tag = 0, Day = -1; FString Keeper, Note; std::vector<Trade::FOffer> Shelf; };
    TMap<int32,FStore> Counters;
    int32 Counter = INDEX_NONE;
    void Buy(int32 Offer);
    void Sell(int32 Item);
    /** Sets out the soldiers of whoever rules a place: guards in peace, a fight in war. */
    void Arm(int32 Place);
    void TickTroops();
    bool Foes(int32 Place) const;
    void OpenBench();
    void OpenChapter(int32 Place);
    void OpenCourt(int32 Place);
    void Descend(int32 Place, int32 Tag);
    void OpenPassage(int32 Place);

    // Ways across the world: tunnels, ships, journeys and the map.
    struct FLink { bool bSea = false; int32 End[2] = {}; FString Name; };
    TArray<FLink> Links;
    struct FPassage { int32 To = 0, Fare = 0; double Seconds = 0; FVector2D Pier; FString Ship; };
    struct FTrip { float Clock = 0; int32 Place = INDEX_NONE; FVector2D At = FVector2D::ZeroVector; double Seconds = 0; FString Text; } Trip;
    struct FChart { FVector2D Center = FVector2D::ZeroVector; double Zoom = 0; int32 Picked = INDEX_NONE, Goal = INDEX_NONE; } Chart;
    TArray<FColor> Sheet;
    UE::Tasks::FTask Sketch;
    void Dig();
    void Draw();
    void Crawl(int32 Place, int32 Link);
    FString TunnelTo(int32 Place, int32 Link) const;
    TArray<FPassage> Sailings(int32 Port) const;
    /** Why the heir cannot set out right now, or nothing. */
    FString Stuck() const;
    bool Hunted() const;
    void Depart(int32 Place, FVector2D At, double Seconds, const FString& Text);
    void TickTrip(float Delta);
    void SetDown(int32 Place, FVector2D At);
    FVector2D Way(int32 Place) const;
    FVector2D Whereabouts() const;
    double Trek(int32 Place) const;
    int32 Holder(int32 Place) const;
    int32 Errand(const Contract::FJob& J) const;
    bool OnChart(int32 Place) const;

    // The wilds: beasts, things to gather and what lies underground.
    static constexpr int32 Roamer = 100000;
    struct FGrowing
    {
        int32 Key = 0;
        /** Row of Contract::Grown. */
        int32 Kind = 0, Level = 1, Place = INDEX_NONE;
        FIntPoint Tile = FIntPoint::ZeroValue;
        FVector At = FVector::ZeroVector;
        UInstancedStaticMeshComponent* Body = nullptr;
        UInstancedStaticMeshComponent* Shine = nullptr;
        bool bBelow = false;
        bool bGlint = false;
        USceneComponent* Spark = nullptr;
    };
    TArray<FGrowing> Growing;
    /** Row of a shoal, which has no row in Contract::Grown. */
    static constexpr int32 Fish = -1;
    static FString Resource(int32 Kind);
    void Sparkle(FGrowing& Node, bool Glint);
    struct FCasket { int32 Key, Grade; FVector At; UInstancedStaticMeshComponent* Lid = nullptr; };
    struct FDelve
    {
        int32 Place = INDEX_NONE;
        FVector Outside = FVector::ZeroVector, Entry = FVector::ZeroVector, Safe = FVector::ZeroVector;
        TArray<UInstancedStaticMeshComponent*> Parts, Tall, Spikes;
        TArray<TPair<FVector,FColor>> Lights;
        TArray<FVector> Rooms;
        TArray<FCasket> Chests;
        float Clock = 0, Hurt = 0;
    } Down;
    float WildClock = 0;
    int32 Danger(double E, double N, std::uint32_t Roll) const;
    FString Tally(int32 Place) const;
    void Lair(int32 Species, int32 Level, FVector At, int32 Place, bool Leader, bool Below);
    FVector Open(FVector Want, float Girth) const;
    /** The nearest free standing room that leaves the way in from the door clear. */
    FVector Aside(FVector Want) const;
    void Stock(int32 Place);
    void Empty(int32 Place, bool Below);
    void Grow(int32 Key, int32 Kind, double E, double N, int32 Level, int32 Place, FIntPoint Tile = FIntPoint::ZeroValue);
    void Pluck(int32 Id);
    void Scatter(FIntPoint Tile, bool Wet);
    void Harvest(int32 Id);
    void Spill(FVector At, int32 Level, int32 Grade);
    void OpenCasket(int32 Id);
    void Surface();
    void ClimbOut();
    void TickWilds(float Delta);
    void TickDelve(float Delta);
    void Visiting(int32 Place);
    UInstancedStaticMeshComponent* Batch(UStaticMesh* Form, const TArray<FTransform>& Poses, FVector At, bool Solid, double Far);

    TStrongObjectPtr<class UMaterialParameterCollection> Weather;
    TMap<FString,UStaticMesh*> Meshes;
    UStaticMesh* Mesh(const FString& Name, const TCHAR* Material);
    UStaticMesh* Block = nullptr;
    static UMaterialInterface* Paint(const TCHAR* Name);
};
