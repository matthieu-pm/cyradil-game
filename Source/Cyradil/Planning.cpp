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
    constexpr const TCHAR* Tabs[]={TEXT("Village plan"),TEXT("Members"),TEXT("Storehouse"),TEXT("Contracts")};
    for (int I=0; I<4; ++I)
        UI.Button(28+I*287,116,282,45,Tabs[I],[this,I]{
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
            else if (Kind==Hall) Effect=FString::Printf(TEXT("Each rank adds 1 gold per cycle and 3 per contract"));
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
            UI.Text(580,190,564,42,WorkerName(Worker)+TEXT("   /   ")+UTF8_TO_TCHAR(Roles[M.Job]),21,Gold);
            UI.Button(606,244,517,39,TEXT("Adventurer   /   Patrol"),[this]{Record(Look->Village.State.Assign(Worker,0));},!M.Job);
            for (int K=Farm; K<=Market; ++K)
                UI.Button(606+(K-2)%2*260,294+(K-2)/2*39,258,38,UTF8_TO_TCHAR(Roles[K]),
                    [this,K]{Record(Look->Village.State.Assign(Worker,K));},M.Job==K,G.Level(K)>0);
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
    else
    {
        UI.Text(62,209,1072,68,TEXT("Standing contracts"),25,Gold);
        UI.Text(60,282,1077,46,FString::Printf(TEXT("Each delivery earns 15 reputation and %d gold"),32+G.Rank()*3),18);
        UI.Text(75,370,610,47,FString::Printf(TEXT("Supply the valley    /    %s    %d of 4"),UTF8_TO_TCHAR(Goods[G.Order()]),G.Stock[G.Order()]),21);
        UI.Text(75,470,610,47,FString::Printf(TEXT("Defeat wolves or goblins    /    %d of 3"),G.Kills),21);
        for (int I=0; I<2; ++I)
            UI.Button(750,367+I*100,310,52,I ? TEXT("Claim bounty") : TEXT("Deliver goods"),
                [this,I]{Record(Look->Village.State.Contract(I,Look->Gold));},true,I ? G.Kills>=3 : G.Stock[G.Order()]>=4);
    }
    ShowPanel(UI.Fit(1200,740));
}
