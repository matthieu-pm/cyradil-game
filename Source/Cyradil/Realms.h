#pragma once

#include "Briarwell.h"
#include "RealmsAtlas.h"
#include <algorithm>
#include <bit>
#include <cmath>
#include <vector>

/** Eleven realms, their guilds and yours: who holds what, who thinks what of whom, and what they do about it. */
namespace Realms
{
constexpr int Kingdoms = 11, You = 11, Factions = 12, Nobody = -1;
/** Briarwell's number among the holdings. It can be raided, never taken. */
constexpr int Home = Places, Nodes = Places+1;
constexpr int Day = 120, Step = 30, Quarters = Day/Step;

enum ETemper { Honourable, Greedy, Warlike, Cautious, Scheming, Pious, TemperCount };
inline constexpr const char* TemperNames[TemperCount] = {"Honourable","Greedy","Warlike","Cautious","Scheming","Pious"};
enum EGood {
    Cider, Grain, Wool, Timber, Copper, Ice, Maps, Oil, Rope, Salvage, Resin, Paper, Dye, SaltFish, Basalt, Pigment,
    Glass, Spice, Salt, Silk, Ironwork, GoodCount
};
inline constexpr const char* GoodNames[GoodCount] = {
    "cider","grain","wool","timber","copper","ice","maps","fish oil","rope","salvage","resin","paper","dye","salt fish","basalt","pigment",
    "glass","spice","salt","heatproof silk","ironwork"
};
constexpr unsigned Bit(int I) { return 1u<<I; }

/** What stands between two factions. Any mix of them, save that war ends the rest. */
enum EPact { Trade = 1, Passage = 2, Peace = 4, Alliance = 8, War = 16, Truce = 32, Embargo = 64 };

struct FLeader { const char* Name; const char* Title; int Temper; };
/** A place to hold, or a pact to win from another realm when Place is -1. */
struct FAim { int Place, Realm, Pact; const char* Text; };
struct FRealm
{
    const char* Name;
    const char* Guild;
    int Capital;
    unsigned Color;
    FLeader Ruler, Master;
    unsigned Makes, Wants;
    /** Soldiers in the field and usual level of the guild's fighters on the first day. */
    int Army, Level;
    FAim Aims[2];
    const char* History;
    /** Those who may run one of the guild's halls. */
    const char* Names[6];
};

inline constexpr FRealm Lands[Kingdoms] = {
    {"Vale Moot","Hearth Wardens",5,0x8fb35a,{"Josse Harrow","Elected Miller",Cautious},{"Tamsin Oakley","Warden of the Hearth",Honourable},
        Bit(Cider)|Bit(Grain)|Bit(Wool)|Bit(Timber),Bit(Copper)|Bit(Paper),150,18,
        {{-1,1,Passage,"Free ferry rights east, before the Crown takes the winter stores"},{-1,2,Trade,"March copper for the mills"}},
        "Millers elected over the grain scales of Wickbarrow. Everything they own sits above the last flood mark.",
        {"Hob Fennimore","Alys Reeve","Corm Wainwright","Dilly Marsh","Ned Osier","Prue Hallam"}},
    {"Rime Crown","White Survey",12,0x9fd3e6,{"Isolde Veyr","Keeper of the Unspent Summer",Greedy},{"Halvard Snell","Surveyor General",Scheming},
        Bit(Ice)|Bit(Maps)|Bit(Oil),Bit(Timber)|Bit(Grain),170,38,
        {{1,0,0,"Timber rights in the Moot, beginning with Hurdle Mill"},{76,0,0,"The ford at Alder, and the road to its granaries"}},
        "They pledged one summer of heat in 151 and have paid interest on it since. The glacier keeps the ledger.",
        {"Sunniva Frost","Torvald Rask","Eira Holm","Ulf Brenner","Signy Vane","Odd Kjell"}},
    {"Osric March","Copper Riders",18,0xc9743c,{"Roderic Osk","March-Captain",Warlike},{"Idris Tallow","First Inspector",Honourable},
        Bit(Copper)|Bit(Salvage),Bit(Grain)|Bit(Rope)|Bit(Cider),180,30,
        {{24,3,0,"Tithe Cut, to move metal without paying Latch for every axle"},{-1,0,Trade,"Barley for the garrison wells"}},
        "Riders who inspect every well they claim, and pay double for the dry ones.",
        {"Garron Pike","Mabyn Dray","Osgar Flint","Linnet Hale","Tobias Rook","Wynn Carder"}},
    {"Toll Freeholds","Sound Pilots",25,0x5f7fc0,{"Nan Cleat","Harbour Magistrate",Greedy},{"Jory Fathom","Senior Pilot",Scheming},
        Bit(Rope)|Bit(Salvage)|Bit(SaltFish),Bit(Copper)|Bit(Oil)|Bit(Glass),160,30,
        {{27,3,0,"The mint reef, outside March jurisdiction"},{24,2,0,"Tithe Cut and both of its receipts"}},
        "Crews who own shares in every wreck, and are never far from one.",
        {"Bess Garnet","Kit Hawser","Dav Mizzen","Ro Spanner","Tam Shoal","Ivy Capstan"}},
    {"Enshu Courts","Ink Divers",29,0xc45a6a,{"Enju Saida","Chief Petitioner",Cautious},{"Mirei Kuro","Keeper of the Drowned Archive",Pious},
        Bit(Paper)|Bit(Resin),Bit(Glass)|Bit(SaltFish)|Bit(Pigment),170,36,
        {{-1,5,Peace,"A neutral register at Enri, before Ur rewrites the water grants"},{-1,6,Trade,"Dry passage for wet paper"}},
        "They hear petitions in order of thaw. A complaint made in winter must be patient.",
        {"Haru Tsume","Aiko Senda","Renji Mor","Yuna Kasai","Daito Inoue","Sora Michi"}},
    {"Ur Empire","Well Lancers",34,0xd9b14a,{"Nahal Ur-Sefen","Founder of Wells",Warlike},{"Dazir Sesh","Lance of the Third Cistern",Greedy},
        Bit(Dye)|Bit(Spice)|Bit(Salt),Bit(Paper)|Bit(Timber)|Bit(Basalt),200,34,
        {{38,4,0,"Brass Measure, and the headwater behind it"},{77,4,0,"The register at Enri"}},
        "An empire measured in shade. They auction the best hours of the day and tax the rest.",
        {"Sefa Amun","Kadir Tel","Nehet Oss","Yasir Dune","Imar Bey","Tali Rahn"}},
    {"Kai Confederacy","Reed Fleet",40,0x59b39a,{"Toma Kairi","First Speaker",Honourable},{"Sui Nagare","Fleet Pole",Cautious},
        Bit(SaltFish)|Bit(Basalt),Bit(Resin)|Bit(Grain)|Bit(Rope),160,40,
        {{39,5,0,"Ur Sel, and an end to the blockade"},{-1,4,Alliance,"Enshu seals on their water claims"}},
        "Towns that rise and fall twice a day. They negotiate in writing, so as not to attract the eels.",
        {"Nori Hamae","Kenji Ushio","Mizu Arata","Taka Funa","Emi Sawa","Jun Isobe"}},
    {"Amat Houses","Ochre Hands",47,0xb5532e,{"Oru Adeba","Eldest Aunt",Greedy},{"Keya Manu","Bearer of the Seed Keys",Pious},
        Bit(Grain)|Bit(Pigment),Bit(Salt)|Bit(Ironwork)|Bit(Cider),170,30,
        {{57,8,0,"Choir Gap, for the winter freight"},{-1,10,Trade,"Interest on the grain that saved Keld"}},
        "Grain banks run by rival aunts. Nobody has ever repaid one early, or been late twice.",
        {"Sade Oru","Kofi Tembe","Amara Ilu","Bisi Daro","Uche Mandla","Nia Saffi"}},
    {"Nai Commons","Glass Choir",54,0x9a7fd0,{"Vara Solenne","Voice of the Tree",Pious},{"Olo Brightreed","First Listener",Honourable},
        Bit(Glass)|Bit(Maps),Bit(Paper)|Bit(Grain)|Bit(Oil),170,42,
        {{51,7,0,"Their testimony heard at the House of Weights"},{-1,4,Trade,"Enshu paper, which cannot repeat what it hears"}},
        "The trees here remember what was said beneath them. Visitors talk about the weather.",
        {"Lirien Vos","Cael Thrum","Ona Whist","Pell Quaver","Ruan Echo","Sylvi Tarn"}},
    {"Sula Admiralty","Salt Sisters",62,0x3f8fa8,{"Vel Carrow","Admiral by Oar Vote",Scheming},{"Marisol Brine","Eldest Sister",Warlike},
        Bit(Spice)|Bit(Salt),Bit(Timber)|Bit(Cider)|Bit(Copper),180,34,
        {{66,9,0,"Third Sister, and a count of its divers"},{-1,7,Peace,"Amat to forget the saltworks were ever collateral"}},
        "Every rescue crew may cast an oar. Some rescues are timed for the election.",
        {"Dorotea Pan","Ines Coral","Rafa Lume","Celia Drift","Mateo Ash","Luz Tidewell"}},
    {"Keld Cantons","Ash Runners",68,0x7c8794,{"Arne Slate","Speaker of the Coldest House",Honourable},{"Signe Coal","Head Runner",Scheming},
        Bit(Silk)|Bit(Ironwork),Bit(Copper)|Bit(Grain)|Bit(Wool),165,44,
        {{64,9,0,"The copper camp at Sula Or, and no more tariff on it"},{-1,7,Passage,"Their own mail, by their own road"}},
        "One long pipe heats them all. Strikes are short, and end about supper.",
        {"Bruni Halm","Kare Stokke","Liv Ember","Stig Varde","Tove Klinker","Asmund Rye"}}
};

/** How two realms felt about each other before you came: the lower number first. */
struct FBias { int A, B, Value; const char* Text; };
inline constexpr FBias Biases[] = {
    {0,1,-12,"The winter stores"},{0,2,16,"Cider for copper"},{0,9,8,"The Cider Packet"},{1,2,-10,"The Yoke tolls"},{1,3,8,"Weather reports"},
    {2,3,-34,"Both receipts at Tithe Cut"},{3,5,8,"The Chain Run"},{4,5,-28,"The water grants"},{4,6,20,"Seals for pilots"},{4,8,16,"Glass for paper"},
    {5,6,-26,"The blockade"},{5,8,-6,"Desert taxes"},{7,8,-14,"What the trees said about the orchards"},{7,9,-22,"The saltworks"},
    {7,10,20,"The relief grain of 83"},{9,10,-26,"The copper tariff"},{1,10,6,"Cold houses"},{3,9,-8,"Salvage rights"}
};

enum EReason {
    Courtesy, Gifts, Praised, Insulted, Traded, Helped, BrokeWord, Fought, TookLand, TookSeat, Raided, SpyCaught, Sabotaged,
    PaidUp, Pressed, Refused, SharedFoe, FoesFriend, Conquests, GaveBack, Ignored, Rivalry, Bribery, Humbled, ReasonCount
};
/** Fade is points forgotten in ten days. */
struct FReason { const char* Text; int Fade; };
inline constexpr FReason Reasons[ReasonCount] = {
    {"Envoys received",6},{"Gifts",5},{"Kind words",12},{"Insults",7},{"Years of trade",2},{"Help when it counted",3},{"A broken word",2},
    {"Blood in the field",4},{"Took our land",2},{"Took our seat",1},{"Raids",4},{"A spy in the pantry",5},{"Sabotage",4},{"Paid what we asked",6},
    {"Demands made",6},{"Refusals",7},{"The same enemy",5},{"Friend of our enemy",6},{"Conquests elsewhere",3},{"Gave land back",1},
    {"Letters left unanswered",8},{"Contracts taken",6},{"Bribes",6},{"Beat us fairly",8}
};

enum EAct {
    Envoy, GiveGold, GiveGoods, GiveItem, Praise, Insult, OfferTrade, OfferPassage, OfferPeace, OfferAlliance, OfferTruce, Submit,
    DemandFealty, DemandTribute, DemandPlace, BuyPlace, AskAid, Spy, Sabotage, StartEmbargo, EndPacts, DeclareWar, ActCount
};
inline constexpr const char* ActNames[ActCount] = {
    "Send an envoy","Give gold","Give goods","Give a crafted gift","Send praise","Send an insult","Offer trade","Ask for passage",
    "Offer sworn peace","Offer an alliance","Ask for a truce","Swear fealty","Demand fealty","Demand tribute","Demand a place","Buy a place",
    "Ask for aid","Send a spy","Sabotage","Close your market","End your treaties","Declare war"
};
constexpr int PactOf(int Act)
{
    return Act == OfferTrade ? Trade : Act == OfferPassage ? Passage : Act == OfferPeace ? Peace : Act == OfferAlliance ? Alliance : 0;
}

enum ELetter {
    Greeting, TributeAsked, TradeOffered, PassageOffered, PeaceOffered, AllianceOffered, TruceOffered, AidAsked, WarCall, RaidWarning,
    RaidBeaten, RaidSuffered, PostLost, PostHeld, CaravanLost, CaravanSafe, Assault, AssaultFailed, SeatTaken, GiftSent, Condolence, WarOnYou, WordBroken,
    PlaceRevolted, SpyReport, SpyLost, HelpComing, Boast, Overtaken, VassalPlea, TruceEnds, Insulting, LetterKinds
};
enum ENews {
    WarBegan, WarEnded, PlaceTaken, PlaceHeld, SeatFell, WipedOut, Restored, Swore, BrokeFree, Allied, TradeSigned, PactBroken, Embargoed, Rising,
    BadHarvest, HallRose, HallFell, Joined, NewsKinds
};

struct FHolding
{
    bool operator==(const FHolding&) const = default;
    int Owner = Nobody, Garrison = 0, Fort = 0, Unrest = 0;
    /** Day it last changed hands. */
    int Since = -400;
    /** 0 light, 1 fair, 2 heavy. */
    int Tax = 1;
    int Governor = -1;
};
struct FPower
{
    bool operator==(const FPower&) const = default;
    int Alive = 1, Gold = 0, Food = 60, Army = 0, Fighters = 0, Level = 1, Renown = 0, Stability = 70, Weary = 0, Lord = Nobody, Seat = -1;
};
/** The hall a guild keeps in a city. */
struct FChapter
{
    bool operator==(const FChapter&) const = default;
    int Place = 0, Guild = 0, Master = 0, Temper = 0, Level = 1, Members = 6, Renown = 0;
    /** What they think of you, and what the city does. */
    int Toward = 0, Fame = 0;
    int BribedUntil = 0, Next = 0;
};
struct FMemory
{
    bool operator==(const FMemory&) const = default;
    int Value = 0, Day = 0;
};
struct FMarch
{
    bool operator==(const FMarch&) const = default;
    int Realm = 0, Place = 0, Troops = 0, Due = 0;
};
enum ETarget { Hall, Post, Caravan };
struct FRaid
{
    bool operator==(const FRaid&) const = default;
    int Id = 0, Realm = 0, Target = Hall, Place = Home, Troops = 0, Level = 1, Due = 0, Price = 0;
    /** Fighters each friend has promised. */
    int Help[Factions]{};
    int Called = 0;
    /** They are at the gate; the hall's fight waits for the game to settle it. */
    int Here = 0;
    int Helpers() const
    {
        int N = 0;
        for (int H : Help) N += H;
        return N;
    }
};
struct FLetter
{
    bool operator==(const FLetter&) const = default;
    int Id = 0, Kind = 0, Realm = 0, Other = 0, Place = -1, Value = 0, Time = 0;
    /** Second by which it wants an answer, or 0 when it wants none. */
    int Due = 0;
    int Read = 0, Answer = -1, Roll = 0;
    bool Waiting() const { return Due > 0 && Answer < 0; }
};
struct FNews
{
    bool operator==(const FNews&) const = default;
    int Kind = 0, A = 0, B = 0, Place = -1, Time = 0;
};

/** What the rules need to know about your guild. Gold is spent and earned through it. */
struct FGuild
{
    int Gold = 0, Renown = 0, Rank = 0, Members = 0, Level = 1, Hero = 1;
    bool HeroHome = true, Tower = false;
};

/** Everything a raid did, for the game to carry out. */
struct FRaidOutcome
{
    int Raid = 0, Realm = 0, Target = Hall, Place = Home;
    bool Won = false;
    /** Percent of your gold and of every stock they carried off. */
    int GoldShare = 0, StockShare = 0;
    /** Gold taken from them, when they lost. */
    int Booty = 0;
    /** Buildings that lose a level, and members who die for good. */
    int Burned = 0, Lost = 0;
    int Slain = 0;
};
enum ESide { North, West, South, East, SideCount };
struct FWave
{
    /** Seconds after the first of them is seen. */
    float At = 0;
    int Side = North;
    /** How many of each Beast::Soldier rank: footmen, archers, captains. */
    int Count[3]{};
    int Level = 1;
    int Size() const { return Count[0]+Count[1]+Count[2]; }
};
struct FPulse
{
    bool Changed = false;
    std::vector<FRaidOutcome> Outcomes;
    /** A raid just reached Briarwell: its number, or 0. */
    int Arrived = 0;
    int NewLetters = 0;
};

struct FWhy { const char* Text; int Value; };
/** How likely they are to say yes, and why. */
struct FVerdict
{
    int Sum = 0, Count = 0;
    FWhy Why[12]{};
    /** Set when it can't be asked at all. */
    const char* Never = nullptr;
    void Add(const char* Text, int Value)
    {
        if (!Value) return;
        Sum += Value;
        if (Count < 12) Why[Count++] = {Text,Value};
    }
    int Percent() const { return Never ? 0 : std::clamp(Sum,2,97); }
};
struct FReply { bool Done = false, Agreed = false; };

struct FAtlas
{
    struct FRoad { int To; bool Sea; };
    std::vector<FRoad> Roads[Nodes];
    double X[Nodes], Y[Nodes];
    bool Held[Nodes];
    double Between(int A, int B) const { return std::hypot(X[A]-X[B],Y[A]-Y[B]); }
    FAtlas()
    {
        for (int I = 0; I < Places; ++I)
        {
            X[I] = Sites[I].X;
            Y[I] = Sites[I].Y;
            Held[I] = Sites[I].Held;
        }
        X[Home] = 295;
        Y[Home] = 261;
        Held[Home] = true;
        for (const auto& L : Links) Join(L.A,L.B,L.Sea);
    }
    void Join(int A, int B, bool Sea)
    {
        for (const auto& R : Roads[A]) if (R.To == B) return;
        Roads[A].push_back({B,Sea});
        Roads[B].push_back({A,Sea});
    }
    /** Adds a border between holdings that stand close together, from positions in metres. */
    void Survey(const double* East, const double* North, double Near)
    {
        for (int A = 0; A < Places; ++A)
            for (int B = A+1; B < Places; ++B)
                if (Held[A] && Held[B] && std::hypot(East[A]-East[B],North[A]-North[B]) < Near) Join(A,B,false);
    }
};
inline FAtlas& Atlas()
{
    static FAtlas World;
    return World;
}

constexpr bool City(int Place)
{
    return Place >= 0 && Place < Places && (Sites[Place].Kind == 1 || Sites[Place].Kind == 2 || Sites[Place].Kind == 3);
}
/** A realm's first seat. The Freeholds rule from a port. */
constexpr bool Throne(int Place) { return Place >= 0 && Place < Places && Lands[Sites[Place].Realm].Capital == Place; }
/** Gold a holding brings its owner each day. */
constexpr int Worth(int Place)
{
    if (Place < 0 || Place >= Places || !Sites[Place].Held) return 0;
    constexpr int ByKind[] = {0,14,8,9,4,2,3,3,7,0,0,0,0,0,5,5,0};
    return Throne(Place) ? 14 : ByKind[Sites[Place].Kind];
}
constexpr int Harvest(int Place)
{
    constexpr int ByKind[] = {0,1,3,3,4,0,1,3,0,0,0,0,0,0,2,0,0};
    return Sites[Place].Held ? ByKind[Sites[Place].Kind] : 0;
}
constexpr int NativeOf(int Place) { return Place == 27 || Place == 66 ? Nobody : Sites[Place].Realm; }
constexpr int Wary(int Temper) { return Temper == Warlike ? 58 : Temper == Cautious ? 26 : Temper == Greedy ? 34 : 42; }

constexpr const char* Mood(int Standing)
{
    return Standing >= 60 ? "Devoted" : Standing >= 35 ? "Warm" : Standing >= 12 ? "Friendly" : Standing > -12 ? "Cool" :
        Standing > -35 ? "Sour" : Standing > -60 ? "Hostile" : "Bitter";
}

/** Which realm wants a good from Briarwell's storehouse, by Briar::EKind. */
constexpr bool Craves(int Realm, int Kind)
{
    const unsigned W = Lands[Realm].Wants;
    const unsigned As = Kind == Briar::Farm || Kind == Briar::Bakery ? Bit(Grain) : Kind == Briar::Mine ? Bit(Copper) : Kind == Briar::Smithy ? Bit(Ironwork) :
        Kind == Briar::Lumber ? Bit(Timber) : Kind == Briar::Tailor || Kind == Briar::Hunter ? Bit(Wool)|Bit(Rope) : Kind == Briar::Fishery ? Bit(SaltFish)|Bit(Oil) :
        Kind == Briar::Jeweler ? Bit(Glass)|Bit(Pigment) : Kind == Briar::Apothecary ? Bit(Resin)|Bit(Salt) : Kind == Briar::Tavern ? Bit(Cider) :
        Kind == Briar::Enchanter ? Bit(Paper)|Bit(Basalt) : 0u;
    return W&As;
}

struct FState
{
    bool operator==(const FState&) const = default;
    FHolding Land[Places];
    FPower Power[Factions];
    std::vector<FChapter> Chapters;
    FMemory Past[Factions][Factions][ReasonCount]{};
    int Pacts[Factions][Factions]{};
    /** Day a truce ends. */
    int Until[Factions][Factions]{};
    int Met[Kingdoms]{};
    /** Day until which your spies' numbers on a realm hold good. */
    int Known[Kingdoms]{};
    int Ready[Kingdoms][ActCount]{};
    std::vector<FMarch> Marches;
    std::vector<FRaid> Raids;
    std::vector<FLetter> Letters;
    std::vector<FNews> News;
    int Time = 0, NextRaid = 0, Serial = 0;
    unsigned Seed = 417;

    explicit FState(unsigned InSeed = 417) : Seed(InSeed*2654435761u+97u)
    {
        for (int I = 0; I < Places; ++I)
        {
            const auto& S = Sites[I];
            if (!S.Held) continue;
            auto& L = Land[I];
            L.Owner = NativeOf(I);
            constexpr int Walls[] = {0,3,2,2,1,4,1,0,1,0,0,0,0,0,1,3,0}, Watch[] = {0,45,24,24,12,40,14,10,16,0,0,0,0,0,18,30,0};
            L.Fort = Walls[S.Kind];
            L.Garrison = Watch[S.Kind];
            if (Throne(I)) L.Fort = 3, L.Garrison = 45;
        }
        // The two border posts everyone argues over begin on the side that annoys the claimant.
        Land[24].Owner = 3;
        Land[38].Owner = 4;
        for (int F = 0; F < Kingdoms; ++F)
        {
            auto& P = Power[F];
            P.Army = Lands[F].Army;
            P.Level = Lands[F].Level;
            P.Gold = 220+Roll(0,120);
            P.Fighters = 16+Roll(0,8);
            P.Seat = Lands[F].Capital;
        }
        Power[You].Seat = Home;
        Power[You].Stability = 80;
        for (int I = 0; I < Places; ++I)
        {
            if (!City(I)) continue;
            FChapter C;
            C.Place = I;
            C.Guild = Land[I].Owner;
            C.Master = Roll(0,5);
            // The guildmaster keeps the hall in the capital.
            if (Throne(I)) C.Master = -1;
            C.Temper = C.Master < 0 ? Lands[C.Guild].Master.Temper : Roll(0,TemperCount-1);
            C.Level = std::clamp(Sites[I].High/12+Throne(I)-Roll(0,1),1,8);
            C.Members = 5+3*C.Level+Roll(0,4);
            C.Renown = Bar(C.Level)+Roll(0,30);
            Chapters.push_back(C);
        }
        // Old partners already trade.
        for (const auto& B : Biases)
            if (B.Value >= 16) Sign(B.A,B.B,Trade);
        Met[0] = 1;
        NextRaid = 6;
        News.clear();
    }

    // Chance ---------------------------------------------------------------------------------------------------------
    unsigned Next()
    {
        Seed ^= Seed<<13;
        Seed ^= Seed>>17;
        Seed ^= Seed<<5;
        return Seed;
    }
    int Roll(int Low, int High) { return Low+int(Next()%unsigned(High-Low+1)); }
    bool OneIn(int N) { return Roll(1,std::max(N,1)) == 1; }
    bool Percent(int P) { return Roll(1,100) <= P; }

    // Who is who -----------------------------------------------------------------------------------------------------
    int Today() const { return Time/Day; }
    int Holds(int F) const
    {
        int N = 0;
        for (const auto& L : Land) N += L.Owner == F;
        return N;
    }
    static int AllHeld()
    {
        int N = 0;
        for (const auto& S : Sites) N += S.Held;
        return N;
    }
    int OwnerOf(int Place) const { return Place == Home ? int(You) : Place >= 0 && Place < Places ? Land[Place].Owner : int(Nobody); }
    int TemperOf(int F) const { return F == You ? int(Cautious) : Lands[F].Ruler.Temper; }
    bool Has(int A, int B, int Pact) const { return Pacts[A][B]&Pact; }
    bool AtWar(int A, int B) const { return Pacts[A][B]&War; }
    int Wars(int F) const
    {
        int N = 0;
        for (int G = 0; G < Factions; ++G) N += AtWar(F,G);
        return N;
    }
    int Friends(int F) const
    {
        int N = 0;
        for (int G = 0; G < Factions; ++G) N += Has(F,G,Alliance);
        return N;
    }
    bool Bound(int A, int B) const { return Power[A].Lord == B || Power[B].Lord == A; }
    static double Quality(int Level) { return 1+Level/120.; }
    int Garrisons(int F) const
    {
        int N = 0;
        for (const auto& L : Land) if (L.Owner == F) N += L.Garrison;
        return N;
    }
    /** Soldiers and guild fighters together, in trained soldiers. */
    int Strength(int F) const
    {
        const auto& P = Power[F];
        return P.Alive ? int((P.Army+Garrisons(F)/3)*Quality(P.Level)+P.Fighters*(1+P.Level/20.)) : 0;
    }
    /** Share of the world past which everybody starts to worry, in points. */
    int Threat(int F) const { return std::clamp((Holds(F)*100/AllHeld()-15)*2,0,45); }

    int Recall(int A, int B, int Reason) const
    {
        const auto& M = Past[A][B][Reason];
        const int Lost = (Today()-M.Day)*Reasons[Reason].Fade/10;
        return M.Value > 0 ? std::max(0,M.Value-Lost) : std::min(0,M.Value+Lost);
    }
    /** A will remember what B did. */
    void Remember(int A, int B, int Reason, int Value)
    {
        if (A == B || A < 0 || B < 0) return;
        Past[A][B][Reason] = {std::clamp(Recall(A,B,Reason)+Value,-60,60),Today()};
    }
    /** Everything A holds for or against B. */
    template<class T> void Weights(int A, int B, T&& Each) const
    {
        for (const auto& X : Biases)
            if ((X.A == A && X.B == B) || (X.A == B && X.B == A)) Each(X.Text,X.Value);
        for (int R = 0; R < ReasonCount; ++R)
            if (Past[A][B][R].Value) if (const int V = Recall(A,B,R)) Each(Reasons[R].Text,V);
        const int P = Pacts[A][B];
        if (P&Alliance) Each("Allies",14);
        if (P&Trade) Each("Trade",6);
        if (P&Peace) Each("Sworn peace",5);
        if (P&Embargo) Each("Closed markets",-14);
        if (P&War) Each("At war",-40);
        if (Power[B].Lord == A) Each("Sworn to us",20);
        if (Power[A].Lord == B) Each("Our overlord",-8);
        if (const int Fear = Threat(B)) Each("They have grown too large",-Fear);
        if (B == You && Power[You].Renown >= 60) Each("Your good name",std::min(14,Power[You].Renown/60));
    }
    /** What A thinks of B, -100 to 100. */
    int Standing(int A, int B) const
    {
        if (A == B) return 100;
        int Sum = 0;
        Weights(A,B,[&](const char*, int V) { Sum += V; });
        return std::clamp(Sum,-100,100);
    }

    // Papers ---------------------------------------------------------------------------------------------------------
    int Unread() const
    {
        int N = 0;
        for (const auto& L : Letters) N += !L.Read;
        return N;
    }
    FLetter* FindLetter(int Id)
    {
        for (auto& L : Letters) if (L.Id == Id) return &L;
        return nullptr;
    }
    FLetter& Write(int Kind, int Realm, int Place = -1, int Value = 0, int Days = 0, int Other = -1)
    {
        if (Letters.size() >= 40)
        {
            auto Old = std::find_if(Letters.begin(),Letters.end(),[](const FLetter& L) { return !L.Waiting(); });
            Letters.erase(Old == Letters.end() ? Letters.begin() : Old);
        }
        FLetter L;
        L.Id = ++Serial;
        L.Kind = Kind;
        L.Realm = Realm;
        L.Other = Other;
        L.Place = Place;
        L.Value = Value;
        L.Time = Time;
        L.Due = Days ? Time+Days*Day : 0;
        L.Roll = Roll(0,999);
        Letters.push_back(L);
        if (Realm >= 0 && Realm < Kingdoms) Met[Realm] = 1;
        if (Kind == GiftSent || Kind == Condolence)
        {
            Power[Realm].Gold = std::max(0,Power[Realm].Gold-Value);
            Power[You].Gold += Value;
        }
        return Letters.back();
    }
    void Tell(int Kind, int A, int B = -1, int Place = -1)
    {
        if (News.size() >= 60) News.erase(News.begin());
        News.push_back({Kind,A,B,Place,Time});
    }

    // Treaties -------------------------------------------------------------------------------------------------------
    void Sign(int A, int B, int Pact)
    {
        Pacts[A][B] = Pacts[B][A] = (Pacts[A][B]|Pact)&~(Pact&(Trade|Passage|Peace|Alliance) ? int(Embargo) : 0);
        if (Pact == Alliance) Pacts[A][B] = Pacts[B][A] = Pacts[A][B]|Peace;
        if (Pact == Alliance) Tell(Allied,A,B);
        if (Pact == Trade) Tell(TradeSigned,A,B);
    }
    void Drop(int A, int B, int Pact) { Pacts[A][B] = Pacts[B][A] = Pacts[A][B]&~Pact; }
    /** A walks out on what they swore. Everyone takes note. */
    void Break(int A, int B)
    {
        const int Sworn = Pacts[A][B]&(Trade|Passage|Peace|Alliance|Truce);
        if (!Sworn) return;
        Drop(A,B,Trade|Passage|Peace|Alliance|Truce);
        Remember(B,A,BrokeWord,Sworn&(Peace|Alliance|Truce) ? -26 : -10);
        if (Sworn&(Peace|Alliance|Truce))
            for (int F = 0; F < Kingdoms; ++F)
                if (F != A && F != B) Remember(F,A,BrokeWord,TemperOf(F) == Honourable || TemperOf(F) == Pious ? -10 : -5);
        Tell(PactBroken,A,B);
        if (B == You) Write(WordBroken,A);
    }
    void Begin(int A, int B, bool Called = false)
    {
        if (A == B || AtWar(A,B) || !Power[A].Alive || !Power[B].Alive) return;
        if (!Called) Break(A,B);
        Drop(A,B,~0);
        Pacts[A][B] = Pacts[B][A] = War;
        if (Power[A].Lord == B) { Power[A].Lord = Nobody; Tell(BrokeFree,A,B); }
        else if (Power[B].Lord == A) Power[B].Lord = Nobody;
        Tell(Called ? int(Joined) : int(WarBegan),A,B);
        if (B == You) Write(WarOnYou,A);
        if (Called) return;
        Remember(B,A,Fought,-20);
        for (int F = 0; F < Kingdoms; ++F)
        {
            if (F == A || F == B || !Power[F].Alive) continue;
            if (AtWar(F,B)) Remember(F,A,SharedFoe,12);
            else if (Has(F,B,Alliance|Trade)) Remember(F,A,FoesFriend,-10);
            const bool Duty = Power[F].Lord == B || Power[B].Lord == F;
            if ((!Duty && !Has(F,B,Alliance)) || Has(F,A,Alliance|Peace|Truce|War) || Bound(F,A)) continue;
            const int Temper = TemperOf(F), Will = Temper == Honourable ? 90 : Temper == Cautious ? 40 : Temper == Scheming ? 45 : 65;
            if (Duty || Percent(Will-Power[F].Weary))
            {
                Begin(F,A,true);
                Remember(B,F,Helped,16);
            }
            else Remember(B,F,Refused,-12);
        }
        if (Has(You,B,Alliance) && B != You && !AtWar(You,A)) Write(WarCall,B,-1,0,2,A);
    }
    void MakePeace(int A, int B, int Days = 25)
    {
        if (!AtWar(A,B)) return;
        Drop(A,B,War);
        Sign(A,B,Truce);
        Until[A][B] = Until[B][A] = Today()+Days;
        std::erase_if(Marches,[&](const FMarch& M) {
            const bool Off = (M.Realm == A && OwnerOf(M.Place) == B) || (M.Realm == B && OwnerOf(M.Place) == A);
            if (Off) Power[M.Realm].Army += M.Troops;
            return Off;
        });
        if (A == You || B == You) CallOff(A == You ? B : A);
        Tell(WarEnded,A,B);
    }
    void CallOff(int Realm)
    {
        std::erase_if(Raids,[&](const FRaid& R) {
            if (R.Realm != Realm || R.Here) return false;
            Power[Realm].Army += R.Troops;
            Close(R.Id);
            return true;
        });
    }
    /** Nobody expects an answer to a warning once the raid is over. */
    void Close(int Raid)
    {
        for (auto& L : Letters) if (L.Kind == RaidWarning && L.Other == Raid) L.Due = 0;
    }
    void Kneel(int Vassal, int Lord)
    {
        if (Vassal == Lord || Power[Lord].Lord == Vassal) return;
        if (AtWar(Vassal,Lord)) MakePeace(Vassal,Lord);
        Drop(Vassal,Lord,Truce|Embargo|War);
        Power[Vassal].Lord = Lord;
        for (auto& P : Power) if (P.Lord == Vassal) P.Lord = Lord;
        Power[Vassal].Weary = 0;
        for (int F = 0; F < Factions; ++F) if (F != Lord && AtWar(F,Vassal)) MakePeace(F,Vassal);
        Tell(Swore,Vassal,Lord);
    }

    // Land -----------------------------------------------------------------------------------------------------------
    int Yield(int Place) const
    {
        const auto& L = Land[Place];
        if (L.Owner < 0) return 0;
        int V = Worth(Place)*(100-L.Unrest)/10;
        if (L.Owner == You) V = V*(L.Tax == 0 ? 12 : L.Tax == 1 ? 20 : 30)/10+(L.Governor >= 0 ? V/4 : 0);
        else if (L.Owner != NativeOf(Place)) V = V*7/10;
        return (V+5)/10;
    }
    /** Where unrest settles if nothing changes. */
    int Grumbling(int Place) const
    {
        const auto& L = Land[Place];
        const int Native = NativeOf(Place);
        if (L.Owner < 0) return 0;
        int T = 40-Power[L.Owner].Stability/2;
        if (L.Owner != Native)
        {
            T = std::max(24,72-(Today()-L.Since)/4)+(60-Power[L.Owner].Stability)/4+std::max(0,Holds(L.Owner)-13)*4-L.Garrison/3;
            if (Native >= 0 && !Power[Native].Alive) T += 14;
            if (Native < 0) T -= 22;
        }
        if (L.Owner == You) T += (L.Tax == 0 ? -14 : L.Tax == 2 ? 24 : 0)-(L.Governor >= 0 ? 16 : 0);
        return std::clamp(T,0,100);
    }
    bool Seat(int Place) const
    {
        const int Owner = OwnerOf(Place);
        return Owner >= 0 && Power[Owner].Seat == Place;
    }
    /** Soldiers an attacker must be ready to meet. */
    int Defence(int Place) const
    {
        const auto& L = Land[Place];
        if (L.Owner < 0) return 14;
        const auto& P = Power[L.Owner];
        const double Share = Seat(Place) ? .5 : L.Owner == You ? .15 : .3;
        return int((L.Garrison+P.Army*Share+(L.Owner == You ? 0 : P.Fighters*.4))*(1+.2*L.Fort)*Quality(P.Level));
    }
    void Settle(int Place, int Owner, int Garrison)
    {
        auto& L = Land[Place];
        L.Owner = Owner;
        L.Garrison = Garrison;
        L.Since = Today();
        L.Fort = std::max(L.Fort-1,Throne(Place) ? 2 : 0);
        L.Tax = 1;
        L.Governor = -1;
        L.Unrest = Owner == NativeOf(Place) ? 25 : 55;
        for (auto& C : Chapters)
            if (C.Place == Place && C.Guild != Owner)
            {
                C.Guild = Owner;
                C.Master = Roll(0,5);
                C.Temper = Roll(0,TemperCount-1);
                C.Members = std::max(3,C.Members/2);
                C.Renown = C.Renown*6/10;
                C.Level = std::max(1,Rung(C.Renown));
                C.Toward = Owner == You ? 60 : 0;
            }
    }
    void WipeOut(int F)
    {
        if (F == You) return;
        auto& P = Power[F];
        P.Alive = P.Army = P.Fighters = P.Gold = P.Weary = 0;
        P.Lord = Nobody;
        P.Seat = -1;
        for (int G = 0; G < Factions; ++G)
        {
            Pacts[F][G] = Pacts[G][F] = 0;
            if (Power[G].Lord == F) Power[G].Lord = Nobody;
        }
        std::erase_if(Marches,[F](const FMarch& M) { return M.Realm == F; });
        std::erase_if(Raids,[F](const FRaid& R) { return R.Realm == F && !R.Here; });
        Tell(WipedOut,F);
    }
    void Restore(int F, int Place, int Helper = Nobody)
    {
        auto& P = Power[F];
        const int Level = P.Level;
        P = {};
        P.Level = Level;
        P.Army = 45;
        P.Gold = 120;
        P.Fighters = 8;
        P.Seat = Place;
        P.Stability = 62;
        for (int G = 0; G < Factions; ++G)
            if (G != F && Power[G].Alive)
            {
                Pacts[F][G] = Pacts[G][F] = Truce;
                Until[F][G] = Until[G][F] = Today()+20;
            }
        Settle(Place,F,24);
        Tell(Restored,F,Helper,Place);
    }
    /** A place changes hands by force. */
    void Take(int Place, int By, int Garrison)
    {
        const int Old = Land[Place].Owner;
        if (Old == By) return;
        const bool WasSeat = Seat(Place);
        Settle(Place,By,Garrison);
        Tell(WasSeat ? int(SeatFell) : int(PlaceTaken),By,Old,Place);
        const int Native = NativeOf(Place);
        for (int F = 0; F < Kingdoms; ++F)
        {
            if (F == By || F == Old || !Power[F].Alive) continue;
            if (Old >= 0 && AtWar(F,Old)) Remember(F,By,SharedFoe,4);
            else if (Old != Native || By != Native) Remember(F,By,Conquests,WasSeat ? -6 : -2);
        }
        if (Old < 0) return;
        if (Old == You) std::erase_if(Raids,[&](const FRaid& R) { return R.Target == Post && R.Place == Place && !R.Here; });
        Remember(Old,By,WasSeat ? int(TookSeat) : int(TookLand),WasSeat ? -40 : -16);
        auto& P = Power[Old];
        P.Stability = std::max(0,P.Stability-(WasSeat ? 30 : 5));
        if (!WasSeat || Old == You) { if (Old != You && !Holds(Old)) WipeOut(Old); return; }
        const int Haul = P.Gold/2;
        P.Gold -= Haul;
        Power[By].Gold += Haul;
        int Best = -1;
        for (int I = 0; I < Places; ++I)
            if (Land[I].Owner == Old && (Best < 0 || Worth(I) > Worth(Best))) Best = I;
        P.Seat = Best;
        if (Best < 0) WipeOut(Old);
        else if (Holds(Old) <= 4 && Percent(TemperOf(By) == Warlike || TemperOf(By) == Greedy ? 45 : 80)) Kneel(Old,By);
    }
    void Revolt(int Place)
    {
        const int Old = Land[Place].Owner, Native = NativeOf(Place);
        if (Old == You) Write(PlaceRevolted,Native >= 0 ? Native : 0,Place);
        Tell(Rising,Native >= 0 ? Native : Old,Old,Place);
        if (Seat(Place)) Power[Old].Seat = -1;
        if (Native < 0) Settle(Place,Nobody,10);
        else if (!Power[Native].Alive) Restore(Native,Place);
        else Settle(Place,Native,16);
        Reseat(Old);
        if (Old != You && !Holds(Old)) WipeOut(Old);
    }
    void Reseat(int F)
    {
        auto& P = Power[F];
        if (F == You || !P.Alive) return;
        const int Old = Lands[F].Capital;
        // A people always move back to the old capital when they have it.
        if (Land[Old].Owner == F) { P.Seat = Old; return; }
        if (P.Seat >= 0 && Land[P.Seat].Owner == F) return;
        P.Seat = -1;
        for (int I = 0; I < Places; ++I)
            if (Land[I].Owner == F && (P.Seat < 0 || Worth(I) > Worth(P.Seat))) P.Seat = I;
    }
    /** Hands a place back to the people it belongs to, bringing them back if they were gone. */
    bool GiveBack(int Place)
    {
        if (Place < 0 || Place >= Places || Land[Place].Owner != You) return false;
        const int Native = NativeOf(Place);
        Power[You].Army += Land[Place].Garrison;
        if (Native < 0) Settle(Place,Nobody,8);
        else if (!Power[Native].Alive) Restore(Native,Place,You);
        else Settle(Place,Native,14);
        // Half of what they held against you goes with the keys.
        if (Native >= 0)
            for (int Why : {TookLand,TookSeat,Fought}) Past[Native][You][Why] = {Recall(Native,You,Why)/2,Today()};
        if (Native >= 0) Remember(Native,You,GaveBack,Throne(Place) ? 45 : 26);
        for (int F = 0; F < Kingdoms; ++F) if (F != Native && Power[F].Alive) Remember(F,You,GaveBack,4);
        return true;
    }

    /** Whether F's soldiers can walk or sail to a place from land they hold or may cross. */
    bool Reaches(int F, int Place, bool* Sea = nullptr) const
    {
        bool Wet = false;
        for (const auto& R : Atlas().Roads[Place])
        {
            const int Owner = OwnerOf(R.To);
            if (Owner == F && !R.Sea) return true;
            if (Owner == F) { Wet = true; continue; }
            if (Owner < 0 || !(Has(F,Owner,Passage|Alliance) || Bound(F,Owner))) continue;
            for (const auto& S : Atlas().Roads[R.To])
                if (OwnerOf(S.To) == F) { Wet |= R.Sea || S.Sea; if (!Wet) return true; }
        }
        if (Wet && Sea) *Sea = true;
        return Wet;
    }
    double Distance(int F, int Place) const
    {
        double Best = 2000;
        for (int I = 0; I < Places; ++I)
            if (Land[I].Owner == F) Best = std::min(Best,Atlas().Between(I,Place));
        return Best;
    }
    bool Wants(int F, int Place) const
    {
        if (F == You) return false;
        if (NativeOf(Place) == F) return true;
        for (const auto& A : Lands[F].Aims) if (A.Place == Place) return true;
        return false;
    }
    static int Match(int A, int B)
    {
        if (A == You || B == You)
        {
            const int R = A == You ? B : A;
            return 1+bool(Lands[R].Wants&(Bit(Cider)|Bit(Grain)|Bit(Timber)|Bit(Wool)));
        }
        return std::min(4,std::popcount(Lands[A].Makes&Lands[B].Wants)+std::popcount(Lands[B].Makes&Lands[A].Wants));
    }
    int TradeGold(int A, int B) const { return Has(A,B,Trade) ? 2+2*Match(A,B) : 0; }

    // Asking ---------------------------------------------------------------------------------------------------------
    int Price(int Place) const { return Worth(Place)*(Throne(Place) ? 120 : 45)+Land[Place].Garrison*3; }
    static int GoldFor(int Act)
    {
        switch (Act)
        {
        case Envoy: return 15;
        case GiveGold: return 60;
        case Praise: return 5;
        case Insult: return 0;
        case Spy: return 40;
        case Sabotage: return 70;
        default: return 0;
        }
    }
    static int Wait(int Act)
    {
        switch (Act)
        {
        case Envoy: case GiveGold: case GiveGoods: return 1;
        case GiveItem: return 1;
        case Praise: case Insult: case Spy: return 2;
        case DemandTribute: case DemandPlace: case DemandFealty: case AskAid: case Sabotage: return 5;
        case EndPacts: case StartEmbargo: case DeclareWar: return 0;
        default: return 3;
        }
    }
    double Ratio(int A, int B) const { return double(Strength(A)+20)/(Strength(B)+20); }

    /** What To makes of a request by From. The same scales serve you and the realms among themselves. */
    FVerdict Weigh(int From, int To, int Act, int Place = -1) const
    {
        FVerdict V;
        const int S = Standing(To,From), Temper = TemperOf(To), P = Pacts[To][From];
        const double Edge = Ratio(From,To);
        const int Muscle = std::clamp(int((Edge-1)*30),-40,40);
        if (!Power[To].Alive || !Power[From].Alive) { V.Never = "There is nobody left to ask"; return V; }
        const auto Opinion = [&](double Weight) { V.Add(S >= 0 ? "They think well of you" : "They think poorly of you",int(S*Weight)); };
        const bool Pledge = Act == OfferTrade || Act == OfferPassage || Act == OfferPeace || Act == OfferAlliance;
        if (Pledge && P&War) { V.Never = "You are at war. Ask for a truce first"; return V; }
        if (Pledge && P&PactOf(Act)) { V.Never = "Already signed"; return V; }
        switch (Act)
        {
        case OfferTrade:
        {
            V.Add("Trade is trade",26);
            Opinion(.7);
            V.Add("They want what you carry",7*Match(From,To));
            if (Temper == Greedy) V.Add("They like a profit",14);
            if (P&Embargo) V.Add("Their market is closed to you",-20);
            for (int F = 0; F < Factions; ++F)
                if (AtWar(To,F) && Has(From,F,Trade)) { V.Add("You trade with their enemy",-14); break; }
            break;
        }
        case OfferPassage:
            V.Add("A road is only a road",12);
            Opinion(.8);
            if (P&Trade) V.Add("Your carts already use it",12);
            if (Temper == Cautious) V.Add("They count strangers",-12);
            if (Threat(From)) V.Add("You have grown too large",-Threat(From)/2);
            break;
        case OfferPeace:
        {
            V.Add("Peace costs little",18);
            Opinion(.8);
            V.Add(Muscle > 0 ? "They would rather not fight you" : "They don't fear you",Muscle/2);
            if (Temper == Cautious) V.Add("They are careful people",15);
            if (Temper == Warlike) V.Add("Peace bores them",-18);
            if (Temper == Honourable || Temper == Pious) V.Add("They keep their oaths",6);
            for (const auto& A : Lands[To == You ? 0 : To].Aims)
                if (To != You && A.Place >= 0 && Land[A.Place].Owner == From) { V.Add("You hold something they want",-22); break; }
            break;
        }
        case OfferAlliance:
        {
            V.Add("An alliance is other people's wars",-22);
            Opinion(.95);
            if (P&Peace) V.Add("Your peace has held",8);
            if (P&Trade) V.Add("Your trade is good",6);
            int Foes = 0, Fear = 0;
            for (int F = 0; F < Factions; ++F)
            {
                if (F == From || F == To) continue;
                Foes += AtWar(To,F) && Standing(From,F) < 0;
                Fear = std::max(Fear,Threat(F));
            }
            if (Foes) V.Add("You have an enemy in common",22);
            if (Fear > 8) V.Add("Someone is growing too large",Fear);
            if (Friends(To) >= 2) V.Add("They have friends enough",-28);
            if (Temper == Scheming) V.Add("They dislike promises",-8);
            V.Add(Edge > .6 ? "You would be some use" : "You would need carrying",Edge > .6 ? 8 : -14);
            break;
        }
        case OfferTruce:
            if (!(P&War)) { V.Never = "You are not at war"; return V; }
            V.Add("Wars end",8);
            V.Add("They are tired of it",Power[To].Weary);
            V.Add(Muscle > 0 ? "They are losing" : "They are winning",Muscle*3/4);
            if (Temper == Warlike) V.Add("They like a war",-18);
            if (Temper == Cautious || Temper == Pious) V.Add("They would rather be home",12);
            if (Power[To].Stability < 40) V.Add("Trouble at home",16);
            if (Wars(To) > 1) V.Add("They fight more than one war",14);
            break;
        case Submit:
            if (Power[From].Lord == To) { V.Never = "You have already sworn"; return V; }
            V.Add("Nobody refuses a present",70);
            Opinion(.3);
            break;
        case DemandFealty:
            if (Power[To].Lord == From) { V.Never = "Already sworn to you"; return V; }
            V.Add("Nobody kneels gladly",-62);
            V.Add(Muscle > 0 ? "They can't stop you" : "They could stop you",int(Muscle*1.5));
            Opinion(.25);
            if (To != You && Power[To].Seat != Lands[To].Capital) V.Add("Their capital is lost",28);
            V.Add("They are worn out",Power[To].Weary/2);
            break;
        case DemandTribute:
            if (P&(Alliance|Trade)) { V.Never = "Friends don't send bills like that"; return V; }
            V.Add("Who asked you?",-24);
            V.Add(Muscle > 0 ? "They fear you" : "They don't fear you",int(Muscle*1.2));
            if (Temper == Cautious) V.Add("They buy quiet when they can",16);
            if (Temper == Warlike || Temper == Honourable) V.Add("They are proud",-16);
            if (Power[To].Gold < 80) V.Add("There is nothing to take",-30);
            break;
        case DemandPlace: case BuyPlace:
            if (Place < 0 || Place >= Places || Land[Place].Owner != To) { V.Never = "It isn't theirs to give"; return V; }
            if (Seat(Place)) { V.Never = "No one sells the roof over their own head"; return V; }
            V.Add("Land is land",Act == BuyPlace ? -14 : -58);
            Opinion(Act == BuyPlace ? .8 : .45);
            if (Act == DemandPlace) V.Add(Muscle > 0 ? "They fear you" : "They don't fear you",Muscle);
            if (Act == BuyPlace && Temper == Greedy) V.Add("They like a profit",18);
            V.Add("What it earns them",-Worth(Place)*2);
            if (Sites[Place].Kind == 6) V.Add("A guild post is only a stove and a ledger",24);
            if (To != You && Wants(To,Place)) V.Add("It has always been theirs",-10);
            if (To != You && Wants(From,Place) && From != You) V.Add("You have a claim",12);
            V.Add("It has been trouble",Land[Place].Unrest/3);
            break;
        case AskAid:
            V.Add("Every fighter has a mother",-12);
            Opinion(.7);
            if (P&Alliance) V.Add("Allies",45);
            if (Bound(To,From)) V.Add("Sworn to each other",40);
            if (Temper == Honourable) V.Add("They come when called",10);
            if (Wars(To)) V.Add("They are at war themselves",-15);
            break;
        case Spy: case Sabotage:
        {
            V.Add("Someone always leaves a window open",Act == Spy ? 48 : 34);
            int Bought = 0;
            for (const auto& C : Chapters) Bought += From == You && C.Guild == To && C.BribedUntil > Today();
            V.Add("A bribed hall opens doors",std::min(30,Bought*20));
            if (To != You && Lands[To].Master.Temper == Scheming) V.Add("They keep spies themselves",-14);
            V.Add("A rabble keeps poor watch",(70-Power[To].Stability)/3);
            if (From == You) V.Add("Your guild's skill",std::min(20,Power[You].Level/3));
            break;
        }
        default: V.Sum = 100; break;
        }
        return V;
    }
    /** Carries out what was agreed. */
    void Grant(int From, int To, int Act, int Place = -1)
    {
        switch (Act)
        {
        case OfferTrade: case OfferPassage: case OfferPeace: case OfferAlliance: Sign(From,To,PactOf(Act)); break;
        case OfferTruce: MakePeace(From,To); break;
        case Submit: Kneel(From,To); break;
        case DemandFealty: Kneel(To,From); break;
        case DemandTribute:
        {
            const int Sum = std::min(Power[To].Gold,60+Power[To].Gold/5);
            Power[To].Gold -= Sum;
            Power[From].Gold += Sum;
            Remember(To,From,Pressed,-12);
            break;
        }
        case DemandPlace: case BuyPlace:
            Settle(Place,From,10);
            Land[Place].Unrest = 30;
            Tell(PlaceTaken,From,To,Place);
            if (Act == DemandPlace) Remember(To,From,Pressed,-18);
            Reseat(To);
            if (To != You && !Holds(To)) WipeOut(To);
            break;
        default: break;
        }
    }

    /** One of your own acts. Param is a place, or the worth of goods given. Costs are taken from the guild's gold. */
    FReply Act(int Id, int Realm, int Param, FGuild& G)
    {
        FReply R;
        if (Realm < 0 || Realm >= Kingdoms || !Power[Realm].Alive || Id < 0 || Id >= ActCount) return R;
        Power[You].Renown = G.Renown;
        Power[You].Level = G.Level;
        const int Cost = Id == BuyPlace && Param >= 0 && Param < Places ? Price(Param) : GoldFor(Id);
        if (G.Gold < Cost || Ready[Realm][Id] > Today() || (!Met[Realm] && Id != Envoy)) return R;
        const auto V = Weigh(You,Realm,Id,Param);
        if (V.Never) return R;
        R.Done = true;
        Ready[Realm][Id] = Today()+Wait(Id);
        const int Temper = TemperOf(Realm);
        if (Id != BuyPlace) G.Gold -= Cost;
        switch (Id)
        {
        case Envoy:
            Met[Realm] = 1;
            Remember(Realm,You,Courtesy,Temper == Pious || Temper == Honourable ? 7 : 5);
            R.Agreed = true;
            return R;
        case GiveGold:
            Power[Realm].Gold += Cost;
            Remember(Realm,You,Gifts,Temper == Greedy ? 13 : 9);
            R.Agreed = true;
            return R;
        case GiveGoods: case GiveItem:
            Power[Realm].Gold += Param;
            Remember(Realm,You,Gifts,std::clamp(3+Param/8,3,24));
            R.Agreed = true;
            return R;
        case Praise:
            // Flattery wears thin.
            R.Agreed = Recall(Realm,You,Praised) < 10;
            Remember(Realm,You,Praised,R.Agreed ? Temper == Scheming ? 2 : 5 : -2);
            return R;
        case Insult:
            Remember(Realm,You,Insulted,Temper == Warlike || Temper == Greedy ? -16 : -12);
            for (int F = 0; F < Kingdoms; ++F) if (AtWar(F,Realm)) Remember(F,You,SharedFoe,5);
            R.Agreed = true;
            return R;
        case StartEmbargo:
            Drop(You,Realm,Trade);
            Sign(You,Realm,Embargo);
            Remember(Realm,You,Refused,-10);
            Tell(Embargoed,You,Realm);
            R.Agreed = true;
            return R;
        case EndPacts:
            if (Power[You].Lord == Realm) { Begin(You,Realm); R.Agreed = true; return R; }
            Break(You,Realm);
            R.Agreed = true;
            return R;
        case DeclareWar:
            Begin(You,Realm);
            R.Agreed = true;
            return R;
        default: break;
        }
        R.Agreed = Percent(V.Percent());
        if (Id == Spy)
        {
            if (R.Agreed)
            {
                Known[Realm] = Today()+20;
                Write(SpyReport,Realm,-1,Strength(Realm));
            }
            else
            {
                Remember(Realm,You,SpyCaught,-14);
                Write(SpyLost,Realm);
            }
            return R;
        }
        if (Id == Sabotage)
        {
            Harm(You,Realm,R.Agreed);
            if (!R.Agreed) Write(SpyLost,Realm);
            return R;
        }
        if (Id == AskAid)
        {
            if (R.Agreed) Promise(Realm);
            else Remember(Realm,You,Pressed,-2);
            return R;
        }
        if (R.Agreed)
        {
            if (Id == BuyPlace)
            {
                G.Gold -= Cost;
                Power[Realm].Gold += Cost;
            }
            if (Id == DemandTribute)
            {
                const int Before = Power[You].Gold;
                Grant(You,Realm,Id,Param);
                G.Gold += Power[You].Gold-Before;
                Power[You].Gold = Before;
            }
            else Grant(You,Realm,Id,Param);
        }
        else if (Id == DemandTribute || Id == DemandPlace || Id == DemandFealty) Remember(Realm,You,Pressed,-14);
        return R;
    }
    void Harm(int By, int To, bool Worked)
    {
        auto& P = Power[To];
        if (!Worked)
        {
            Remember(To,By,Sabotaged,-22);
            return;
        }
        P.Army = P.Army*92/100;
        P.Gold = P.Gold*85/100;
        P.Stability = std::max(0,P.Stability-6);
    }

    // Raids on you ---------------------------------------------------------------------------------------------------
    FRaid* FindRaid(int Id)
    {
        for (auto& R : Raids) if (R.Id == Id) return &R;
        return nullptr;
    }
    const FRaid* NextOnHall() const
    {
        const FRaid* Best = nullptr;
        for (const auto& R : Raids) if (!Best || R.Due < Best->Due) Best = &R;
        return Best;
    }
    /** Friends promise fighters for the raid that is coming soonest. */
    int Promise(int Realm)
    {
        FRaid* R = nullptr;
        for (auto& Each : Raids) if (Each.Realm != Realm && !Each.Here && (!R || Each.Due < R->Due)) R = &Each;
        if (!R || R->Help[Realm]) return 0;
        const int N = std::clamp(2+Strength(Realm)/90-int(Distance(Realm,R->Place)/300),2,5);
        R->Help[Realm] = N;
        Remember(You,Realm,Helped,8);
        Write(HelpComing,Realm,R->Place,N);
        return N;
    }
    /** Fighters who would join you at a place, by realm. */
    std::vector<std::pair<int,int>> HelpFor(int Place) const
    {
        std::vector<std::pair<int,int>> List;
        for (int F = 0; F < Kingdoms; ++F)
        {
            if (!Power[F].Alive || OwnerOf(Place) == F || !(Has(F,You,Alliance) || Power[F].Lord == You)) continue;
            const double Far = Distance(F,Place);
            if (Far < 260) List.push_back({F,std::clamp(4-int(Far/90),2,4)});
        }
        return List;
    }
    /** Sends a warning and sets the hour. */
    int Threaten(int Realm, int Target, int Place, const FGuild& G, int Days = 0)
    {
        auto& P = Power[Realm];
        const double Far = Distance(Realm,Place);
        const int Anger = std::max(0,-Standing(Realm,You));
        // They have scouts too: enough to win by their own count, as far as their strength and the road allow.
        FRaid R;
        R.Target = Target;
        R.Place = Place;
        R.Level = std::clamp(P.Level,std::max(1,G.Hero-1),G.Hero+3);
        const int Reach = std::max(6,8+Strength(Realm)/12-int(Far/40));
        int Troops = std::clamp(int(Guard(R,G)*(70+Anger/4+Roll(0,45))/100),5,Reach);
        if (Target == Post) Troops = std::clamp(int(Defence(Place)*(.7+.1*Roll(0,7))),12,std::max(12,P.Army/2));
        if (Target == Caravan) Troops = std::max(4,Troops/2);
        for (const auto& C : Chapters) if (C.Guild == Realm && C.BribedUntil > Today()) { Troops = std::max(4,Troops*3/4); break; }
        R.Id = ++Serial;
        R.Realm = Realm;
        R.Troops = Troops;
        R.Due = Time+(Days ? Days*Day : Roll(2*Day,3*Day));
        R.Price = std::clamp(25+Troops*8+G.Gold/8,40,900);
        P.Army = std::max(0,P.Army-Troops);
        Raids.push_back(R);
        auto& L = Write(RaidWarning,Realm,Place,Troops);
        L.Due = R.Due;
        L.Other = R.Id;
        NextRaid = Today()+Roll(8,13);
        for (int F = 0; F < Kingdoms; ++F)
            if (F != Realm && Power[F].Alive && (Has(F,You,Alliance) || Power[You].Lord == F) && !Has(F,Realm,Alliance) &&
                (TemperOf(F) == Honourable || Percent(65))) Promise(F);
        return R.Id;
    }
    /** What stands ready at the target, in raiders of the raid's own level. */
    double Guard(const FRaid& R, const FGuild& G) const
    {
        const double Worth_ = 10.+R.Level;
        double D = R.Helpers()*1.1;
        if (R.Target == Hall)
        {
            D += G.Members*(10.+G.Level)/Worth_*.7+G.Rank*.35+(G.Tower ? 2.5 : 0)+Power[You].Army*.12;
            if (G.HeroHome) D += 4*(10.+G.Hero)/Worth_;
        }
        else if (R.Target == Caravan) D += 2+G.Members*.25*(10.+G.Level)/Worth_+Power[You].Army*.05;
        else if (R.Place >= 0 && R.Place < Places) D += Defence(R.Place);
        return D;
    }
    int Hope(const FRaid& R, const FGuild& G) const { return std::clamp(int(50+(Guard(R,G)/std::max(1,R.Troops)-1)*70),3,97); }
    /** Settles a raid nobody watched. */
    FRaidOutcome Resolve(int Id, const FGuild& G)
    {
        const auto* R = FindRaid(Id);
        if (!R) return {};
        const double Odds = Guard(*R,G)*(.75+.05*Roll(0,10))/std::max(1,R->Troops);
        return Finish(Id,G,std::clamp(int(Odds*62),0,100),Odds >= 1 ? 0 : 1+int((1-Odds)*3),Odds >= 1 ? 0 : 100,-1);
    }
    /**
     * Ends a raid. Felled is the percent of raiders brought down, Burned the buildings they fired, Looted the percent of their sacks they got away with.
     * Lost is how many members have already died in the open, or -1 to decide it here.
     */
    FRaidOutcome Finish(int Id, const FGuild& G, int Felled, int Burned, int Looted, int Lost)
    {
        FRaidOutcome O;
        const auto Found = std::find_if(Raids.begin(),Raids.end(),[Id](const FRaid& R) { return R.Id == Id; });
        if (Found == Raids.end()) return O;
        const FRaid R = *Found;
        Raids.erase(Found);
        Close(Id);
        auto& P = Power[R.Realm];
        O.Raid = Id;
        O.Realm = R.Realm;
        O.Target = R.Target;
        O.Place = R.Place;
        O.Slain = R.Troops*Felled/100;
        O.Won = Felled >= 60;
        if (P.Alive) P.Army += R.Troops-O.Slain;
        if (O.Won)
        {
            O.Booty = 10+R.Troops*4;
            O.Lost = Lost >= 0 ? Lost : Felled < 75 && Percent(35) ? 1 : 0;
            P.Weary = std::min(100,P.Weary+5);
            P.Stability = std::max(0,P.Stability-4);
            // A beaten realm thinks again.
            Remember(R.Realm,You,Humbled,10);
            NextRaid = std::max(NextRaid,Today()+Roll(9,15));
        }
        else
        {
            const int Harsh = std::clamp(60-Felled,10,60);
            O.GoldShare = (15+Harsh/2)*Looted/100;
            O.StockShare = (20+Harsh/2)*Looted/100;
            O.Burned = R.Target == Hall ? std::clamp(Burned,0,4) : 0;
            O.Lost = Lost >= 0 ? Lost : R.Target == Hall ? std::min(G.Members,1+Harsh/25) : 0;
            if (R.Target == Caravan) { O.GoldShare /= 2; O.StockShare /= 2; }
            if (R.Target == Post) O.GoldShare = O.StockShare = 0;
            Remember(You,R.Realm,Raided,-20);
            // Satisfied, for now.
            Remember(R.Realm,You,PaidUp,8);
        }
        if (R.Target == Post && R.Place < Places)
        {
            if (O.Won) Land[R.Place].Garrison = Land[R.Place].Garrison*3/4;
            else if (Land[R.Place].Owner == You) Take(R.Place,R.Realm,std::max(8,R.Troops/2));
        }
        const int Kind = R.Target == Hall ? O.Won ? RaidBeaten : RaidSuffered : R.Target == Post ? O.Won ? PostHeld : PostLost :
            O.Won ? CaravanSafe : CaravanLost;
        Write(Kind,R.Realm,R.Place,O.Won ? O.Slain : O.Lost);
        for (int F = 0; F < Kingdoms; ++F)
            if (!O.Won && F != R.Realm && Power[F].Alive && (Has(F,You,Alliance) || Standing(F,You) > 40)) Write(Condolence,F,-1,40+Roll(0,6)*10);
        return O;
    }
    /** How a raid comes on when the hero is there to meet it. */
    static constexpr int MostInField = 24;
    static std::vector<FWave> Waves(const FRaid& R)
    {
        std::vector<FWave> List;
        const int N = R.Troops > 13 ? 3 : R.Troops > 7 ? 2 : 1;
        // More than a village can hold on its feet at once come as better soldiers instead.
        int Left = std::min(R.Troops,MostInField);
        const int Extra = std::min(6,(R.Troops-Left)/5);
        for (int I = 0; I < N; ++I)
        {
            FWave W;
            W.At = I*24.f;
            W.Side = (R.Id*7+I*(R.Realm%2 ? 1 : 3))%SideCount;
            W.Level = R.Level;
            const int Size = Left/(N-I);
            Left -= Size;
            W.Count[2] = std::min(Size,(I == N-1)+Extra/N);
            W.Count[1] = (Size-W.Count[2])/3;
            W.Count[0] = Size-W.Count[1]-W.Count[2];
            List.push_back(W);
        }
        return List;
    }

    // Your own wars --------------------------------------------------------------------------------------------------
    static constexpr int HirePrice = 6;
    bool Hire(int N, FGuild& G)
    {
        if (N <= 0 || G.Gold < N*HirePrice) return false;
        G.Gold -= N*HirePrice;
        Power[You].Army += N;
        return true;
    }
    bool Station(int Place, int N)
    {
        if (Place < 0 || Place >= Places || Land[Place].Owner != You || N > Power[You].Army || -N > Land[Place].Garrison) return false;
        Land[Place].Garrison += N;
        Power[You].Army -= N;
        return true;
    }
    bool Marching(int F) const
    {
        for (const auto& M : Marches) if (M.Realm == F) return true;
        return false;
    }
    int AttackPower(int F, int Troops, bool Sea) const { return int(Troops*Quality(Power[F].Level)*(Sea ? .85 : 1)); }
    int AttackOdds(int F, int Place, int Troops) const
    {
        bool Sea = false;
        Reaches(F,Place,&Sea);
        return std::clamp(int(50+(double(AttackPower(F,Troops,Sea))/std::max(1,Defence(Place))-1)*110),2,98);
    }
    bool CanMarch(int F, int Place) const
    {
        return Place >= 0 && Place < Places && Sites[Place].Held && Land[Place].Owner != F && Reaches(F,Place) &&
            (Land[Place].Owner < 0 || AtWar(F,Land[Place].Owner));
    }
    bool March(int F, int Place, int Troops)
    {
        if (!CanMarch(F,Place) || Troops <= 0 || Troops > Power[F].Army) return false;
        Power[F].Army -= Troops;
        Marches.push_back({F,Place,Troops,Time+Roll(Day,2*Day)});
        return true;
    }
    /** You took a place in person. */
    void Conquer(int Place, int Garrison = 0)
    {
        if (Place < 0 || Place >= Places || !Sites[Place].Held || Land[Place].Owner == You) return;
        const int Old = Land[Place].Owner;
        const bool WasSeat = Seat(Place);
        if (Old >= 0 && !AtWar(You,Old)) Begin(You,Old);
        Garrison = std::clamp(Garrison,0,Power[You].Army);
        Power[You].Army -= Garrison;
        if (Old >= 0) Power[Old].Army = Power[Old].Army*3/4;
        Take(Place,You,Garrison);
        Write(WasSeat ? int(SeatTaken) : int(Assault),Old >= 0 ? Old : 0,Place,Garrison);
    }

private:
    void Battle(const FMarch& M)
    {
        auto& P = Power[M.Realm];
        const int Owner = Land[M.Place].Owner;
        if (Owner == M.Realm || !Reaches(M.Realm,M.Place) || (Owner >= 0 && !AtWar(M.Realm,Owner)))
        {
            P.Army += M.Troops;
            return;
        }
        bool Sea = false;
        Reaches(M.Realm,M.Place,&Sea);
        const double A = AttackPower(M.Realm,M.Troops,Sea)*(.75+.05*Roll(0,10)), D = std::max(8.,Defence(M.Place)*(.8+.04*Roll(0,10)));
        const bool Won = A > D;
        const double Close = Won ? D/A : A/D;
        const int Left = int(M.Troops*(Won ? 1-.45*Close : .5-.2*Close));
        auto& L = Land[M.Place];
        P.Weary = std::min(100,P.Weary+(Won ? 3 : 9));
        if (Owner >= 0)
        {
            auto& Q = Power[Owner];
            Q.Weary = std::min(100,Q.Weary+(Won ? 8 : 3));
            Q.Army -= int(Q.Army*(Won ? .14 : .07)*Close);
            Remember(Owner,M.Realm,Fought,-5);
            Remember(M.Realm,Owner,Fought,-3);
        }
        if (Won)
        {
            const int Stay = std::min(Left,std::max(10,Left/3));
            P.Army += Left-Stay;
            const bool WasSeat = Seat(M.Place);
            Take(M.Place,M.Realm,Stay);
            if (M.Realm == You) Write(WasSeat ? int(SeatTaken) : int(Assault),Owner >= 0 ? Owner : 0,M.Place,Left);
        }
        else
        {
            P.Army += Left;
            L.Garrison = std::max(4,int(L.Garrison*(1-.4*Close)));
            Tell(PlaceHeld,Owner >= 0 ? Owner : M.Realm,M.Realm,M.Place);
            if (M.Realm == You) Write(AssaultFailed,Owner >= 0 ? Owner : 0,M.Place,Left);
        }
    }

    void Economy(int F, FGuild& G)
    {
        auto& P = Power[F];
        int Income = 0, Food = 0, Held = 0, Troops = P.Army;
        for (int I = 0; I < Places; ++I)
        {
            auto& L = Land[I];
            if (L.Owner != F) continue;
            ++Held;
            Income += Yield(I);
            Food += Harvest(I)*(100-L.Unrest)/100;
            Troops += L.Garrison;
            const int Goal = Grumbling(I);
            L.Unrest += std::clamp(Goal-L.Unrest,-3,3);
            if (L.Unrest >= 70 && NativeOf(I) != F && OneIn(6)) Revolt(I);
        }
        if (!P.Alive) return;
        for (int O = 0; O < Factions; ++O)
        {
            Income += TradeGold(F,O);
            if (O != You && Has(F,O,Trade) && Lands[O].Makes&Bit(Grain)) Food += 3;
            if (Has(F,O,Trade) && OneIn(4)) Remember(F,O,Traded,Recall(F,O,Traded) < 14 ? 1 : 0);
        }
        if (F == You)
        {
            for (int V = 0; V < Kingdoms; ++V) if (Power[V].Lord == You) Income += 2+Holds(V)*2;
            if (P.Lord >= 0) Income -= 5+2*G.Rank;
            Income -= P.Army/12+Garrisons(You)/12;
            P.Weary = std::max(0,P.Weary-2);
            G.Gold += Income;
            if (G.Gold < 0)
            {
                G.Gold = 0;
                P.Army = P.Army*8/10;
            }
            return;
        }
        if (P.Lord >= 0 && P.Lord != You)
        {
            const int Due = Income/5;
            Income -= Due;
            Power[P.Lord].Gold += Due;
        }
        // Clerks beget clerks: a large realm spends most of what it earns on running itself.
        P.Gold += Income-Troops/9-Held*Held/12;
        P.Food = std::clamp(P.Food+Food-Troops/16-Held/3,-20,160);
        if (P.Gold < 0)
        {
            P.Gold = 0;
            P.Army = P.Army*92/100;
            P.Stability = std::max(0,P.Stability-2);
        }
        const int Room = int(50+45*std::sqrt(double(Held)))-P.Army;
        if (Room > 0 && P.Gold > 30)
        {
            const int N = std::min({Room,2+Held/3,P.Gold/4});
            P.Army += N;
            P.Gold -= N*2;
        }
        if (P.Gold > 420)
        {
            // Money looks for walls first and feasts second.
            P.Gold -= 160;
            int Weak = -1;
            for (int I = 0; I < Places; ++I)
                if (Land[I].Owner == F && (Weak < 0 || Land[I].Garrison*8+Land[I].Fort*40-Worth(I)*20 < Land[Weak].Garrison*8+Land[Weak].Fort*40-Worth(Weak)*20)) Weak = I;
            if (Weak >= 0 && OneIn(2))
            {
                Land[Weak].Garrison = std::min(Land[Weak].Garrison+10,70);
                Land[Weak].Fort = std::min(Land[Weak].Fort+1,5);
            }
            else P.Stability = std::min(100,P.Stability+8);
        }
        const int Goal = std::clamp(76-P.Weary/2-(P.Food < 0 ? 22 : 0)-std::max(0,Held-14)*2-(P.Seat != Lands[F].Capital ? 18 : 0)-(P.Lord >= 0 ? 6 : 0),0,100);
        P.Stability += std::clamp(Goal-P.Stability,-2,2);
        P.Weary = std::clamp(P.Weary+(Wars(F) ? 1 : -2),0,100);
        if (P.Fighters < 14+Held && OneIn(3)) ++P.Fighters;
        if (P.Level < std::min(98,Lands[F].Level+30) && OneIn(16)) ++P.Level;
        if (OneIn(120) && P.Food > 20)
        {
            P.Food -= 60;
            Tell(BadHarvest,F);
        }
    }

    void Fight(int F)
    {
        auto& P = Power[F];
        if (!Wars(F))
        {
            // Islands nobody has claimed yet, and lost homes that broke away.
            if (P.Army > 90 && !Marching(F) && OneIn(30))
                for (const auto& A : Lands[F].Aims)
                    if (A.Place >= 0 && Land[A.Place].Owner < 0 && Reaches(F,A.Place)) { March(F,A.Place,40); break; }
            return;
        }
        for (int E = 0; E < Factions; ++E)
        {
            if (!AtWar(F,E)) continue;
            const bool Tired = P.Weary > Wary(TemperOf(F)) || P.Stability < 30 || P.Army < 25;
            if (!Tired || !OneIn(3)) continue;
            if (E == You)
            {
                bool Asked = false;
                for (const auto& L : Letters) Asked |= L.Kind == TruceOffered && L.Realm == F && L.Waiting();
                if (!Asked) Write(TruceOffered,F,-1,0,3);
            }
            else if (Percent(Weigh(F,E,OfferTruce).Percent())) MakePeace(F,E);
        }
        if (Marching(F) || P.Army < 40 || !OneIn(2)) return;
        const int Temper = TemperOf(F);
        const double Margin = Temper == Warlike ? .95 : Temper == Cautious ? 1.35 : 1.12;
        int Best = -1, Score = 0, Send = 0;
        for (int I = 0; I < Places; ++I)
        {
            const int Owner = Land[I].Owner;
            bool Sea = false;
            // Your own land gets a warning letter first; see Regard.
            if (Owner < 0 || Owner == You || !AtWar(F,Owner) || !Reaches(F,I,&Sea)) continue;
            const int Need = int(Defence(I)*Margin/Quality(P.Level)/(Sea ? .85 : 1));
            if (Need > P.Army*3/4) continue;
            if (Seat(I) && Holds(Owner) > 5 && Ratio(F,Owner) < 1.3) continue;
            const int S = 20+Worth(I)*3+Wants(F,I)*30-Need/5+Roll(0,15);
            if (S > Score) { Score = S; Best = I; Send = Need; }
        }
        if (Best >= 0) March(F,Best,std::clamp(Send*13/10,20,P.Army*3/4));
    }

    void Consider(int F)
    {
        auto& P = Power[F];
        const int Temper = TemperOf(F);
        // To arms?
        if (P.Weary < 12 && P.Stability > 42 && P.Army > 80 && P.Lord < 0 && Wars(F) < (Temper == Warlike ? 2 : 1))
        {
            int Best = -1, Most = 32;
            for (int E = 0; E < Kingdoms; ++E)
            {
                if (E == F || !Power[E].Alive || Pacts[F][E]&(War|Truce|Alliance) || Bound(F,E)) continue;
                const int Lord = Power[E].Lord;
                if (Lord >= 0 && (Lord == F || Pacts[F][Lord]&(Truce|Alliance))) continue;
                bool Border = false, Claim = false;
                for (int I = 0; I < Places && !(Border && Claim); ++I)
                    if (Land[I].Owner == E && Reaches(F,I))
                    {
                        Border = true;
                        Claim |= Wants(F,I);
                    }
                if (!Border) continue;
                int Motive = -Standing(F,E)*6/10+Claim*22+std::clamp(int((Ratio(F,E)-1)*35),-35,30)+Threat(E)/2;
                Motive += Temper == Warlike ? 16 : Temper == Greedy ? 5 : Temper == Cautious ? -14 : Temper == Scheming ? 2 : -6;
                if (Has(F,E,Peace)) Motive -= Temper == Scheming || Temper == Warlike ? 24 : 60;
                if (Has(F,E,Trade)) Motive -= 12;
                for (int A = 0; A < Kingdoms; ++A) if (Has(E,A,Alliance)) Motive -= 9;
                if (Motive > Most) { Most = Motive; Best = E; }
            }
            if (Best >= 0 && OneIn(std::max(4,22-(Most-32)/2)))
            {
                Begin(F,Best);
                return;
            }
        }
        // A vassal with a weak lord.
        if (P.Lord >= 0 && P.Lord != You && P.Stability > 45 && OneIn(12) && (Ratio(F,P.Lord) > .8 || Wars(P.Lord) > 1))
        {
            const int Lord = P.Lord;
            P.Lord = Nobody;
            Tell(BrokeFree,F,Lord);
            Remember(Lord,F,BrokeWord,-14);
            return;
        }
        // Letters among themselves.
        if (!OneIn(2)) return;
        for (const auto& A : Lands[F].Aims)
            if (A.Pact && Power[A.Realm].Alive && !Has(F,A.Realm,A.Pact|War|Truce) && OneIn(6)) return Ask(F,A.Realm,A.Pact == Trade ? OfferTrade :
                A.Pact == Passage ? OfferPassage : A.Pact == Peace ? OfferPeace : OfferAlliance);
        const int O = Roll(0,Kingdoms-1);
        if (O == F || !Power[O].Alive || AtWar(F,O)) return;
        const int S = Standing(F,O);
        if (S < -28)
        {
            if (Temper == Scheming && OneIn(3))
            {
                const bool Worked = Percent(Weigh(F,O,Sabotage).Percent());
                Harm(F,O,Worked);
            }
            else if (Temper == Honourable || Temper == Pious || Temper == Cautious)
            {
                // Someone has to write first.
                Remember(O,F,Courtesy,5);
                Remember(F,O,Courtesy,3);
            }
            else if (OneIn(3) && !Has(F,O,Embargo))
            {
                Drop(F,O,Trade);
                Sign(F,O,Embargo);
                Remember(O,F,Refused,-8);
                Tell(Embargoed,F,O);
            }
            else Remember(O,F,Insulted,-7);
            return;
        }
        if (Has(F,O,Embargo) && S > -18) Drop(F,O,Embargo);
        if (Has(F,O,Alliance) && (S < 12 ? OneIn(2) : OneIn(9))) { Drop(F,O,Alliance); return; }
        if (S > 28 && P.Gold > 260 && OneIn(3))
        {
            P.Gold -= 50;
            Power[O].Gold += 50;
            Remember(O,F,Gifts,8);
        }
        else if (!Has(F,O,Trade) && S > -10 && Match(F,O)) Ask(F,O,OfferTrade);
        else if (!Has(F,O,Alliance) && S > 22 && Friends(F) < 2 && OneIn(2)) Ask(F,O,OfferAlliance);
        else if (!Has(F,O,Peace) && S > 0) Ask(F,O,OfferPeace);
        else if (!Has(F,O,Passage) && S > 14) Ask(F,O,OfferPassage);
        else if ((Temper == Greedy || Temper == Warlike) && Ratio(F,O) > 1.8 && !Bound(F,O)) Ask(F,O,DemandTribute);
        else Remember(O,F,Courtesy,3);
    }
    void Ask(int F, int O, int Act)
    {
        const auto V = Weigh(F,O,Act);
        if (V.Never) return;
        if (Percent(V.Percent())) Grant(F,O,Act);
        else Remember(F,O,Refused,-3);
    }

    bool Pending(int Realm, int Kind) const
    {
        for (const auto& L : Letters) if (L.Realm == Realm && L.Kind == Kind && L.Waiting()) return true;
        return false;
    }
    /** How a realm deals with you today. */
    void Regard(int F, const FGuild& G)
    {
        if (!Met[F])
        {
            // Word of you travels with your name.
            const int Near = int(Atlas().Between(Lands[F].Capital,Home));
            if (G.Rank && G.Renown*8 > Near && OneIn(20)) Write(Greeting,F);
            return;
        }
        const int S = Standing(F,You), Temper = Lands[F].Ruler.Temper;
        const bool Safe = Pacts[F][You]&(Peace|Alliance|Truce) || Bound(F,You);
        const bool Worthwhile = G.Rank >= 1 && G.Members >= 2;
        if (!Safe && Worthwhile && Raids.size() < 2 && Today() >= NextRaid && (S <= -30 || AtWar(F,You)) && Power[F].Army > 30 && OneIn(4))
        {
            int Lost = -1, N = 0;
            for (int I = 0; I < Places; ++I)
                if (Land[I].Owner == You && (Reaches(F,I) || Distance(F,I) < 120) && OneIn(++N)) Lost = I;
            int Carts = 0;
            for (int O = 0; O < Kingdoms; ++O) Carts += Has(O,You,Trade);
            if (Lost >= 0 && Percent(AtWar(F,You) ? 65 : 45)) Threaten(F,Post,Lost,G);
            else if (Carts && Percent(30)) Threaten(F,Caravan,Home,G);
            else Threaten(F,Hall,Home,G);
            return;
        }
        // A guild that takes work without so much as a treaty makes no friends among the ambitious.
        const bool Jealous = Temper == Greedy || Temper == Warlike || Temper == Scheming;
        if (Jealous && !Safe && Worthwhile && !Has(F,You,Trade) && OneIn(5)) Remember(F,You,Rivalry,-3);
        // Rulers don't declare war on a village, only on whoever holds land beside theirs.
        if (!Safe && S <= -60 && Holds(You) && Wars(F) < 2 && Power[F].Weary < 12 && OneIn(14))
        {
            Begin(F,You);
            return;
        }
        if (AtWar(F,You) || !OneIn(4)) return;
        if (S < 6 && !Safe && Worthwhile && Jealous && G.Gold > 180 && OneIn(9))
        {
            if (!Pending(F,TributeAsked)) Write(TributeAsked,F,-1,std::clamp(G.Gold/6,30,600),2);
        }
        else if (S > 8 && !Has(F,You,Trade) && OneIn(5) && !Pending(F,TradeOffered)) Write(TradeOffered,F,-1,2+2*Match(F,You),3);
        else if (S > 20 && !Has(F,You,Peace) && OneIn(6) && !Pending(F,PeaceOffered)) Write(PeaceOffered,F,-1,0,3);
        else if (S > 45 && !Has(F,You,Alliance) && Friends(F) < 2 && Worthwhile && OneIn(7) && !Pending(F,AllianceOffered)) Write(AllianceOffered,F,-1,0,3);
        else if (S > 18 && Wars(F) && OneIn(9) && !Pending(F,AidAsked))
        {
            int Foe = 0;
            while (!AtWar(F,Foe)) ++Foe;
            Write(AidAsked,F,-1,40+Roll(0,4)*10,2,Foe);
        }
        else if (S > 40 && Power[F].Gold > 220 && OneIn(14)) Write(GiftSent,F,-1,30+Roll(0,5)*10);
        else if (S < -20 && OneIn(12)) Write(Insulting,F);
    }

    static int Bar(int Level) { return 28*Level*Level; }
    static int Rung(int Renown)
    {
        int L = 1;
        while (L < 10 && Renown >= Bar(L+1)) ++L;
        return L;
    }
    void Contest(FChapter& C)
    {
        const int Owner = Land[C.Place].Owner;
        const int Before = C.Level, Ahead = C.Renown-C.Fame;
        C.Renown += Roll(0,3+C.Level)+(Owner >= 0 && Power[Owner].Stability > 60)-C.Renown/110;
        if (OneIn(90)) C.Renown = C.Renown*3/4;
        C.Renown = std::max(0,C.Renown);
        const int L = Rung(C.Renown);
        // A rank is only lost once they are well below its bar.
        if (L > C.Level || (L < C.Level && C.Renown < Bar(C.Level)*85/100)) C.Level = L;
        C.Members += C.Members < 5+4*C.Level && OneIn(3);
        if (C.Fame && OneIn(5)) --C.Fame;
        if (C.Toward && OneIn(4)) C.Toward -= C.Toward > 0 ? 1 : -1;
        if (C.Level != Before && C.Guild >= 0) Tell(C.Level > Before ? int(HallRose) : int(HallFell),C.Guild,C.Level,C.Place);
        if (Ahead <= 0 && C.Renown > C.Fame && C.Guild != You && C.Guild >= 0 && C.Fame > 20) Write(Boast,C.Guild,C.Place);
    }

public:
    /** One second. Strategy turns four times a day, three realms at a time. */
    FPulse Tick(FGuild& G)
    {
        FPulse Pulse;
        ++Time;
        Power[You].Renown = G.Renown;
        Power[You].Level = std::max(1,G.Level);
        Power[You].Fighters = G.Members+1;
        const int Before = Serial;
        for (std::size_t I = 0; I < Marches.size();)
        {
            if (Marches[I].Due > Time) { ++I; continue; }
            const FMarch M = Marches[I];
            Marches.erase(Marches.begin()+I);
            Battle(M);
            Pulse.Changed = true;
            // A battle can end a war and clear other marches with it.
            I = 0;
        }
        for (std::size_t I = 0; I < Raids.size(); ++I)
        {
            auto& R = Raids[I];
            if (R.Due > Time || R.Here) continue;
            if (R.Target == Hall)
            {
                R.Here = 1;
                Pulse.Arrived = R.Id;
            }
            else
            {
                Pulse.Outcomes.push_back(Resolve(R.Id,G));
                I = std::size_t(-1);
            }
            Pulse.Changed = true;
        }
        for (std::size_t I = 0; I < Letters.size(); ++I)
            if (Letters[I].Waiting() && Letters[I].Due <= Time)
            {
                const int Id = Letters[I].Id, Kind = Letters[I].Kind, From = Letters[I].Realm;
                Reply(Id,Choices(Kind)-1,G);
                if (Kind != RaidWarning) Remember(From,You,Ignored,-3);
                Pulse.Changed = true;
            }
        if (Time%Step == 0)
        {
            const int Q = Time/Step%Quarters;
            for (int F = Q; F < Factions; F += Quarters)
            {
                if (!Power[F].Alive) continue;
                Economy(F,G);
                Reseat(F);
                for (int O = 0; O < Factions; ++O)
                    if (Has(F,O,Truce) && Until[F][O] <= Today())
                    {
                        Drop(F,O,Truce);
                        if ((F == You || O == You) && Met[F == You ? O : F] && Standing(F == You ? O : F,You) < -20) Write(TruceEnds,F == You ? O : F);
                    }
                if (F == You || !Power[F].Alive) continue;
                Fight(F);
                Consider(F);
                Regard(F,G);
            }
            for (std::size_t I = Q; I < Chapters.size(); I += Quarters) Contest(Chapters[I]);
            Pulse.Changed = true;
        }
        for (const auto& L : Letters) Pulse.NewLetters += L.Id > Before;
        // Gifts and plunder wait here until the hour is over.
        G.Gold += Power[You].Gold;
        Power[You].Gold = 0;
        return Pulse;
    }

    // Letters that want an answer ------------------------------------------------------------------------------------
    /** How many answers a letter offers. The last one is always the refusal, and what silence means. */
    static int Choices(int Kind)
    {
        switch (Kind)
        {
        case RaidWarning: case AidAsked: return 3;
        case TributeAsked: case TradeOffered: case PassageOffered: case PeaceOffered: case AllianceOffered: case TruceOffered: case WarCall: return 2;
        default: return 0;
        }
    }
    bool CanAnswer(const FLetter& L, int Choice, const FGuild& G) const
    {
        if (!L.Waiting() || Choice < 0 || Choice >= Choices(L.Kind)) return false;
        if (L.Kind == TributeAsked && !Choice) return G.Gold >= L.Value;
        if (L.Kind == AidAsked) return Choice == 0 ? G.Gold >= L.Value : Choice == 1 ? Power[You].Army >= 10 : true;
        if (L.Kind == RaidWarning)
        {
            for (const auto& R : Raids)
                if (R.Id == L.Other) return R.Here ? Choice == 2 : Choice == 0 ? G.Gold >= R.Price : Choice == 1 ? !R.Called : true;
            return Choice == 2;
        }
        return true;
    }
    bool Reply(int Id, int Choice, FGuild& G)
    {
        auto* L = FindLetter(Id);
        if (!L || !CanAnswer(*L,Choice,G)) return false;
        const FLetter Copy = *L;
        const int F = Copy.Realm;
        // Calling for help leaves the warning open.
        if (Copy.Kind != RaidWarning || Choice != 1) L->Answer = Choice;
        L->Read = 1;
        switch (Copy.Kind)
        {
        case TributeAsked:
            if (Choice) Remember(F,You,Refused,-14);
            else
            {
                G.Gold -= Copy.Value;
                Power[F].Gold += Copy.Value;
                Remember(F,You,PaidUp,12);
            }
            break;
        case TradeOffered: Choice ? Remember(F,You,Refused,-3) : Agree(F,Trade); break;
        case PassageOffered: Choice ? Remember(F,You,Refused,-3) : Agree(F,Passage); break;
        case PeaceOffered: Choice ? Remember(F,You,Refused,-5) : Agree(F,Peace); break;
        case AllianceOffered: Choice ? Remember(F,You,Refused,-6) : Agree(F,Alliance); break;
        case TruceOffered: if (!Choice) MakePeace(F,You); break;
        case AidAsked:
            if (Choice == 0)
            {
                G.Gold -= Copy.Value;
                Power[F].Gold += Copy.Value;
                Remember(F,You,Helped,12);
                Remember(Copy.Other,You,FoesFriend,-6);
            }
            else if (Choice == 1)
            {
                Power[You].Army -= 10;
                Power[F].Army += 10;
                Remember(F,You,Helped,18);
                Remember(Copy.Other,You,FoesFriend,-12);
            }
            else Remember(F,You,Refused,-6);
            break;
        case WarCall:
            if (Choice)
            {
                Drop(F,You,Alliance);
                Remember(F,You,Refused,-24);
            }
            else
            {
                Begin(You,Copy.Other,true);
                Remember(F,You,Helped,24);
                Remember(Copy.Other,You,Fought,-16);
            }
            break;
        case RaidWarning:
        {
            auto* R = FindRaid(Copy.Other);
            if (!R) break;
            if (Choice == 0)
            {
                G.Gold -= R->Price;
                Power[F].Gold += R->Price;
                Power[F].Army += R->Troops;
                std::erase_if(Raids,[&](const FRaid& X) { return X.Id == Copy.Other; });
                Remember(F,You,PaidUp,20);
            }
            else if (Choice == 1)
            {
                R->Called = 1;
                const int Raid = R->Id;
                for (int O = 0; O < Kingdoms; ++O)
                {
                    const auto* Now = FindRaid(Raid);
                    if (O == F || !Power[O].Alive || !Met[O] || !Now || Now->Help[O] || Standing(O,You) < 5) continue;
                    if (Percent(Weigh(You,O,AskAid).Percent())) Promise(O);
                }
            }
            break;
        }
        default: break;
        }
        return true;
    }
    void Agree(int F, int Pact)
    {
        if (!Power[F].Alive || AtWar(F,You)) return;
        Sign(F,You,Pact);
        Remember(F,You,Courtesy,5);
    }

    // City halls -----------------------------------------------------------------------------------------------------
    FChapter* Chapter(int Place)
    {
        for (auto& C : Chapters) if (C.Place == Place) return &C;
        return nullptr;
    }
    const FChapter* Chapter(int Place) const { return const_cast<FState*>(this)->Chapter(Place); }
    struct FRow { int Guild, Score; };
    /** The city's own hall, the two strongest visitors and you, best first. */
    std::vector<FRow> League(int Place) const
    {
        std::vector<FRow> Rows;
        const auto* C = Chapter(Place);
        if (!C) return Rows;
        if (C->Guild >= 0 && C->Guild != You) Rows.push_back({C->Guild,C->Renown});
        std::vector<FRow> Others;
        for (int F = 0; F < Kingdoms; ++F)
        {
            if (F == C->Guild || !Power[F].Alive) continue;
            int Best = 0;
            for (const auto& O : Chapters)
                if (O.Guild == F) Best = std::max(Best,int(O.Renown*60/(100+Atlas().Between(O.Place,Place))));
            if (Best) Others.push_back({F,Best});
        }
        std::sort(Others.begin(),Others.end(),[](const FRow& A, const FRow& B) { return A.Score > B.Score; });
        for (std::size_t I = 0; I < Others.size() && I < 3; ++I) Rows.push_back(Others[I]);
        Rows.push_back({You,C->Fame+(C->Guild == You ? C->Renown : 0)});
        std::stable_sort(Rows.begin(),Rows.end(),[](const FRow& A, const FRow& B) { return A.Score > B.Score; });
        return Rows;
    }
    /** Every guild in the world by the renown of its halls. */
    std::vector<FRow> WorldLeague() const
    {
        std::vector<FRow> Rows;
        for (int F = 0; F < Factions; ++F)
        {
            int Sum = F == You ? Power[You].Renown : 0;
            for (const auto& C : Chapters) Sum += C.Guild == F ? C.Renown : F == You ? C.Fame : 0;
            if (Power[F].Alive) Rows.push_back({F,Sum});
        }
        std::stable_sort(Rows.begin(),Rows.end(),[](const FRow& A, const FRow& B) { return A.Score > B.Score; });
        return Rows;
    }
    /** Your guild finished work for a city. */
    void Credit(int Place, int Fame)
    {
        auto* C = Chapter(Place);
        if (!C) return;
        const bool Behind = C->Fame <= C->Renown;
        C->Fame += Fame;
        if (Behind && C->Fame > C->Renown && C->Guild >= 0 && C->Guild != You) Write(Overtaken,C->Guild,Place);
    }
    enum EFavour { Supper, Share, Poach, Bribe, FavourCount };
    static int FavourGold(int Favour) { return Favour == Supper ? 20 : Favour == Share ? 0 : Favour == Poach ? 0 : 90; }
    FVerdict WeighFavour(int Place, int Favour) const
    {
        FVerdict V;
        const auto* C = Chapter(Place);
        if (!C || C->Guild < 0) { V.Never = "The hall is shut"; return V; }
        if (C->Guild == You) { V.Never = "This hall is yours"; return V; }
        if (AtWar(C->Guild,You) && Favour != Bribe) { V.Never = "Their realm is at war with you"; return V; }
        if (C->Next > Today()) { V.Never = "Come back tomorrow"; return V; }
        if (Favour == Supper) V.Sum = 100;
        else if (Favour == Share)
        {
            V.Add("Work is work",45);
            V.Add(C->Toward >= 0 ? "They like you" : "They don't like you",C->Toward/2);
            V.Add("Your good name",std::min(25,Power[You].Renown/25));
        }
        else if (Favour == Poach)
        {
            V.Add("The client is here first",40);
            V.Add("Your good name",std::min(35,Power[You].Renown/20));
            V.Add("A strong hall",-C->Level*6);
            V.Add("The city knows you",std::min(20,C->Fame/6));
        }
        else
        {
            V.Add("Everybody has a roof to mend",42);
            V.Add(C->Temper == Greedy ? "This one is greedy" : C->Temper == Honourable || C->Temper == Pious ? "This one has principles" : "This one is listening",
                C->Temper == Greedy ? 30 : C->Temper == Scheming ? 14 : C->Temper == Honourable || C->Temper == Pious ? -30 : 4);
            V.Add(C->Toward >= 0 ? "They like you" : "They don't like you",C->Toward/3);
        }
        return V;
    }
    FReply Favour(int Place, int Id, FGuild& G)
    {
        FReply R;
        auto* C = Chapter(Place);
        const auto V = WeighFavour(Place,Id);
        if (!C || V.Never || G.Gold < FavourGold(Id)) return R;
        G.Gold -= FavourGold(Id);
        const int Realm = C->Guild;
        Met[Realm] = 1;
        C->Next = Today()+1;
        R.Done = true;
        R.Agreed = Percent(V.Percent());
        switch (Id)
        {
        case Supper:
            C->Toward = std::min(100,C->Toward+9);
            Remember(Realm,You,Courtesy,2);
            break;
        case Share:
            if (!R.Agreed) break;
            C->Toward = std::min(100,C->Toward+7);
            C->Renown += 6;
            Credit(Place,10+Roll(0,5));
            G.Gold += 18+4*C->Level;
            Remember(Realm,You,Courtesy,3);
            break;
        case Poach:
            C->Toward = std::max(-100,C->Toward-10);
            Remember(Realm,You,Rivalry,-4);
            if (!R.Agreed) break;
            C->Renown = std::max(0,C->Renown-10);
            Credit(Place,16+Roll(0,8));
            G.Gold += 35+7*C->Level;
            break;
        case Bribe:
            if (R.Agreed) C->BribedUntil = Today()+15;
            else
            {
                C->Toward = std::max(-100,C->Toward-15);
                Remember(Realm,You,Bribery,-9);
            }
            break;
        }
        return R;
    }

    /** Reads or writes everything, for any archive with << on int. */
    template<class T> void Pack(T& Ar)
    {
        const auto Each = [&](auto&... V) { (void(Ar << V),...); };
        const auto Row = [&](int* V, int N) { for (int I = 0; I < N; ++I) Ar << V[I]; };
        const auto List = [&](auto& V, auto&& One) {
            int N = int(V.size());
            Ar << N;
            V.resize(std::size_t(std::clamp(N,0,4096)));
            for (auto& E : V) One(E);
        };
        int Rolled = int(Seed);
        Each(Time,NextRaid,Serial,Rolled);
        Seed = unsigned(Rolled) ? unsigned(Rolled) : 1u;
        for (auto& L : Land) Each(L.Owner,L.Garrison,L.Fort,L.Unrest,L.Since,L.Tax,L.Governor);
        for (auto& P : Power) Each(P.Alive,P.Gold,P.Food,P.Army,P.Fighters,P.Level,P.Renown,P.Stability,P.Weary,P.Lord,P.Seat);
        List(Chapters,[&](FChapter& C) { Each(C.Place,C.Guild,C.Master,C.Temper,C.Level,C.Members,C.Renown,C.Toward,C.Fame,C.BribedUntil,C.Next); });
        Row(&Pacts[0][0],Factions*Factions);
        Row(&Until[0][0],Factions*Factions);
        Row(Met,Kingdoms);
        Row(Known,Kingdoms);
        Row(&Ready[0][0],Kingdoms*ActCount);
        List(Marches,[&](FMarch& M) { Each(M.Realm,M.Place,M.Troops,M.Due); });
        List(Raids,[&](FRaid& R) { Each(R.Id,R.Realm,R.Target,R.Place,R.Troops,R.Level,R.Due,R.Price,R.Called,R.Here); Row(R.Help,Factions); });
        List(Letters,[&](FLetter& L) { Each(L.Id,L.Kind,L.Realm,L.Other,L.Place,L.Value,L.Time,L.Due,L.Read,L.Answer,L.Roll); });
        List(News,[&](FNews& N) { Each(N.Kind,N.A,N.B,N.Place,N.Time); });
        // Most pairs remember nothing in particular, so only the rest are written.
        struct FNote { int Key, Value, Day; };
        std::vector<FNote> Notes;
        auto* First = &Past[0][0][0];
        constexpr int All = Factions*Factions*ReasonCount;
        for (int I = 0; I < All; ++I) if (First[I].Value || First[I].Day) Notes.push_back({I,First[I].Value,First[I].Day});
        List(Notes,[&](FNote& N) { Each(N.Key,N.Value,N.Day); });
        for (int I = 0; I < All; ++I) First[I] = {};
        for (const auto& N : Notes) if (N.Key >= 0 && N.Key < All) First[N.Key] = {N.Value,N.Day};
    }
};

/** What a raid took from the village, in its own terms. */
struct FDamage
{
    int Gold = 0, Stock = 0;
    std::vector<int> Sites;
};
/**
 * Carries a raid's outcome out on the village. Burned lists the buildings that already caught fire; the rest are picked.
 * The hall, the old landmarks and the family cottages are never touched, and nobody loses the bed they sleep in.
 */
inline FDamage Apply(const FRaidOutcome& O, Briar::FState& V, int& Gold, unsigned Seed, std::vector<int> Burned = {})
{
    FDamage D;
    if (O.Won)
    {
        Gold += O.Booty;
        V.Reputation += 12;
        return D;
    }
    D.Gold = Gold*O.GoldShare/100;
    Gold -= D.Gold;
    for (int& S : V.Stock)
    {
        const int N = S*O.StockShare/100;
        S -= N;
        D.Stock += N;
    }
    const auto Burns = [&](int I) {
        const auto& S = V.Site[I];
        return I < Briar::Parcels && S.Level > 0 && !S.Work && (S.Kind != Briar::House || V.Occupants(I) <= (S.Level-1)*2);
    };
    std::vector<int> Left;
    for (int I = 0; I < Briar::Parcels; ++I) if (Burns(I) && std::find(Burned.begin(),Burned.end(),I) == Burned.end()) Left.push_back(I);
    std::erase_if(Burned,[&](int I) { return !Burns(I); });
    while (int(Burned.size()) < O.Burned && !Left.empty())
    {
        Seed = Seed*1664525u+1013904223u;
        const auto At = Left.begin()+std::size_t((Seed>>8)%Left.size());
        Burned.push_back(*At);
        Left.erase(At);
    }
    if (int(Burned.size()) > O.Burned) Burned.resize(std::size_t(O.Burned));
    for (int I : Burned) --V.Site[I].Level;
    D.Sites = Burned;
    V.Reputation = std::max(0,V.Reputation-8);
    return D;
}
}
