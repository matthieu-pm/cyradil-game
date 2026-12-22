#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Monster.h"
#include "Stores.h"
#include "UnrealClient.h"
#include "WideWorld.h"
#include "Components/InstancedStaticMeshComponent.h"

/** Rides, sails, crawls, reads the map, shops, gathers, meets guards in peace and beats a garrison in war. */
void ACyradilController::SmokeTravel(float Delta)
{
    static int32 Faults = 0, Stop = 0, Frames = 0;
    static FVector From;
    static double Clock = 0, Busy = 0, Worst = 0;
    static TArray<TPair<int32,int32>> Mouths;
    static TArray<int32> Ports;
    SmokeTime+=Delta;
    auto& W=*Wide;
    auto Fail=[&](const FString& Text) {
        ++Faults;
        UE_LOG(LogTemp,Display,TEXT("TRAVEL FAULT %s"),*Text);
    };
    auto Say=[](const FString& Text) { UE_LOG(LogTemp,Display,TEXT("TRAVEL %s"),*Text); };
    auto Shot=[](const TCHAR* Name) { FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),true,false); };
    auto Next=[&] { SmokeTime=0; ++SmokeStep; };
    auto Named=[&](const TCHAR* Name) {
        for (int32 I=0; I<int32(W.Land.Places.size()); ++I) if (W.Title(I)==Name) return I;
        checkf(false,TEXT("No place called %s"),Name);
        return 0;
    };
    auto Put=[&](FVector2D At) {
        const FVector Spot=FWideWorld::Spot(At.X,At.Y,W.Land.At(At.X,At.Y).Height);
        W.Settle(Spot);
        Hero->SetActorLocation(Spot+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
    };
    auto Dry=[&](const FString& What) {
        const FVector At=Hero->GetActorLocation();
        FCollisionQueryParams Query(NAME_None,true,Hero);
        if (At.Z-100<Terra::Water*100-20) Fail(FString::Printf(TEXT("%s left the heir at %.0f, under water"),*What,At.Z-100));
        if (GetWorld()->OverlapBlockingTestByChannel(At+FVector(0,0,12),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,80),Query)) Fail(What+TEXT(" left the heir inside something at ")+At.ToCompactString());
    };
    auto Shift=[&](EInputEvent Event) {
        InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,FInputDeviceId::CreateFromInternalId(0),EKeys::LeftShift,Event,FPlatformTime::Cycles64()));
    };
    if (SmokeStep) Health=Look->Effective().MaxHealth();
    switch (SmokeStep)
    {
    case 0:
        if (SmokeTime<2) return;
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=30;
        Look->Gold=20000;
        Look->Village.State.Funded=true;
        Look->Validate();
        Travel(INDEX_NONE);
        // Every way into a place must be dry, and every mouth of a tunnel must have been dug.
        for (int32 I=0; I<int32(W.Land.Places.size()); ++I)
        {
            const auto At=W.Way(I);
            if (W.Land.Places[I].Kind!=Terra::Home && W.Land.At(At.X,At.Y).Height<Terra::Water) Fail(W.Title(I)+TEXT(" is reached under water"));
            for (const auto& Mark : W.Plans[I].Marks) if (Mark.Kind=="under") Mouths.Emplace(I,Mark.Tag);
            if (W.Sailings(I).Num() && W.Plans[I].Marks.end()!=std::find_if(W.Plans[I].Marks.begin(),W.Plans[I].Marks.end(),[](const auto& M) { return M.Kind=="dock"; })) Ports.Add(I);
        }
        if (Mouths.Num()!=2*W.Links.FilterByPredicate([](const auto& L) { return !L.bSea; }).Num()) Fail(FString::Printf(TEXT("%d tunnel mouths"),Mouths.Num()));
        Say(FString::Printf(TEXT("%d ports, %d tunnel mouths"),Ports.Num(),Mouths.Num()));
        Stop=0;
        SmokeStep=40;
        SmokeTime=0;
        return;
    case 40:
    {
        // Out of Briarwell's vale by each of its three roads, on horseback, starting well inside.
        if (SmokeTime<.6f) return;
        static const FVector2D Starts[]={{206,-4},{-64,242},{-42,-192}};
        FVector At=FWideWorld::Spot(Starts[Stop].X,Starts[Stop].Y,0);
        W.Settle(At);
        Ground(At,4000);
        Hero->SetActorLocation(At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
        if (!Hero->IsRiding()) ToggleHorse();
        Hero->Distance=2600;
        return Next();
    }
    case 41:
    {
        static const FVector2D Gates[]={{240,-3},{-60,288},{-45,-240}}, Ways[]={{1,0},{0,1},{0,-1}};
        static const TCHAR* Names[]={TEXT("GateEast"),TEXT("GateNorth"),TEXT("GateSouth")};
        const auto M=FWideWorld::Meters(Hero->GetActorLocation());
        const double Out=(M-Gates[Stop])|Ways[Stop];
        FVector2D Best=(Gates[Stop]+Ways[Stop]*3-M).GetSafeNormal();
        if (Out>-1)
        {
            double Gap=1e9;
            for (int32 K=-6; K<=6; ++K)
            {
                const FVector2D Try=Ways[Stop].GetRotated(K*10);
                const double Cost=FMath::Max(W.Land.At(M.X+Try.X*10,M.Y+Try.Y*10,false).Gap,-1.)+FMath::Abs(K)*.12;
                if (Cost<Gap) Gap=Cost, Best=Try;
            }
        }
        Hero->AddMovementInput(FVector(Best.Y,Best.X,0));
        if (Out>0 && !Clock) Clock=1, Shot(Names[Stop]);
        if (Out<25 && SmokeTime<14) return;
        if (Out<25) Fail(FString::Printf(TEXT("%s is shut: the heir stands at %.0f %.0f"),Names[Stop],M.X,M.Y));
        Clock=0;
        if (++Stop<3) { SmokeStep=40; SmokeTime=0; return; }
        if (Hero->IsRiding()) ToggleHorse();
        Put({300,-4});
        SmokeStep=1;
        SmokeTime=0;
        return;
    }
    case 1:
        if (SmokeTime<1) return;
        ToggleHorse();
        if (!Hero->IsRiding()) Fail(TEXT("no horse"));
        Hero->Distance=900;
        From=Hero->GetActorLocation();
        return Next();
    case 2:
        if (SmokeTime<1.2f) return;
        if (SmokeTime<1.3f) Shot(TEXT("HorseStand"));
        if (SmokeTime<1.6f) return;
        Hero->SetActorRotation(FRotator(0,90,0));
        Clock=Busy=Worst=0;
        Frames=0;
        return Next();
    case 3:
    {
        // Follows the road east as fast as the horse will go.
        const auto M=FWideWorld::Meters(Hero->GetActorLocation());
        FVector2D Best(1,0);
        double Gap=1e9;
        for (int32 K=-6; K<=6; ++K)
        {
            const FVector2D Try(FMath::Cos(K*.18),FMath::Sin(K*.18));
            const auto S=W.Land.At(M.X+Try.X*13,M.Y+Try.Y*13,false);
            const double Cost=FMath::Max(S.Gap,-1.)+FMath::Abs(K)*.12;
            if (Cost<Gap) Gap=Cost, Best=Try;
        }
        Hero->AddMovementInput(FVector(Best.Y,Best.X,0));
        static double Ridden=0, Top=0;
        static int32 Slow=0;
        if (SmokeTime<=Delta) Shift(IE_Pressed);
        // Taking the picture costs a few frames of its own.
        const bool Posing=SmokeTime>4.9 && SmokeTime<6;
        if (SmokeTime>5 && !Clock) Clock=1, Shot(TEXT("HorseRide"));
        Top=FMath::Max(Top,Hero->GetVelocity().Size2D()*.01);
        Ridden+=Hero->GetVelocity().Size2D()*Delta*.01;
        if (!Posing) Busy+=Delta, Worst=FMath::Max(Worst,double(Delta)), ++Frames, Slow+=Delta>.033;
        if (SmokeTime<25) return;
        Shift(IE_Released);
        Say(FString::Printf(TEXT("rode %.0f m in 25 s, %.1f ms a frame, worst %.0f, %d of %d slow"),Ridden,Busy/Frames*1000,Worst*1000,Slow,Frames));
        if (Ridden<160 || Top<14) Fail(FString::Printf(TEXT("the horse only made %.1f m a second"),Top));
        if (Slow>8) Fail(TEXT("the ride stutters"));
        if (!Hero->IsRiding()) Fail(TEXT("fell off the horse"));
        Attack();
        if (Hero->IsRiding()) Fail(TEXT("still riding with a sword out"));
        return Next();
    }
    case 4:
        if (SmokeTime<1) return;
        W.Look().See(Named(TEXT("Pipfold")));
        W.Look().See(Named(TEXT("Wickbarrow")));
        W.Chart.Picked=Named(TEXT("Wickbarrow"));
        ToggleWorldMap();
        if (!bWorldMap) Fail(TEXT("the map did not open"));
        return Next();
    case 5:
        if (SmokeTime<.8f) return;
        Shot(TEXT("Chart"));
        return Next();
    case 6:
        if (SmokeTime<.3f) return;
        W.Chart.Zoom=.001;
        W.Chart.Picked=INDEX_NONE;
        W.ShowChart();
        return Next();
    case 7:
        if (SmokeTime<.6f) return;
        Shot(TEXT("ChartWide"));
        return Next();
    case 8:
        if (SmokeTime<.3f) return;
        Clock=W.Look().Clock;
        if (!W.Stuck().IsEmpty()) Fail(TEXT("cannot set out: ")+W.Stuck());
        W.Depart(Named(TEXT("Wickbarrow")),W.Way(Named(TEXT("Wickbarrow"))),W.Trek(Named(TEXT("Wickbarrow"))),TEXT("There"));
        return Next();
    case 9:
        if (SmokeTime<2) return;
        if (bAway || W.PlaceAt(Hero->GetActorLocation())!=Named(TEXT("Wickbarrow"))) Fail(TEXT("did not arrive at Wickbarrow"));
        if (W.Look().Clock<Clock+20) Fail(TEXT("no time went by"));
        Dry(TEXT("Wickbarrow"));
        Shot(TEXT("Arrive"));
        Stop=0;
        return Next();
    case 10:
        // One counter of every sort.
        if (SmokeTime<.25f) return;
        SmokeTime=0;
        if (Stop>=Stores::StoreCount) { ClosePanels(); return Next(); }
        for (int32 P=0; P<int32(W.Plans.Num()); ++P)
            for (int32 M=0; M<int32(W.Plans[P].Marks.size()); ++M)
            {
                const auto& Mark=W.Plans[P].Marks[M];
                if (Mark.Kind!="shop" || Mark.Tag%Stores::StoreCount!=Stop) continue;
                ClosePanels();
                Put({Mark.X,Mark.Y});
                W.Enter(P,M);
                W.OpenShop();
                if (Shop!=WideShop) Fail(TEXT("the shop did not open"));
                const auto& Store=W.Counters[W.Counter];
                const int32 Gold=Look->Gold, Shelf=int32(Store.Shelf.size());
                if (Shelf<4) Fail(FString::Printf(TEXT("%s has %d things"),UTF8_TO_TCHAR(Stores::Names[Stop]),Shelf));
                Buy(0);
                if (Look->Gold>=Gold) Fail(TEXT("nothing was paid"));
                const int32 Paid=Gold-Look->Gold;
                int32 Sold=0;
                for (int32 I=0; I<Look->Items.Num() && !Sold; ++I)
                    if (!Look->Items[I].bWorn && Stores::Buys(Stop,Look->Items[I].Rule()))
                    {
                        const int32 Had=Look->Gold;
                        Sell(I);
                        Sold=Look->Gold-Had;
                    }
                Say(FString::Printf(TEXT("%s in %s, %d things, paid %d, sold for %d"),UTF8_TO_TCHAR(Stores::Names[Stop]),*W.Title(P),Shelf,Paid,Sold));
                if (Stop==0) Shot(TEXT("CityShop"));
                ++Stop;
                return;
            }
        Fail(FString::Printf(TEXT("nobody keeps a %s"),UTF8_TO_TCHAR(Stores::Names[Stop])));
        ++Stop;
        return;
    case 11:
        if (SmokeTime<.4f) return;
        W.OpenBench();
        if (Station==INDEX_NONE) Fail(TEXT("the bench did not open"));
        ClosePanels();
        W.StepOut();
        Stop=0;
        return Next();
    case 12:
    {
        if (SmokeTime<.12f) return;
        SmokeTime=0;
        if (Stop>=Ports.Num()) { Stop=0; return Next(); }
        const auto List=W.Sailings(Ports[Stop]);
        const auto& Boat=List[0];
        W.SetDown(Boat.To,Boat.Pier);
        Dry(W.Title(Boat.To)+TEXT(" pier"));
        if (W.Find().Kind!=FWideWorld::FAct::Dock) Fail(W.Title(Boat.To)+TEXT(" pier has nobody to ask, E does: ")+Prompt());
        if (Stop==0)
        {
            W.OpenPassage(Boat.To);
            Shot(TEXT("Passage"));
        }
        else ClosePanels();
        ++Stop;
        return;
    }
    case 13:
    {
        if (SmokeTime<.12f) return;
        SmokeTime=0;
        if (Stop>=Mouths.Num()) return Next();
        const auto [Place,Link]=Mouths[Stop++];
        for (const auto& Mark : W.Plans[Place].Marks)
            if (Mark.Kind=="under" && Mark.Tag==Link)
            {
                W.SetDown(Place,FVector2D(Mark.X,Mark.Y-1.5));
                Dry(W.Title(Place)+TEXT(" tunnel"));
                if (W.Find().Kind!=FWideWorld::FAct::Tunnel) Fail(W.Title(Place)+TEXT(" tunnel does not answer, E does: ")+Prompt());
                if (Stop==1) Hero->Distance=1500, Shot(TEXT("Tunnel"));
            }
        return;
    }
    case 14:
    {
        // Something to gather, by hand.
        if (SmokeTime<.5f) return;
        if (Stop!=99)
        {
            Stop=99;
            Put({900,-250});
            SmokeTime=0;
            return;
        }
        int32 Shoals=0, Id=INDEX_NONE;
        for (int32 I=0; I<W.Growing.Num(); ++I)
        {
            Shoals+=W.Growing[I].Kind==FWideWorld::Fish;
            if (W.Growing[I].Kind!=FWideWorld::Fish && W.Growing[I].Body->IsVisible() && W.Growing[I].At.Z>Terra::Water*100) Id=I;
        }
        Say(FString::Printf(TEXT("%d things grow round here, %d shoals"),W.Growing.Num(),Shoals));
        if (Id==INDEX_NONE) Fail(TEXT("nothing to gather"));
        else
        {
            for (auto& Skill : Look->Craft.State.Hero) Skill.Level=90;
            Clock=W.Growing[Id].Key;
            Hero->SetActorLocation(W.Growing[Id].At+FVector(-80,0,110));
            Say(TEXT("gathering: ")+W.Resource(W.Growing[Id].Kind));
            W.Harvest(Id);
        }
        return Next();
    }
    case 15:
        if (SmokeTime<9) { if (int32(SmokeTime*4)%2) StrikeWork(); return; }
        if (!W.Look().Empty(int32(Clock),1e9)) Fail(TEXT("the node is still full"));
        StopGathering();
        // A stronghold in peace, then in war.
        Stop=INDEX_NONE;
        for (int32 P=0; P<Realms::Places && Stop==INDEX_NONE; ++P)
            if (Realms::Sites[P].Held && W.Land.Places[P].Kind==Terra::Fort && RealmOwner(P)>=0 && RealmOwner(P)<Realms::Kingdoms && W.Land.Places[P].High<45) Stop=P;
        W.SetDown(Stop,W.Way(Stop));
        Hero->SetActorLocation(FWideWorld::Spot(W.Land.Places[Stop].X,W.Land.Places[Stop].Y-6,W.Land.Places[Stop].Z)+FVector(0,0,120));
        return Next();
    case 16:
    {
        if (SmokeTime<3) return;
        int32 Calm=0;
        for (const auto& Who : W.People) Calm+=Who.Role==FWideWorld::FPerson::Guard && Who.Trooper.IsValid();
        Say(FString::Printf(TEXT("%s of the %s keeps %d soldiers in peace"),*W.Title(Stop),FWideWorld::RealmName(RealmOwner(Stop)),Calm));
        if (!Calm) Fail(TEXT("no guards"));
        Hero->Distance=2600;
        Shot(TEXT("Garrison"));
        const int32 Ruler=RealmOwner(Stop);
        for (auto [A,B] : {TPair<int32,int32>(Ruler,Realms::You),TPair<int32,int32>(Realms::You,Ruler)}) Look->Realms.State.Pacts[A][B]=Realms::War;
        return Next();
    }
    case 17:
    {
        if (SmokeTime<4) return;
        int32 Foes=0;
        for (const auto& Den : Dens) Foes+=Den.Place==Stop && Den.bTroop;
        Say(FString::Printf(TEXT("%d soldiers in war, %d of them out"),Foes,Pack.Num()));
        if (Foes<4) Fail(TEXT("no garrison"));
        Shot(TEXT("Assault"));
        return Next();
    }
    case 18:
        for (const auto& Beast : TArray<TObjectPtr<AMonster>>(Pack))
            if (Beast && Beast->Combat.Health) DamageFoe(Beast,100000);
        if (RealmOwner(Stop)!=Realms::You && SmokeTime<25)
        {
            // Walk round the walls until everyone has shown themselves.
            for (const auto& Den : Dens)
                if (Den.Place==Stop && Den.bTroop && Den.Empty<=0) { Hero->SetActorLocation(Den.At+FVector(-300,0,130)); break; }
            return;
        }
        if (RealmOwner(Stop)!=Realms::You) Fail(TEXT("the stronghold did not fall"));
        Say(FString::Printf(TEXT("%s fell in %.0f s"),*W.Title(Stop),SmokeTime));
        return Next();
    case 19:
        if (SmokeTime<2) return;
        Shot(TEXT("Taken"));
        // Leaving the game out here must bring the heir back here.
        W.NoteClock=0;
        From=Hero->GetActorLocation();
        return Next();
    case 20:
        if (SmokeTime<1) return;
        if (!W.Look().Out) Fail(TEXT("the save thinks the heir is home"));
        Hero->SetActorLocation(FVector(0,300,103));
        RoomIndex=0;
        Hero->bOutside=false;
        ResumeHall();
        if (RoomIndex!=INDEX_NONE || FVector::Dist2D(From,Hero->GetActorLocation())>900) Fail(TEXT("woke up somewhere else"));
        if (FParse::Param(FCommandLine::Get(),TEXT("TravelRaid")))
        {
            // Leads a full band against a great beast on the other side of the world.
            auto& Folk=Look->Company.State;
            auto& V=Look->Village.State;
            V.Site[Briar::Guild]={Briar::Hall,5,0};
            for (int32 I=0; I<6; ++I) V.Site[I]={Briar::House,3,I%4};
            while (V.Recruit()) {}
            SyncMembers();
            FRaidPlan Plan;
            for (int32 I=0; I<int32(Atlas.size()); ++I)
                if (Atlas[I].Kind==Terra::Boss && (Plan.Place<0 || Atlas[I].Low<Atlas[Plan.Place].Low)) Plan.Place=I;
            for (auto& P : Folk.People) if (P.Here) P.Level=Atlas[Plan.Place].Low+2;
            Look->Level=Atlas[Plan.Place].Low;
            Plan.Aim=Members::WorldBoss;
            Plan.Level=Atlas[Plan.Place].Low;
            Plan.Where=Atlas[Plan.Place].Name;
            Folk.Fill(Plan);
            Say(FString::Printf(TEXT("raid on %s, level %d, with %d, match %d"),UTF8_TO_TCHAR(Plan.Where.c_str()),Plan.Level,int32(Plan.Picks.size()),Folk.Match(Plan,Look->Level)));
            FVector Where;
            if (!FieldOf(Plan.Place,Where)) Fail(TEXT("no field"));
            Stop=Plan.Place;
            StartRaid(Plan,Where);
            if (!Raiding() || Raid.Band.size()<10) Fail(TEXT("the band did not march"));
            SmokeStep=30;
            SmokeTime=0;
            return;
        }
        W.Depart(Named(TEXT("Briarwell")),W.Way(Named(TEXT("Briarwell"))),60,TEXT("Home"));
        return Next();
    case 30:
    {
        if (SmokeTime<7) return;
        int32 Near=0;
        for (const auto& Who : Walkers) Near+=FVector::Dist2D(Who->GetActorLocation(),Hero->GetActorLocation())<3500;
        Say(FString::Printf(TEXT("%.0f m from the field, %d of the band here, stage %d"),FVector::Dist2D(Hero->GetActorLocation(),Battlefield)*.01,Near,int32(Raid.Stage)));
        if (Near<int32(Raid.Band.size())/2) Fail(TEXT("the band stayed behind"));
        Dry(TEXT("camp"));
        Hero->Distance=2800;
        Shot(TEXT("Camp"));
        Busy=Worst=0;
        Frames=0;
        return Next();
    }
    case 31:
    {
        const FVector Toward=Battlefield-Hero->GetActorLocation();
        Hero->AddMovementInput(FVector(Toward.X,Toward.Y,0).GetSafeNormal());
        if (Raid.Stage!=Members::Fight && SmokeTime<40) return;
        if (Raid.Stage!=Members::Fight) Fail(TEXT("never reached the field"));
        Order(Squad::Attack);
        return Next();
    }
    case 32:
        // The band is on trial here, not the heir.
        Health=100000;
        Busy+=Delta, Worst=FMath::Max(Worst,double(Delta)), ++Frames;
        if (SmokeTime>22 && SmokeTime-Delta<=22) Shot(TEXT("RaidBoss"));
        if (Raiding() && int32(SmokeTime/20)!=int32((SmokeTime-Delta)/20))
        {
            FString Still;
            for (const auto& Enemy : Host) if (Enemy) Still+=FString::Printf(TEXT(" %s %d%%"),UTF8_TO_TCHAR(Enemy->Kind().Name),Enemy->Combat.Health*100/FMath::Max(1,Enemy->Combat.Stats.Health));
            int32 Up=0;
            for (const auto& F : Raid.Band) Up+=F.Up();
            Say(FString::Printf(TEXT("%.0f s, %d of the band up, hero %d,%s"),SmokeTime,Up,Health,*Still));
        }
        // The rest of it goes the same way, so the end comes sooner.
        if (SmokeTime>60 && SmokeTime-Delta<=60)
            for (auto& Enemy : Host) if (Enemy && Enemy->Kind().Rank==Beast::Boss) Enemy->Combat.Health=FMath::Min(Enemy->Combat.Health,Enemy->Combat.Stats.Health*3/20);
        if (Raiding() && SmokeTime<200) return;
        Say(FString::Printf(TEXT("raid over after %.0f s, %.1f ms a frame, %s"),SmokeTime,Busy/FMath::Max(1,Frames)*1000,*Notice));
        if (Raiding()) Fail(FString::Printf(TEXT("still fighting, %d hosts left"),Host.Num()));
        SmokeStep=21;
        SmokeTime=0;
        W.Depart(Named(TEXT("Briarwell")),W.Way(Named(TEXT("Briarwell"))),60,TEXT("Home"));
        return;
    case 21:
        if (SmokeTime<2.5f) return;
        if (!W.InVale(Hero->GetActorLocation()) || RoomIndex!=INDEX_NONE) Fail(TEXT("did not get home"));
        UE_LOG(LogTemp,Display,TEXT("CYRADIL TRAVEL %s, %d faults"),Faults ? TEXT("FAIL") : TEXT("PASS"),Faults);
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        FPlatformMisc::RequestExit(false);
        ++SmokeStep;
        return;
    }
}
#endif
