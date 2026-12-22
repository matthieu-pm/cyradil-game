#include "Cyradil.h"
#include "Engine/OverlapResult.h"

#if !UE_BUILD_SHIPPING
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Monster.h"
#include "UnrealClient.h"
#include "WideWorld.h"

/** Drops the hero at a list of places, checks the ground, roads and marks there, and takes a picture of each. */
void ACyradilController::SmokeWide(float Delta)
{
    static TArray<FString> Stops;
    static double Busy = 0, Worst = 0;
    static int32 Frames = 0, Faults = 0;
    SmokeTime+=Delta;
    if (SmokeStep==0)
    {
        if (SmokeTime<2) return;
        SmokeTime=0;
        SmokeStep=1;
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=9;
        Look->Validate();
        Travel(INDEX_NONE);
        FString List = TEXT("east+north+south+Pipfold+Wickbarrow+Pearmouth+Tokai+Isken");
        FParse::Value(FCommandLine::Get(),TEXT("WideStops="),List,false);
        List.ReplaceInline(TEXT("_"),TEXT(" "));
        List.ParseIntoArray(Stops,TEXT("+"));
        return;
    }
    Health=Look->Effective().MaxHealth();
    const int32 Id=(SmokeStep-1)/2;
    if (Id>=Stops.Num())
    {
        UE_LOG(LogTemp,Display,TEXT("CYRADIL WIDE %s, %d faults"),Faults ? TEXT("FAIL") : TEXT("PASS"),Faults);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (SmokeStep%2)
    {
        if (SmokeTime<1) return;
        FVector2D At = Stops[Id]==TEXT("east") ? FVector2D(240,-3) : Stops[Id]==TEXT("north") ? FVector2D(-60,288) : FVector2D(-45,-240);
        int32 Place=INDEX_NONE;
        FString X, Y;
        if (Stops[Id].Split(TEXT(","),&X,&Y)) At=FVector2D(FCString::Atod(*X),FCString::Atod(*Y));
        for (int32 I=0; I<int32(Wide->Land.Places.size()); ++I)
            if (Stops[Id]==UTF8_TO_TCHAR(Wide->Land.Places[I].Name.c_str())) Place=I;
        if (Place!=INDEX_NONE)
        {
            const auto& P=Wide->Land.Places[Place];
            At=FVector2D(P.X,P.Y-FMath::Max(4.,Wide->Plans[Place].Plaza*.5));
        }
        const double Began=FPlatformTime::Seconds();
        const FVector Spot=FWideWorld::Spot(At.X,At.Y,Wide->Land.At(At.X,At.Y).Height);
        Wide->Settle(Spot);
        Hero->SetActorLocation(Spot+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
        Hero->Distance=FParse::Param(FCommandLine::Get(),TEXT("WideHigh")) ? 9300 : 3600;
        int32 Checked=0, Bare=0, Blocked=0;
        FCollisionQueryParams Query(NAME_None,true,Hero);
        const auto Body=FCollisionShape::MakeCapsule(36,86);
        auto Test=[&](double E, double N, const TCHAR* What) {
            if (Terra::InVale(E,N) || FMath::Abs(E-At.X)>84 || FMath::Abs(N-At.Y)>70) return;
            const double H=Wide->Land.At(E,N).Height;
            if (H<Terra::Water) return;
            ++Checked;
            const FVector G=FWideWorld::Spot(E,N,H);
            FHitResult Hit;
            const bool Found=GetWorld()->LineTraceSingleByChannel(Hit,G+FVector(0,0,40),G-FVector(0,0,120),ECC_Pawn,Query);
            if (!Found || FMath::Abs(Hit.ImpactPoint.Z-G.Z)>30)
            {
                if (++Bare<4) UE_LOG(LogTemp,Display,TEXT("WIDE no ground under %s at %.1f %.1f, off by %.0f"),What,E,N,Found ? Hit.ImpactPoint.Z-G.Z : -999.);
            }
            // A stall or lamp on the line is fine while there is room to walk round it.
            else if (auto Shut=[&](FVector At) { return GetWorld()->OverlapBlockingTestByChannel(At+FVector(0,0,128),FQuat::Identity,ECC_Pawn,Body,Query); };
                Shut(G) && Shut(G+FVector(190,0,0)) && Shut(G-FVector(190,0,0)) && Shut(G+FVector(0,190,0)) && Shut(G-FVector(0,190,0)))
                if (++Blocked<4) UE_LOG(LogTemp,Display,TEXT("WIDE %s blocked at %.1f %.1f"),What,E,N);
        };
        for (const auto& Way : Wide->Land.Ways)
        {
            if (Way.Kind>Terra::Alley) continue;
            for (size_t I=1; I<Way.Line.size(); ++I)
            {
                const auto &A=Way.Line[I-1], &B=Way.Line[I];
                const int32 Parts=FMath::CeilToInt(std::hypot(B.X-A.X,B.Y-A.Y)/2);
                for (int32 K=0; K<Parts; ++K) Test(FMath::Lerp(A.X,B.X,double(K)/Parts),FMath::Lerp(A.Y,B.Y,double(K)/Parts),TEXT("road"));
            }
        }
        if (Place!=INDEX_NONE)
            for (const auto& Mark : Wide->Plans[Place].Marks)
                if (Mark.Kind=="folk" || Mark.Kind=="guard" || Mark.Kind=="den" || Mark.Kind=="giver") Test(Mark.X,Mark.Y,UTF8_TO_TCHAR(Mark.Kind.c_str()));
        Faults+=Bare+Blocked;
        UE_LOG(LogTemp,Display,TEXT("WIDE STOP %s: settled in %.0f ms, %d checked, %d bare, %d blocked"),*Stops[Id],(FPlatformTime::Seconds()-Began)*1000,Checked,Bare,Blocked);
        Busy=Worst=0;
        Frames=0;
        SmokeTime=0;
        ++SmokeStep;
        return;
    }
    if (SmokeTime>1.2f)
    {
        Busy+=Delta;
        Worst=FMath::Max(Worst,double(Delta));
        ++Frames;
    }
    if (SmokeTime<3.4f) return;
    UE_LOG(LogTemp,Display,TEXT("WIDE FRAME %s: %.1f ms, worst %.1f"),*Stops[Id],Busy/FMath::Max(1,Frames)*1000,Worst*1000);
    FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Wide%02d.png"),Id),true,false);
    SmokeTime=0;
    ++SmokeStep;
}

/** Goes through one door of every kind in every realm, talks to everyone inside, reads the board and comes back out. */
void ACyradilController::SmokeRooms(float Delta)
{
    struct FStop { int32 Place, Mark; };
    static TArray<FStop> Stops;
    static int32 Faults = 0, Talks = 0;
    static FVector Porch;
    SmokeTime+=Delta;
    auto& W=*Wide;
    auto Fail=[&](const FString& Text) {
        ++Faults;
        UE_LOG(LogTemp,Display,TEXT("ROOM FAULT %s"),*Text);
    };
    if (SmokeStep==0)
    {
        if (SmokeTime<2) return;
        SmokeTime=0;
        SmokeStep=1;
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=9;
        Look->Gold=5000;
        Look->Validate();
        Travel(INDEX_NONE);
        int32 Only=INDEX_NONE;
        FParse::Value(FCommandLine::Get(),TEXT("WideRealm="),Only);
        for (int32 Realm=0; Realm<int32(UE_ARRAY_COUNT(Burg::Realms)); ++Realm)
            for (const char* Kind : {"door","shop","inn","hall","court","board","altar","lore"})
            {
                if (Only!=INDEX_NONE && Only!=Realm) continue;
                bool Found=false;
                for (int32 P=0; P<int32(W.Land.Places.size()) && !Found; ++P)
                    for (int32 M=0; M<int32(W.Plans[P].Marks.size()) && !Found; ++M)
                        if (W.Land.Places[P].Realm==Realm && W.Plans[P].Marks[M].Kind==Kind)
                        {
                            Stops.Add({P,M});
                            Found=true;
                        }
                if (!Found) UE_LOG(LogTemp,Verbose,TEXT("ROOM realm %d has no %s"),Realm,UTF8_TO_TCHAR(Kind));
            }
        // Two runs can share the work.
        int32 Half=INDEX_NONE;
        if (FParse::Value(FCommandLine::Get(),TEXT("RoomsHalf="),Half))
        {
            TArray<FStop> Mine;
            for (int32 I=0; I<Stops.Num(); ++I)
                if (I%2==Half) Mine.Add(Stops[I]);
            Stops=Mine;
        }
        return;
    }
    Health=Look->Effective().MaxHealth();
    const int32 Id=(SmokeStep-1)/2;
    if (Id>=Stops.Num())
    {
        UE_LOG(LogTemp,Display,TEXT("CYRADIL ROOMS %s, %d doors and signs, %d talks, %d faults"),Faults ? TEXT("FAIL") : TEXT("PASS"),Stops.Num(),Talks,Faults);
        FPlatformMisc::RequestExit(false);
        return;
    }
    const auto [Place,MarkId]=Stops[Id];
    const auto& Mark=W.Plans[Place].Marks[MarkId];
    const FString What=W.Title(Place)+TEXT(" ")+UTF8_TO_TCHAR(Mark.Kind.c_str());
    const bool Door=Mark.Kind=="door" || Mark.Kind=="shop" || Mark.Kind=="inn" || Mark.Kind=="hall" || Mark.Kind=="court";
    if (SmokeStep%2)
    {
        if (SmokeTime<.15f) return;
        const FVector Spot=FWideWorld::Spot(Mark.X,Mark.Y,W.Land.At(Mark.X,Mark.Y).Height);
        W.Settle(Spot);
        Hero->SetActorLocation(Spot+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
        Hero->Distance=1500;
        const auto Act=W.Find();
        UE_LOG(LogTemp,Display,TEXT("ROOM %s: %s"),*What,*Prompt());
        if (Act.Place!=Place || Act.Id!=MarkId || Prompt().IsEmpty()) Fail(What+TEXT(" does not answer"));
        else
        {
            Porch=Hero->GetActorLocation();
            Use();
            if (Door && RoomIndex!=WideRoom) Fail(What+TEXT(" did not let the heir in"));
            if (Mark.Kind=="board" && !bBoard) Fail(What+TEXT(" did not open"));
        }
        SmokeTime=0;
        ++SmokeStep;
        return;
    }
    if (SmokeTime<.9f) return;
    if (Door && RoomIndex==WideRoom)
    {
        const FVector In=Hero->GetActorLocation();
        FCollisionQueryParams Query(NAME_None,true,Hero);
        if (FMath::Abs(In.Z-103)>40) Fail(FString::Printf(TEXT("%s floor is off, hero at %.0f"),*What,In.Z));
        TArray<FOverlapResult> Hits;
        GetWorld()->OverlapMultiByChannel(Hits,In+FVector(0,0,30),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(34,80),Query);
        for (const auto& Hit : Hits)
            if (Hit.bBlockingHit && Hit.GetComponent())
                Fail(FString::Printf(TEXT("%s entrance is blocked by %s of %s at %s, hero at %s"),*What,*Hit.GetComponent()->GetName(),*GetNameSafe(Hit.GetActor()),
                    *Hit.GetComponent()->Bounds.GetBox().ToString(),*In.ToString()));
        int32 Here=0;
        for (int32 I=0; I<W.People.Num(); ++I)
        {
            if (!W.People[I].bRoom) continue;
            ++Here;
            if (!W.People[I].Body.IsValid()) { Fail(What+TEXT(" has someone without a body")); continue; }
            const FString Name=W.People[I].Name;
            const auto Role=W.People[I].Role;
            if (Role==FWideWorld::FPerson::Keeper || Role==FWideWorld::FPerson::Master || Role==FWideWorld::FPerson::Ruler) continue;
            Hero->SetActorLocation(W.People[I].At+FVector(-70,0,103));
            W.Greet(I);
            if (Speaker!=WideSpeaker || SpeakerName()!=Name || Dialogue().IsEmpty() || Reply().IsEmpty()) Fail(What+TEXT(": ")+Name+TEXT(" has nothing to say"));
            for (int32 K=0; K<9 && Speaker!=INDEX_NONE; ++K) Use();
            if (Speaker!=INDEX_NONE || Hero->bTalking) Fail(What+TEXT(": ")+Name+TEXT(" will not stop talking"));
            ClosePanels();
            ++Talks;
        }
        if (!Here && Mark.Kind!="door") Fail(What+TEXT(" is empty"));
        static bool Posed = false;
        if (!Posed)
        {
            // The picture is taken on the next frame, so the room has to stay up for it.
            Posed=true;
            Hero->SetActorLocation(W.Door+FVector(60,0,103));
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Room%s.png"),*What.Replace(TEXT(" "),TEXT("_"))),true,false);
            SmokeTime=.6f;
            return;
        }
        Posed=false;
        Hero->SetActorLocation(W.Door+FVector(60,0,103));
        if (W.Find().Kind!=FWideWorld::FAct::Leave) Fail(What+TEXT(" has no way out"));
        W.StepOut();
        if (RoomIndex!=INDEX_NONE || !(Hero->GetActorLocation()-Porch).IsNearlyZero(120)) Fail(What+TEXT(" did not let the heir out"));
    }
    else
    {
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Room%s.png"),*What.Replace(TEXT(" "),TEXT("_"))),true,false);
        ClosePanels();
    }
    SmokeTime=0;
    ++SmokeStep;
}

/** Goes down into mines, dungeons and vaults, and checks the way in, the beasts, the chests and the ore there. */
void ACyradilController::SmokeDelve(float Delta)
{
    static TArray<int32> Stops;
    static int32 Faults = 0, Worst = 0;
    static double Busy = 0;
    static int32 Frames = 0;
    SmokeTime+=Delta;
    auto& W=*Wide;
    auto Fail=[&](const FString& Text) {
        ++Faults;
        UE_LOG(LogTemp,Display,TEXT("DELVE FAULT %s"),*Text);
    };
    if (SmokeStep==0)
    {
        if (SmokeTime<2) return;
        SmokeTime=0;
        SmokeStep=1;
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Look->Level=100;
        Look->Validate();
        Travel(INDEX_NONE);
        int32 Third=0;
        FParse::Value(FCommandLine::Get(),TEXT("DelveThird="),Third);
        TArray<int32> All;
        for (int32 P=0; P<int32(W.Land.Places.size()); ++P)
            for (const auto& Mark : W.Plans[P].Marks)
                if (Mark.Kind=="enter") All.Add(P);
        for (int32 I=Third; I<All.Num(); I+=3) Stops.Add(All[I]);
        return;
    }
    Health=Look->Effective().MaxHealth();
    const int32 Id=(SmokeStep-1)/3;
    if (Id>=Stops.Num())
    {
        UE_LOG(LogTemp,Display,TEXT("CYRADIL DELVE %s, %d places, most beasts %d, %d faults"),Faults ? TEXT("FAIL") : TEXT("PASS"),Stops.Num(),Worst,Faults);
        FPlatformMisc::RequestExit(false);
        return;
    }
    const int32 Place=Stops[Id];
    const FString What=W.Title(Place);
    int32 MarkId=0;
    while (W.Plans[Place].Marks[MarkId].Kind!="enter") ++MarkId;
    const auto& Mark=W.Plans[Place].Marks[MarkId];
    const int32 Part=(SmokeStep-1)%3;
    if (Part==0)
    {
        if (SmokeTime<.1f) return;
        const FVector Spot=FWideWorld::Spot(Mark.X,Mark.Y,W.Land.At(Mark.X,Mark.Y).Height);
        W.Settle(Spot);
        Hero->SetActorLocation(Spot+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
        const auto Act=W.Find();
        if (Act.Kind!=FWideWorld::FAct::Enter) Fail(What+TEXT(" cannot be entered, E does: ")+Prompt());
        int32 Dens0=0, Nodes0=0;
        for (const auto& Den : Dens) Dens0+=Den.Place==Place;
        for (const auto& Node : W.Growing) Nodes0+=Node.Place==Place;
        if (!Dens0) Fail(What+TEXT(" has no beasts outside"));
        const double Began=FPlatformTime::Seconds();
        W.Descend(Place,Mark.Tag);
        UE_LOG(LogTemp,Display,TEXT("DELVE %s: %d dens and %d things to gather outside, built in %.0f ms, %d walls, %d rooms, %d chests"),*What,Dens0,Nodes0,
            (FPlatformTime::Seconds()-Began)*1000,W.Down.Tall.Num(),W.Down.Rooms.Num(),W.Down.Chests.Num());
        if (RoomIndex!=DelveRoom) Fail(What+TEXT(" did not open"));
        Hero->Distance=1900;
    }
    else if (Part==1)
    {
        if (SmokeTime>.4f) Busy+=Delta, ++Frames;
        if (SmokeTime<1.1f) return;
        FCollisionQueryParams Query(NAME_None,true,Hero);
        for (const auto& Beast : Pack) Query.AddIgnoredActor(Beast.Get());
        const auto Body=FCollisionShape::MakeCapsule(34,80);
        auto Stands=[&](FVector At, const TCHAR* Who) {
            FHitResult Hit;
            if (!GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(0,0,120),At-FVector(0,0,140),ECC_Pawn,Query)) Fail(FString::Printf(TEXT("%s: no floor under %s"),*What,Who));
            else if (GetWorld()->OverlapBlockingTestByChannel(Hit.ImpactPoint+FVector(0,0,112),FQuat::Identity,ECC_Pawn,Body,Query)) Fail(FString::Printf(TEXT("%s: %s is inside something at %s"),*What,Who,*At.ToCompactString()));
        };
        Stands(Hero->GetActorLocation()-FVector(0,0,95),TEXT("the way in"));
        int32 Below=0, Leaders=0;
        for (const auto& Den : Dens)
            if (Den.bDelve) ++Below, Leaders+=Den.bLeader, Stands(Den.At,TEXT("a beast"));
        if (Below<4 || Leaders!=1) Fail(FString::Printf(TEXT("%s has %d beasts and %d masters"),*What,Below,Leaders));
        if (W.Down.Chests.IsEmpty()) Fail(What+TEXT(" has no chest"));
        Worst=FMath::Max(Worst,Pack.Num());
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Delve%s.png"),*What.Replace(TEXT(" "),TEXT("_")).Replace(TEXT("'"),TEXT(""))),true,false);
        UE_LOG(LogTemp,Display,TEXT("DELVE %s: %d beasts, %d awake, %.1f ms a frame"),*What,Below,Pack.Num(),Busy/FMath::Max(1,Frames)*1000);
        Busy=Frames=0;
    }
    else
    {
        if (SmokeTime<.15f) return;
        const auto& Box=W.Down.Chests.Last();
        Hero->SetActorLocation(Box.At+FVector(-95,0,103));
        if (const auto Act=W.Find(); Act.Kind!=FWideWorld::FAct::Casket) Fail(What+TEXT(" chest is out of reach"));
        else Use();
        if (Bags.IsEmpty()) Fail(What+TEXT(" chest was empty"));
        while (!Bags.IsEmpty()) RemoveBag(0);
        Hero->SetActorLocation(W.Down.Entry+FVector(-120,0,103));
        if (W.Find().Kind!=FWideWorld::FAct::Climb) Fail(What+TEXT(" has no way out"));
        Use();
        if (RoomIndex!=INDEX_NONE || W.Down.Place!=INDEX_NONE) Fail(What+TEXT(" did not let the heir out"));
        for (const auto& Den : Dens)
            if (Den.bDelve) { Fail(What+TEXT(" left beasts behind")); break; }
    }
    SmokeTime=0;
    ++SmokeStep;
}
#endif
