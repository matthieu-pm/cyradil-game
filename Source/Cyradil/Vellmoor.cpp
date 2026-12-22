#include "Cyradil.h"
#include "GuildLayout.h"
#include "Trade.h"
#include "Voxel.h"
#include "Stores.h"
#include "WideWorld.h"
#include "Algo/IndexOf.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "Widgets/Layout/SScrollBox.h"
#if !UE_BUILD_SHIPPING
#include "UnrealClient.h"
#endif

namespace
{
const FString VellmoorFolder = TEXT("Vellmoor");
constexpr float Feet = 102;
/** Townsfolk farther than this from the heir stand still and skip animation. */
constexpr float Awake = 5200;
/** Steps on the hill track and cathedral stairs are up to 40 cm. */
constexpr float Climb = 45;

/** A building the heir can enter, the room it opens into and its name on the prompt. */
struct FTownDoor
{
    const TCHAR* Building;
    const TCHAR* Room;
    const TCHAR* Title;
    int32 Shop;
};

const FTownDoor TownDoors[] = {
    {TEXT("GuildHall"),TEXT("GuildRoom"),TEXT("the Tidewardens' guildhall"),INDEX_NONE},
    {TEXT("Tavern"),TEXT("TavernRoom"),TEXT("the Drowned Lantern"),INDEX_NONE},
    {TEXT("Cathedral"),TEXT("CathedralRoom"),TEXT("the Cathedral of Saint Vell"),INDEX_NONE},
    {TEXT("Apothecary"),TEXT("ApothecaryRoom"),TEXT("Hollin's Apothecary"),Trade::Apothecary},
    {TEXT("Armory"),TEXT("ArmoryRoom"),TEXT("Brask & Daughters, armourers"),Trade::Armory},
    {TEXT("TradingPost"),TEXT("TradingRoom"),TEXT("the Vellmoor Trading Post"),Trade::TradingPost},
    {TEXT("Warehouse"),TEXT("ImporterRoom"),TEXT("Saltmarsh Imports"),Trade::Importer},
};

/** What townsfolk say, three lines each. */
const TCHAR* const Lines[][3] = {
    // 0 guards
    {TEXT("Keep your blade sheathed inside the walls and we'll get along."),
     TEXT("Gate closes at the ninth bell. After that it's the ferryman or the moat."),
     TEXT("The Tidewardens pay half our wages. Don't tell the council I said so.")},
    // 1 porters and dockhands
    {TEXT("Salt from the barges, cloth from the south, and my back carries all of it."),
     TEXT("Three ships in since morning. The importer pays by the crate, not by the hour."),
     TEXT("If you're not lifting, you're in the way. Kindly.")},
    // 2 market stalls
    {TEXT("Fresh from the hill farms this morning. Squeeze it, I don't mind."),
     TEXT("Two coppers less than the stall across the square, and twice as honest."),
     TEXT("The fountain draws the crowd. I just stand where the crowd stops.")},
    // 3 shoppers
    {TEXT("Onions, thread, a new wick for the lamp... I've forgotten the fourth thing."),
     TEXT("Prices go up every time a Tidewarden walks past. Coincidence, surely."),
     TEXT("If you want a real bargain, wait until the bells. The stalls hate carrying stock home.")},
    // 4 Tidewardens members
    {TEXT("You're not one of ours. Contracts here are for members."),
     TEXT("We cleared the cistern under Tanners' Lane last month. Six of us went down, six came up."),
     TEXT("Ysolde keeps the board full. Lantern guilds from the north keep sniffing around it.")},
    // 5 tavern patrons
    {TEXT("The Drowned Lantern pours the only ale that tastes of nothing bad."),
     TEXT("A sailor swore he saw lights under the lake last night. Third time this month."),
     TEXT("Sit, stranger. The bard's working up to the song about the bell.")},
    // 6 worshippers
    {TEXT("Saint Vell kept the water out for three hundred years. We keep the candles lit."),
     TEXT("The black spires were tarred after the great fire. Nobody wanted to scrub them white again."),
     TEXT("Speak softly. The choir sleeps in the north tower.")},
    // 7 fishers and hamlet folk
    {TEXT("We live across the river so the town can't tax our nets."),
     TEXT("The island has the best eel holes. Don't tell the importer."),
     TEXT("When the bridge lamps go out, the fish come up to look for them.")},
    // 8 hill folk and woodcutters
    {TEXT("Mind the switchbacks. The track's steep but it's honest."),
     TEXT("Every beam in those red roofs came down this hill on a sledge."),
     TEXT("From the clearing you can count the ships before the harbourmaster does.")},
    // 9 travellers
    {TEXT("First time through Vellmoor? Look up. Everyone does."),
     TEXT("I walked from the south road. The cathedral spires show long before the walls do."),
     TEXT("They say the guild here doesn't take outsiders. I'm here for the ale anyway.")},
};

struct FFolk
{
    const TCHAR* Name;
    /** A spot to stand at, or a route to walk back and forth. */
    const TCHAR* Place;
    int32 Style;
    /** Vellmoor tool carried in the right hand, without the "Tool" prefix. */
    const TCHAR* Tool = nullptr;
    /** Clip looped while standing. */
    const TCHAR* Work = nullptr;
    int32 Say = 3;
    int32 Shop = INDEX_NONE;
    bool bArmed = false;
    /** Route point to start from. */
    int32 Start = 0;
    const TCHAR* Own[3] = {};
};

const FFolk Folk[] = {
    // Shopkeepers.
    {TEXT("Hollin"),TEXT("ApothecaryRoom.keeper"),11,TEXT("Ledger"),nullptr,3,Trade::Apothecary},
    {TEXT("Brask"),TEXT("ArmoryRoom.keeper"),23,TEXT("Hammer"),nullptr,3,Trade::Armory},
    {TEXT("Odile"),TEXT("TradingRoom.keeper"),31,TEXT("Ledger"),nullptr,3,Trade::TradingPost},
    {TEXT("Captain Merrow"),TEXT("ImporterRoom.keeper"),44,nullptr,nullptr,3,Trade::Importer},
    {TEXT("Wenna"),TEXT("ApothecaryRoom.customer"),13,TEXT("Basket"),TEXT("Talk"),3},
    {TEXT("Jory"),TEXT("ArmoryRoom.customer"),27,nullptr,TEXT("Talk"),4,INDEX_NONE,true},
    {TEXT("Bertil"),TEXT("TradingRoom.customer"),35,TEXT("Sack"),TEXT("Talk"),1},
    {TEXT("Nell"),TEXT("ImporterRoom.customer"),40,nullptr,TEXT("Talk"),9},
    // The Tidewardens' guildhall.
    {TEXT("Guildmaster Ysolde"),TEXT("GuildRoom.master"),62,nullptr,nullptr,4,INDEX_NONE,false,0,
        {TEXT("Ysolde Varn. I run the Tidewardens, and the Tidewardens run this harbour."),
         TEXT("Every contract on that board is spoken for. We've forty sworn members and a waiting list."),
         TEXT("Build your own guild, wanderer. When it's worth fearing, come back and we'll talk.")}},
    {TEXT("Pell the clerk"),TEXT("GuildRoom.clerk"),17,TEXT("Ledger"),nullptr,4,INDEX_NONE,false,0,
        {TEXT("Names, dates, payouts. If it isn't in my ledger, it never happened."),
         TEXT("Corin's crew came back from the barge escort with two hundred gold and one less boot."),
         TEXT("Outsiders can read the board. Reading is free. Signing is not.")}},
    {TEXT("Corin"),TEXT("GuildRoom.spar0"),51,nullptr,TEXT("Sword1"),4,INDEX_NONE,true},
    {TEXT("Bree"),TEXT("GuildRoom.spar1"),58,nullptr,TEXT("Sword3"),4,INDEX_NONE,true},
    {TEXT("Tamsin"),TEXT("GuildRoom.report"),66,nullptr,TEXT("Talk"),4},
    {TEXT("Hask"),TEXT("GuildRoom.bench0"),70,TEXT("Mug"),TEXT("Talk"),4},
    {TEXT("Odo"),TEXT("GuildRoom.bench1"),74,TEXT("Mug"),nullptr,4},
    {TEXT("Lira"),TEXT("GuildRoom.bench2"),77,nullptr,TEXT("Talk"),4},
    {TEXT("Fenwick"),TEXT("GuildRoom.bench3"),81,nullptr,nullptr,4},
    {TEXT("Sable"),TEXT("GuildRoom.west"),85,nullptr,nullptr,4,INDEX_NONE,true},
    {TEXT("Garrow"),TEXT("GuildRoom.east"),88,nullptr,nullptr,4,INDEX_NONE,true},
    {TEXT("Ama"),TEXT("GuildRoom.hearth"),92,nullptr,TEXT("Kneel"),4},
    {TEXT("Teodor"),TEXT("GuildRoom.desk"),95,TEXT("Ledger"),TEXT("Talk"),4},
    // The Drowned Lantern.
    {TEXT("Marta the keeper"),TEXT("TavernRoom.keeper"),101,TEXT("Mug"),nullptr,5,INDEX_NONE,false,0,
        {TEXT("Ale's two coppers, stew's three, and the gossip comes free."),
         TEXT("The Tidewardens drink in the back. Don't take their table, even when it's empty."),
         TEXT("Rooms upstairs are full until the salt fleet sails.")}},
    {TEXT("Rook"),TEXT("TavernRoom.bard"),105,nullptr,TEXT("Talk"),5,INDEX_NONE,false,0,
        {TEXT("Requests are a copper. Silence is a silver."),
         TEXT("This next one's about the bell that rang under the lake for forty days."),
         TEXT("If you've a tale worth singing, I'm buying the next round.")}},
    {TEXT("Gully"),TEXT("TavernRoom.bar"),108,TEXT("Mug"),TEXT("Talk"),5},
    {TEXT("Ines"),TEXT("TavernRoom.seat0"),111,TEXT("Mug"),TEXT("Talk"),5},
    {TEXT("Petra"),TEXT("TavernRoom.seat1"),114,TEXT("Mug"),nullptr,5},
    {TEXT("Bram"),TEXT("TavernRoom.seat2"),117,TEXT("Mug"),TEXT("Talk"),1},
    {TEXT("Sorrel"),TEXT("TavernRoom.seat3"),121,TEXT("Mug"),nullptr,9},
    {TEXT("Dace"),TEXT("TavernRoom.seat5"),124,TEXT("Mug"),TEXT("Talk"),4},
    {TEXT("Lotte"),TEXT("barmaid"),127,TEXT("Mug"),nullptr,5},
    // The Cathedral of Saint Vell.
    {TEXT("Mother Aveline"),TEXT("CathedralRoom.altar"),131,TEXT("Ledger"),TEXT("Talk"),6,INDEX_NONE,false,0,
        {TEXT("Welcome to Saint Vell's house. Leave your worries at the font and your boots on."),
         TEXT("The rose window was cut from glass the sea gave back after the flood."),
         TEXT("The Tidewardens tithe well. The poor of Tanners' Lane tithe better, for what they have.")}},
    {TEXT("Brother Anselm"),TEXT("monk"),134,TEXT("Lantern"),nullptr,6},
    {TEXT("Ottilie"),TEXT("CathedralRoom.pew0"),137,nullptr,TEXT("Kneel"),6},
    {TEXT("Harl"),TEXT("CathedralRoom.pew1"),141,nullptr,TEXT("Kneel"),6},
    {TEXT("Mabyn"),TEXT("CathedralRoom.pew3"),144,nullptr,TEXT("Kneel"),6},
    {TEXT("Cass"),TEXT("CathedralRoom.pew4"),147,nullptr,TEXT("Kneel"),6},
    {TEXT("Ewan"),TEXT("CathedralRoom.pew5"),151,nullptr,nullptr,6},
    // The market square.
    {TEXT("Ruth"),TEXT("stall0.keeper"),201,nullptr,TEXT("Talk"),2},
    {TEXT("Aldo"),TEXT("stall1.keeper"),204,nullptr,nullptr,2},
    {TEXT("Mirelle"),TEXT("stall2.keeper"),207,nullptr,TEXT("Talk"),2},
    {TEXT("Gus"),TEXT("stall3.keeper"),211,nullptr,nullptr,2},
    {TEXT("Yara"),TEXT("stall4.keeper"),214,nullptr,TEXT("Talk"),2},
    {TEXT("Tobin"),TEXT("stall5.keeper"),217,nullptr,nullptr,2},
    {TEXT("Agnes"),TEXT("plaza.sw"),221,TEXT("Basket"),TEXT("Talk"),3},
    {TEXT("Wim"),TEXT("plaza.se"),224,TEXT("Basket"),nullptr,3},
    {TEXT("Della"),TEXT("plaza.nw"),227,TEXT("Sack"),TEXT("Talk"),3},
    {TEXT("Kit"),TEXT("fountain"),231,TEXT("Basket"),TEXT("Draw"),3},
    {TEXT("Hob"),TEXT("board.out"),234,nullptr,nullptr,9},
    {TEXT("Fen"),TEXT("board.out2"),237,nullptr,TEXT("Talk"),4,INDEX_NONE,true},
    {TEXT("Rosamund"),TEXT("guild.chat0"),241,nullptr,TEXT("Talk"),4},
    {TEXT("Ulric"),TEXT("guild.chat1"),244,nullptr,nullptr,4,INDEX_NONE,true},
    {TEXT("Pim"),TEXT("terrace0.a"),247,TEXT("Mug"),TEXT("Talk"),5},
    {TEXT("Sorcha"),TEXT("terrace0.b"),251,TEXT("Mug"),nullptr,5},
    {TEXT("Jem"),TEXT("terrace1.a"),254,TEXT("Mug"),nullptr,5},
    {TEXT("Vera"),TEXT("terrace1.b"),257,TEXT("Mug"),TEXT("Talk"),5},
    {TEXT("Smith Halvard"),TEXT("smith"),261,TEXT("Hammer"),TEXT("Hammer"),1,INDEX_NONE,false,0,
        {TEXT("Brask sells it, I hammer it. She takes the credit and I take the burns."),
         TEXT("Half the Tidewardens' blades came off this anvil."),
         TEXT("Bring me iron bands from the goblin camps and I'll make you something worth the walk.")}},
    // The walls and gates.
    {TEXT("Sergeant Wyck"),TEXT("gate.s.guard0"),301,nullptr,nullptr,0,INDEX_NONE,true},
    {TEXT("Guard Ione"),TEXT("gate.s.guard1"),304,nullptr,nullptr,0,INDEX_NONE,true},
    {TEXT("Guard Tull"),TEXT("patrol0"),307,TEXT("Lantern"),nullptr,0,INDEX_NONE,true},
    {TEXT("Guard Marro"),TEXT("patrol0"),311,nullptr,nullptr,0,INDEX_NONE,true,4},
    {TEXT("Guard Sefa"),TEXT("patrol1"),314,TEXT("Lantern"),nullptr,0,INDEX_NONE,true},
    {TEXT("Guard Bastian"),TEXT("patrol1"),317,nullptr,nullptr,0,INDEX_NONE,true,3},
    // People going about the town.
    {TEXT("Hedda"),TEXT("shopper0"),321,TEXT("Basket"),nullptr,3},
    {TEXT("Milo"),TEXT("shopper1"),324,TEXT("Basket"),nullptr,3,INDEX_NONE,false,2},
    {TEXT("Clem"),TEXT("shopper2"),327,TEXT("Sack"),nullptr,3},
    {TEXT("Ottie"),TEXT("shopper2"),331,TEXT("Basket"),nullptr,3,INDEX_NONE,false,4},
    {TEXT("Ada"),TEXT("water"),334,TEXT("Basket"),nullptr,3},
    {TEXT("Vance"),TEXT("adventurers"),337,nullptr,nullptr,4,INDEX_NONE,true},
    {TEXT("Kestra"),TEXT("adventurers"),341,nullptr,nullptr,4,INDEX_NONE,true,1},
    {TEXT("Dunmore"),TEXT("adventurers"),344,nullptr,nullptr,4,INDEX_NONE,true,5},
    {TEXT("Lamplighter Ebb"),TEXT("lamplighter"),347,TEXT("Lantern"),nullptr,3,INDEX_NONE,false,0,
        {TEXT("Two hundred lamps inside the walls, and every one wants oil before the bells."),
         TEXT("The bridges first. Sailors steer by them."),
         TEXT("When I was a boy, the town went dark for a whole winter. Never again.")}},
    {TEXT("Sister Maud"),TEXT("pilgrim"),351,TEXT("Lantern"),nullptr,6},
    {TEXT("Pilgrim Osk"),TEXT("pilgrim"),354,TEXT("Sack"),nullptr,9,INDEX_NONE,false,5},
    {TEXT("Traveller Ilse"),TEXT("traveller"),357,TEXT("Sack"),nullptr,9},
    {TEXT("Traveller Bo"),TEXT("traveller"),361,TEXT("Sack"),nullptr,9,INDEX_NONE,false,4},
    {TEXT("Carter Rudd"),TEXT("carter"),364,TEXT("Crate"),nullptr,1},
    // The harbour.
    {TEXT("Joss"),TEXT("porter0"),401,TEXT("Crate"),nullptr,1},
    {TEXT("Marek"),TEXT("porter1"),404,TEXT("Sack"),nullptr,1,INDEX_NONE,false,2},
    {TEXT("Tilde"),TEXT("porter2"),407,TEXT("Crate"),nullptr,1,INDEX_NONE,false,1},
    {TEXT("Ned"),TEXT("dockhand"),411,TEXT("Crate"),nullptr,1},
    {TEXT("Sully"),TEXT("dockhand"),414,TEXT("Fish"),nullptr,1,INDEX_NONE,false,3},
    {TEXT("Fishwife Gert"),TEXT("fish.keeper"),417,TEXT("Fish"),TEXT("Talk"),7},
    {TEXT("Arno"),TEXT("quay0"),421,nullptr,TEXT("Kneel"),1},
    {TEXT("Lisbet"),TEXT("quay1"),424,TEXT("Ledger"),nullptr,1},
    {TEXT("Corm"),TEXT("quay2"),427,nullptr,TEXT("Kneel"),1},
    {TEXT("Old Ferrin"),TEXT("pier0.end"),431,TEXT("Fish"),TEXT("Kneel"),7},
    {TEXT("Dilly"),TEXT("pier2.end"),434,TEXT("Fish"),nullptr,7},
    // Outside the walls.
    {TEXT("Fisher Rhun"),TEXT("fisher"),501,TEXT("Fish"),nullptr,7},
    {TEXT("Hamlet wife Senna"),TEXT("hamlet.n"),504,TEXT("Basket"),TEXT("Harvest"),7},
    {TEXT("Ulla"),TEXT("hamlet.s"),507,nullptr,TEXT("Plant"),7},
    {TEXT("Woodcutter Garm"),TEXT("woodcutter"),511,TEXT("Hammer"),nullptr,8},
    {TEXT("Ilka"),TEXT("woodpile"),514,TEXT("Hammer"),TEXT("Hammer"),8},
    {TEXT("Hillwife Bette"),TEXT("hillhome0"),517,nullptr,TEXT("Water"),8},
    {TEXT("Tomas"),TEXT("hillhome1"),521,nullptr,TEXT("Plant"),8},
    {TEXT("Hillman Orrin"),TEXT("hillfolk"),524,TEXT("Basket"),nullptr,8},
    {TEXT("Grandmother Yew"),TEXT("hillhome2"),527,nullptr,TEXT("Harvest"),8},
};

/** The Tidewardens' contracts: title, reward and who holds it. */
const TCHAR* const Contracts[][3] = {
    {TEXT("Raise the drowned bell from the west river"),TEXT("120 gold"),TEXT("Taken by Corin's crew")},
    {TEXT("Escort the salt barge to Kestrel Point"),TEXT("200 gold"),TEXT("Taken by Tamsin")},
    {TEXT("Wolves above the woodcutters' clearing"),TEXT("90 gold"),TEXT("Taken by Bree")},
    {TEXT("Find Saltmarsh Imports' missing crate"),TEXT("60 gold"),TEXT("Taken by Hask & Odo")},
    {TEXT("Night watch on the cathedral terrace"),TEXT("45 gold a week"),TEXT("Members only")},
    {TEXT("Clear the old cistern under Tanners' Lane"),TEXT("150 gold"),TEXT("Completed")},
    {TEXT("Chart the north ridge track"),TEXT("75 gold"),TEXT("Members only")},
};
}

struct FVellmoor
{
    struct FSpot
    {
        FVector At = FVector::ZeroVector;
        float Yaw = 0;
    };
    struct FPerson
    {
        TArray<FSpot> Path;
        int32 Next = 0;
        int32 Direction = 1;
        float Wait = 0;
        float Stuck = 0;
        bool bIndoors = false;
    };
    TMap<FString,FSpot> Spots;
    TMap<FString,TArray<FString>> Routes;
    TArray<UProceduralMeshComponent*> Occluders;
    TArray<FBox> Shapes;
    TMap<UInstancedStaticMeshComponent*,TArray<float>> Scales;
    TArray<FPerson> People;
    /** The door the heir went in by, or INDEX_NONE outdoors. */
    int32 Room = INDEX_NONE;
    std::vector<Trade::FOffer> Stock[Trade::ShopCount];
    FString ShopNote;
    USceneComponent* Ship = nullptr;
    TArray<FVector> Sail;
    float ShipTravel = 0;
    TArray<USceneComponent*> Gulls;
    TArray<FVector> SmokeStart;

    FSpot Spot(const FString& Name) const
    {
        const auto* Found = Spots.Find(Name);
        checkf(Found,TEXT("Vellmoor has no spot %s"),*Name);
        return *Found;
    }

    void Load()
    {
        TArray<FString> Rows;
        FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Vellmoor/places.txt")));
        for (const auto& Row : Rows)
        {
            TArray<FString> Words;
            Row.ParseIntoArrayWS(Words);
            if (Words.Num() == 6 && Words[0] == TEXT("spot"))
                Spots.Add(Words[1],{FVector(FCString::Atod(*Words[2]),FCString::Atod(*Words[3]),FCString::Atod(*Words[4])),
                    float(FCString::Atod(*Words[5]))});
            else if (Words.Num() > 2 && Words[0] == TEXT("route"))
                Routes.Add(Words[1],TArray<FString>(Words.GetData()+2,Words.Num()-2));
        }
    }

    static bool Indoors(const FVector& At) { return At.X < -30000; }
};

void ACyradilController::BeginVellmoor()
{
    auto* World = GetWorld();
    Town = MakeShared<FVellmoor>();
    auto& City = *Town;
    City.Load();
    USceneComponent* Root = Stage;
    auto* Glow = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow"));

    TArray<FString> Files;
    IFileManager::Get().FindFiles(Files,*(FPaths::ProjectContentDir()/TEXT("Voxels/Vellmoor/Ground*.vxm")),true,false);
    for (const auto& File : Files)
        Voxel::Add(Root,VellmoorFolder/FPaths::GetBaseFilename(File),FVector::ZeroVector,FColor::White,true);
    Voxel::Add(Root,VellmoorFolder/TEXT("Dressing"));
    auto* Surface = Voxel::Add(Root,VellmoorFolder/TEXT("Water"));
    Surface->SetCastShadow(false);
    auto* River = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_River.M_River"));
    if (ensure(River && Surface->GetNumSections()))
    {
        FProcMeshSection Section = *Surface->GetProcMeshSection(0);
        for (auto& Vertex : Section.ProcVertexBuffer)
            Vertex.UV0 = FVector2D(Vertex.Position.X,Vertex.Position.Y)*.01;
        Surface->SetProcMeshSection(0,Section);
        Surface->CreateDynamicMaterialInstance(0,River)->SetScalarParameterValue(TEXT("Dusk"),1.f);
    }

    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Vellmoor/map.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> Fields;
        if (Row.ParseIntoArrayWS(Fields) != 6) continue;
        const FString& Flags = Fields[5];
        const FVector At(FCString::Atod(*Fields[1]),FCString::Atod(*Fields[2]),FCString::Atod(*Fields[3]));
        auto* Mesh = Voxel::Add(Root,Fields[0],At,FColor::White,Flags.Contains(TEXT("w")));
        Mesh->SetRelativeRotation(FRotator(0,FCString::Atod(*Fields[4]),0));
        if (Flags.Contains(TEXT("g")))
        {
            auto* Pane = Voxel::Add(Mesh,Fields[0]+TEXT("Glow"));
            Pane->SetMaterial(0,Glow);
            Pane->SetCastShadow(false);
        }
        if (Flags.Contains(TEXT("o"))) City.Occluders.Add(Mesh);
    }
    Voxel::Barriers(Root,VellmoorFolder/TEXT("collision.txt"));
    Voxel::Groves(Root,Crowns,VellmoorFolder);
    for (auto& Batch : Crowns)
    {
        auto& Scales = City.Scales.Add(Batch.Get());
        for (int32 I=0; I<Batch->GetInstanceCount(); ++I)
        {
            FTransform Pose;
            Batch->GetInstanceTransform(I,Pose);
            Scales.Add(Pose.GetScale3D().Z);
        }
    }

    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Vellmoor/lights.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> Fields;
        if (Row.ParseIntoArrayWS(Fields) != 6) continue;
        auto* Light = NewObject<UPointLightComponent>(Root->GetOwner());
        Light->SetupAttachment(Root);
        Light->SetRelativeLocation(FVector(FCString::Atod(*Fields[0]),FCString::Atod(*Fields[1]),FCString::Atod(*Fields[2])));
        Light->SetAttenuationRadius(FCString::Atod(*Fields[3]));
        Light->SetLightColor(FLinearColor::FromSRGBColor(FColor::FromHex(Fields[4])));
        Light->SetIntensity(FCString::Atod(*Fields[5]));
        Light->SetCastShadows(false);
        Light->RegisterComponent();
    }

    // Dusk: a low pink sun from the south-west, rose haze and warm windows.
    auto* Sun = NewObject<UDirectionalLightComponent>(Root->GetOwner());
    Sun->SetupAttachment(Root);
    Sun->SetRelativeRotation(FRotator(-24,-27,0));
    Sun->SetIntensity(2.2f);
    Sun->SetLightColor(FLinearColor(1.f,.36f,.46f));
    Sun->RegisterComponent();
    auto* Haze = NewObject<UExponentialHeightFogComponent>(Root->GetOwner());
    Haze->SetupAttachment(Root);
    Haze->SetFogInscatteringColor(FLinearColor(.55f,.21f,.31f));
    Haze->SetFogDensity(.015f);
    Haze->SetFogHeightFalloff(.0012f);
    Haze->SetStartDistance(2600);
    Haze->RegisterComponent();
    if (auto* Grade = World->SpawnActor<APostProcessVolume>())
    {
        Grade->bUnbound = true;
        Grade->Settings.bOverride_AutoExposureBias = true;
        Grade->Settings.AutoExposureBias = .22f;
        Grade->Settings.bOverride_ColorOffset = true;
        Grade->Settings.ColorOffset = FVector4(.018f,.002f,.009f,0.f);
        Grade->Settings.bOverride_BloomIntensity = true;
        Grade->Settings.BloomIntensity = 1.15f;
        Grade->Settings.bOverride_WhiteTemp = true;
        Grade->Settings.WhiteTemp = 5600;
    }

    // A cutter tacks around the harbour while gulls wheel overhead.
    for (int32 I=0; I<10; ++I) City.Sail.Add(City.Spot(FString::Printf(TEXT("sail%d"),I)).At);
    City.Ship = Voxel::Add(Root,TEXT("Harbor/PearlCutter"),City.Sail[0]+FVector(0,0,8));
    for (int32 I=0; I<6; ++I)
        City.Gulls.Add(Voxel::Add(Root,TEXT("Harbor/HerringGull")));

    FActorSpawnParameters Clear;
    Clear.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
    Hero = World->SpawnActor<AHeir>(City.Spot(TEXT("gate.s.out")).At+FVector(0,0,Feet+2),FRotator::ZeroRotator,Clear);
    check(Hero);
    Hero->InitAttackEffects(Root);
    Possess(Hero);
    SetViewTarget(Hero);
    Hero->GetCharacterMovement()->MaxStepHeight = Climb;
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSmoke"))) Slot = TEXT("CyradilSmoke");
#endif

    // A wanderer with a purse and a pack of things to sell. Save() skips them, so real heirs stay untouched.
    Look = NewObject<UHeirSave>(this);
    Look->HeirName = TEXT("Wanderer");
    Look->StartKit();
    Look->Gold = 300;
    Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::GoblinTooth,6)));
    Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::IronBand,1)));
    Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::WolfPelt,2)));
    Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::AlphaPelt,1)));
    Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Potion,Loot::Minor,1)));
    // Two light spare pieces to sell, so the pack stays under the starting carry limit.
    Loot::FRandom Random(1187);
    for (int32 Rarity : {int32(Loot::Uncommon),int32(Loot::Rare)})
    {
        Loot::FItem Spare = Loot::RollGear(Random,Rarity);
        while (Spare.Weight() > 12) Spare = Loot::RollGear(Random,Rarity);
        Look->Add(FHeirItem::From(Spare));
    }
    Look->Validate();
    Look->SelectAppearance(Look->Appearance);
    bHasSave = false;
    RoomIndex = INDEX_NONE;
    Hero->bCreating = false;
    Hero->bOutside = true;
    Hero->Dress(*Look);
    Health = Look->Effective().MaxHealth();
    Resources = {};

    for (int32 I=0; I<UE_ARRAY_COUNT(Folk); ++I)
    {
        const auto& Who = Folk[I];
        FVellmoor::FPerson Person;
        if (const auto* Route = City.Routes.Find(Who.Place))
            for (const auto& Name : *Route) Person.Path.Add(City.Spot(Name));
        else Person.Path.Add(City.Spot(Who.Place));
        Person.Next = Who.Start % Person.Path.Num();
        Person.bIndoors = FVellmoor::Indoors(Person.Path[0].At);
        const auto& Start = Person.Path[Person.Next];
        FActorSpawnParameters Placement;
        Placement.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
        AHeir* Local = World->SpawnActor<AHeir>(Start.At+FVector(0,0,Feet+2),FRotator(0,Start.Yaw,0),Placement);
        check(Local);
        Local->bCreating = false;
        Local->bTalksBack = true;
        UHeirSave* Clothes = NewObject<UHeirSave>(Local);
        const int32 Style = Who.Style;
        Clothes->Appearance = Style%3 == 2 ? 4 : 3;
        Clothes->Body = (Style/3)%2;
        Clothes->Coat = (Style*7+3)%Training::TorsoCount;
        Clothes->Hood = Style%4 == 0 ? (Style*5)%Training::HeadCount : Training::NoHead;
        Clothes->Cloak = Style%5 == 1 ? (Style*3)%Training::CapeCount : Training::NoCape;
        Clothes->Gloves = Style%Training::HandsCount;
        Clothes->Boots = (Style*3)%Training::FeetCount;
        if (Who.bArmed)
        {
            Clothes->Job = Training::Warrior;
            Clothes->Held = Training::ClassWeapons[Training::Warrior][Style%2];
        }
        Local->Dress(*Clothes,Who.Tool ? VellmoorFolder/TEXT("Tool")+Who.Tool : FString());
        if (Who.bArmed && Who.Work) Local->ToggleWeapon();
        auto* Move = Local->GetCharacterMovement();
        Move->bRunPhysicsWithNoController = true;
        Move->SetMovementMode(MOVE_Walking);
        Move->MaxWalkSpeed = Who.bArmed ? 160 : 135+(Style%5)*6;
        Move->MaxStepHeight = Climb;
        Move->bOrientRotationToMovement = false;
        Person.Wait = (Style%7)*.6f;
        Family.Add(Local);
        City.People.Add(MoveTemp(Person));
    }

    Hero->SetActorRotation(FRotator::ZeroRotator);
    bShowMouseCursor = false;
    SetOverlay(Hud());
    SetInputMode(FInputModeGameOnly());
    Notice = TEXT("Vellmoor    ·    A preview heir: nothing here is saved");
    NoticeTime = 6;
}

void ACyradilController::TickVellmoor(float Delta)
{
    auto& City = *Town;
    const FVector Here = Hero->GetActorLocation();
    const bool Indoors = City.Room != INDEX_NONE;

    if (City.Shapes.IsEmpty())
        for (const auto* Mesh : City.Occluders) City.Shapes.Add(Mesh->Bounds.GetBox());
    // Roofs and walls between the camera and the heir step aside, as in Briarwell.
    for (int32 I=0; I<City.Occluders.Num(); ++I)
    {
        const auto& Box = City.Shapes[I];
        const float Rise = Box.Max.Z-(Here.Z-Feet);
        const bool Between = !Indoors && Rise > 150 && Here.X >= Box.Min.X-40 && Here.X < Box.Max.X+Rise*.86f &&
            Here.Y >= Box.Min.Y-30 && Here.Y < Box.Max.Y+30;
        if (City.Occluders[I]->IsVisible() == Between) City.Occluders[I]->SetVisibility(!Between,true);
    }
    for (auto& Batch : Crowns)
    {
        const auto Crown = Batch->GetStaticMesh()->GetBoundingBox();
        const auto& Scales = City.Scales.FindChecked(Batch.Get());
        for (int32 Id=0; Id<Scales.Num(); ++Id)
        {
            FTransform Pose;
            Batch->GetInstanceTransform(Id,Pose);
            const auto Gap = Here-Pose.GetLocation();
            const double Width = Crown.GetExtent().Size2D()*Scales[Id]+70;
            const double Shade = (Crown.Max.Z*Scales[Id]-Gap.Z)*.87+Width;
            const bool Hide = !Indoors && FMath::Abs(Gap.Y)<Width && Gap.X>-Width && Gap.X<Shade;
            if (Hide == (Pose.GetScale3D().Z<.01)) continue;
            Pose.SetScale3D(FVector(Hide ? .001f : Scales[Id]));
            Batch->UpdateInstanceTransform(Id,Pose,false,true,true);
        }
    }

    const float Now = GetWorld()->GetTimeSeconds();
    if (City.Ship)
    {
        City.ShipTravel += Delta*.035f;
        const int32 Count = City.Sail.Num();
        const float Along = FMath::Fmod(City.ShipTravel,1.f)*Count;
        const int32 Leg = FMath::FloorToInt(Along);
        const FVector From = City.Sail[Leg%Count], To = City.Sail[(Leg+1)%Count];
        const FVector Course = (To-From).GetSafeNormal2D();
        City.Ship->SetRelativeLocation(FMath::Lerp(From,To,Along-Leg)+FVector(0,0,8+6*FMath::Sin(Now*.9f)));
        City.Ship->SetRelativeRotation(FRotator(0,Course.Rotation().Yaw-90,2*FMath::Sin(Now*.7f)));
    }
    const FVector Harbour = City.Spot(TEXT("quay.road")).At;
    for (int32 I=0; I<City.Gulls.Num(); ++I)
    {
        const float Angle = Now*(.25f+.04f*I)+I*1.7f;
        const float Radius = 900+260*I;
        const FVector At = Harbour+FVector(-1200+FMath::Cos(Angle)*Radius,1800+FMath::Sin(Angle)*Radius*.7f,
            820+90*I+40*FMath::Sin(Now*1.3f+I));
        City.Gulls[I]->SetRelativeLocation(At);
        // Gulls face +Y, so their heading along the circle is the angle itself.
        City.Gulls[I]->SetRelativeRotation(FRotator(0,FMath::RadiansToDegrees(Angle),12*FMath::Sin(Now*2+I)));
    }

    for (int32 I=0; I<Family.Num(); ++I)
    {
        auto* Local = Family[I].Get();
        auto& Person = City.People[I];
        const auto& Who = Folk[I];
        const FVector Position = Local->GetActorLocation();
        auto* Move = Local->GetCharacterMovement();
        Local->Work = NAME_None;
        Local->bTalking = Speaker == I;
        if (Person.bIndoors != Indoors || FVector::Dist2D(Here,Position) > Awake)
        {
            Move->StopMovementImmediately();
            continue;
        }
        const auto& Goal = Person.Path[Person.Next];
        const bool Nearby = FVector::Dist2D(Here,Position) < 226 && FMath::Abs(Here.Z-Position.Z) < 200;
        FRotator Facing(0,Goal.Yaw,0);
        if (Nearby || Speaker == I)
        {
            Move->StopMovementImmediately();
            Facing = (Here-Position).GetSafeNormal2D().Rotation();
        }
        else if (Person.Wait > 0)
        {
            Person.Wait -= Delta;
            if (Who.Work) Local->Work = Who.Work;
        }
        else if (Person.Path.Num() == 1 || FVector::Dist2D(Goal.At,Position) < (Person.Stuck > .8f ? 170 : 40))
        {
            Move->StopMovementImmediately();
            Person.Stuck = 0;
            if (Person.Path.Num() == 1) Person.Wait = 4;
            else
            {
                Person.Wait = 1.5f+(I*37%5);
                if (!Person.Path.IsValidIndex(Person.Next+Person.Direction)) Person.Direction = -Person.Direction;
                Person.Next += Person.Direction;
            }
        }
        else
        {
            const FVector Direction = (Goal.At-Position).GetSafeNormal2D();
            Local->AddMovementInput(Direction,1,true);
            Facing = Direction.Rotation();
            // Someone wedged against a cart or a crowd finishes the leg out of sight.
            Person.Stuck = Local->GetVelocity().Size2D() < 15 ? Person.Stuck+Delta : 0;
            if (Person.Stuck > 4 && FVector::Dist2D(Goal.At,Position) > 170)
            {
                Local->SetActorLocation(Goal.At+FVector(0,0,Feet+2),false,nullptr,ETeleportType::TeleportPhysics);
                Person.Stuck = 0;
            }
        }
        Local->SetActorRotation(FMath::RInterpTo(Local->GetActorRotation(),Facing,Delta,7));
        Local->Animate(Delta,2);
    }
}

int32 ACyradilController::TownDoor() const
{
    const auto& City = *Town;
    const FVector Here = Hero->GetActorLocation()-FVector(0,0,Feet);
    if (City.Room != INDEX_NONE)
        return FVector::Dist2D(Here,City.Spot(FString(TownDoors[City.Room].Room)+TEXT(".in")).At) < 200 ? City.Room : INDEX_NONE;
    for (int32 I=0; I<UE_ARRAY_COUNT(TownDoors); ++I)
    {
        const auto Door = City.Spot(FString(TEXT("door."))+TownDoors[I].Building).At;
        if (FVector::Dist2D(Here,Door) < 225 && FMath::Abs(Here.Z-Door.Z) < 150) return I;
    }
    return INDEX_NONE;
}

int32 ACyradilController::TownFolk() const
{
    const FVector Here = Hero->GetActorLocation();
    int32 Best = INDEX_NONE;
    double Closest = 225;
    for (int32 I=0; I<Family.Num(); ++I)
    {
        const FVector There = Family[I]->GetActorLocation();
        const double Distance = FVector::Dist2D(Here,There);
        if (FMath::Abs(Here.Z-There.Z) >= 200) continue;
        // Shopkeepers serve across their counter, ahead of whoever is browsing.
        if (Folk[I].Shop != INDEX_NONE && Distance < 300) return I;
        if (Distance < Closest)
        {
            Closest = Distance;
            Best = I;
        }
    }
    return Best;
}

bool ACyradilController::NearTownBoard() const
{
    if (Town->Room != 0) return false;
    return FVector::Dist2D(Hero->GetActorLocation(),Town->Spot(TEXT("GuildRoom.board")).At) < 170;
}

bool ACyradilController::NameVisible(int32 Id) const
{
    if (!Town) return true;
    const FVector There = Family[Id]->GetActorLocation(), Here = Hero->GetActorLocation();
    return FVector::Dist2D(Here,There) < 650 && FMath::Abs(Here.Z-There.Z) < 300;
}

FString ACyradilController::TownName(int32 Id) const
{
    return Folk[Id].Name;
}

FString ACyradilController::TownLine() const
{
    const auto& Who = Folk[Speaker];
    return Who.Own[0] ? Who.Own[Line] : Lines[Who.Say][Line];
}

FString ACyradilController::TownPrompt() const
{
    const int32 Door = TownDoor();
    if (Door != INDEX_NONE)
        return Town->Room == INDEX_NONE ? FString(TEXT("E   Enter "))+TownDoors[Door].Title : TEXT("E   Go outside to Vellmoor");
    if (NearTownBoard()) return TEXT("E   Read the contract board");
    const int32 Person = TownFolk();
    if (Person != INDEX_NONE)
        return FString(Folk[Person].Shop != INDEX_NONE ? TEXT("E   Trade with ") : TEXT("E   Talk to "))+Folk[Person].Name;
    return {};
}

bool ACyradilController::UseVellmoor()
{
    const int32 Door = TownDoor();
    if (Door != INDEX_NONE)
    {
        TravelVellmoor(Door);
        return true;
    }
    if (NearTownBoard())
    {
        bBoard = true;
        Hero->GetCharacterMovement()->StopMovementImmediately();
        ShowPanel(BoardWindow());
        return true;
    }
    const int32 Person = TownFolk();
    if (Person == INDEX_NONE) return false;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorRotation((Family[Person]->GetActorLocation()-Hero->GetActorLocation()).GetSafeNormal2D().Rotation());
    if (Folk[Person].Shop != INDEX_NONE)
    {
        OpenShop(Folk[Person].Shop);
        return true;
    }
    Speaker = Person;
    Line = 0;
    Hero->bTalking = true;
    SetOverlay(Hud());
    return true;
}

void ACyradilController::TravelVellmoor(int32 Door)
{
    auto& City = *Town;
    const auto& Entry = TownDoors[Door];
    const bool Leaving = City.Room != INDEX_NONE;
    FVellmoor::FSpot VellmoorArrival = City.Spot(Leaving ? FString(TEXT("door."))+Entry.Building : FString(Entry.Room)+TEXT(".in"));
    if (!Leaving) VellmoorArrival.At -= FVector(150,0,0);
    if (!Leaving && Entry.Shop != INDEX_NONE) City.Stock[Entry.Shop] = Trade::Stock(Entry.Shop,FMath::Rand32());
    auto* Move = Hero->GetCharacterMovement();
    Move->StopMovementImmediately();
    Hero->ConsumeMovementInputVector();
    Hero->SetActorLocationAndRotation(VellmoorArrival.At+FVector(0,0,Feet+2),FRotator(0,VellmoorArrival.Yaw,0),false,nullptr,
        ETeleportType::TeleportPhysics);
    City.Room = Leaving ? INDEX_NONE : Door;
    Hero->bOutside = Leaving;
    ClearCombat();
    SetOverlay(Hud());
}

void ACyradilController::ReviveVellmoor()
{
    Town->Room = INDEX_NONE;
    const auto Start = Town->Spot(TEXT("gate.s.out"));
    Hero->SetActorLocationAndRotation(Start.At+FVector(0,0,Feet+2),FRotator::ZeroRotator,false,nullptr,ETeleportType::TeleportPhysics);
    Hero->bOutside = true;
    Health = Look->Effective().MaxHealth();
    ClearCombat();
}

void ACyradilController::OpenShop(int32 Id)
{
    if (Town->Stock[Id].empty()) Town->Stock[Id] = Trade::Stock(Id,FMath::Rand32());
    Shop = Id;
    Town->ShopNote.Reset();
    ShowPanel(ShopWindow());
}

void ACyradilController::Buy(int32 Index)
{
    if (Shop == WideShop) return Wide->Buy(Index);
    if (Shop == INDEX_NONE) return;
    auto& Shelf = Town->Stock[Shop];
    if (Index < 0 || Index >= int32(Shelf.size())) return;
    auto& Offer = Shelf[Index];
    const int32 Price = Trade::BuyPrice(Shop,Offer.Item,Look->Effective().NegotiationPercent());
    const auto Item = FHeirItem::From(Offer.Item);
    if (Look->Gold < Price)
    {
        Town->ShopNote = FString::Printf(TEXT("%s costs %d gold. You have %d."),*Item.Name(),Price,Look->Gold);
        ShowPanel(ShopWindow());
        return;
    }
    Look->Gold -= Price;
    Look->Add(Item);
    if (--Offer.Left <= 0) Shelf.erase(Shelf.begin()+Index);
    Town->ShopNote = FString::Printf(TEXT("Bought %s for %d gold"),*Item.Name(),Price);
    Changed();
}

void ACyradilController::Sell(int32 Index)
{
    if (Shop == WideShop) return Wide->Sell(Index);
    if (Shop == INDEX_NONE || !Look->Items.IsValidIndex(Index) || Look->Items[Index].bWorn) return;
    const int32 Price = Trade::SellPrice(Shop,Look->Items[Index].Rule(),Look->Effective().NegotiationPercent());
    if (Price <= 0) return;
    FHeirItem Rest = Look->Remove(Index);
    if (Rest.Count <= 0) return;
    const FString Name = Rest.Name();
    if (--Rest.Count > 0) Look->Add(Rest);
    Look->Gold += Price;
    Town->ShopNote = FString::Printf(TEXT("Sold %s for %d gold"),*Name,Price);
    Changed();
}

TSharedRef<SWidget> ACyradilController::ShopWindow()
{
    using namespace Guild;
    FLayout UI;
    const int32 Id = Shop;
    const int32 Charm = Look->Effective().NegotiationPercent();
    const float W = 1180, H = 720;
    const bool Broad = Id == WideShop;
    const FWideWorld::FStore* Store = Broad ? &Wide->Counters[Wide->Counter] : nullptr;
    const int32 Keeper = Broad ? INDEX_NONE : Algo::IndexOfByPredicate(Folk,[Id](const FFolk& Who) { return Who.Shop == Id; });
    const int32 Local = Broad ? Markup(Store->Place) : 100;
    UI.Panel(0,0,W,H,Broad ? FString::Printf(TEXT("%s, %s"),UTF8_TO_TCHAR(Stores::Names[Store->Tag]),UTF8_TO_TCHAR(Wide->Land.Places[Store->Place].Name.c_str())) :
        FString(ANSI_TO_TCHAR(Trade::ShopNames[Id])));
    UI.Text(30,64,760,34,FString::Printf(TEXT("%s    ·    Charm %d%% better prices%s"),Broad ? *Store->Keeper : Folk[Keeper].Name,
        FMath::Min(Charm,Trade::MaxDiscount),Local < 100 ? *FString::Printf(TEXT("    ·    Friends of the realm pay %d%% less"),100-Local) :
        Local > 100 ? *FString::Printf(TEXT("    ·    They charge your guild %d%% more"),Local-100) : TEXT("")),15,Soft,HAlign_Left);
    auto Cost = [&](const Loot::FItem& Item) { return Broad ? Stores::BuyPrice(Item,Charm,Local) : Trade::BuyPrice(Id,Item,Charm); };
    UI.Text(W-330,64,300,34,FString::Printf(TEXT("%d gold"),Look->Gold),19,Gold,HAlign_Right);

    auto Row = [&](FLayout& Card, const FHeirItem& Item, int32 Price, int32 Left, const FString& Action, TFunction<void()> Do,
                   bool Enabled) {
        Card.Box(0,0,535,70,Edge);
        Card.Art(8,7,56,56,GuildArt::Item(Item,Look->Body));
        const FString Name = Left > 1 ? FString::Printf(TEXT("%s  x%d"),*Item.Name(),Left) : Item.Name();
        Card.Text(74,6,300,29,Name,17,Item.Kind == Loot::Gear ? RarityColor(Item.Rarity) : Paper,HAlign_Left);
        Card.Text(74,34,300,28,Item.Details(),14,Soft,HAlign_Left);
        Card.Text(370,13,62,44,FString::Printf(TEXT("%d g"),Price),16,Gold,HAlign_Right);
        Card.Button(440,13,86,44,Action,Do,false,Enabled);
    };

    UI.Text(30,100,535,34,TEXT("For sale"),18,Gold,HAlign_Left);
    auto Wares = SNew(SScrollBox);
    const auto& Shelf = Broad ? Store->Shelf : Town->Stock[Id];
    for (int32 I=0; I<int32(Shelf.size()); ++I)
    {
        FLayout Card;
        const int32 Price = Cost(Shelf[I].Item);
        Row(Card,FHeirItem::From(Shelf[I].Item),Price,Shelf[I].Left,TEXT("Buy"),[this,I] { Buy(I); },Look->Gold >= Price);
        Wares->AddSlot()[SNew(SBox).HeightOverride(76)[Card.Canvas]];
    }
    if (Shelf.empty()) UI.Text(30,140,535,40,Broad ? TEXT("Sold out for now. New goods come every other day") : TEXT("Sold out until the next ship"),16,Soft);
    UI.Put(26,136,550,H-250,Wares);

    UI.Text(W-565,100,535,34,TEXT("Your goods"),18,Gold,HAlign_Left);
    auto Goods = SNew(SScrollBox);
    int32 Sellable = 0;
    for (int32 I=0; I<Look->Items.Num(); ++I)
    {
        const auto& Item = Look->Items[I];
        if (Item.bWorn || Item.bCatalogPreview ||
            !(Broad ? Stores::Buys(Store->Tag,Item.Rule()) : Trade::Buys(Id,Item.Rule()))) continue;
        FLayout Card;
        Row(Card,Item,Broad ? Stores::SellPrice(Item.Rule(),Charm) : Trade::SellPrice(Id,Item.Rule(),Charm),Item.Count,TEXT("Sell"),[this,I] { Sell(I); },true);
        Goods->AddSlot()[SNew(SBox).HeightOverride(76)[Card.Canvas]];
        ++Sellable;
    }
    if (!Sellable)
        UI.Text(W-565,140,535,40,Broad ? *FString(UTF8_TO_TCHAR(Stores::Wanted[Store->Tag])) : Id == Trade::Armory ? TEXT("Brask buys weapons and armour you aren't wearing") :
            Id == Trade::TradingPost ? TEXT("Odile buys teeth, pelts and iron bands") : TEXT("This shop doesn't buy"),15,Soft);
    UI.Put(W-578,136,550,H-250,Goods);

    UI.Text(30,H-98,W-420,40,Broad ? Store->Note : Town->ShopNote,16,Gold,HAlign_Left);
    UI.Text(30,H-62,360,36,FString::Printf(TEXT("Carrying  %.1f / %d kg"),Look->Carried()*.1f,Look->Capacity()/10),
        15,Look->Burdened() ? Red : Soft,HAlign_Left);
    UI.Button(W-200,H-80,170,50,TEXT("Esc   Leave"),[this] { ClosePanels(); });
    return SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
        [SNew(SBox).WidthOverride(1440).HeightOverride(900).HAlign(HAlign_Center).VAlign(VAlign_Center)
            [SNew(SBox).WidthOverride(W).HeightOverride(H)[UI.Canvas]]];
}

TSharedRef<SWidget> ACyradilController::BoardWindow()
{
    using namespace Guild;
    FLayout UI;
    const float W = 900, H = 190+70*UE_ARRAY_COUNT(Contracts);
    UI.Panel(0,0,W,H,TEXT("Tidewardens' contract board"));
    for (int32 I=0; I<UE_ARRAY_COUNT(Contracts); ++I)
    {
        const float Y = 78+70*I;
        const bool Open = FCString::Strcmp(Contracts[I][2],TEXT("Members only")) == 0;
        UI.Box(26,Y,W-52,62,Color(0x2d2838));
        UI.Box(26,Y,6,62,Open ? Gold : Brass);
        UI.Text(46,Y+4,520,30,Contracts[I][0],17,Paper,HAlign_Left);
        UI.Text(46,Y+32,300,26,Contracts[I][1],14,Gold,HAlign_Left);
        UI.Text(W-330,Y+10,290,42,Contracts[I][2],15,Open ? Gold : Soft,HAlign_Right);
    }
    UI.Text(30,H-100,W-260,40,TEXT("Contracts go to sworn Tidewardens. Outsiders may read, not sign."),15,Soft,HAlign_Left);
    UI.Button(W-200,H-90,170,50,TEXT("Esc   Close"),[this] { ClosePanels(); });
    return SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
        [SNew(SBox).WidthOverride(1440).HeightOverride(900).HAlign(HAlign_Center).VAlign(VAlign_Center)
            [SNew(SBox).WidthOverride(W).HeightOverride(H)[UI.Canvas]]];
}

#if !UE_BUILD_SHIPPING
void ACyradilController::SmokeVellmoor(float Delta)
{
    auto& City = *Town;
    SmokeTime += Delta;
    auto Wait = [this](float Seconds) {
        if (SmokeTime < Seconds) return true;
        SmokeTime = 0;
        ++SmokeStep;
        return false;
    };
    auto Shot = [](const TCHAR* Name) { FScreenshotRequest::RequestScreenshot(Name,true,false); };
    auto Go = [&](const FString& Name, FVector Offset = FVector::ZeroVector) {
        const auto VellmoorArrival = City.Spot(Name);
        Hero->GetCharacterMovement()->StopMovementImmediately();
        Hero->SetActorLocationAndRotation(VellmoorArrival.At+Offset+FVector(0,0,Feet+2),FRotator(0,VellmoorArrival.Yaw,0),false,nullptr,
            ETeleportType::TeleportPhysics);
    };
    auto Enter = [&](const TCHAR* Building) {
        const int32 Door = Algo::IndexOfByPredicate(TownDoors,[Building](const FTownDoor& Each) {
            return FCString::Strcmp(Each.Building,Building) == 0;
        });
        if (City.Room != INDEX_NONE) TravelVellmoor(City.Room);
        Go(FString(TEXT("door."))+Building);
        checkf(TownDoor() == Door,TEXT("No door prompt at %s"),Building);
        Use();
        checkf(City.Room == Door,TEXT("Could not enter %s"),Building);
    };
    auto Trader = [&](int32 Id) {
        const int32 Keeper = Algo::IndexOfByPredicate(Folk,[Id](const FFolk& Who) { return Who.Shop == Id; });
        Go(Folk[Keeper].Place,FVector(230,-100,0));
        checkf(TownFolk() == Keeper,TEXT("Keeper %s not in reach"),Folk[Keeper].Name);
        Use();
        checkf(Shop == Id,TEXT("Shop %d did not open"),Id);
    };
    auto Find = [this](int32 Kind, int32 Type) {
        return Look->Items.IndexOfByPredicate([Kind,Type](const FHeirItem& Item) {
            return Item.Kind == Kind && (Kind == Loot::Gear ? !Item.bWorn : Item.Type == Type);
        });
    };
    switch (SmokeStep)
    {
    case 0:
        if (Wait(3)) return;
        checkf(Family.Num() >= 90,TEXT("Only %d townsfolk"),Family.Num());
        checkf(Look->Gold == 300 && Look->HeirName == TEXT("Wanderer"),TEXT("Preview heir missing"));
        checkf(!Look->Burdened(),TEXT("Preview heir starts over-encumbered: %d / %d"),Look->Carried(),Look->Capacity());
        for (const auto& Person : Family) City.SmokeStart.Add(Person->GetActorLocation());
        Shot(TEXT("Vellmoor0_Gate.png"));
        return;
    case 1:
        if (Wait(1)) return;
        Go(TEXT("main.n"),FVector(-300,0,0));
        return;
    case 2:
    {
        // A walker can idle up to 3.6 s at first and 5.5 s on arrival before setting off.
        if (Wait(10)) return;
        int32 Moved = 0;
        for (int32 I=0; I<Family.Num(); ++I)
        {
            const FVector Now = Family[I]->GetActorLocation();
            const bool bWalked = FVector::Dist2D(City.SmokeStart[I],Now) > 120;
            Moved += bWalked;
            if (!bWalked && City.People[I].Path.Num() > 1 && FVector::Dist2D(Now,Hero->GetActorLocation()) < Awake)
                UE_LOG(LogTemp,Display,TEXT("Vellmoor: %s stood still at %s"),Folk[I].Name,*Now.ToCompactString());
        }
        UE_LOG(LogTemp,Display,TEXT("Vellmoor: %d townsfolk walked"),Moved);
        checkf(Moved >= 8,TEXT("Only %d townsfolk walked"),Moved);
        Shot(TEXT("Vellmoor1_Market.png"));
        return;
    }
    case 3:
        if (Wait(1)) return;
        Go(TEXT("quay.road"),FVector(-200,-600,0));
        return;
    case 4:
        if (Wait(3)) return;
        Shot(TEXT("Vellmoor2_Harbour.png"));
        return;
    case 5:
        if (Wait(1)) return;
        Go(TEXT("stairs.top"),FVector(0,300,0));
        return;
    case 6:
        if (Wait(3)) return;
        Shot(TEXT("Vellmoor3_Cathedral.png"));
        return;
    case 7:
        if (Wait(1)) return;
        Go(TEXT("forest1"));
        return;
    case 8:
        if (Wait(3)) return;
        Shot(TEXT("Vellmoor4_Hill.png"));
        return;
    case 9:
        if (Wait(1)) return;
        Enter(TEXT("GuildHall"));
        return;
    case 10:
        if (Wait(2.5f)) return;
        Shot(TEXT("Vellmoor5_Guild.png"));
        return;
    case 11:
        if (Wait(.3f)) return;
        Go(TEXT("GuildRoom.board"),FVector(-90,0,0));
        checkf(NearTownBoard(),TEXT("Board not in reach"));
        Use();
        checkf(bBoard,TEXT("Board did not open"));
        return;
    case 12:
        if (Wait(1)) return;
        Shot(TEXT("Vellmoor6_Board.png"));
        return;
    case 13:
    {
        if (Wait(.3f)) return;
        Back();
        checkf(!bBoard && !Busy(),TEXT("Board did not close"));
        Enter(TEXT("Apothecary"));
        Trader(Trade::Apothecary);
        const int32 Gold = Look->Gold, Potions = Look->Count(Loot::Potion,Loot::Minor);
        const int32 Offer = int32(std::find_if(City.Stock[Shop].begin(),City.Stock[Shop].end(),[](const Trade::FOffer& Each) {
            return Each.Item.Kind == Loot::Potion && Each.Item.Type == Loot::Minor;
        })-City.Stock[Shop].begin());
        const int32 Price = Trade::BuyPrice(Shop,City.Stock[Shop][Offer].Item,Look->Effective().NegotiationPercent());
        Buy(Offer);
        checkf(Look->Gold == Gold-Price && Look->Count(Loot::Potion,Loot::Minor) == Potions+1,TEXT("Potion purchase failed"));
        return;
    }
    case 14:
        if (Wait(1)) return;
        Shot(TEXT("Vellmoor7_Apothecary.png"));
        return;
    case 15:
    {
        if (Wait(.3f)) return;
        Back();
        Enter(TEXT("TradingPost"));
        Trader(Trade::TradingPost);
        const int32 Gold = Look->Gold;
        const int32 Pelt = Find(Loot::Material,Loot::AlphaPelt);
        const int32 Price = Trade::SellPrice(Shop,Look->Items[Pelt].Rule(),Look->Effective().NegotiationPercent());
        Sell(Pelt);
        checkf(Price > 0 && Look->Gold == Gold+Price && Find(Loot::Material,Loot::AlphaPelt) == INDEX_NONE,TEXT("Pelt sale failed"));
        return;
    }
    case 16:
        if (Wait(1)) return;
        Shot(TEXT("Vellmoor8_TradingPost.png"));
        return;
    case 17:
    {
        if (Wait(.3f)) return;
        Back();
        Enter(TEXT("Armory"));
        Trader(Trade::Armory);
        const int32 Gold = Look->Gold, Count = Look->Items.Num();
        Sell(Find(Loot::Gear,0));
        checkf(Look->Gold > Gold && Look->Items.Num() == Count-1,TEXT("Gear sale failed"));
        return;
    }
    case 18:
        if (Wait(1)) return;
        Shot(TEXT("Vellmoor9_Armory.png"));
        return;
    case 19:
        if (Wait(.3f)) return;
        Back();
        Enter(TEXT("Warehouse"));
        Trader(Trade::Importer);
        checkf(!City.Stock[Trade::Importer].empty(),TEXT("Importer has no stock"));
        return;
    case 20:
        if (Wait(1)) return;
        Shot(TEXT("Vellmoor10_Importer.png"));
        return;
    case 21:
        if (Wait(.3f)) return;
        Back();
        Enter(TEXT("Tavern"));
        Go(TEXT("TavernRoom.in"),FVector(-600,-250,0));
        return;
    case 22:
        if (Wait(2.5f)) return;
        Shot(TEXT("Vellmoor11_Tavern.png"));
        return;
    case 23:
        if (Wait(.3f)) return;
        Enter(TEXT("Cathedral"));
        Go(TEXT("CathedralRoom.in"),FVector(-900,0,0));
        return;
    case 24:
        if (Wait(2.5f)) return;
        Shot(TEXT("Vellmoor12_Cathedral.png"));
        return;
    case 25:
    {
        if (Wait(.3f)) return;
        Go(TEXT("CathedralRoom.in"));
        TravelVellmoor(City.Room);
        checkf(City.Room == INDEX_NONE && Hero->bOutside,TEXT("Could not leave the cathedral"));
        const int32 Person = Algo::IndexOfByPredicate(Folk,[](const FFolk& Who) {
            return FCString::Strcmp(Who.Place,TEXT("smith")) == 0;
        });
        Go(TEXT("smith"),FVector(0,180,0));
        checkf(TownFolk() == Person,TEXT("Smith not in reach"));
        Use();
        checkf(Speaker == Person && !TownLine().IsEmpty(),TEXT("Smith did not talk"));
        return;
    }
    case 26:
        if (Wait(1.5f)) return;
        Shot(TEXT("Vellmoor13_Talk.png"));
        return;
    case 27:
        if (Wait(.3f)) return;
        Use();
        Use();
        Use();
        checkf(Speaker == INDEX_NONE,TEXT("Conversation did not end"));
        UE_LOG(LogTemp,Display,TEXT("CYRADIL VELLMOOR PASS"));
        FPlatformMisc::RequestExit(false);
        ++SmokeStep;
        return;
    default:
        return;
    }
}
#endif
