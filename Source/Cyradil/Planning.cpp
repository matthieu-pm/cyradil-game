#include "Cyradil.h"
#include "GuildLayout.h"
#include "GameFramework/CharacterMovementComponent.h"

void ACyradilController::OpenLedger()
{
    auto& G=Look->Village.State;
    bPlanning=true;
    Moving=-1;
    bRemoving=false;
    Report.Reset();
    if (!G.Funded)
    {
        G.Funded=true;
        Look->Gold+=90;
        Report=TEXT("Found 90 gold in the charter chest. Start with a house, then recruit a worker.");
        if (!Save()) Report=Notice;
    }
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Ledger();
}

void ACyradilController::Record(bool Success)
{
    if (!Success) Report=TEXT("Order declined. Check beds, staff and supplies.");
    else if (!Save()) Report=Notice;
    else Report=TEXT("Recorded in the guild ledger");
    Ledger();
}

void ACyradilController::Ledger()
{
    using namespace Guild;
    using namespace Briar;
    auto& G=Look->Village.State;
    FLayout UI;
    UI.Panel(0,0,1200,740,TEXT("BRIARWELL   /   Planning table"));
    UI.Icon(18,13,39,TEXT("book"));
    UI.Live(62,15,172,38,[this]{
        const int Time=Look->Village.State.Time;
        return FString::Printf(TEXT("Day %d    %02d:%02d"),1+Time/Day,(6+Time/5)%24,Time%5*12);
    },16,Gold);
    UI.Button(1060,14,119,39,TEXT("Close   Esc"),[this]{ClosePanels();});
    UI.Icon(36,71,35,TEXT("coins"));
    UI.Text(72,70,95,36,FString::FromInt(Look->Gold),19,Gold,HAlign_Left);
    UI.Text(165,70,190,36,FString::Printf(TEXT("%d wood    %d ore"),G.Stock[Lumber],G.Stock[Briar::Mine]),18);
    UI.Text(391,70,250,36,FString::Printf(TEXT("%d / %d beds occupied"),G.Size,G.Beds()),18,Green);
    UI.Text(674,70,242,36,FString::Printf(TEXT("%d reputation"),G.Reputation),18);
    UI.Text(937,70,222,36,FString::Printf(TEXT("Guild hall   Lv %d / 10"),G.Rank()),18,Gold);
    constexpr const TCHAR* Tabs[]={TEXT("Village plan"),TEXT("Members"),TEXT("Storehouse")};
    for (int I=0; I<3; ++I)
        UI.Button(28+I*382,116,377,45,Tabs[I],[this,I]{
            LedgerTab=I; Moving=-1; bRemoving=false; Report.Reset(); Ledger();
        },LedgerTab==I);
    UI.Box(28,173,1143,501,Color(0x19192b));
    UI.Text(37,680,1124,38,Report.IsEmpty() ? TEXT("Work continues while the table is open. Goods and income arrive every 30 seconds.") : Report,16,Gold);
    if (LedgerTab==0)
    {
        UI.Box(40,188,669,319,Color(0x344636));
        UI.Box(452,188,26,319,Color(0x326982));
        const auto Path=Color(0x957958);
        for (int Y : {228,293,411,466}) UI.Box(79,Y,231,4,Path);
        for (int Y : {293,411}) UI.Box(509,Y,187,4,Path);
        UI.Box(152,226,5,243,Path);
        UI.Box(595,293,5,121,Path);
        UI.Box(45,349,655,8,Path);
        UI.Box(444,346,45,14,Color(0xcfad7d));
        UI.Box(372,289,6,155,Path);
        UI.Box(361,368,28,23,Brass);
        UI.Box(366,372,18,14,Color(0x5796a9));
        UI.Text(355,389,41,20,TEXT("Well"),12);
        UI.Text(299,192,140,26,TEXT("N   /   Hills"),14,Paper);
        UI.Text(483,192,215,26,TEXT("Orchard bank"),14,Paper);
        auto Choose=[this](int I) {
            auto& State=Look->Village.State;
            Report.Reset();
            bRemoving=false;
            if (Moving>=0)
            {
                const int From=Moving;
                Moving=-1;
                if (State.Swap(From,I))
                {
                    UpdateSite(From); UpdateSite(I);
                    Selection=I;
                    return Record(true);
                }
                Report=TEXT("Choose a guild plot with no construction in progress.");
            }
            else Selection=I;
            Ledger();
        };
        for (int I=0; I<West; ++I)
        {
            const auto XY=Plots[I].GetCenter();
            const auto& S=G.Site[I];
            const float X=375+XY.Y*.024-15, Y=376-XY.X*.032-16;
            UI.Box(X,Y,30,31,I==Selection ? Gold : Edge);
            UI.Box(X+2,Y+2,26,27,S.Work ? Brass : I>=Parcels ? Color(0x894627) :
                S.Kind ? Color(0x346865) : Color(0x514961));
            UI.Text(X,Y,30,30,I>=Parcels ? FString::Printf(TEXT("C%d"),I-Parcels+1) : FString::FromInt(I+1),14);
            UI.Hit(X,Y,30,31,[Choose,I]{ Choose(I); },SiteName(I));
        }
        for (int I=West; I<Sites; ++I)
        {
            const auto XY=Front(I);
            const float X=375+XY.Y*.024-13, Y=376-XY.X*.032-13;
            UI.Box(X,Y,26,26,I==Selection ? Gold : Edge);
            UI.Box(X+2,Y+2,22,22,I==West ? Color(0x894627) : Color(0x724b38));
            constexpr const TCHAR* Marks[]={TEXT("C12"),TEXT("GH"),TEXT("TH"),TEXT("V"),TEXT("F"),TEXT("S")};
            UI.Text(X,Y,26,25,Marks[I-West],12,Paper);
            UI.Hit(X,Y,26,26,[Choose,I]{Choose(I);},SiteName(I));
        }
        UI.Text(50,469,643,30,Moving>=0 ? TEXT("Pick a second guild plot to swap with the first") :
            TEXT("1–23   Guild land       C1–12   Family cottages       Teal   Built"),15,Gold);
        for (int I=West; I<Sites; ++I)
        {
            const auto& S=G.Site[I];
            const FString Title=(I==West ? FString(TEXT("C12  ")) : FString())+SiteName(I);
            UI.Button(40+(I-West)%3*225,519+(I-West)/3*55,221,49,Title+FString::Printf(TEXT("   %d"),S.Level),
                [Choose,I]{Choose(I);},I==Selection);
        }
        UI.Text(47,630,649,35,TEXT("Your heir is guild master. Civilian families keep their own homes."),15,Soft);
        const auto& S=G.Site[Selection];
        const int Kind=S.Kind ? S.Kind : BlueprintKind;
        const FString Title=Selection<Parcels ? FString::Printf(TEXT("Plot %02d   /   "),Selection+1) : FString();
        UI.Text(734,184,420,40,Title+SiteName(Selection),22,Gold);
        if (!S.Kind)
        {
            for (int K=House; K<=Library; ++K)
                UI.Button(735+(K-1)%2*211,231+(K-1)/2*34,209,34,UTF8_TO_TCHAR(Names[K]),[this,K]{
                    BlueprintKind=K; Report.Reset(); Ledger();
                },K==Kind,K==House || G.Find(K)<0);
            if (Kind==House)
            {
                UI.Button(735,510,51,36,TEXT("<"),[this]{ Design=(Design+7)%8; Ledger(); });
                UI.Text(791,510,300,36,FString::Printf(TEXT("%s   /   2 beds"),UTF8_TO_TCHAR(Briar::Styles[Design])),17);
                UI.Button(1102,510,51,36,TEXT(">"),[this]{ Design=(Design+1)%8; Ledger(); });
            }
            else UI.Text(735,511,420,37,Kind==Library ? TEXT("Adventurers earn more per patrol") : FString(UTF8_TO_TCHAR(Roles[Kind])),17,Green);
        }
        else
        {
            UI.Text(739,241,411,45,FString::Printf(TEXT("Level %d of %d"),S.Level,S.Limit()),20);
            FString Effect;
            if (Kind==House)
                Effect=Selection>=Parcels ? FString::Printf(TEXT("%d residents   /   Two return per level"),S.Beds()) :
                    FString::Printf(TEXT("%d of %d beds occupied"),G.Occupants(Selection),S.Beds());
            else if (Kind==Hall) Effect=TEXT("Each rank adds 1 gold per cycle and 3 per mission");
            else if (Kind==Library) Effect=TEXT("Higher patrol earnings for adventurers");
            else if (Kind==Council) Effect=TEXT("Higher sale prices for all goods");
            else if (Kind==Forge) Effect=TEXT("One extra ore per level");
            else if (Kind==Vale || Kind==Pantry) Effect=TEXT("Improves the garden's grain harvest");
            else Effect=FString::Printf(TEXT("%s   /   %d assigned"),UTF8_TO_TCHAR(Roles[Kind]),G.Staff(Kind));
            UI.Text(739,296,411,37,Effect,17,Green);
            if (Kind>=Farm && Kind<Market && Kind!=Builder)
            {
                const int Input=Ingredient(Kind);
                const FString Supply=Input ? FString(UTF8_TO_TCHAR(Goods[Input]))+TEXT(" into ") : FString();
                UI.Text(739,339,411,34,FString::Printf(TEXT("%s%s    /    %d per cycle per worker"),*Supply,
                    UTF8_TO_TCHAR(Goods[Kind]),S.Level),16,Soft);
            }
            if (Kind==Builder) UI.Text(739,339,411,34,FString::Printf(TEXT("Construction speed   x%d"),G.Speed()),16,Soft);
            if (Kind==Market) UI.Text(739,339,411,34,FString::Printf(TEXT("Sell goods at %d gold each"),G.Price()),16,Soft);
            if (Kind==Hall && S.Level<10)
            {
                UI.Text(739,348,411,40,UTF8_TO_TCHAR(Renovations[S.Level]),20,Gold);
                UI.Text(739,395,411,40,FString::Printf(TEXT("Requires %d reputation"),G.Cost(Selection).Fame),17,Gold);
            }
            if (!S.Work && Selection<Parcels)
            {
                UI.Button(743,385,401,42,Moving>=0 ? TEXT("Cancel move") : TEXT("Move or swap"),[this]{ Moving=Moving>=0 ? -1 : Selection; Ledger(); });
                if (Kind==House)
                    UI.Button(743,438,401,42,bRemoving ? TEXT("Confirm removal and rehouse") : TEXT("Remove house"),[this]{
                        if (!bRemoving) { bRemoving=true; Ledger(); return; }
                        bRemoving=false;
                        const bool Ok=Look->Village.State.Remove(Selection);
                        if (Ok) UpdateSite(Selection);
                        Record(Ok);
                    });
            }
        }
        if (S.Work)
            UI.Live(740,545,410,70,[this]{
                const auto& State=Look->Village.State;
                return FString::Printf(TEXT("Work underway    %d s"),FMath::DivideAndRoundUp(State.Site[Selection].Work,State.Speed()));
            },21,Gold);
        else if (S.Level==S.Limit()) UI.Text(740,545,410,70,TEXT("Fully upgraded"),20,Green);
        else
        {
            const auto C=G.Cost(Selection);
            const bool Enough=Look->Gold>=C.Coins && G.Stock[Lumber]>=C.Wood && G.Stock[Briar::Mine]>=C.Ore && G.Reputation>=C.Fame;
            UI.Text(736,555,420,37,FString::Printf(TEXT("%d gold    %d wood    %d ore    %d s"),C.Coins,C.Wood,C.Ore,
                FMath::DivideAndRoundUp(C.Seconds,G.Speed())),17,Enough ? Paper : Red);
            UI.Button(735,601,419,53,S.Level || Kind==Hall ? TEXT("Upgrade") : S.Kind ? TEXT("Repair home") : TEXT("Build"),[this,Kind]{
                const bool Ok=Look->Village.State.Start(Selection,Kind,Design,Look->Gold);
                if (Ok) UpdateSite(Selection);
                Moving=-1; bRemoving=false;
                Record(Ok);
            },true,Enough && (S.Kind || Kind==House || G.Find(Kind)<0));
        }
    }
    else if (LedgerTab==1)
    {
        UI.Text(51,195,490,40,TEXT("Guild members"),22,Gold);
        for (int I=0; I<G.Size; ++I)
            UI.Button(46+I%6*86,244+I/6*42,85,41,UTF8_TO_TCHAR(First[I%12]),[this,I]{Worker=I; Ledger();},Worker==I);
        UI.Button(51,600,498,52,G.Size<Members ? TEXT("Recruit   /   ")+WorkerName(G.Size) : FString(TEXT("Guild full")),[this]{
            const bool Ok=Look->Village.State.Recruit();
            if (Ok) Worker=Look->Village.State.Size-1;
            Record(Ok);
        },true,G.Size<G.Beds());
        if (Worker<G.Size)
        {
            const auto& M=G.People[Worker];
            UI.Text(580,190,564,42,WorkerName(Worker)+TEXT("   /   ")+(Look->Party.Contains(Worker) ? TEXT("In your party") : UTF8_TO_TCHAR(Roles[M.Job])),21,Gold);
            UI.Button(606,244,517,39,TEXT("Adventurer   /   Patrol"),[this]{Record(Look->Village.State.Assign(Worker,0));},!M.Job);
            for (int K=Farm; K<=Market; ++K)
                UI.Button(606+(K-2)%2*260,294+(K-2)/2*39,258,38,UTF8_TO_TCHAR(Roles[K]),
                    [this,K]{
                        const bool Ok=Look->Village.State.Assign(Worker,K);
                        if (Ok) Look->Party.Remove(Worker);
                        Record(Ok);
                    },M.Job==K,G.Level(K)>0);
            if (!M.Job) UI.Text(606,538,517,38,Look->Party.Contains(Worker) ? TEXT("Talk again to send them back to patrol.") : TEXT("Meet this adventurer near the training dummy or on patrol."),16,Soft);
            UI.Button(606,586,517,53,FString::Printf(TEXT("Plot %d   /   Move to next free bed"),M.Home+1),[this]{
                auto& State=Look->Village.State;
                for (int I=1; I<Parcels; ++I)
                    if (State.HouseMember(Worker,(State.People[Worker].Home+I)%Parcels)) return Record(true);
                Record(false);
            },false,G.Vacancy(M.Home)>=0);
        }
        else UI.Text(580,334,560,71,TEXT("Build a guild house to welcome your first recruit."),18,Soft);
    }
    else if (LedgerTab==2)
    {
        UI.Text(50,186,1090,50,FString::Printf(TEXT("Stores   /   Sell up to five at %d gold each   /   Buy wood or ore for 8 gold"),G.Price()),19,Gold);
        int N=0;
        for (int K=Farm; K<Market; ++K)
        {
            if (K==Builder) continue;
            const int X=50+N%2*562,Y=250+N/2*65;
            UI.Text(X,Y,170,41,FString::Printf(TEXT("%s   %d"),UTF8_TO_TCHAR(Goods[K]),G.Stock[K]),18,Paper,HAlign_Left);
            UI.Button(X+180,Y,149,43,TEXT("Sell"),[this,K]{Record(Look->Village.State.Trade(K,false,Look->Gold));},false,G.Stock[K]>0);
            if (K==Briar::Mine || K==Lumber)
                UI.Button(X+341,Y,149,43,TEXT("Buy one"),[this,K]{Record(Look->Village.State.Trade(K,true,Look->Gold));},false,Look->Gold>=8);
            ++N;
        }
    }
    ShowPanel(UI.Fit(1200,740));
}

void ACyradilController::Missions(int32 Selected)
{
    using namespace Guild;
    Poster=Selected;
    const auto& G=Look->Village.State;
    const FString Goods=UTF8_TO_TCHAR(Briar::Goods[G.Order()]);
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
    UI.Plate(314,42,492,82,Pine,true);
    UI.Text(334,52,452,56,TEXT("Mission board"),35,Gold);
    UI.Button(865,53,147,44,TEXT("Close    Esc"),[this]{ClosePanels();});
    auto PaperSheet=[&](int X,int Y,int W,int H){
        UI.Box(X+7,Y+9,W,H,FLinearColor(.025f,.01f,.018f,.55f));
        UI.Box(X,Y,W,H,Color(0xd0995a));
        UI.Box(X+2,Y+2,W-4,H-7,Color(0xf4d99e));
        UI.Box(X+12,Y+12,W-24,H-27,Color(0xba7c46));
        UI.Box(X+14,Y+14,W-28,H-31,Color(0xffe6ae));
        for (int Pin : {X+29,X+W-43})
        {
            UI.Box(Pin,Y+20,15,16,Ink);
            UI.Box(Pin,Y+18,14,13,Brass);
            UI.Box(Pin+2,Y+19,8,5,Gold);
        }
    };
    for (int I=0; I<2; ++I)
    {
        const int X=I ? 593 : 189, Y=I ? 167 : 147;
        const FString Title=I ? TEXT("The north hunt") : TEXT("Supply the valley");
        const int Count=G.Progress(I), Need=I ? 3 : 4;
        const bool Ready=Count>=Need;
        const FString Status=Count<0 ? TEXT("Available") : Ready ? TEXT("Ready to claim") :
            FString::Printf(TEXT("In progress    %d / %d"),Count,Need);
        const FString Objective=I ? TEXT("Defeat 3 wolves or goblins") : TEXT("Gather 4 units of ")+Goods;
        const FString Reward=FString::Printf(TEXT("%d gold    +15 reputation"),G.Reward());
        if (Selected<0)
        {
            PaperSheet(X,Y,338,403);
            UI.Text(X+32,Y+38,274,34,I ? TEXT("BOUNTY") : TEXT("DELIVERY"),15,Rust);
            UI.Text(X+24,Y+72,290,48,Title,30,Ink);
            UI.Icon(X+118,Y+126,102,I ? TEXT("pelt") : TEXT("bag"));
            UI.Text(X+24,Y+237,290,34,Objective,18,Ink);
            UI.Text(X+24,Y+271,290,34,Reward,17,Rust);
            UI.Plate(X+43,Y+317,252,54,Ready ? Color(0x296245) : Pine);
            UI.Text(X+48,Y+318,242,47,Status,18,Paper);
            UI.Hit(X,Y,338,403,[this,I]{Missions(I);},TEXT("Read mission"),FName(*Title));
        }
        else if (Selected==I)
        {
            PaperSheet(231,148,658,429);
            UI.Text(268,180,584,58,Title,34,Ink);
            UI.Box(301,248,518,2,Brass);
            UI.Text(260,263,600,36,Objective,21,Ink);
            UI.Text(260,302,600,32,I ? TEXT("Hunt north of the hall or fight goblins inside.") :
                TEXT("Bring newly gathered goods from the guild stores."),17,Ink);
            UI.Text(260,336,600,32,TEXT("Progress starts on acceptance. Return here for payment."),17,Ink);
            UI.Text(260,380,600,36,Reward,20,Rust);
            UI.Text(260,417,600,34,Status,18,Pine);
            UI.Button(298,478,222,56,TEXT("Back to board"),[this]{Missions();});
            UI.Button(539,478,279,56,Count<0 ? TEXT("Accept mission") : I ? TEXT("Claim bounty") : TEXT("Deliver goods"),
                [this,I]{
                    auto& State=Look->Village.State;
                    const bool Accepting=State.Progress(I)<0;
                    if (!(Accepting ? State.Accept(I) : State.Contract(I,Look->Gold))) return;
                    if (Save())
                    {
                        Notice=Accepting ? TEXT("Mission accepted") : FString::Printf(TEXT("+%d gold    +15 reputation"),State.Reward());
                        NoticeTime=3;
                    }
                    Missions();
                },true,Count<0 || Ready);
        }
    }
    UI.Text(180,580,760,36,NoticeTime>0 ? Notice : Selected<0 ? TEXT("Select a poster to read the mission") : TEXT("Briarwell Adventurers’ Guild"),17,Gold);
    ShowPanel(UI.Fit(1120,700));
}
