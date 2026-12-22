#pragma once

#include "Realms.h"
#include <string>

/** What the realms write to you, and what the couriers say about them. */
namespace Realms
{
inline std::string NameOf(int F) { return F == You ? "Briarwell" : F < 0 ? "nobody" : std::string("the ")+Lands[F].Name; }
inline const char* PlaceNamed(int Place) { return Place == Home ? "Briarwell" : Place >= 0 && Place < Places ? Sites[Place].Name : "nowhere"; }
inline std::string MasterOf(const FChapter& C)
{
    if (C.Guild < 0 || C.Guild == You) return "";
    return C.Master < 0 ? Lands[C.Guild].Master.Name : Lands[C.Guild].Names[C.Master%6];
}

inline std::string Fill(const char* Text, const FLetter& L)
{
    std::string Out;
    const int F = std::clamp(L.Realm,0,Kingdoms-1);
    const auto& R = Lands[F];
    for (const char* C = Text; *C; ++C)
    {
        if (*C != '{' || !C[1] || C[2] != '}') { Out += *C; continue; }
        switch (C[1])
        {
        case 'R': Out += NameOf(F); break;
        case 'r': Out += R.Name; break;
        case 'G': Out += R.Guild; break;
        case 'L': Out += R.Ruler.Name; break;
        case 'M': Out += R.Master.Name; break;
        case 'P': Out += PlaceNamed(L.Place); break;
        case 'O': Out += NameOf(L.Other); break;
        case 'N': Out += std::to_string(L.Value); break;
        }
        C += 2;
    }
    if (!Out.empty() && Out[0] >= 'a' && Out[0] <= 'z') Out[0] += 'A'-'a';
    return Out;
}

inline std::string Title(const FLetter& L)
{
    constexpr const char* Text[LetterKinds] = {
        "{R} sends greetings","{R} wants {N} gold","{R} offers trade","{R} asks to cross your land","{R} offers sworn peace",
        "{R} offers an alliance","{R} asks for a truce","{R} asks for help","{R} calls you to war","The {G} are coming",
        "The {G} were driven off","The {G} broke the village","{P} is lost","{P} held","A caravan was robbed","A caravan came through",
        "{P} is yours","The assault on {P} failed","{P} has fallen to you","A gift from {R}","{R} heard about the raid","{R} has declared war",
        "{R} tore up your treaties","{P} rose against you","Your spy is back","Your spy was caught","{R} is sending fighters","A word from the hall in {P}",
        "You lead the table in {P}","{R} asks for shelter","The truce with {R} is over","{R} writes, unkindly"
    };
    return Fill(Text[std::clamp(L.Kind,0,LetterKinds-1)],L);
}

inline std::string Body(const FLetter& L)
{
    constexpr int Most = 3;
    constexpr const char* Text[LetterKinds][Most] = {
        {"We hear someone has lit the stove at Briarwell. Your grandfather owed us a supper. We would rather have the company. {L}",
         "{L} has found your hall on an old map and corrected the spelling. Write when the road is dry.",
         "A guild with its doors open is news even here. The {G} send regards, and a question about your prices."},
        {"Roads cost money and so do the people who watch them. {N} gold would settle this season. {L}",
         "{L} has reviewed the ledgers and finds that you owe {N} gold. The ledgers do not say what for.",
         "You are doing well. We are glad. We would be {N} gold gladder."},
        {"Our carts pass your gate with nothing to say to it. Let them stop. We think {N} gold a day for both of us. {L}",
         "You have what we lack, and the reverse. It seems a waste of two good roads. {L}",
         "The {G} would sooner buy from you than from the people we buy from now. Please don't tell them."},
        {"Our couriers would like to stop pretending to be shepherds. May they use your road? {L}",
         "A straight line from here to there crosses your orchard. We will shut the gate. {L}",nullptr},
        {"I am told peace is what happens anyway if nobody writes. I would rather write. {L}",
         "Neither of us can spare the people. Let us both swear to it and go back to work. {L}",
         "Put your name under mine and we can each send a night watch home. {L}"},
        {"If they come for you, we come. If they come for us, bring lamps. {L}",
         "{L} asks me to say that friends are cheaper than walls. The {G} would stand with you. {M}",nullptr},
        {"Enough. We are burying people who owed each other money. Shall we stop? {L}",
         "The bakers here have run out of bakers. {L} proposes a truce, and so do I. {M}",nullptr},
        {"We are at war with {O} and short of everything but songs. {N} gold would help. So would soldiers. {L}",
         "{O} has more spears than we have doors. Anything you can spare will be remembered. {L}",nullptr},
        {"{O} marched on us this morning. You swore to come. We have kept your places at the table. {L}",
         "The bells are ringing here, {O} is on the road and your name is on the treaty. {L}",nullptr},
        {"This is a courtesy. {N} of ours are on the road to {P}. Anyone who does not wish to be there should not be. {M}",
         "You have had our letters. Now have our people, {N} of them, at {P}. Pay, or bar the doors. {M}",
         "{L} dislikes surprises, and so you are not getting one. {N} fighters, {P}, soon. {M}"},
        {"They left {N} behind and most of their pride. The mill cat is wearing a captured sash.",
         "{N} of the {G} will not be going home. We buried them facing it.",nullptr},
        {"They went through the stores with a list. The hall stands. We lost {N} of our own, and there are stones to cut.",
         "Smoke until noon. The hall held, the rest did not. {N} of ours are dead. They were not finished, any of them.",nullptr},
        {"The {G} hold {P} now. They have already repainted the sign. It can be won back.",
         "{P} went dark at supper time. The garrison did what it could with what it had.",nullptr},
        {"The {G} came to {P} and found the door locked and somebody awake behind it.",
         "{P} held. The garrison asks for new hinges, and a day off.",nullptr},
        {"The {G} stopped a caravan at the ford. The drivers walked home. The goods did not.",
         "One cart back out of five. The driver says they were polite about it, which made it worse.",nullptr},
        {"The {G} tried the caravan. The drivers had been told, and had brought friends.",
         "The carts are in, two arrows heavier. Nothing is missing except the {G}.",nullptr},
        {"{P} opened its gate. Someone has to decide about the bins, and it seems to be you now.",
         "Your banner is up in {P}. The children have already learned to draw it, wrong.",nullptr},
        {"{P} would not open. {N} of our soldiers are on the way home, and would like not to talk about it.",
         "We reached the wall at {P}. It was a good wall. {N} are coming back.",nullptr},
        {"{P} is yours, the seat of {R}. Clerks are standing in the hall with their ledgers, waiting to be told what day it is.",
         "The gate of {P} is open. {L} left the lamps lit and the accounts in order. Rule kindly. They will write it down.",nullptr},
        {"{N} gold, no conditions. We had a good year and you were part of it. {L}",
         "{L} was clearing a shelf and thought of you. {N} gold. Buy something that lasts.",nullptr},
        {"We heard. {N} gold for the roofs. Tell the families we asked their names. {L}",
         "No letter helps, so there is {N} gold inside this one. {L}",nullptr},
        {"This is to inform you that we are at war. The form requires a reason. There were several. {L}",
         "{L} has run out of polite paper. Consider the roads closed and the season open.",nullptr},
        {"The treaties between us are in the stove. They burned well. {L}",
         "We find we can no longer keep our word to you. We would rather say so than be caught. {L}",nullptr},
        {"{P} has thrown the garrison out, gently, with its luggage. The old flag is up.",
         "The people of {P} have decided to be ruled by someone they already know.",nullptr},
        {"I counted twice. {r} can put {N} in the field, all told. The soup is good. I would not go again.",
         "Back in one piece. Their strength is about {N}. They store the spears beside the onions.",nullptr},
        {"We found your friend in the pantry. They are on the road home with a loaf. Next time there is no loaf. {M}",
         "Your spy was very good. Our cook is better. {M}",nullptr},
        {"{N} fighters are on their way to {P}. They eat a lot. They are worth it. {L}",
         "You will have {N} of ours beside you at {P}. Send them back with stories. {L}",nullptr},
        {"We are ahead of you again in {P}. Nobody is counting, of course. We happened to count.",
         "The board in {P} has our name at the top. The paint is still wet, if you would like to come and look.",nullptr},
        {"The {G} have been moved down one line in {P}. The clerk used your name and a very straight ruler.",
         "{P} asks for Briarwell first now. The {G} send congratulations, through their teeth.",nullptr},
        {"We cannot stand alone much longer. {L} asks whether your roof has room under it.",nullptr,nullptr},
        {"The truce has run its course. We have not sharpened anything yet. {L}",
         "Our oath ended at midnight. This letter is only to say that we noticed. {L}",nullptr},
        {"{L} asks whether the smell from the south is your cooking or your principles.",
         "We have had better guilds than yours in our stables. They paid for the hay. {L}",
         "Your last letter was read aloud at dinner. The laughter was not unkind until the second page. {L}"}
    };
    const auto& Set = Text[std::clamp(L.Kind,0,LetterKinds-1)];
    int N = 1;
    while (N < Most && Set[N]) ++N;
    return Fill(Set[L.Roll%N],L);
}

/** The words on each answer's button. */
inline std::string AnswerLabel(const FLetter& L, int Choice, int Price)
{
    const std::string Sum = std::to_string(Price)+" gold";
    switch (L.Kind)
    {
    case RaidWarning: return Choice == 0 ? "Pay "+Sum : Choice == 1 ? "Call for aid" : "Stand and fight";
    case AidAsked: return Choice == 0 ? "Send "+std::to_string(L.Value)+" gold" : Choice == 1 ? "Send 10 soldiers" : "Refuse";
    case TributeAsked: return Choice ? "Refuse" : "Pay "+std::to_string(L.Value)+" gold";
    case WarCall: return Choice ? "Break the alliance" : "Go to war";
    case TruceOffered: return Choice ? "Fight on" : "Accept the truce";
    default: return Choice ? "Decline" : "Sign";
    }
}

inline std::string Line(const FNews& N)
{
    const std::string A = NameOf(N.A), B = NameOf(N.B), P = PlaceNamed(N.Place);
    std::string S;
    switch (N.Kind)
    {
    case WarBegan: S = A+" went to war with "+B; break;
    case WarEnded: S = A+" and "+B+" signed a truce"; break;
    case PlaceTaken: S = A+" took "+P+(N.B >= 0 ? " from "+B : ""); break;
    case PlaceHeld: S = P+" held against "+B; break;
    case SeatFell: S = P+" has fallen. "+std::string(N.A == You ? "Briarwell" : Lands[N.A].Name)+" banners fly over the seat of "+B; break;
    case WipedOut: S = A+" is no more. Its clerks are looking for work"; break;
    case Restored: S = A+" stands again, at "+P; break;
    case Swore: S = A+" swore fealty to "+B; break;
    case BrokeFree: S = A+" no longer answers to "+B; break;
    case Allied: S = A+" and "+B+" are allies"; break;
    case TradeSigned: S = A+" opened its markets to "+B; break;
    case PactBroken: S = A+" broke its word to "+B; break;
    case Embargoed: S = A+" closed its markets to "+B; break;
    case Rising: S = P+" rose against "+B; break;
    case BadHarvest: S = "A thin harvest in the lands of "+A; break;
    case HallRose: S = std::string(N.A == You ? "Your" : std::string("The ")+Lands[N.A].Guild)+" hall in "+P+" rose to rank "+std::to_string(N.B); break;
    case HallFell: S = std::string(N.A == You ? "Your" : std::string("The ")+Lands[N.A].Guild)+" hall in "+P+" fell to rank "+std::to_string(N.B); break;
    case Joined: S = A+" joined the war against "+B; break;
    default: break;
    }
    if (!S.empty() && S[0] >= 'a' && S[0] <= 'z') S[0] += 'A'-'a';
    return S;
}

/** What you sent back, or what came of it. */
inline std::string Answered(int Act, int Realm, bool Agreed)
{
    const auto& R = Lands[Realm];
    const std::string L = R.Ruler.Name, G = std::string("The ")+R.Guild;
    const bool Stiff = R.Ruler.Temper == Warlike || R.Ruler.Temper == Greedy;
    switch (Act)
    {
    case Envoy: return L+" received your envoy, and fed them";
    case GiveGold: return Stiff ? L+" counted it in front of your envoy" : L+" was touched, and a little suspicious";
    case GiveGoods: return "The goods went straight to market. "+L+" noticed the quality";
    case GiveItem: return L+" has put your gift where visitors will ask about it";
    case Praise: return Agreed ? L+" read it twice" : L+" has started to wonder what you want";
    case Insult: return L+" had it framed. That is not a good sign";
    case Submit: return Agreed ? "You have sworn to "+NameOf(Realm) : L+" has vassals enough";
    case OfferTrade: return Agreed ? "Signed. The first carts leave at dawn" : L+" would rather not, at those prices";
    case OfferPassage: return Agreed ? "The gates will open for you" : L+" says the road is being mended. It isn't";
    case OfferPeace: return Agreed ? "Sworn and sealed" : L+" would not put it in writing";
    case OfferAlliance: return Agreed ? "Allies. They want to know what you eat" : L+" thanked you, and changed the subject";
    case OfferTruce: return Agreed ? "The fighting is over for now" : L+" isn't finished";
    case DemandFealty: return Agreed ? L+" knelt, and will remember doing it" : L+" laughed, then stopped laughing";
    case DemandTribute: return Agreed ? "They paid. The coins were cold" : L+" sent back an empty purse";
    case DemandPlace: return Agreed ? "They have handed you the keys" : L+" suggests you come and get it";
    case BuyPlace: return Agreed ? "Sold. The keys are on the hook" : "It isn't for sale to you";
    case AskAid: return Agreed ? "Help is on its way, if you have a use for it" : G+" are sorry. They are always sorry";
    case Spy: return Agreed ? "Your spy is home" : "Your spy was caught";
    case Sabotage: return Agreed ? "Something burned down. Nobody saw who" : G+" know exactly who";
    case StartEmbargo: return "Your market is closed to them";
    case EndPacts: return "You have broken your word";
    case DeclareWar: return "You are at war with "+NameOf(Realm);
    default: return "";
    }
}
}
