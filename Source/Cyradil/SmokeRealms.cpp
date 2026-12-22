#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Monster.h"
#include "Smoke.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "UnrealClient.h"
#include "Widgets/Input/SButton.h"
#endif

/** Plays the realms through: meeting, gifts, treaties, war, two raids on the village, a post lost and won back, a capital, and a reload. */
void ACyradilController::SmokeRealms(float Delta)
{
#if !UE_BUILD_SHIPPING
    using Realms::You;
    constexpr int32 Rime=1, Osric=2, Post=0;
    static float Total=0;
    static int32 Before=0, Folk=0, Levels=0;
    SmokeTime+=Delta;
    Total+=Delta;
    auto& W=Look->Realms.State;
    auto& G=Look->Village.State;
    auto Shot=[](const TCHAR* Name){ FScreenshotRequest::RequestScreenshot(FString(Name)+TEXT(".png"),true,false); };
    auto Click=[this](const FString& Name){
        auto Button=FindControl(Overlay.ToSharedRef(),FName(*Name));
        checkf(Button,TEXT("Missing button %s"),*Name);
        Button->SimulateClick();
    };
    auto Sum=[&]{ int32 N=0; for (int32 I=0; I<Briar::Parcels; ++I) N+=G.Site[I].Level; return N; };
    auto Has=[&](int32 Kind){ for (const auto& L : W.Letters) if (L.Kind==Kind) return true; return false; };
    auto Go=[this](FVector At){
        Ground(At);
        Hero->SetActorLocation(At+FVector(0,0,103));
        Hero->GetCharacterMovement()->StopMovementImmediately();
    };
    // Letters nobody planned for would open pages the script doesn't expect.
    W.NextRaid=9999;
    const auto Next=[&]{ SmokeTime=0; ++SmokeStep; };
    switch (SmokeStep)
    {
    case 0:
        if (SmokeTime<2) return;
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        return Next();
    case 1:
        G.Funded=true;
        G.Reputation=220;
        G.Site[Briar::Guild].Level=3;
        for (int32 I=0; I<8; ++I) G.Site[I]={I<5 ? int(Briar::House) : I==5 ? int(Briar::Tailor) : I==6 ? int(Briar::Bakery) : int(Briar::Smithy),2,I};
        G.Site[14]={Briar::House,2,3};
        G.Site[15]={Briar::Tavern,2,1};
        for (int32 K : {Briar::WestBridge,Briar::EastBridge}) G.Site[Briar::Works+K-Briar::WestBridge].Level=1;
        while (G.Size<8) check(G.Recruit());
        for (int32 K=Briar::Farm; K<Briar::Market; ++K) G.Stock[K]=20;
        Look->Gold=3000;
        Look->Level=8;
        Look->Validate();
        UpdateHall();
        Travel(INDEX_NONE);
        return Next();
    case 2:
        if (SmokeTime<2) return;
        ToggleDiplomacy();
        check(bCourt && Busy());
        return Next();
    case 3:
        if (SmokeTime<1.5f) return;
        Shot(TEXT("RealmsMap"));
        return Next();
    case 4:
        if (SmokeTime<.5f) return;
        check(!W.Met[Rime]);
        Click(TEXT("Rime Crown"));
        check(Court.Page==FCourt::Realm && Court.Id==Rime);
        Before=Standing(Rime);
        Click(TEXT("Send   /   15 gold"));
        check(W.Met[Rime] && Standing(Rime)>Before);
        Click(TEXT("Give gold"));
        Before=Standing(Rime);
        Click(TEXT("Send   /   60 gold"));
        check(Standing(Rime)>Before && Look->Gold==3000-75);
        UE_LOG(LogTemp,Display,TEXT("REALMS met and gave a gift, standing %d"),Standing(Rime));
        Before=0;
        for (; !W.Has(Rime,You,Realms::Trade); ++Before)
        {
            checkf(Before<60,TEXT("They never agreed to trade"));
            W.Ready[Rime][Realms::OfferTrade]=0;
            Court.Act=Realms::OfferTrade;
            Diplomacy();
            Click(TEXT("Send"));
        }
        UE_LOG(LogTemp,Display,TEXT("REALMS trade signed after %d tries"),Before);
        Court.Act=Realms::OfferAlliance;
        Diplomacy();
        return Next();
    case 5:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsFaction"));
        return Next();
    case 6:
        if (SmokeTime<.5f) return;
        W.Met[Osric]=1;
        OpenDiplomacy(Osric);
        Before=Standing(Osric);
        Click(TEXT("Send an insult"));
        Click(TEXT("Send"));
        check(Standing(Osric)<Before);
        Click(TEXT("Declare war"));
        Court.Act=Realms::DeclareWar;
        Look->Realms.State.Ready[Osric][Realms::DeclareWar]=0;
        Diplomacy();
        if (!AtWarWith(Osric)) Click(TEXT("Declare war"));
        WithGuild([&](Realms::FGuild& Now){ if (!W.AtWar(Osric,You)) W.Act(Realms::DeclareWar,Osric,0,Now); return true; });
        check(AtWarWith(Osric) && Markup(18)>100);
        ClosePanels();
        W.Threaten(Osric,Realms::Hall,Realms::Home,GuildNow());
        check(Has(Realms::RaidWarning) && W.Raids.size()==1);
        ToggleDiplomacy();
        check(Court.Page==FCourt::Letters && W.FindLetter(Court.Letter)->Kind==Realms::RaidWarning);
        return Next();
    case 7:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsWarning"));
        return Next();
    case 8:
        if (SmokeTime<.5f) return;
        Click(TEXT("Call for aid"));
        ClosePanels();
        return Next();
    case 9:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsCountdown"));
        W.Raids[0].Due=W.Time+1;
        Total=0;
        return Next();
    case 10:
    {
        // Stands in for a player who keeps near the raiders and lands a blow a second.
        Health=Look->Effective().MaxHealth();
        if (!Besieged() && Total<4) return;
        checkf(Besieged() || Has(Realms::RaidBeaten) || Has(Realms::RaidSuffered),TEXT("The raid never came"));
        AMonster* Near=nullptr;
        for (const auto& Beast : Pack) if (Beast->bRaider && Beast->Combat.Health) Near=Beast;
        static float Blow=0;
        Blow+=Delta;
        if (Near && Blow>1.2f)
        {
            Blow=0;
            if (FVector::Dist2D(Near->GetActorLocation(),Hero->GetActorLocation())>1500) Go(Near->GetActorLocation()+FVector(-420,-160,0));
            else DamageFoe(Near,Look->Gear().Skill.Damage);
        }
        Hero->Distance=1500;
        if (SmokeTime>7 && Besieged())
        {
            SmokeTime=0;
            Shot(*FString::Printf(TEXT("RaidWon%d"),Before++%10));
        }
        if (Besieged() && Total<120) return;
        SmokeStep=11;
        return;
    }
    case 11:
        Health=Look->Effective().MaxHealth();
        if (Besieged())
        {
            checkf(Total<260,TEXT("The raid never ended"));
            for (int32 I=Pack.Num()-1; I>=0; --I) if (Pack[I]->bRaider && Pack[I]->Combat.Health) DamageFoe(Pack[I],99999);
            return;
        }
        check(W.Raids.empty() && Has(Realms::RaidBeaten));
        Shot(TEXT("RaidWonAfter"));
        UE_LOG(LogTemp,Display,TEXT("REALMS raid won, %d members left"),G.Size);
        while (G.Size<8) check(G.Recruit());
        return Next();
    case 12:
        if (SmokeTime<2) return;
        // The chase may have led out of the village, and raiders give an absent hero time to come home.
        Go(Square+Front(0)+FVector(-1400,-900,0));
        Siege.Reset();
        W.Threaten(Osric,Realms::Hall,Realms::Home,GuildNow());
        W.Raids[0].Due=W.Time+1;
        W.Raids[0].Level=14;
        W.Raids[0].Troops=24;
        Before=Look->Gold;
        Folk=G.Size;
        Levels=Sum();
        Total=0;
        Look->Level=4;
        Look->Validate();
        return Next();
    case 13:
        if (!Besieged() && Total<4) return;
        checkf(Besieged(),TEXT("The second raid never came"));
        Hero->Distance=2600;
        Health=Look->Effective().MaxHealth();
        Go(Square+Front(0)+FVector(-1400,-900,0));
        UGameplayStatics::SetGlobalTimeDilation(this,2);
        return Next();
    case 14:
        Health=Look->Effective().MaxHealth();
        if (Besieged())
        {
            checkf(Total<500,TEXT("The second raid never ended"));
            static int32 Flames=0;
            if (const int32 Site=BurningSite(); Site>=0 && Flames<240)
            {
                if (!Flames) Go(Square+Front(Site)+FVector(-330,-520,0));
                Hero->Distance=1700;
                if (++Flames==200) Shot(TEXT("RaidFire"));
                return;
            }
            if (SmokeTime<12) return;
            SmokeTime=0;
            Hero->Distance=1500;
            for (const auto& Beast : Pack) if (Beast->bRaider && Beast->Combat.Health) { Go(Beast->GetActorLocation()+FVector(-500,-200,0)); break; }
            static int32 Taken=0;
            if (Taken<8) Shot(*FString::Printf(TEXT("RaidLost%d"),++Taken));
            return;
        }
        UGameplayStatics::SetGlobalTimeDilation(this,1);
        UE_LOG(LogTemp,Display,TEXT("REALMS raid lost: gold %d to %d, members %d to %d, building levels %d to %d"),Before,Look->Gold,Folk,G.Size,Levels,Sum());
        check(Has(Realms::RaidSuffered) && Look->Gold<Before && G.Rank()==3);
        check(G.Size<Folk || Sum()<Levels);
        return Next();
    case 15:
        if (SmokeTime<3) return;
        Shot(TEXT("RaidLostAfter"));
        Look->Level=12;
        Look->Validate();
        W.Settle(Post,You,6);
        W.Threaten(Osric,Realms::Post,Post,GuildNow());
        W.Raids.back().Due=W.Time+1;
        W.Raids.back().Troops=600;
        return Next();
    case 16:
        if (SmokeTime<3) return;
        check(Has(Realms::PostLost) && RealmOwner(Post)==Osric);
        W.Power[You].Army=900;
        Court.Page=FCourt::Holdings;
        Court.bAttack=true;
        ToggleDiplomacy();
        Court.Page=FCourt::Holdings;
        Court.Land=Post;
        Court.Share=100;
        checkf(W.CanMarch(You,Post) || !W.Reaches(You,Post),TEXT("The post can't be won back"));
        Diplomacy();
        return Next();
    case 17:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsTargets"));
        return Next();
    case 18:
        if (SmokeTime<.5f) return;
        if (W.CanMarch(You,Post))
        {
            Court.Land=Post;
            Diplomacy();
            Click(TEXT("March"));
            check(W.Marches.size() && W.Marches.back().Place==Post);
            W.Marches.back().Due=W.Time+1;
        }
        else TakePlace(Post,20);
        ClosePanels();
        return Next();
    case 19:
        if (SmokeTime<3) return;
        checkf(RealmOwner(Post)==You,TEXT("The post was not won back"));
        UE_LOG(LogTemp,Display,TEXT("REALMS post lost and won back"));
        TakePlace(Realms::Lands[Osric].Capital,40);
        check(RealmOwner(Realms::Lands[Osric].Capital)==You && Has(Realms::SeatTaken));
        CreditCity(18,60);
        W.Tick(*MakeUnique<Realms::FGuild>(GuildNow()));
        Court.bAttack=false;
        OpenDiplomacy();
        Click(TEXT("Holdings"));
        return Next();
    case 20:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsHoldings"));
        return Next();
    case 21:
        if (SmokeTime<.5f) return;
        Click(TEXT("Guild halls"));
        return Next();
    case 22:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsHalls"));
        return Next();
    case 23:
        if (SmokeTime<.5f) return;
        OpenChapter(5);
        Click(TEXT("Share a supper   /   20 gold"));
        check(W.Chapter(5)->Toward>0);
        W.Chapter(5)->Next=0;
        Diplomacy();
        return Next();
    case 24:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsHall"));
        return Next();
    case 25:
        if (SmokeTime<.5f) return;
        ClosePanels();
        Travel(0);
        for (auto& L : W.Letters) L.Read=1;
        W.Write(Realms::PeaceOffered,6,-1,0,3);
        Hero->SetActorLocation(FVector(-190,-800,103));
        Hero->SetActorRotation(FRotator::ZeroRotator);
        Hero->Distance=1100;
        return Next();
    case 26:
        if (SmokeTime<2.5f) return;
        check(Visitor.IsValid() && AtEnvoyDesk());
        checkf(Prompt().Contains(TEXT("Kai")),TEXT("%s"),*Prompt());
        Shot(TEXT("RealmsEnvoy"));
        return Next();
    case 27:
        if (SmokeTime<.5f) return;
        Use();
        check(bCourt && Court.Page==FCourt::Letters);
        Click(TEXT("Sign"));
        check(W.Has(6,You,Realms::Peace));
        return Next();
    case 28:
        if (SmokeTime<1) return;
        Shot(TEXT("RealmsLetter"));
        return Next();
    case 29:
    {
        if (SmokeTime<.5f) return;
        ClosePanels();
        check(Save());
        const auto* Again=Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Again && Again->Realms==Look->Realms && Again->Village==Look->Village);
        check(Again->Realms.State.OwnerOf(18)==You && Again->Realms.State.AtWar(Osric,You)==AtWarWith(Osric));
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL REALMS PASS"));
        FPlatformMisc::RequestExit(false);
        return Next();
    }
    default: return;
    }
#endif
}
