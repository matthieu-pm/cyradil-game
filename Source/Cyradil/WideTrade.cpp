#include "WideWorld.h"
#include "Cyradil.h"
#include "Creatures.h"
#include "GuildArt.h"
#include "GuildLayout.h"
#include "Monster.h"
#include "Stores.h"
#include "Components/InstancedStaticMeshComponent.h"

// What the towns and wilds hand on to the trades, the realms and their soldiers.

FString FWideWorld::Resource(int32 Kind) { return Kind==Fish ? FString(TEXT("Shoal")) : FString(UTF8_TO_TCHAR(Contract::Grown[Kind].Key)); }

void FWideWorld::Sparkle(FGrowing& Node, bool Glint)
{
    if (Node.Spark)
    {
        TArray<USceneComponent*> Lights;
        Node.Spark->GetChildrenComponents(true,Lights);
        for (auto* Light : Lights) Light->DestroyComponent();
        Node.Spark->DestroyComponent();
        Node.Spark = nullptr;
    }
    Node.bGlint = Glint;
    if (Glint) Node.Spark = ACyradilController::AddGlint(Root,Node.At-ACyradilController::Square);
}

void FWideWorld::Harvest(int32 Id)
{
    const auto& Node = Growing[Id];
    Owner.GatherResource(Resource(Node.Kind),Node.Level,Node.At,Node.bGlint,[this,Key=Node.Key] {
        Look().Drain(Key);
        WildClock = 0;
    });
}

int32 FWideWorld::Holding(const Contract::FJob& J) const
{
    const int32 Id = Trades::FindResource(Contract::Grown[J.Item].Key);
    return Id<0 ? 0 : Owner.Look->Count(Loot::Material,Trades::Resources[Id].Id);
}

bool FWideWorld::Deliver(const Contract::FJob& J)
{
    const int32 Id = Trades::FindResource(Contract::Grown[J.Item].Key);
    return Id>=0 && Owner.SpendMaterial(Trades::Resources[Id].Id,J.Need);
}

void FWideWorld::Credit(int32 Place, int32 Fame)
{
    if (Place>=0 && Place<Realms::Places) Owner.CreditCity(Place,Fame);
}

void FWideWorld::OpenBench() { Owner.OpenBench(Stores::Bench(Visit.Tag%Stores::StoreCount)); }
void FWideWorld::OpenChapter(int32 Place) { Owner.OpenChapter(Place); }
void FWideWorld::OpenCourt(int32 Place)
{
    const int32 Ruler = Place<Realms::Places ? Owner.RealmOwner(Place) : INDEX_NONE;
    Owner.OpenDiplomacy(Ruler>=0 && Ruler<Realms::Kingdoms ? Ruler : INDEX_NONE);
}

// Shops ---------------------------------------------------------------------------------------------------------------

void FWideWorld::OpenShop()
{
    if (Visit.Place==INDEX_NONE || Visit.Kind!=FVisit::Shop) return;
    const auto& P = Land.Places[Visit.Place];
    Counter = ChestKey(Visit.Place,Visit.Mark);
    auto& Store = Counters.FindOrAdd(Counter);
    // New goods come in every other day.
    const int32 Day = Look().Day()/2;
    if (Store.Day!=Day)
    {
        Store.Day = Day;
        Store.Shelf = Stores::Stock(Visit.Tag%Stores::StoreCount,(P.Low+P.High)/2,Terra::Hash(Counter,Day,61));
    }
    Store.Place = Visit.Place;
    Store.Tag = Visit.Tag%Stores::StoreCount;
    Store.Note.Reset();
    for (const auto& Who : People)
        if (Who.bRoom && Who.Role==FPerson::Keeper) Store.Keeper = Who.Name;
    Owner.Shop = ACyradilController::WideShop;
    Owner.ShowPanel(Owner.ShopWindow());
}

void FWideWorld::Buy(int32 Index)
{
    auto* Store = Counters.Find(Counter);
    if (!Store || Index<0 || Index>=int32(Store->Shelf.size())) return;
    auto& Offer = Store->Shelf[Index];
    const int32 Price = Stores::BuyPrice(Offer.Item,Owner.Look->Effective().NegotiationPercent(),Owner.Markup(Store->Place));
    const auto Item = FHeirItem::From(Offer.Item);
    if (Owner.Look->Gold<Price)
    {
        Store->Note = FString::Printf(TEXT("%s costs %d gold. You have %d."),*Item.Name(),Price,Owner.Look->Gold);
        return Owner.ShowPanel(Owner.ShopWindow());
    }
    Owner.Look->Gold -= Price;
    Owner.Look->Add(Item);
    if (--Offer.Left<=0) Store->Shelf.erase(Store->Shelf.begin()+Index);
    Store->Note = FString::Printf(TEXT("Bought %s for %d gold"),*Item.Name(),Price);
    Owner.Changed();
}

void FWideWorld::Sell(int32 Index)
{
    auto* Store = Counters.Find(Counter);
    if (!Store || !Owner.Look->Items.IsValidIndex(Index) || Owner.Look->Items[Index].bWorn || !Stores::Buys(Store->Tag,Owner.Look->Items[Index].Rule())) return;
    const int32 Price = Stores::SellPrice(Owner.Look->Items[Index].Rule(),Owner.Look->Effective().NegotiationPercent());
    FHeirItem Rest = Owner.Look->Remove(Index);
    if (Rest.Count<=0) return;
    const FString Name = Rest.Name();
    if (--Rest.Count>0) Owner.Look->Add(Rest);
    Owner.Look->Gold += Price;
    Store->Note = FString::Printf(TEXT("Sold %s for %d gold"),*Name,Price);
    Owner.Changed();
}

// Soldiers ------------------------------------------------------------------------------------------------------------

bool FWideWorld::Foes(int32 Place) const
{
    if (Place<0 || Place>=Realms::Places || !Realms::Sites[Place].Held) return false;
    const int32 Ruler = Owner.RealmOwner(Place);
    // Strongholds nobody rules have fallen to deserters.
    return Ruler<0 ? !Terra::Settled(Land.Places[Place].Kind) : Owner.AtWarWith(Ruler);
}

void FWideWorld::Arm(int32 Id)
{
    auto& Set = Standing[Id];
    for (int32 I=People.Num()-1; I>=0; --I)
        if (People[I].Place==Id && People[I].Role==FPerson::Guard)
        {
            if (Talker==I) Leave(false);
            else if (Talker>I) --Talker;
            Dismiss(People[I]);
            People.RemoveAt(I);
        }
    for (int32 I=Owner.Dens.Num()-1; I>=0; --I)
        if (Owner.Dens[I].Place==Id && Owner.Dens[I].bTroop)
        {
            if (auto* Beast = Owner.Dens[I].Beast.Get())
            {
                if (Owner.Foe==Beast) Owner.Foe = nullptr;
                Owner.Pack.Remove(Beast);
                Beast->Destroy();
            }
            Owner.Dens.RemoveAt(I);
        }
    Set.Ruler = Id<Realms::Places ? Owner.RealmOwner(Id) : INDEX_NONE;
    Set.bFoe = Foes(Id);
    Set.Troops = 0;
    const auto& P = Land.Places[Id];
    const bool Town = Terra::Settled(P.Kind);
    if (Town && Set.Ruler<0) return;
    const int32 Arms = Set.Ruler>=0 && Set.Ruler<Realms::Kingdoms ? Set.Ruler : P.Realm;
    struct FPosting { double E, N; float Yaw; int32 Rank; };
    TArray<FPosting> Postings;
    for (const auto& Mark : Plans[Id].Marks)
        if (Mark.Kind=="guard" || Mark.Kind=="soldier" || Mark.Kind=="captain")
            Postings.Add({Mark.X,Mark.Y,float(Mark.Yaw),Mark.Kind=="captain" ? 2 : Postings.Num()%3==2});
    if (Postings.IsEmpty() && !(Town && Set.bFoe)) return;
    if (Set.bFoe)
    {
        // In war the garrison turns out round its captain, as many as the realm can spare.
        const int32 Muster = FMath::Clamp(Owner.Look->Realms.State.Defence(Id)/9,Town ? 6 : 4,14);
        const double Ring = FMath::Max(6.,Plans[Id].Plaza*.6);
        const bool Led = Postings.ContainsByPredicate([](const FPosting& Post) { return Post.Rank==2; });
        for (int32 K=Postings.Num(); K<Muster+Led; ++K)
            Postings.Add({P.X+Ring*FMath::Cos(K*2.4),P.Y+Ring*FMath::Sin(K*2.4),float(K*50),K%3==2});
        if (!Led) Postings.Add({P.X,P.Y-3,180,2});
    }
    for (const auto& Post : Postings)
    {
        const FVector At = Spot(Post.E,Post.N,Land.At(Post.E,Post.N,false).Height);
        const int32 Species = Beast::Soldier(Arms,Post.Rank);
        if (Set.bFoe)
        {
            Lair(Species,Post.Rank==2 ? P.High : (P.Low+P.High)/2,Open(At,48),Id,Post.Rank==2,false);
            Owner.Dens.Last().bTroop = true;
            ++Set.Troops;
            continue;
        }
        FPerson Who;
        Who.Role = FPerson::Guard;
        Who.Place = Id;
        Who.Mark = 5000+People.Num();
        Who.Name = Post.Rank==2 ? TEXT("Captain") : TEXT("Guard");
        Who.At = At;
        Who.Yaw = Post.Yaw;
        Who.Species = Species;
        People.Add(MoveTemp(Who));
    }
}

/** Follows wars and conquests wherever the heir can see them, and hands over a place once its garrison has fallen. */
void FWideWorld::TickTroops()
{
    for (auto& Entry : Standing)
    {
        const int32 Id = Entry.Key;
        auto& Set = Entry.Value;
        if (Id>=Realms::Places || !Realms::Sites[Id].Held) continue;
        if (Set.Ruler!=Owner.RealmOwner(Id) || Set.bFoe!=Foes(Id)) return Arm(Id);
        if (!Set.bFoe || !Set.Troops || Owner.Raiding()) continue;
        int32 Left = 0;
        for (const auto& Den : Owner.Dens)
            if (Den.Place==Id && Den.bTroop) Left += Den.Beast.IsValid() ? Den.Beast->Combat.Health>0 : Den.Empty<=0;
        if (Left) continue;
        Owner.TakePlace(Id);
        return Arm(Id);
    }
}
