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

namespace
{
void Shot(const FString& Name) { FScreenshotRequest::RequestScreenshot(Name+TEXT(".png"),true,false); }
}

/** Visits every place, person, road, patch, chest and kind of mission in the vale. */
void ACyradilController::SmokeVale(float Delta)
{
    SmokeTime+=Delta;
    if (SmokeTime<(SmokeStep==0 ? 2.f : 1.f)) return;
    SmokeTime=0;
    auto Click=[this](const FString& Name) {
        auto Button=FindControl(Overlay.ToSharedRef(),FName(*Name));
        checkf(Button,TEXT("Missing button %s"),*Name);
        Button->SimulateClick();
    };
    auto Stand=[this](FVector At) {
        Ground(At);
        Hero->SetActorLocation(At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
    };
    auto& Village=Look->Village;
    auto& Board=Village.Board;
    // The tour is about the places, not about surviving them.
    Health=Look->Effective().MaxHealth();
    const int32 Step=SmokeStep++;
    constexpr int32 Tour=100, People=200, Errands=300;
    if (Step==0)
    {
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=9;
        Look->Validate();
        Travel(INDEX_NONE);
        return;
    }
    if (Step==1)
    {
        for (int32 I=0; I<Briar::Sites-Briar::Works; ++I)
        {
            if (I+Briar::WestBridge==Briar::Lamps) continue;
            Village.State.Site[Briar::Works+I].Level=1;
            UpdateSite(Briar::Works+I);
        }
        return;
    }
    if (Step==2)
    {
        int32 Steep=0, Blocked=0, Checked=0;
        const auto Body=FCollisionShape::MakeCapsule(38,88);
        FCollisionQueryParams Query(NAME_None,false,Hero);
        for (auto& Person : Family) Query.AddIgnoredActor(Person.Get());
        for (int32 A=0; A<Crossings.Num(); ++A)
            for (const auto& Link : Links[A])
            {
                if (Link.To<A) continue;
                const int32 Parts=FMath::Max(1,FMath::CeilToInt(Link.Length/60));
                double Before=0;
                for (int32 I=0; I<=Parts; ++I)
                {
                    FVector At=Square+FMath::Lerp(Crossings[A],Crossings[Link.To],double(I)/Parts);
                    Ground(At);
                    ++Checked;
                    if (I && FMath::Abs(At.Z-Before)>62)
                    {
                        ++Steep;
                        UE_LOG(LogTemp,Display,TEXT("VALE steep %.0f at %s"),At.Z-Before,*(At-Square).ToString());
                    }
                    Before=At.Z;
                    if (GetWorld()->OverlapBlockingTestByChannel(At+FVector(0,0,125),FQuat::Identity,ECC_Pawn,Body,Query))
                    {
                        ++Blocked;
                        UE_LOG(LogTemp,Display,TEXT("VALE blocked at %s"),*(At-Square).ToString());
                    }
                }
            }
        UE_LOG(LogTemp,Display,TEXT("VALE ROADS %d checked, %d steep, %d blocked"),Checked,Steep,Blocked);
        for (int32 A=0; A<Briar::West; ++A)
        {
            const auto& Way=Route(900,A,(A+9)%Briar::West);
            checkf(Way.Path.Num()>2 && Way.Length>300,TEXT("No way from site %d"),A);
        }
        Routes.Reset();
        SmokeStep=Tour;
        return;
    }
    if (Step>=Tour && Step<Tour+2*Places.Num())
    {
        const int32 Id=(Step-Tour)/2;
        const auto& Place=Places[Id];
        if (Step%2==0)
        {
            Stand(Square+Place.At+FVector(-420,0,0));
            Hero->Distance=1500;
            return;
        }
        const FVector Here=Hero->GetActorLocation()-Square;
        checkf(FMath::Abs(Here.Z-Place.At.Z)<650,TEXT("%s stands at %.0f, not %.0f"),*Place.Name,Here.Z,Place.At.Z);
        checkf(PlaceAt(Here)==Id || PlaceAt(Here)!=INDEX_NONE,TEXT("Nobody knows this is %s"),*Place.Name);
        int32 Near=0;
        for (const auto& Beast : Pack)
        {
            Near+=FVector::Dist2D(Beast->GetActorLocation(),Hero->GetActorLocation())<6000;
            checkf(Beast->GetActorLocation().Z>-400,TEXT("%s fell through"),*Beast->Title());
        }
        UE_LOG(LogTemp,Display,TEXT("VALE %s ok, %d beasts, height %.0f"),*Place.Name,Near,Here.Z);
        Shot(FString::Printf(TEXT("Vale%02d"),Id));
        if (Id==Places.Num()-1) SmokeStep=People;
        return;
    }
    if (Step>=People && Step<People+3*Recruit::Count)
    {
        const int32 Who=(Step-People)/3, Id=Recruit::First+Who;
        const auto& A=Recruit::Band[Who];
        switch ((Step-People)%3)
        {
        case 0:
        {
            const auto* Camp=FindSpot(TEXT("recruit"),UTF8_TO_TCHAR(A.Look));
            check(Camp);
            Stand(Square+Camp->At+FRotator(0,Camp->Yaw,0).Vector()*140);
            Hero->Distance=640;
            break;
        }
        case 1:
        {
            const int32 Index=WalkerIds.Find(Id);
            checkf(Index>=0,TEXT("%hs is not at their camp"),A.Name);
            const FVector Gap=Walkers[Index]->GetActorLocation()-Hero->GetActorLocation();
            checkf(Gap.Size()<211,TEXT("%hs is out of reach by %s"),A.Name,*Gap.ToString());
            Hero->SetActorRotation(Gap.GetSafeNormal2D().Rotation());
            Shot(FString::Printf(TEXT("Recruit%d"),Who));
            Speaker=Family.Num()+Id;
            RecruitSpeaker=Id;
            Line=0;
            check(Dialogue()==UTF8_TO_TCHAR(A.Greeting) && !CanJoin(Who));
            Use();
            check(Village.Band.Met[Who] && Dialogue()==UTF8_TO_TCHAR(A.Asking));
            Use();
            check(RecruitSpeaker<0);
            break;
        }
        case 2:
        {
            if (A.Deed==Recruit::Bring) Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,A.Target,A.Need)));
            else
                for (int32 I=0; I<A.Need; ++I)
                    for (int32 S=0; S<Beast::SpeciesCount; ++S)
                        if (A.Deed==Recruit::SlayOne ? S==A.Target : Beast::Species[S].Family==A.Target)
                        {
                            Village.Band.Slay(S);
                            break;
                        }
            Speaker=Family.Num()+Id;
            RecruitSpeaker=Id;
            Line=0;
            check(CanJoin(Who) && Dialogue()==UTF8_TO_TCHAR(A.Joining));
            Use();
            check(Village.Band.Joined[Who]);
            check(Look->Party.Contains(Id)==(Who<Recruit::Party));
            break;
        }
        }
        if (Step==People+3*Recruit::Count-1) SmokeStep=Errands;
        return;
    }
    switch (Step-Errands)
    {
    case 0:
    {
        TSet<FString> Kinds;
        for (int32 I=0; I<Nodes.Num(); ++I)
        {
            auto& Node=Nodes[I];
            Stand(Node.At+FVector(-90,0,0));
            const auto Reach=Within();
            checkf(Reach.Kind!=FReach::None || NearbyDoor()>=0,TEXT("Nothing in reach at %s %d, %s"),*Node.Kind,I,*(Node.At-Square).ToString());
            if (Kinds.Contains(Node.Kind)) continue;
            Kinds.Add(Node.Kind);
            const int32 Before=Look->Carried()+Village.State.Stock[Briar::Lumber]+Village.State.Stock[Briar::Mine];
            GatherNode(I);
            FinishGathering(false);
            check(Node.Empty>0 && Look->Carried()+Village.State.Stock[Briar::Lumber]+Village.State.Stock[Briar::Mine]>Before);
        }
        check(Kinds.Num()==8);
        const auto* Stones=FindSpot(TEXT("visit"),TEXT("Stones"));
        Stand(Square+Stones->At);
        check(Within().Kind==FReach::Stones);
        Stand(Square+Landmarks[Briar::Shrine-Briar::WestBridge]+FVector(-90,0,0));
        check(Within().Kind==FReach::Shrine);
        check(UseReach() && Boons.Amount[Spells::Empower]==15);
        for (int32 I=0; I<Chests.Num(); ++I)
        {
            if (Chests[I].bInside) continue;
            Stand(Chests[I].At+FVector(-100,0,0));
            checkf(Within().Kind==FReach::Chest,TEXT("Chest %d is out of reach at %s"),I,*(Chests[I].At-Square).ToString());
            check(UseReach() && (Village.Opened>>I&1));
        }
        check(!Bags.IsEmpty() && Bags.Last().Items.Num()>=2);
        break;
    }
    case 1:
        for (auto& Q : Board.Slot) Q={};
        Board.Slot[0]={Quest::Deliver,Quest::Fen,1,0,1,0,Quest::Taken,10,5,20};
        Board.Slot[1]={Quest::Rescue,1,1,0,2,1,Quest::Taken,10,5,20};
        Board.Slot[2]={Quest::Gather,Loot::Berries,3,0,1,2,Quest::Taken,10,5,20};
        Board.Slot[3]={Quest::Hunt,Beast::Briars,1,0,1,2,Quest::Taken,10,5,20};
        SpendMaterial(Loot::Berries,Look->Count(Loot::Material,Loot::Berries));
        Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::Berries,2)));
        check(!QuestReady(Board.Slot[2]) && QuestCount(Board.Slot[2])==2);
        Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::Berries,1)));
        check(QuestReady(Board.Slot[2]));
        for (int32 I=0; I<4; ++I)
        {
            FVector At;
            checkf(QuestPoint(Board.Slot[I],At),TEXT("No marker for mission %d"),I);
        }
        Stand(Family[Quest::Fen]->GetActorLocation()+FVector(-150,0,0));
        break;
    case 2:
        Hero->Distance=1060;
        check(NearbyVillager()==Quest::Fen);
        Speaker=INDEX_NONE;
        Use();
        check(Speaker==Quest::Fen && Board.Slot[0].State==Quest::Ready);
        LeaveConversation();
        Shot(TEXT("Tracker"));
        break;
    case 3:
    {
        int32 Spot=0;
        for (const auto& S : Spots)
            if (S.Kind==TEXT("lost") && Spot++==1) Stand(Square+S.At+FVector(-140,0,0));
        break;
    }
    case 4:
        check(WalkerIds.Contains(LostFolk+1));
        check(Within().Kind==FReach::Lost && Within().Id==1);
        check(UseReach() && Escorted.Contains(1));
        Shot(TEXT("Rescue"));
        Stand(Hero->GetActorLocation()+FVector(500,600,0));
        break;
    case 5:
        check(WalkerIds.Contains(LostFolk+1) &&
            FVector::Dist2D(Walkers[WalkerIds.Find(LostFolk+1)]->GetActorLocation(),Hero->GetActorLocation())<950);
        Stand(Square+FVector(-700,-6500,0));
        break;
    case 6:
        check(Board.Slot[1].State==Quest::Ready && !Escorted.Contains(1));
        Hero->SetActorLocation(Square+FVector(-900,-7000,103));
        Summon(Beast::Briarling,2,Square+FVector(-900,-6700,0));
        DamageFoe(Pack[0],999);
        check(Board.Slot[3].State==Quest::Ready);
        Shot(TEXT("Market"));
        break;
    case 7:
        Travel(0);
        break;
    case 8:
        Shot(TEXT("HallBand"));
        break;
    case 9:
    {
        check(WalkerIds.Contains(Recruit::First+4));
        Hero->SetActorLocation({395,-400,103});
        Use();
        check(bBoard);
        const int32 Coins=Look->Gold;
        for (int32 I=0; I<4; ++I)
        {
            Click(FString::Printf(TEXT("Poster%d"),I));
            Click(TEXT("Claim reward"));
        }
        check(Look->Gold==Coins+40 && Board.Done==4 && Look->Count(Loot::Material,Loot::Berries)==0);
        Back();
        break;
    }
    case 10:
        // Lamps are the last work standing between the village and its evenings.
        Village.State.Site[Briar::Works+Briar::Lamps-Briar::WestBridge].Level=1;
        UpdateSite(Briar::Works+Briar::Lamps-Briar::WestBridge);
        ToggleWorldMap();
        check(bWorldMap);
        break;
    case 11:
        Shot(TEXT("ValeMap"));
        break;
    case 12:
        Click(TEXT("World map"));
        Click(TEXT("The vale"));
        Back();
        check(!Busy());
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL VALE PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}

/** Runs The Buried Oven from the door to the Keeper's hoard. */
void ACyradilController::SmokeOven(float Delta)
{
    SmokeTime+=Delta;
    if (SmokeTime<(SmokeStep==0 ? 2.f : 1.f)) return;
    SmokeTime=0;
    Health=Look->Effective().MaxHealth();
    auto Stand=[this](FVector At) {
        Hero->SetActorLocation(OvenOrigin+At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
    };
    auto& Board=Look->Village.Board;
    auto Boss=[this]() -> AMonster* {
        for (auto& Beast : Pack)
            if (Beast->Species==Beast::OvenKeeper) return Beast;
        return nullptr;
    };
    auto Light=[&](int32 Stamp) {
        const int32 Id=Furnaces.IndexOfByPredicate([Stamp](const FSpot& F) { return int32(F.Tag)==Stamp; });
        check(Id>=0);
        for (const FVector Side : {FVector(-150,0,0),FVector(-190,0,0),FVector(-220,0,0)})
        {
            Stand(Furnaces[Id].At+Side);
            if (Within().Kind==FReach::Furnace) break;
        }
        checkf(Within().Kind==FReach::Furnace && Within().Id==Id,TEXT("Furnace %d is out of reach"),Stamp);
        check(UseReach());
    };
    switch (SmokeStep++)
    {
    case 0:
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=9;
        Look->Validate();
        Travel(INDEX_NONE);
        break;
    case 1:
        Board.Slot[0]={Quest::Dungeon,Quest::LightOven,3,0,6,0,Quest::Taken,10,5,20};
        Board.Slot[1]={Quest::Dungeon,Quest::SlayKeeper,1,0,8,0,Quest::Taken,10,5,20};
        Hero->SetActorLocation(Square+OvenDoor+FVector(-170,0,110));
        Hero->Distance=1300;
        break;
    case 2:
        checkf(NearbyDoor()==OvenRoom,TEXT("The Oven's door is out of reach from %s"),*(Hero->GetActorLocation()-Square).ToString());
        Shot(TEXT("OvenDoor"));
        break;
    case 3:
        Use();
        check(InOven() && NearbyDoor()==OvenRoom);
        break;
    case 4:
        check(Hero->GetCharacterMovement()->IsMovingOnGround());
        Shot(TEXT("OvenPorch"));
        Stand(FVector(2600,0,0));
        break;
    case 5:
        check(Pack.Num()>=4 && !Boss());
        Shot(TEXT("OvenHub"));
        Light(1);
        check(Burning==1);
        break;
    case 6:
    {
        Shot(TEXT("OvenFurnace"));
        const int32 Before=Dens.Num();
        Light(3);
        check(!Burning && Dens.Num()==Before+2);
        Light(1);
        Light(2);
        check(Burning==2 && OvenGate->IsVisible());
        Light(3);
        check(Burning==3 && !OvenGate->IsVisible() && Board.Slot[0].State==Quest::Ready);
        Stand(FVector(5600,0,0));
        break;
    }
    case 7: case 8: case 9:
        break;
    case 10:
        check(Boss());
        Shot(TEXT("OvenKeeper"));
        DamageFoe(Boss(),Boss()->Combat.Health*3/5);
        break;
    case 11:
        check(Boss() && Boss()->bRallied && Pack.Num()>=3);
        Shot(TEXT("OvenRally"));
        DamageFoe(Boss(),9999);
        check(Board.Slot[1].State==Quest::Ready);
        break;
    case 12:
    {
        const int32 Hoard=Chests.IndexOfByPredicate([](const FTrove& T) { return T.Kind==TEXT("Hoard"); });
        Hero->SetActorLocation(Chests[Hoard].At+FVector(-110,0,103));
        check(Within().Kind==FReach::Chest && UseReach());
        check(Bags.Last().Items.ContainsByPredicate([](const FHeirItem& Item) { return Item.Kind==Loot::Gear && Training::IsLegendary(Item.Base) && Item.Type==Loot::Weapon; }));
        break;
    }
    case 13:
        Shot(TEXT("OvenHoard"));
        Travel(INDEX_NONE);
        break;
    case 14:
        check(RoomIndex==INDEX_NONE && FVector::Dist2D(Hero->GetActorLocation(),Square+OvenDoor)<400);
        check(!Pack.ContainsByPredicate([](const auto& Beast) { return Beast->GetActorLocation().X<Rooms.X+20000 && Beast->GetActorLocation().X>-20000; }));
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL OVEN PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}
#endif
