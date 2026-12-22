#include "Cyradil.h"
#include "GuildLayout.h"
#include "Monster.h"

namespace
{
constexpr const TCHAR* Hunts[Beast::FamilyCount]={
    TEXT("Wolves on the road"),TEXT("Boars in the beans"),TEXT("The walking brambles"),TEXT("Crabs in the clay"),
    TEXT("Men of clay"),TEXT("Candles that walk"),TEXT("Embers in the ash"),TEXT("Toll collectors"),
    // Families of the wide world, in the order of Beast::EFamily.
    TEXT("Sheepdogs without sheep"),TEXT("Six-legged tracks"),TEXT("Whiskers of ice"),TEXT("Slabs on the move"),
    TEXT("Tusks and echoes"),TEXT("Antlers of glass"),TEXT("Teeth in the shallows"),TEXT("Newts in the cracks"),
    TEXT("Rats in the granary"),TEXT("The bellmouth choir"),TEXT("Soup that bites"),TEXT("Copper gnawers"),TEXT("Seeds with legs"),
    TEXT("Stings under the salt"),TEXT("The angry swarm"),TEXT("Wings of paper"),TEXT("Kites off the leash"),TEXT("Bells in the dark"),
    TEXT("Hawks and mirrors"),TEXT("Gulls gone bad"),TEXT("Fins in the sand"),TEXT("Eels in the ink"),TEXT("Slag that crawls"),
    TEXT("The reef walks"),TEXT("Unpaid spirits"),TEXT("Loose pages"),TEXT("Faces without heads"),TEXT("Clerks of ice"),
    TEXT("Roots that wander"),TEXT("Giants on the road"),TEXT("Stones that watch"),TEXT("Lights in the fen"),TEXT("Straw men"),
    TEXT("Old bones"),TEXT("A terror of the world"),TEXT("Swords for hire")};
constexpr const TCHAR* Haunts[Beast::FamilyCount]={
    TEXT("Look along the north road and in Tallow Copse."),TEXT("They root about by Mirror Mere and the bee field."),
    TEXT("They creep along the west road and round Bramble Kiln."),TEXT("Try the yard at Bramble Kiln, or Crock Meadow."),
    TEXT("They dig at the Swallow Pit and the quarry."),TEXT("They gather at the Fallen Chapel and the Standing Stones."),
    TEXT("They nest around The Buried Oven."),TEXT("They hold the Toll Camp, over the east river."),
    TEXT("They run on open grass and moor."),TEXT("They follow walkers over the snowfields."),TEXT("They hunt along frozen water."),
    TEXT("They graze the dry plains."),TEXT("They root about under the glass trees."),TEXT("They stand among the glass trees at dawn."),
    TEXT("They lie in wait on reefs and beaches."),TEXT("They warm themselves by heath vents and wet moss."),TEXT("They go where grain is stored."),
    TEXT("They sing in the mangrove pools."),TEXT("They simmer around hot springs."),TEXT("They gnaw the taiga's oldest trees."),
    TEXT("They hang in the dry grass and wait."),TEXT("They hide under salt and sand."),TEXT("They nest wherever something is warm."),
    TEXT("They gather in the cedar woods."),TEXT("They ride the wind over steppe and heath."),TEXT("They hang in mines and hollow trees."),
    TEXT("They circle over maples and plains."),TEXT("They hold the coasts and the high heath."),TEXT("They swim through the dunes."),
    TEXT("They live where the water is black."),TEXT("They crawl out of old furnaces."),TEXT("They walk the reefs at low tide."),
    TEXT("They keep accounts in snow and moss."),TEXT("They blow about the northern moss."),TEXT("They haunt the maple shrines."),
    TEXT("They work in the ice, day and night."),TEXT("They walk the old orchards."),TEXT("They guard ruins and quarries."),
    TEXT("They stand watch in old vaults."),TEXT("They drift over marsh and cedar pool."),TEXT("They stand in the fields until you turn round."),
    TEXT("They lie in vaults and theatres until disturbed."),TEXT("Ask at the nearest city. Bring sixteen."),TEXT("They serve one of the realms.")};
constexpr const TCHAR* Delves[Quest::DungeonCount]={TEXT("Relight the old oven"),TEXT("Clear the cellars"),TEXT("The Oven Keeper")};
constexpr const TCHAR* Neighbours[Quest::NeighbourCount]={TEXT("Fen"),TEXT("Hazel"),TEXT("Barnaby"),TEXT("Corporal Dace")};
constexpr const TCHAR* Doorways[Quest::NeighbourCount]={
    TEXT("Fen works at Bramble Kiln, over the west bridge."),TEXT("Hazel lives in the hut past The Buried Oven."),
    TEXT("Barnaby keeps bees in the southeast field."),TEXT("The corporal keeps the bar on the east road.")};
constexpr float LostRange=2600;

FString Material(int32 Id) { return UTF8_TO_TCHAR(Loot::MaterialNames[Id]); }

const TCHAR* NodeKind(int32 Goods)
{
    return Goods==Loot::BlueClay ? TEXT("Clay") : Goods==Loot::Herbs ? TEXT("Herbs") : Goods==Loot::Wax ? TEXT("Wax") :
        Goods==Loot::Honey ? TEXT("Honey") : TEXT("Berries");
}

GuildArt::FImage Emblem(const Quest::FQuest& Q)
{
    auto Goods=[](int32 Id) { return GuildArt::Item(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Id,1)),0); };
    switch (Q.Kind)
    {
    case Quest::Hunt:
        for (const auto& S : Beast::Species)
            if (S.Family==Q.Target) return Goods(Loot::Remains(S.Source));
        break;
    case Quest::Elite: return Goods(Loot::Remains(Beast::Species[Q.Target].Source));
    case Quest::Gather: return Goods(Q.Target);
    case Quest::Rescue: return GuildArt::Icon(TEXT("heart"));
    case Quest::Dungeon: return Q.Target==Quest::LightOven ? GuildArt::Icon(TEXT("ember")) :
        Goods(Q.Target==Quest::ClearOven ? Loot::CinderHeart : Loot::KeeperBrand);
    default: break;
    }
    return GuildArt::Icon(TEXT("bag"));
}
}

FString ACyradilController::QuestTitle(const Quest::FQuest& Q) const
{
    switch (Q.Kind)
    {
    case Quest::Hunt: return Hunts[Q.Target];
    case Quest::Elite: return UTF8_TO_TCHAR(Beast::Species[Q.Target].Label);
    case Quest::Gather: return Material(Q.Target)+TEXT(" wanted");
    case Quest::Deliver: return FString(TEXT("A parcel for "))+Neighbours[Q.Target];
    case Quest::Supply: return FString(UTF8_TO_TCHAR(Briar::Goods[Q.Target]))+TEXT(" for the valley");
    case Quest::Rescue: return FString(TEXT("Find "))+LostName(Q.Target);
    case Quest::Dungeon: return Delves[Q.Target];
    default: return {};
    }
}

FString ACyradilController::QuestGoal(const Quest::FQuest& Q) const
{
    switch (Q.Kind)
    {
    case Quest::Hunt: return FString::Printf(TEXT("Defeat %d %s"),Q.Need,*FString(UTF8_TO_TCHAR(Beast::FamilyNames[Q.Target])).ToLower());
    case Quest::Elite: return TEXT("Defeat ")+FString(UTF8_TO_TCHAR(Beast::Species[Q.Target].Label));
    case Quest::Gather: return FString::Printf(TEXT("Bring %d %s"),Q.Need,*Material(Q.Target).ToLower());
    case Quest::Deliver: return FString(TEXT("Take the parcel to "))+Neighbours[Q.Target];
    case Quest::Supply: return FString::Printf(TEXT("Give %d %s from the guild stores"),Q.Need,*FString(UTF8_TO_TCHAR(Briar::Goods[Q.Target])).ToLower());
    case Quest::Rescue: return FString(TEXT("Walk "))+LostName(Q.Target)+TEXT(" home");
    case Quest::Dungeon: return Q.Target==Quest::LightOven ? FString(TEXT("Light all three furnaces")) :
        Q.Target==Quest::ClearOven ? FString::Printf(TEXT("Defeat %d beasts in The Buried Oven"),Q.Need) : FString(TEXT("Defeat the Oven Keeper"));
    default: return {};
    }
}

FString ACyradilController::QuestHint(const Quest::FQuest& Q) const
{
    switch (Q.Kind)
    {
    case Quest::Hunt: return Haunts[Q.Target];
    case Quest::Elite:
        switch (Q.Target)
        {
        case Beast::AlphaWolf: return TEXT("It leads the pack in Tallow Copse.");
        case Beast::Knuckle: return TEXT("He runs the Toll Camp. Bring friends.");
        case Beast::PitGolem: return TEXT("It stands guard in the Swallow Pit.");
        case Beast::Glazeback: return TEXT("It hides among the giant jugs of Crock Meadow.");
        default: return TEXT("The old white wolf dens above Tallow Copse.");
        }
    case Quest::Gather: return TEXT("Follow the marker to the nearest patch. Patches grow back.");
    case Quest::Deliver: return Doorways[Q.Target];
    case Quest::Supply: return TEXT("Grow it, buy it or gather it. Stores fill every 30 seconds.");
    case Quest::Rescue: return TEXT("Search near the marker, then lead them back to Briarwell.");
    case Quest::Dungeon: return Q.Target==Quest::LightOven ? TEXT("The order is written on the Standing Stones.") :
        TEXT("Northwest, past Mirror Mere. Bring potions.");
    default: return {};
    }
}

FString ACyradilController::GiverName(int32 Giver) const
{
    const auto& G=Look->Village.State;
    int32 Left=Giver;
    for (int H=Briar::Parcels; H<=Briar::West; ++H)
    {
        const int Beds=G.Site[H].Beds();
        if (Left<Beds) return WorkerName(Briar::Members+(H-Briar::Parcels)*6+Left);
        Left-=Beds;
    }
    for (int I=0; I<G.Size; ++I)
        if (G.Present(I) && !Left--) return WorkerName(I);
    return TEXT("Mayor Alden");
}

int32 ACyradilController::QuestCount(const Quest::FQuest& Q) const
{
    if (Q.State==Quest::Open) return 0;
    if (Q.Kind==Quest::Gather) return FMath::Min(Q.Need,Look->Count(Loot::Material,Q.Target));
    if (Q.Kind==Quest::Supply) return FMath::Min(Q.Need,Look->Village.State.Stock[Q.Target]);
    if (Q.Kind==Quest::Dungeon && Q.Target==Quest::LightOven && Q.State==Quest::Taken) return Burning;
    return Q.Have;
}

bool ACyradilController::QuestReady(const Quest::FQuest& Q) const
{
    return Q.Kind && Q.State!=Quest::Open && (Q.State==Quest::Ready || QuestCount(Q)>=Q.Need);
}

bool ACyradilController::QuestPoint(const Quest::FQuest& Q, FVector& At) const
{
    if (!InTheWild()) return false;
    const FVector Here=Hero->GetActorLocation();
    double Best=MAX_dbl;
    auto Consider=[&](FVector Where) {
        const double Gap=FVector::DistSquared2D(Where,Here);
        if (Gap>=Best) return;
        Best=Gap;
        At=Where;
    };
    if (InOven())
    {
        if (Q.Kind!=Quest::Dungeon || QuestReady(Q))
        {
            At=OvenOrigin;
            return true;
        }
        if (Q.Target==Quest::ClearOven)
        {
            for (const auto& Den : Dens)
                if (Den.bInside && Den.Empty<=0) Consider(Den.At);
        }
        else if (Burning<3)
        {
            for (const auto& Furnace : Furnaces)
                if (int32(Furnace.Tag)==Burning+1) Consider(OvenOrigin+Furnace.At);
        }
        else
            for (const auto& Den : Dens)
                if (Den.Species==Beast::OvenKeeper) Consider(Den.At);
        return Best<MAX_dbl;
    }
    if (QuestReady(Q))
    {
        At=Square+Doorsteps[0];
        return true;
    }
    switch (Q.Kind)
    {
    case Quest::Hunt: case Quest::Elite:
        for (int Pass=0; Pass<2 && Best==MAX_dbl; ++Pass)
            for (const auto& Den : Dens)
                if (!Den.bInside && (Pass || Den.Empty<=0) &&
                    (Q.Kind==Quest::Hunt ? Beast::Species[Den.Species].Family==Q.Target : Den.Species==Q.Target))
                    Consider(Den.Beast.IsValid() ? Den.Beast->GetActorLocation() : Den.At);
        break;
    case Quest::Gather:
        for (const auto& Node : Nodes)
            if (Node.Empty<=0 && Node.Kind==NodeKind(Q.Target)) Consider(Node.At);
        break;
    case Quest::Supply:
        for (const auto& Node : Nodes)
            if (Node.Empty<=0 && ((Q.Target==Briar::Lumber && Node.Kind==TEXT("Wood")) || (Q.Target==Briar::Mine && Node.Kind==TEXT("Ore"))))
                Consider(Node.At);
        break;
    case Quest::Deliver: Consider(Family[Q.Target]->GetActorLocation()); break;
    case Quest::Rescue:
    {
        if (Escorted.Contains(Q.Target))
        {
            Consider(Square);
            break;
        }
        int32 Spot=0;
        for (const auto& S : Spots)
            if (S.Kind==TEXT("lost") && Spot++==Q.Target)
            {
                // Only roughly where they went missing; the last stretch is a search.
                const FVector Blur(900*FMath::Sin(Q.Target*2.4),900*FMath::Cos(Q.Target*2.4),0);
                if (FVector::Dist2D(Here,Square+S.At)<LostRange) return false;
                Consider(Square+S.At+Blur);
            }
        break;
    }
    case Quest::Dungeon: Consider(Square+OvenDoor); break;
    default: break;
    }
    return Best<MAX_dbl;
}

void ACyradilController::TickBoard(float Delta)
{
    BoardClock+=Delta;
    if (BoardClock<1) return;
    BoardClock-=1;
    auto& Village=Look->Village;
    if (!Village.Board.Tick(Village.State.Villagers(),Look->Level,++BoardSeconds,bBoard)) return;
    Save();
    if (bBoard) Missions(Poster);
}

bool ACyradilController::SpendMaterial(int32 Type, int32 Count)
{
    if (Look->Count(Loot::Material,Type)<Count) return false;
    for (int32 I=Look->Items.Num()-1; I>=0 && Count>0; --I)
    {
        auto& Item=Look->Items[I];
        if (Item.Kind!=Loot::Material || Item.Type!=Type) continue;
        const int32 Share=FMath::Min(Count,Item.Count);
        Count-=Share;
        if (!(Item.Count-=Share)) Look->Items.RemoveAt(I);
    }
    LastStack=INDEX_NONE;
    return true;
}

void ACyradilController::ClaimQuest(int32 Id)
{
    auto& Village=Look->Village;
    auto& Q=Village.Board.Slot[Id];
    if (!QuestReady(Q)) return;
    if (Q.Kind==Quest::Gather && !SpendMaterial(Q.Target,Q.Need)) return;
    if (Q.Kind==Quest::Supply) Village.State.Stock[Q.Target]-=Q.Need;
    Q.State=Quest::Ready;
    const auto Paid=Village.Board.Claim(Id);
    const int32 Gold=Paid.Gold+Village.State.Bonus();
    Look->Gold+=Gold;
    Village.State.Reputation+=Paid.Fame;
    const int32 Before=Look->Level;
    GainXp(Paid.Xp);
    Notice=FString::Printf(TEXT("+%d gold    +%d reputation    +%d XP"),Gold,Paid.Fame,Paid.Xp);
    if (Look->Level>Before) Notice+=FString::Printf(TEXT("    ·    Level %d"),Look->Level);
    NoticeTime=4;
    Save();
}

void ACyradilController::Missions(int32 Selected)
{
    using namespace Guild;
    const auto& G=Look->Village.State;
    const auto& Board=Look->Village.Board;
    if (Selected>=0 && !Board.Slot[Selected].Kind) Selected=INDEX_NONE;
    Poster=Selected;
    const auto Ink=Color(0x39212a), Rust=Color(0x892e28), Pine=Color(0x154453);
    FLayout UI;
    UI.Plate(86,76,948,566,Color(0x8e5032),true);
    for (int I=0; I<10; ++I)
    {
        const int Y=99+I*52;
        UI.Box(106,Y,908,52,Color(0x331e22));
        UI.Box(106,Y,908,49,Color(I%3==0 ? 0x603735 : I%3==1 ? 0x704032 : 0x643c32));
        UI.Box(106,Y,908,3,Color(0x925439));
        for (int J=0; J<6; ++J)
            UI.Box(120+(J*147+I*61)%786,Y+10+(I*21+J*29)%33,41+(I*17+J*13)%70,2,Color(0x522e2a));
    }
    UI.Plate(314,42,492,72,Pine,true);
    UI.Text(334,48,452,52,TEXT("Mission board"),33,Gold);
    UI.Button(865,53,147,44,TEXT("Close    Esc"),[this]{ClosePanels();});
    auto PaperSheet=[&](int X,int Y,int W,int H,bool Lit=false){
        UI.Box(X+5,Y+7,W,H,FLinearColor(.025f,.01f,.018f,.55f));
        UI.Box(X,Y,W,H,Lit ? Gold : Color(0xd0995a));
        UI.Box(X+2,Y+2,W-4,H-6,Color(0xf4d99e));
        UI.Box(X+7,Y+7,W-14,H-17,Color(0xba7c46));
        UI.Box(X+8,Y+8,W-16,H-19,Color(0xffe6ae));
        UI.Box(X+W/2-6,Y+3,13,13,Ink);
        UI.Box(X+W/2-6,Y+2,12,11,Brass);
        UI.Box(X+W/2-4,Y+3,6,4,Gold);
    };
    auto Status=[&](const Quest::FQuest& Q) {
        if (Q.State==Quest::Open) return FString::Printf(TEXT("Level %d"),Q.Level);
        if (QuestReady(Q)) return FString(TEXT("Ready to claim"));
        return FString::Printf(TEXT("Accepted    %d / %d"),QuestCount(Q),Q.Need);
    };
    TArray<int32> Posted;
    for (int32 I=0; I<Quest::Slots; ++I)
        if (Board.Slot[I].Kind) Posted.Add(I);
    if (Selected<0)
    {
        const bool Large=Posted.Num()<=3;
        const int W=Large ? 274 : 214, H=Large ? 376 : 143;
        const int PerRow=Large ? FMath::Max(1,Posted.Num()) : 4;
        const int Left=560-(PerRow*W+(PerRow-1)*12)/2;
        const int Rows=FMath::DivideAndRoundUp(Posted.Num(),PerRow);
        const int Top=Large ? 160 : 341-(Rows*H+(Rows-1)*7)/2;
        for (int N=0; N<Posted.Num(); ++N)
        {
            const int I=Posted[N];
            const auto& Q=Board.Slot[I];
            const int X=Left+N%PerRow*(W+12), Y=Top+N/PerRow*(H+7)+(I*5)%7-3;
            const bool Ready=QuestReady(Q);
            const FString Label=UTF8_TO_TCHAR(Quest::Labels[Q.Kind]);
            const FString Reward=FString::Printf(TEXT("%d gold    +%d rep"),Q.Gold+G.Bonus(),Q.Fame);
            const auto Seal=Ready ? Color(0x296245) : Q.State==Quest::Open ? Pine : Color(0x894627);
            PaperSheet(X,Y,W,H,Ready);
            if (Large)
            {
                UI.Text(X+22,Y+28,W-44,26,Label,14,Rust);
                UI.Text(X+18,Y+56,W-36,44,QuestTitle(Q),26,Ink);
                UI.Art(X+W/2-44,Y+112,88,88,Emblem(Q));
                UI.Text(X+18,Y+216,W-36,32,QuestGoal(Q),17,Ink);
                UI.Text(X+18,Y+250,W-36,32,Reward,16,Rust);
                UI.Plate(X+26,Y+300,W-52,48,Seal);
                UI.Text(X+30,Y+301,W-60,41,Status(Q),17,Paper);
            }
            else
            {
                UI.Text(X+14,Y+17,W-28,18,Label,11,Rust);
                UI.Art(X+14,Y+41,44,44,Emblem(Q));
                UI.Text(X+63,Y+36,W-76,29,QuestTitle(Q),18,Ink,HAlign_Left);
                UI.Text(X+63,Y+63,W-76,23,Reward,13,Rust,HAlign_Left);
                UI.Plate(X+14,Y+94,W-28,34,Seal);
                UI.Text(X+18,Y+94,W-36,29,Status(Q),14,Paper);
            }
            UI.Hit(X,Y,W,H,[this,I]{Missions(I);},QuestGoal(Q),FName(*FString::Printf(TEXT("Poster%d"),I)));
        }
        if (Posted.IsEmpty()) UI.Text(260,310,600,60,TEXT("The board is bare. New papers go up soon."),24,Gold);
        UI.Text(130,572,860,28,FString::Printf(TEXT("%d villagers keep %d papers on the board.   You hold %d of %d."),
            G.Villagers(),Quest::Posters(G.Villagers()),Board.Held(),Quest::Hold),16,Paper);
        UI.Text(180,599,760,30,NoticeTime>0 ? Notice : TEXT("Select a poster to read the mission"),16,Gold);
    }
    else
    {
        const auto& Q=Board.Slot[Selected];
        const bool Open=Q.State==Quest::Open, Ready=QuestReady(Q), Full=Board.Held()>=Quest::Hold;
        PaperSheet(231,134,658,446);
        UI.Text(268,158,584,26,FString::Printf(TEXT("%s    /    LEVEL %d"),UTF8_TO_TCHAR(Quest::Labels[Q.Kind]),Q.Level),15,Rust);
        UI.Text(268,184,584,54,QuestTitle(Q),34,Ink);
        UI.Box(301,243,518,2,Brass);
        UI.Art(520,254,80,80,Emblem(Q));
        UI.Text(260,340,600,34,QuestGoal(Q),21,Ink);
        UI.Text(260,374,600,30,QuestHint(Q),17,Ink);
        UI.Text(260,404,600,28,TEXT("Pinned up by ")+GiverName(Q.Giver),15,Pine);
        UI.Text(260,434,600,32,FString::Printf(TEXT("%d gold    +%d reputation    +%d XP"),Q.Gold+G.Bonus(),Q.Fame,Q.Xp),19,Rust);
        UI.Text(260,466,600,28,Open && Full ? FString::Printf(TEXT("You already hold %d missions"),Quest::Hold) : Status(Q),16,Pine);
        UI.Button(268,504,178,52,TEXT("Back to board"),[this]{Missions();});
        if (!Open)
            UI.Button(458,504,178,52,TEXT("Give up"),[this,Selected]{
                const auto Dropped=Look->Village.Board.Slot[Selected];
                if (!Look->Village.Board.Drop(Selected)) return;
                if (Dropped.Kind==Quest::Rescue) Escorted.Remove(Dropped.Target);
                Save();
                Notice=TEXT("The paper goes back in the drawer");
                NoticeTime=3;
                Missions();
            });
        UI.Button(Open ? 458 : 648,504,Open ? 386 : 196,52,Open ? TEXT("Accept mission") : TEXT("Claim reward"),[this,Selected,Open]{
            if (Open)
            {
                if (!Look->Village.Board.Take(Selected)) return;
                Notice=TEXT("Mission accepted");
                NoticeTime=3;
                Save();
            }
            else ClaimQuest(Selected);
            Missions();
        },true,Open ? !Full : Ready);
        UI.Text(180,599,760,30,TEXT("Briarwell Adventurers’ Guild"),16,Gold);
    }
    ShowPanel(UI.Fit(1120,700));
}
