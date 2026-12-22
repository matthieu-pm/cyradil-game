#include "Cyradil.h"
#include "Monster.h"
#include "Voxel.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
/** Longest absence that missions and wounds catch up on. */
constexpr int64 LongestGap = 14*24*3600;
/** The graveyard on the east bank, from the well. */
const FVector YardAt(-3700,7800,0);
constexpr int32 GravePlots = 30;

void Write(FArchive& Ar, std::string& Text)
{
    int32 Count = int32(Text.size());
    Ar << Count;
    if (Ar.IsLoading())
    {
        if (Count<0 || Count>4096) { Ar.SetError(); return; }
        Text.resize(Count);
    }
    if (Count) Ar.Serialize(Text.data(),Count);
}

template<class T, class F>
void Rows(FArchive& Ar, std::vector<T>& List, F Row)
{
    int32 Count = int32(List.size());
    Ar << Count;
    if (Ar.IsLoading())
    {
        if (Count<0 || Count>100000) { Ar.SetError(); return; }
        List.resize(Count);
    }
    for (auto& Item : List) Row(Item);
}

FString Words(const std::string& Text) { return UTF8_TO_TCHAR(Text.c_str()); }
}

bool FMembersSave::Serialize(FArchive& Ar)
{
    int32 Version = 1;
    Ar << Version << Clock;
    auto Paper = [&](Members::FContract& C) {
        Ar << C.Kind << C.Place << C.Level << C.Hard << C.Seconds << C.Gold << C.Fame << C.Left;
    };
    for (auto& P : State.People)
    {
        Ar << P.Here << P.Dead << P.Rolled << P.Generation << P.Role << P.Level << P.Xp << P.Trait[0] << P.Trait[1] << P.Mood
           << P.Missions << P.Kills << P.Raids << P.Since << P.Wound << P.Errand;
        for (auto& Piece : P.Gear)
        {
            Ar << Piece.Base << Piece.Rarity;
            for (int& Bonus : Piece.Bonus) Ar << Bonus;
        }
    }
    Rows(Ar,State.Board,Paper);
    Rows(Ar,State.Out,[&](Members::FMission& M) {
        Ar << M.Id;
        Paper(M.Job);
        Rows(Ar,M.Party,[&](int& Who) { Ar << Who; });
        Ar << M.Food << M.Potions << M.Left << M.Total;
    });
    Rows(Ar,State.Reports,[&](Members::FReport& R) {
        Ar << R.Day << R.Kind << R.Place << R.Outcome << R.Gold << R.Fame << R.Lost << R.Raid << R.Read;
        Write(Ar,R.Title);
        Rows(Ar,R.Lines,[&](std::string& Line) { Write(Ar,Line); });
    });
    Rows(Ar,State.Graves,[&](Members::FGrave& G) {
        Write(Ar,G.Name);
        Write(Ar,G.Cause);
        Ar << G.Class << G.Level << G.Day << G.Missions << G.Kills << G.Raids << G.Id;
    });
    Ar << State.Seed << State.NextErrand << State.Pin << State.Drift;
    if (!Ar.IsLoading()) return true;
    std::erase_if(State.Out,[](const Members::FMission& M) {
        return M.Job.Kind<0 || M.Job.Kind>=Members::KindCount ||
            std::any_of(M.Party.begin(),M.Party.end(),[](int I) { return I<0 || I>=Members::Slots; });
    });
    // Nobody may be left waiting on a mission that no longer exists.
    for (auto& P : State.People)
        if (std::none_of(State.Out.begin(),State.Out.end(),[&](const Members::FMission& M) { return M.Id==P.Errand; })) P.Errand = 0;
    return true;
}

void ACyradilController::ResetMembers()
{
    if (Raiding())
    {
        for (auto& P : Crew().People) P.InRaid = false;
        for (auto& Beast : Host) if (Beast) { Pack.Remove(Beast); Beast->Destroy(); }
    }
    Raid = {};
    Host.Reset();
    Arrivals.Reset();
    Beside.Reset();
    Minds.Reset();
    Stationed.Reset();
    Picked.clear();
    Draft = {};
    Contract = INDEX_NONE;
    ChosenMember = 0;
    ShownGraves = INDEX_NONE;
    if (Atlas.empty())
    {
        FString Text;
        FFileHelper::LoadFileToString(Text,*(FPaths::ProjectContentDir()/TEXT("World/sites.txt")));
        Atlas = Members::ReadPlaces(TCHAR_TO_UTF8(*Text));
        if (Atlas.size()!=std::size(Members::Far)) UE_LOG(LogTemp,Error,TEXT("sites.txt lists %d places, not %d"),int32(Atlas.size()),int32(std::size(Members::Far)));
    }
    SyncMembers();
}

void ACyradilController::SyncMembers()
{
    auto& Village = Look->Village;
    Crew().Sync(Village.State,Village.Band,{Look->Party.GetData(),Look->Party.GetData()+Look->Party.Num()},Look->Level);
}

void ACyradilController::ThinParty()
{
    SyncMembers();
    for (int32 I=Look->Party.Num()-1; I>=0; --I)
    {
        const int32 Id = Look->Party[I];
        const auto& P = Crew().People[Members::Slot(Id)];
        if (P.Here && !P.Errand && P.Wound<=0) continue;
        Look->Party.RemoveAt(I);
        Beside.Remove(Id);
        Swings.Remove(Id);
    }
    SyncMembers();
}

void ACyradilController::Unpack(const Members::FHaul& Haul)
{
    auto& G = Look->Village.State;
    Look->Gold += Haul.Gold;
    G.Reputation = FMath::Max(0,G.Reputation+Haul.Fame);
    for (int32 Kind=0; Kind<Briar::Count; ++Kind) G.Stock[Kind] += Haul.Stock[Kind];
    for (const auto& Item : Haul.Items) Look->Add(FHeirItem::From(Item));
}

void ACyradilController::AdvanceMembers(float Seconds, bool Offline)
{
    SyncMembers();
    const auto Board = Crew().Board;
    int32 Lives[Members::Slots];
    for (int32 I=0; I<Members::Slots; ++I) Lives[I] = Crew().People[I].Generation*2+Crew().People[I].Dead;
    const auto Hauls = Crew().Tick(Seconds,Atlas,Look->Village.State,Offline);
    for (const auto& Haul : Hauls) Unpack(Haul);
    // Whatever the dead knew of their trade went with them.
    for (int32 I=0; I<Members::Slots; ++I)
        if (Lives[I]!=Crew().People[I].Generation*2+Crew().People[I].Dead) Look->Craft.State.Forget(Members::IdOf(I));
    if (!Hauls.empty())
    {
        ThinParty();
        const auto& Newest = Crew().Reports.front();
        Notice = Hauls.size()>1 ? FString::Printf(TEXT("%d parties are back    ·    G   Read their reports"),int32(Hauls.size())) :
            Words(Newest.Title)+TEXT("    ·    ")+Members::OutcomeNames[Newest.Outcome]+TEXT("    ·    G   Read the report");
        if (Newest.Lost && Hauls.size()==1) Notice = Words(Newest.Title)+TEXT("    ·    Not everyone came back    ·    G   Read the report");
        NoticeTime = 6;
        Save();
    }
    if (bGuild && (!Hauls.empty() || Board.size()!=Crew().Board.size()))
    {
        if (Contract!=INDEX_NONE)
        {
            const auto Same = std::find_if(Crew().Board.begin(),Crew().Board.end(),[&](const Members::FContract& C) {
                return Contract<int32(Board.size()) && C.Kind==Board[Contract].Kind && C.Place==Board[Contract].Place && C.Gold==Board[Contract].Gold;
            });
            Contract = Same==Crew().Board.end() ? INDEX_NONE : int32(Same-Crew().Board.begin());
        }
        ShowGuildPanel();
    }
}

void ACyradilController::TickMembers(float Delta)
{
    TendGraves();
    if ((FolkClock+=Delta)>=1)
    {
        auto& Clock = Look->Company.Clock;
        const int64 Now = FDateTime::UtcNow().ToUnixTimestamp();
        const int64 Gap = Clock ? FMath::Clamp<int64>(Now-Clock,0,LongestGap) : 0;
        AdvanceMembers(Gap>30 ? float(Gap) : FolkClock,Gap>30);
        Clock = Now;
        FolkClock = 0;
        // Whoever was still on the ground when the hero left is carried home hurt.
        TArray<int32> Hurt;
        if (!InTheWild())
            for (auto& Entry : Beside)
            {
                if (Entry.Value.Down>0) Hurt.Add(Entry.Key);
                else Entry.Value.Mend(Entry.Value.Most*.2f);
            }
        for (int32 Id : Hurt)
        {
            Loot::FRandom Random(FMath::Rand32());
            Crew().Injure(Members::Slot(Id),true,Random);
            DropBody(Id);
            Notice = WorkerName(Id)+TEXT(" was carried home wounded    ·    They need rest before they can follow you again");
            NoticeTime = 5;
        }
        ThinParty();
    }
    TickRaid(Delta);
}

void ACyradilController::DropBody(int32 Id)
{
    const int32 Index = WalkerIds.Find(Id);
    if (Index==INDEX_NONE) return;
    Walkers[Index]->Destroy();
    Walkers.RemoveAtSwap(Index);
    WalkerIds.RemoveAtSwap(Index);
}

void ACyradilController::SpawnMember(int32 Id, FVector At)
{
    Look->Party.Remove(Id);
    Stationed.Add(Id,At);
    DropBody(Id);
}

void ACyradilController::RetireMember(int32 Id)
{
    Stationed.Remove(Id);
    DropBody(Id);
}

int32 ACyradilController::LoseMembers(int32 Count, const FString& Cause)
{
    SyncMembers();
    const auto Before = Crew().Graves.size();
    TArray<int32> Alive;
    for (int32 I=0; I<Members::Slots; ++I) if (Crew().People[I].Here) Alive.Add(I);
    TArray<int32> Ages;
    for (int32 I : Alive) Ages.Add(Crew().People[I].Generation);
    const int32 Lost = Crew().Cull(Count,TCHAR_TO_UTF8(*Cause),Look->Village.State);
    for (int32 K=0; K<Alive.Num(); ++K)
        if (const auto& P = Crew().People[Alive[K]]; !P.Here || P.Generation!=Ages[K])
        {
            Stationed.Remove(Members::IdOf(Alive[K]));
            DropBody(Members::IdOf(Alive[K]));
        }
    ThinParty();
    check(int32(Crew().Graves.size()-Before)==Lost);
    Save();
    return Lost;
}

int32 ACyradilController::GuildStrength() const
{
    return Crew().Strength();
}

void ACyradilController::DismissMember(int32 Id)
{
    const FString Name = WorkerName(Id);
    if (!Crew().Dismiss(Members::Slot(Id),Look->Village.State,Look->Village.Band)) return;
    Look->Craft.State.Forget(Id);
    Stationed.Remove(Id);
    DropBody(Id);
    Beside.Remove(Id);
    Minds.Remove(Id);
    ThinParty();
    GuildNote = Name+TEXT(" packed their things and left the guild");
    Save();
}

void ACyradilController::GiveItem(int32 Id, int32 Item)
{
    const int32 I = Members::Slot(Id);
    if (!Look->Items.IsValidIndex(Item) || Look->Items[Item].bWorn || !Crew().Suits(I,Look->Items[Item].Rule())) return;
    const auto Given = Look->Remove(Item);
    const auto Old = Crew().Give(I,Given.Rule());
    if (Old.Base>=0) Look->Add(FHeirItem::From(Old.Item(Given.Type)));
    GuildNote = WorkerName(Id)+TEXT(" now wears the ")+Given.Name()+(Old.Base>=0 ? TEXT("    ·    The old piece is in your pack") : TEXT(""));
    if (auto* F = Fighter(Id))
    {
        const float Most = Crew().MaxHealth(I);
        F->Health += FMath::Max(0.f,Most-F->Most);
        F->Most = FMath::Max(F->Most,Most);
    }
    if (Given.Type==Loot::Weapon) DropBody(Id);
    Save();
}

FVector ACyradilController::GravePlot(int32 Id)
{
    // Rows run south from the gate. The yew and its bench take the north-west corner.
    static const TArray<FVector> Spots = [] {
        TArray<FVector> List;
        for (double North : {330.,60.,-210.,-480.})
            for (double East : {200.,-200.,340.,-340.,480.,-480.,620.,-620.})
                if (North<300 || East>-400) List.Add(YardAt+FVector(North,East,0));
        return List;
    }();
    static_assert(GravePlots==30);
    check(Spots.Num()==GravePlots);
    return Spots[Id%GravePlots];
}

void ACyradilController::TendGraves()
{
    if (!VillageRoot) return;
    auto Group = [this](FVector At) {
        auto* Root = NewObject<USceneComponent>(VillageRoot->GetOwner());
        Root->SetupAttachment(VillageRoot);
        Root->SetRelativeLocation(At);
        Root->RegisterComponent();
        return Root;
    };
    auto Part = [](USceneComponent* Root, const FString& Name) {
        auto* Mesh = Voxel::Add(Root,TEXT("Graves/")+Name);
        Mesh->SetCullDistance(9500);
        return Mesh;
    };
    if (!Yard)
    {
        FVector At = Square+YardAt;
        Ground(At);
        Yard = Group(At-Square);
        for (const TCHAR* Name : {TEXT("Yard"),TEXT("Memorial")}) Part(Yard,Name);
        for (const TCHAR* Name : {TEXT("Lychgate"),TEXT("Yew")}) Canopies.Add(Part(Yard,Name));
        Voxel::Barriers(Yard,TEXT("Graves/collision.txt"));
        // The meadow's stones and tall grass stop at the wall.
        const FVector Middle = Square+YardAt;
        TArray<UInstancedStaticMeshComponent*> Wild;
        VillageRoot->GetOwner()->GetComponents(Wild);
        for (auto* Batch : Wild)
        {
            if (Batch->GetCollisionEnabled()!=ECollisionEnabled::NoCollision) continue;
            const auto Inside = Batch->GetInstancesOverlappingBox(FBox(Middle-FVector(600,790,300),Middle+FVector(600,790,300)));
            if (Inside.Num()) Batch->RemoveInstances(Inside);
        }
    }
    const auto& Graves = Crew().Graves;
    if (ShownGraves==int32(Graves.size())) return;
    ShownGraves = int32(Graves.size());
    for (auto* Stone : Headstones)
    {
        TArray<USceneComponent*> Parts;
        Stone->GetChildrenComponents(true,Parts);
        for (auto* Piece : Parts) Piece->DestroyComponent();
        Stone->DestroyComponent();
    }
    Headstones.Reset();
    // A full yard keeps the newest graves. The memorial remembers everyone.
    const int32 First = FMath::Max(0,ShownGraves-GravePlots);
    for (int32 I=First; I<ShownGraves; ++I)
    {
        const auto& G = Graves[I];
        auto* Root = Group(GravePlot(I)+FVector(0,0,Yard->GetRelativeLocation().Z));
        Part(Root,G.Id>=0 ? FString(TEXT("StoneNamed")) : FString::Printf(TEXT("Stone%d_%d"),FMath::Clamp(G.Class,0,4),I%2));
        Part(Root,FString::Printf(TEXT("Mound%d"),I%3));
        auto* Wall = NewObject<UBoxComponent>(VillageRoot->GetOwner());
        Wall->SetupAttachment(Root);
        Wall->SetRelativeLocation(FVector(0,0,50));
        Wall->SetBoxExtent(FVector(16,30,50));
        Wall->SetCollisionProfileName(TEXT("BlockAll"));
        Wall->RegisterComponent();
        Headstones.Add(Root);
    }
}

void ACyradilController::NearGraves(TFunctionRef<void(int32 Kind,int32 Id,FVector At,double Bonus)> Try) const
{
    for (int32 I=0; I<WalkerIds.Num(); ++I)
        if (const auto* F = Fighter(WalkerIds[I]); F && F->Down>0)
            Try(FReach::Fallen,WalkerIds[I],Walkers[I]->GetActorLocation()-FVector(0,0,100),100);
    if (!Yard || InOven()) return;
    const FVector Here = Hero->GetActorLocation()-FVector(0,0,100);
    if (FVector::Dist2D(Here,Yard->GetComponentLocation())>1600) return;
    for (int32 I=0; I<Headstones.Num(); ++I)
        Try(FReach::Grave,ShownGraves-Headstones.Num()+I,Headstones[I]->GetComponentLocation()-FVector(40,0,0),40);
    Try(FReach::Memorial,0,Yard->GetComponentLocation()+FVector(-20,0,0),20);
}

FString ACyradilController::MemberPrompt(const FReach& Reach) const
{
    if (Reach.Kind==FReach::Fallen) return TEXT("E   Help ")+Words(Crew().FirstName(Members::Slot(Reach.Id)))+TEXT(" up");
    if (Reach.Kind==FReach::Memorial) return TEXT("E   Read the memorial");
    return TEXT("E   Read ")+Words(Crew().Graves[Reach.Id].Name)+TEXT("’s stone");
}

void ACyradilController::UseMemberReach(const FReach& Reach)
{
    if (Reach.Kind==FReach::Memorial)
    {
        OpenGuildPanel();
        GuildTab = 4;
        return ShowGuildPanel();
    }
    if (Reach.Kind==FReach::Fallen)
    {
        const int32 Index = WalkerIds.Find(Reach.Id);
        auto* F = Fighter(Reach.Id);
        if (Index==INDEX_NONE || !F || !F->Raise()) return;
        Walkers[Index]->Rise();
        Hero->Nod();
        CombatNote = WorkerName(Reach.Id)+TEXT(" is back on their feet");
        NoteTime = 2.5f;
        return;
    }
    const auto& G = Crew().Graves[Reach.Id];
    TArray<FString> Deeds;
    if (G.Missions) Deeds.Add(FString::Printf(TEXT("%d mission%s"),G.Missions,G.Missions>1 ? TEXT("s") : TEXT("")));
    if (G.Raids) Deeds.Add(FString::Printf(TEXT("%d raid%s"),G.Raids,G.Raids>1 ? TEXT("s") : TEXT("")));
    if (G.Kills) Deeds.Add(FString::Printf(TEXT("%d kill%s"),G.Kills,G.Kills>1 ? TEXT("s") : TEXT("")));
    Notice = FString::Printf(TEXT("%s, %s, level %d    ·    Day %d    ·    %s"),*Words(G.Name),
        *FString(Members::ClassNames[G.Class]).ToLower(),G.Level,G.Day,*Words(G.Cause));
    if (Deeds.Num()) Notice += TEXT("    ·    ")+FString::Join(Deeds,TEXT(", "));
    NoticeTime = 8;
}
