#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Monster.h"
#include "Smoke.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ProceduralMeshComponent.h"
#include "UnrealClient.h"
#include "Widgets/Input/SButton.h"

using namespace Trades;

namespace
{
void Shot(const FString& Name) { FScreenshotRequest::RequestScreenshot(Name+TEXT(".png"),true,false); }
int32 FindRecipe(const char* Name)
{
    for (int32 I=0; I<RecipeCount; ++I) if (!FCStringAnsi::Strcmp(Recipes[I].Name,Name)) return I;
    checkf(false,TEXT("No recipe called %s"),UTF8_TO_TCHAR(Name));
    return INDEX_NONE;
}
}

/** Gathers, refines, crafts with good and bad timing, has a member fill an order, then saves and loads. */
void ACyradilController::SmokeTrades(float Delta)
{
    SmokeTime+=Delta;
    auto Click=[this](const FString& Name) {
        auto Button=FindControl(Overlay.ToSharedRef(),FName(*Name));
        checkf(Button,TEXT("Missing button %s"),*Name);
        Button->SimulateClick();
    };
    auto Choose=[this,&Click](const FString& Name) {
        for (BenchPage=0; BenchPage<20; ++BenchPage)
        {
            ShowBench();
            if (FindControl(Overlay.ToSharedRef(),FName(*Name))) break;
        }
        Click(Name);
    };
    auto Stand=[this](FVector At) {
        Ground(At);
        Hero->SetActorLocation(At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
    };
    auto Give=[this](int32 Material, int32 Count) { Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Material,Count))); };
    auto NodeOf=[this](const TCHAR* Kind) {
        const int32 Id=Nodes.IndexOfByPredicate([&](const FTrove& Node) { return Node.Kind==Kind; });
        checkf(Id>=0,TEXT("No node of %s"),Kind);
        return Id;
    };
    auto& S=Look->Craft.State;
    auto& G=Look->Village.State;
    Health=Look->Effective().MaxHealth();
    // Holds a step until something has happened, then lets the next one begin.
    auto Next=[this] { SmokeTime=0; ++SmokeStep; };
    constexpr int32 Kinds=6, Tour=10, Craft=40;
    static const TCHAR* const Patch[Kinds]={TEXT("Clay"),TEXT("Wood"),TEXT("Herbs"),TEXT("Berries"),TEXT("Ore"),TEXT("Shoal")};

    if (SmokeStep==0)
    {
        if (SmokeTime<2) return;
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Craft={};
        Travel(INDEX_NONE);
        return Next();
    }
    if (SmokeStep==1)
    {
        // Ore from further afield asks for more than a beginner has.
        const FVector Here=Hero->GetActorLocation();
        check(!GatherResource(TEXT("OreCopper"),8,Here) && !AtWork() && Notice.Contains(TEXT("level 5")));
        check(GatherPrompt(TEXT("OreCopper")).Contains(TEXT("Needs Mining 5")) && GatherPrompt(TEXT("Herbs"))==TEXT("E   Pick moor herbs"));
        for (int32 Id=0; Id<ResourceCount; ++Id) check(!GatherPrompt(UTF8_TO_TCHAR(Trades::Resources[Id].Key)).IsEmpty());
        for (int32 Tool=0; Tool<Loot::ToolCount; ++Tool) Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Tool,Tool,1)));
        check(Look->ToolGrade(Loot::Pick)==0 && Look->ToolGrade(Loot::Rod)==0);
        SmokeStep=Tour;
        SmokeTime=0;
        return;
    }
    if (SmokeStep>=Tour && SmokeStep<Tour+4*Kinds)
    {
        const int32 Which=(SmokeStep-Tour)/4, Part=(SmokeStep-Tour)%4, Id=NodeOf(Patch[Which]);
        auto& Node=Nodes[Id];
        const bool Fish=Which==5;
        if (Part==0)
        {
            Stand(Node.At+(Fish ? FVector(0,130,0) : FVector(-110,0,0)));
            Hero->Distance=620;
            Node.Empty=0;
            return Next();
        }
        if (Part==1)
        {
            if (SmokeTime<1.2f) return;
            checkf(Within().Kind==FReach::Node,TEXT("%s is out of reach at %s"),*Node.Kind,*(Node.At-Square).ToString());
            Use();
            checkf(AtWork() && !Hero->Work.IsNone(),TEXT("Work on %s didn't start: %s"),*Node.Kind,*Notice);
            return Next();
        }
        if (Part==2)
        {
            if (Fish)
            {
                if (Gathering.Phase==FGathering::Wait && SmokeTime>.8f && SmokeTime-Delta<=.8f) Shot(TEXT("TradesFishWait"));
                if (Gathering.Phase==FGathering::Bite) { Use(); check(Gathering.Phase==FGathering::Reel); Shot(TEXT("TradesFishReel")); return; }
                if (Gathering.Phase==FGathering::Reel && Gathering.Line.Gap()<Gathering.Line.Width*.2f) StrikeWork();
            }
            else
            {
                const float Through=Gathering.Clock/Gathering.Length;
                // Four moments of one stroke show how the tool sits in the hand.
                if (Which==1 || Which==2)
                    for (int32 I=0; I<4; ++I)
                        if (const float When=.55f+.2f*I; Gathering.Clock>=When && Gathering.Clock-Delta<When) Shot(FString::Printf(TEXT("TradesSwing%d%d"),Which,I));
                if (!Gathering.Swing && Through>=Gathering.Notch-.02f)
                {
                    Attack();
                    check(Gathering.Swing==1);
                    Shot(FString(TEXT("TradesGather"))+Patch[Which]);
                }
            }
            checkf(SmokeTime<14,TEXT("Still working on %s"),*Node.Kind);
            if (AtWork()) return;
            checkf(Node.Empty>0,TEXT("%s was never picked: %s"),*Node.Kind,*Notice);
            check(Hero->Work.IsNone() && Notice.StartsWith(TEXT("+")));
            UE_LOG(LogTemp,Display,TEXT("TRADES %s: %s"),*Node.Kind,*Notice);
            return Next();
        }
        SmokeTime=0;
        if (++SmokeStep==Tour+4*Kinds) SmokeStep=Craft;
        return;
    }
    if (SmokeTime<1) return;
    SmokeTime=0;
    switch (SmokeStep++-Craft)
    {
    case 0:
        check(Look->Count(Loot::Material,Loot::BlueClay)>=2 && Look->Count(Loot::Material,Loot::Shoal)>=1);
        for (int32 Trade : {Mining,Woodcutting,Herbalism,Fishing,Farming}) check(S.Hero[Trade].Xp>0 || S.Hero[Trade].Level>1);
        // Moving off gives the work up without spending the patch.
        {
            const int32 Id=NodeOf(TEXT("Wax"));
            Nodes[Id].Empty=0;
            Stand(Nodes[Id].At+FVector(-100,0,0));
            GatherNode(Id);
            check(AtWork());
            Gathering.Clock=1;
            Hero->AddMovementInput(FVector::ForwardVector,1);
            TickGathering(.016f);
            check(!AtWork() && Nodes[Id].Empty<=0);
        }
        // A hunter takes more off a beast.
        {
            S.Hero[Hunting].Level=90;
            FLootBag Bag;
            for (int32 I=0; I<40; ++I) Skin(Loot::ESource::Wolf,5,Bag);
            check(Bag.Items.Num()==2 && Bag.Items[0].Count>15);
            Bag.Items.Reset();
            Skin(Loot::ESource::Goblin,5,Bag);
            check(Bag.Items.IsEmpty());
            S.Hero[Hunting]={};
        }
        Travel(3);
        Stand(Inside(3)+FVector(-420,0,60));
        check(RoomBench()==0 && Prompt()==TEXT("E   Work at the forge and anvil"));
        Hero->Distance=760;
        break;
    case 1:
        G.Stock[Briar::Mine]=40;
        G.Stock[Briar::Lumber]=40;
        Give(Loot::Charcoal,12);
        Use();
        check(Station==0 && bHomeBench && Busy());
        Choose(TEXT("Vale iron bar"));
        check(Recipe==FindRecipe("Vale iron bar") && Affordable(Recipes[Recipe]));
        break;
    case 2:
        Shot(TEXT("TradesBench"));
        break;
    case 3:
        Click(TEXT("Make many"));
        check(Look->Count(Loot::Material,Loot::IronBar)>=5 && G.Stock[Briar::Mine]==25 && Look->Count(Loot::Material,Loot::Charcoal)==7);
        for (int32 I=0; I<2; ++I) CraftMany(5);
        check(Look->Count(Loot::Material,Loot::IronBar)>=12);
        S.Hero[Smithing].Level=30;
        Give(Loot::Leather,30);
        Give(Loot::BronzeBar,30);
        Give(Loot::SteelBar,30);
        ShowBench();
        Choose(TEXT("Steel sword"));
        break;
    case 4:
        Shot(TEXT("TradesSword"));
        break;
    case 5:
        Click(TEXT("Make one"));
        check(bTiming && Hero->Work==TEXT("Hammer"));
        break;
    case 6:
        Shot(TEXT("TradesTiming"));
        break;
    case 7:
        // A practised hand against a careless one, over enough swords to tell them apart.
        {
            FinishCraft(0);
            bTiming=false;
            double Points[2]={}, Rarity[2]={};
            for (int32 Hand=0; Hand<2; ++Hand)
                for (int32 I=0; I<60; ++I)
                {
                    const auto& R=Recipes[Recipe];
                    Timing.Begin(R,30,I+1);
                    while (!Timing.Finished())
                    {
                        Timing.Tick(.004f);
                        if (Hand ? Timing.Gap()<Timing.Width*.15f : Timing.Gap()>.3f) Timing.Strike();
                    }
                    check(Hand ? Timing.Score()>.9f : Timing.Score()<.1f);
                    const auto Made=FinishCraft(Timing.Score());
                    check(Made.Kind==Loot::Gear && Made.Type==Loot::Weapon);
                    Rarity[Hand]+=Made.Rarity;
                    for (int32 Bonus : Made.Bonus) Points[Hand]+=Bonus;
                    Look->Items.Pop();
                }
            UE_LOG(LogTemp,Display,TEXT("TRADES swords: careless %.2f rarity %.1f points, practised %.2f rarity %.1f points"),
                Rarity[0]/60,Points[0]/60,Rarity[1]/60,Points[1]/60);
            check(Rarity[1]>Rarity[0]+15 && Points[1]>Points[0]*1.5);
            ShowBench();
            // Played for real, through the keys.
            Click(TEXT("Make one"));
            check(bTiming);
        }
        break;
    case 8:
        for (int32 I=0; I<4000 && !Timing.Finished(); ++I)
        {
            Timing.Tick(.004f);
            SinceStrike=1;
            if (Timing.Gap()<Timing.Width*.15f) Use();
        }
        check(Timing.Finished());
        Shot(TEXT("TradesStruck"));
        break;
    case 9:
        check(!bTiming && Station==0 && LastMade.Kind==Loot::Gear && LastMade.Count==1);
        UE_LOG(LogTemp,Display,TEXT("TRADES made %s: %s"),*LastMade.Name(),*LastMade.Details());
        Shot(TEXT("TradesMade"));
        break;
    case 10:
    {
        Back();
        check(!Busy());
        // The other benches, as a city would open them.
        check(Hero->GetActorLocation().Equals(Inside(3)+FVector(-566,-226,103),30));
        S.Hero.fill({100,0});
        for (int32 I=0; I<Loot::MaterialCount; ++I) Give(I,40);
        OpenBench(Tailoring-FirstCraft);
        check(!bHomeBench);
        Choose(TEXT("Silk robes"));
        break;
    }
    case 11:
        Shot(TEXT("TradesTailor"));
        break;
    case 12:
        OpenBench(Alchemy-FirstCraft);
        BenchFilter=4;
        ShowBench();
        Choose(TEXT("Potion of might"));
        break;
    case 13:
        Shot(TEXT("TradesAlchemy"));
        break;
    case 14:
        // Everything without village goods can be made, and nothing it makes is broken or nameless.
        for (int32 Id=0; Id<RecipeCount; ++Id)
        {
            const auto& R=Recipes[Id];
            Station=R.Trade-FirstCraft;
            bHomeBench=true;
            for (const auto& Need : R.Needs) if (Need.Count) S.Put(G,Need.Id,Need.Count);
            Recipe=Id;
            const int32 Kinds_=int32(Patterns(R).size());
            Pattern=Id%Kinds_;
            check(TakeMaterials(R));
            const auto Made=FinishCraft(1);
            checkf(Made.Rule().Valid() && !Made.Name().IsEmpty() && !Made.Details().IsEmpty(),TEXT("Bad result from %s"),UTF8_TO_TCHAR(R.Name));
        }
        Travel(INDEX_NONE);
        Travel(4);
        OpenBench(Cooking-FirstCraft,true);
        BeginCraft();
        break;
    case 15:
        Shot(TEXT("TradesCooking"));
        break;
    case 16:
        ClosePanels();
        check(!bTiming && Station==INDEX_NONE);
        ToggleInventory();
        PackFilter=4;
        ShowPanel(Inventory());
        break;
    case 17:
        Shot(TEXT("TradesPack"));
        break;
    case 18:
    {
        auto Pick=[this](int32 Kind, int32 Type) {
            const int32 Index=Look->Items.IndexOfByPredicate([=](const FHeirItem& Item) { return Item.Kind==Kind && Item.Type==Type; });
            checkf(Index>=0,TEXT("The pack has no %d / %d"),Kind,Type);
            return Index;
        };
        const auto Before=Look->Effective();
        const int32 Damage=Look->Gear().Skill.Damage;
        UseGood(Pick(Loot::Meal,Loot::FishStew));
        check(Look->Effective().Value[Training::Vitality]==Before.Value[Training::Vitality]+4);
        SetInlay(Pick(Loot::Inlay,Loot::FineRuby),Loot::Torso);
        check(Look->Effective().Value[Training::Strength]==Before.Value[Training::Strength]+6);
        SetInlay(Pick(Loot::Inlay,Loot::RuneEdge),Loot::Weapon);
        check(Look->Gear().Skill.Damage>=Damage+5);
        PotionTime=0;
        Drink(Loot::Might);
        check(Look->Gear().Skill.Damage>=(Damage+5)*119/100 && S.Brewed(Loot::Might)==20);
        PotionTime=0;
        Drink(Loot::Fortune);
        check(Look->Effective().Value[Training::Luck]==Before.Value[Training::Luck]+10);
        PotionTime=0;
        Resources.Stamina=5;
        Drink(Loot::StaminaDraught);
        check(Resources.Stamina==100);
        UseGood(Pick(Loot::Ware,Loot::Broadheads));
        UseGood(Pick(Loot::Ware,Loot::Harness));
        check(S.Shots==40 && S.Horse()==20);
        SelectedItem=Pick(Loot::Inlay,Loot::RuneHaste);
        ShowPanel(Inventory());
        break;
    }
    case 19:
        Shot(TEXT("TradesInlay"));
        break;
    case 20:
        ClosePanels();
        S.Hero.fill({12,40});
        ToggleTrades();
        check(bTrades);
        break;
    case 21:
        Shot(TEXT("TradesWindow"));
        break;
    case 22:
    {
        ClosePanels();
        // A miner, a smith and one named recruit take work at the village.
        G.Funded=true;
        G.Site[0]={Briar::House,3};
        G.Site[1]={Briar::Smithy,2};
        G.Site[2]={Briar::Mine,1};
        G.Site[3]={Briar::Tailor,3};
        for (int32 I=0; I<4; ++I) UpdateSite(I);
        while (G.Size<4) check(G.Recruit());
        Look->Party.Reset();
        check(G.Assign(0,Briar::Smithy) && G.Assign(1,Briar::Mine));
        Look->Village.Band.Joined[0]=true;
        check(S.Assign(G,0,Briar::Tailor) && !S.Assign(G,0,Briar::Jeweler));
        S.Store.fill(0);
        G.Stock[Briar::Mine]=200;
        G.Stock[Briar::Lumber]=50;
        S.Store[Loot::Charcoal]=6;
        Travel(6+1);
        Stand(Inside(6+1)+FVector(-300,0,60));
        check(RoomBench()==0);
        break;
    }
    case 23:
        Use();
        Choose(TEXT("Vale iron bar"));
        BatchSize=3;
        ShowBench();
        Click(TEXT("Order 3 from the guild"));
        check(S.Orders.size()==1 && S.Status(G,S.Orders[0],[](int) { return false; })==Ready);
        Shot(TEXT("TradesHomeBench"));
        break;
    case 24:
    {
        Click(TEXT("Order book"));
        check(bTrades && TradesTab==2);
        S.Order(FindRecipe("Cobalt sword"),0,2,true,2);
        S.Order(FindRecipe("Homespun cloak"),0,1,false,0);
        S.Order(FindRecipe("Silver goblet"),0,4,false,1);
        TradesWindow();
        break;
    }
    case 25:
        Shot(TEXT("TradesOrders"));
        break;
    case 26:
    {
        const int32 Gold=Look->Gold;
        const auto Miner=S.Hand[1].Skill[Mining];
        // The village's own clock does the work.
        for (int32 I=0; I<12*30 && S.Store[Loot::IronBar]<3; ++I) TickSettlement(1);
        checkf(S.Store[Loot::IronBar]>=3,TEXT("Only %d bars"),S.Store[Loot::IronBar]);
        check(!S.Find(1) && S.Hand[0].Skill[Smithing].Xp>0 && S.Hand[1].Skill[Mining]!=Miner && Look->Gold>Gold);
        check(G.Stock[Briar::Smithy]>0);
        TradesTab=1;
        TradesWindow();
        break;
    }
    case 27:
        Shot(TEXT("TradesMembers"));
        break;
    case 28:
        S.ShelveItem(Loot::FItem::Make(Loot::Weapon,1,Loot::Rare));
        S.ShelveItem(Loot::FItem::Stack(Loot::Potion,Loot::Greater,3));
        for (int32 I=0; I<40; ++I) S.Store[I*2]+=I+1;
        Click(TEXT("Stores"));
        break;
    case 29:
        Shot(TEXT("TradesStores"));
        break;
    case 30:
    {
        const int32 Potions=Look->Count(Loot::Potion,Loot::Greater);
        Click(TEXT("Collect all"));
        check(S.Shelf.empty() && Look->Count(Loot::Potion,Loot::Greater)==Potions+3);
        Click(TEXT("Store my materials"));
        check(!Look->Items.ContainsByPredicate([](const FHeirItem& Item) { return Item.Kind==Loot::Material; }));
        S.ShelveItem(Loot::FItem::Make(Loot::Head,7,Loot::Uncommon));
        check(Save());
        const auto* Back=Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Back && Back->Craft==Look->Craft && Back->Items.Num()==Look->Items.Num());
        for (int32 I=0; I<Look->Items.Num(); ++I) check(Back->Items[I].Rule()==Look->Items[I].Rule());
        ClosePanels();
        // The market tab has more to list now.
        for (int32 I=0; I<Loot::MaterialCount; ++I) Give(I,3);
        G.Site[Briar::Works+Briar::Stalls-Briar::WestBridge].Level=1;
        LedgerTab=3;
        OpenLedger();
        break;
    }
    case 31:
        Shot(TEXT("TradesMarket"));
        break;
    case 32:
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL TRADES PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}
#endif
