#pragma once

#include "Loot.h"
#include <algorithm>

/** Who lives in the wild country, how strong they are and how they trade blows. */
namespace Beast
{
enum ESpecies {
    Wolf, AlphaWolf, WhiteMuzzle, Thornboar, Briarling, KilnCrab, Glazeback, Claykin, PitGolem, Wick, Cinderling, OvenKeeper,
    Thorn, Bog, Shard, Kettle, Knuckle,
    // The wide world. New species only ever go at the end.
    Burrdog, Bellwether, SnowHound, SnowAlpha, Lynx, OldMilkstone, ShaleGrazer, SlabCalf, HollowBoar, Soloist, GlassStag, DawnStag,
    ShoreDrake, TwinwakeMother, GlassNewt, CollarNewt, GranaryRat, RatKing, Bellmouth, GreatBass, BrothSlime, Stockpot,
    AntlerBeetle, BeetleQueen, SeedTick, BroodTick, SaltScorpion, SaltKing, NeedleBee, NeedleQueen, AshWasp, AshQueen,
    PaperMoth, PowderMoth, ChainKite, KiteMatriarch, Bellbat, OldClapper, MirrorHawk, MaskThief,
    Plover, SaltGull, BrassGull, IronGull, BlankGull, SandSkate, OldSlosher, InkEel, LockEel, SlagCrawler, SlagMother,
    CoralCrab, PrismCrab, Reefback,
    LedgerWraith, Postmaster, Folio, GrandFolio, MaskSpirit, LastJudge, IceClerk, HeadClerk, Rootling, Rootwarden,
    SandMason, OchreGolem, Hammerman, DrumOni, Sentinel, HighWatcher, FenLantern, Ferryman, Strawman, Vintner,
    Rattle, Skitter, Veil, Bastion, Regent,
    RimeAuditor, KiteMother, CloudRay, Archivore, WalkingKiln,
    // Three ranks for each realm, found through Soldier().
    FirstSoldier, SpeciesCount = FirstSoldier+33
};
/** Bounties count whole families. */
enum EFamily { Wolves, Boars, Briars, Crabs, Clay, Wicks, Cinders, Goblins,
    Burrdogs, SnowHounds, Lynxes, Grazers, HollowBoars, Stags, Drakes, Newts, Rats, Frogs, Slimes, Beetles, Ticks, Scorpions, Stingers,
    Moths, Kites, Bats, Hawks, Shorebirds, Skates, Eels, Slag, Reefcrabs, Wraiths, Folios, Masks, Clerks, Roots, Giants, Sentinels,
    Lanterns, Strawmen, Skeletons, Titans, Soldiers, FamilyCount };
enum ERank { Common, Elite, Boss };
inline constexpr const char* FamilyNames[FamilyCount] = {
    "Wolves","Thornboars","Briarlings","Kiln crabs","Claykin","Wicks","Cinderlings","Goblins",
    "Burrdogs","Snow hounds","Icicle lynxes","Shale grazers","Hollow boars","Glass stags","Shore drakes","Glass newts","Granary rats",
    "Bellmouths","Broth slimes","Antler beetles","Ticks","Salt scorpions","Stingers","Paper moths","Kites","Bellbats","Mirror hawks",
    "Shorebirds","Sand skates","Ink eels","Slag crawlers","Reef crabs","Wraiths","Folios","Mask spirits","Ice clerks","Rootlings",
    "Giants","Sentinels","Fen lanterns","Strawmen","Skeletons","World bosses","Soldiers"
};
/** What a creature throws. Its model is Props/Shot<Name>. */
enum EShot { NoShot, Arrow, Bullet, Needle, Frost, Flame, Ink, Paper, Star, ShotCount };
struct FShot { const char* Name; float Speed; bool Glows; };
inline constexpr FShot Shots[ShotCount] = {
    {"",0,false},{"Arrow",1250,false},{"Bullet",1500,false},{"Needle",1050,false},{"Frost",900,true},{"Flame",820,true},
    {"Ink",800,true},{"Paper",760,false},{"Star",880,true}
};

struct FSpecies
{
    /** File name of the model, looked up in Folder. */
    const char* Name;
    const char* Label;
    const char* Folder;
    EFamily Family;
    ERank Rank;
    /** Level the base numbers describe. */
    int First;
    int Health, Damage, Xp;
    float Speed;
    float Scale;
    float Radius, Half;
    float Reach;
    /** Distance at which it attacks unprovoked. 0 waits to be struck. */
    float Sight;
    /** Seconds into a swing when the blow lands. */
    float Contact;
    Loot::ESource Source;
    /** Strikes from afar when set, and Reach is then how far it shoots. */
    EShot Shot = NoShot;
};

using ELoot = Loot::ESource;

/** What a common creature is worth facing. Past the vale it keeps pace with a hero whose points, gear and affixes all grow. */
struct FGrade { int Level, Health, Damage, Xp; };
inline constexpr FGrade Grades[] = {
    {1,50,7,30},{12,160,22,96},{25,480,36,230},{40,1050,52,440},{60,1850,64,760},{80,2500,72,1040},{100,3100,79,1320}
};
/** The last level at which the vale's own creatures grow by a fifth of their base numbers. */
constexpr int ValeTop = 12;

/** Health, damage or experience of a common creature, in hundredths. */
constexpr long long Curve(int FGrade::* What, int Level)
{
    Level = std::clamp(Level,1,Grades[std::size(Grades)-1].Level);
    int I = 0;
    while (Grades[I+1].Level < Level) ++I;
    const auto& A = Grades[I];
    const auto& B = Grades[I+1];
    return 100ll*(A.*What)+100ll*(B.*What-A.*What)*(Level-A.Level)/(B.Level-A.Level);
}

/** A creature of the wide world. Health and Damage are percentages of a usual one of its rank. */
constexpr FSpecies Wild(const char* Name, const char* Label, EFamily Family, ERank Rank, int First, int Health, int Damage,
    float Speed, float Radius, float Half, float Reach, float Sight, Loot::ESource Source, EShot Shot = NoShot)
{
    constexpr int Tough[] = {100,380,48000}, Fierce[] = {100,170,200}, Worth[] = {100,500,6000};
    const auto Of = [=](int FGrade::* What, long long Percent) { return int((Curve(What,First)*Percent+5000)/10000); };
    return {Name,Label,"Monsters",Family,Rank,First,Of(&FGrade::Health,Tough[Rank]*Health/100),Of(&FGrade::Damage,Fierce[Rank]*Damage/100),
        Of(&FGrade::Xp,Worth[Rank]*(Health+Damage)/200),Speed,1,Radius,Half,Reach,Sight,.53f,Source,Shot};
}
constexpr FSpecies Bones(const char* Name, const char* Label, ERank Rank, int First, int Health, int Damage,
    float Speed, float Radius, float Half, float Reach, float Sight, Loot::ESource Source)
{
    auto Kind = Wild(Name,Label,Skeletons,Rank,First,Health,Damage,Speed,Radius,Half,Reach,Sight,Source);
    Kind.Folder = "Skeletons";
    Kind.Contact = .6f;
    return Kind;
}
constexpr FSpecies Foot(const char* Name, const char* Label) { return Wild(Name,Label,Soldiers,Common,20,115,100,300,38,96,205,620,ELoot::Trooper); }
constexpr FSpecies Marksman(const char* Name, const char* Label, EShot Shot)
{
    return Wild(Name,Label,Soldiers,Common,20,80,90,290,38,96,760,820,ELoot::Trooper,Shot);
}
constexpr FSpecies Captain(const char* Name, const char* Label) { return Wild(Name,Label,Soldiers,Elite,20,100,100,310,46,112,185,700,ELoot::Captain); }

inline constexpr FSpecies Species[SpeciesCount] = {
    {"Timber","Wolf","Wolves",Wolves,Common,1,50,7,30,360,1,50,76,155,430,.52f,ELoot::Wolf},
    {"Brindle","Alpha wolf","Wolves",Wolves,Elite,4,120,13,150,370,1.12f,55,82,168,520,.52f,ELoot::AlphaWolf},
    {"WhiteMuzzle","White Muzzle","Monsters",Wolves,Elite,7,230,21,420,385,1.35f,62,96,190,620,.52f,ELoot::WhiteWolf},
    {"Thornboar","Thornboar","Monsters",Boars,Common,1,64,6,32,330,1.3f,52,62,150,0,.53f,ELoot::Boar},
    {"Briarling","Briarling","Monsters",Briars,Common,1,36,5,24,250,1.25f,42,60,150,360,.53f,ELoot::Briar},
    {"KilnCrab","Kiln crab","Monsters",Crabs,Common,1,58,7,34,235,1,58,70,165,420,.53f,ELoot::Crab},
    {"Glazeback","Glazeback","Monsters",Crabs,Elite,5,210,16,260,250,1,92,120,235,560,.53f,ELoot::GlazedCrab},
    {"Claykin","Claykin","Monsters",Clay,Common,1,52,7,32,265,1,38,78,150,440,.53f,ELoot::ClayFolk},
    {"PitGolem","Pit golem","Monsters",Clay,Elite,5,250,18,280,215,1,72,130,230,560,.53f,ELoot::Golem},
    {"Wick","Wick","Monsters",Wicks,Common,1,42,8,33,290,1,36,80,165,480,.53f,ELoot::Wick},
    {"Cinderling","Cinderling","Monsters",Cinders,Common,1,44,8,34,330,1,38,56,140,520,.53f,ELoot::Cinder},
    {"OvenKeeper","The Oven Keeper","Monsters",Cinders,Boss,9,720,25,1200,240,1,100,165,290,1150,.53f,ELoot::Keeper},
    {"Thorn","Thorn","Goblins",Goblins,Common,1,38,6,30,300,1,36,68,140,440,.6f,ELoot::Goblin},
    {"Bog","Bog","Goblins",Goblins,Common,1,48,6,32,270,1,40,68,140,440,.6f,ELoot::Goblin},
    {"Shard","Shard","Goblins",Goblins,Common,1,36,8,32,310,1,36,68,140,440,.6f,ELoot::Goblin},
    {"Kettle","Kettle","Goblins",Goblins,Common,1,56,6,34,250,1,42,70,140,440,.6f,ELoot::Goblin},
    {"Knuckle","Knuckle","Goblins",Goblins,Elite,4,120,13,150,255,1.12f,52,86,165,560,.6f,ELoot::EliteGoblin},
    Wild("Burrdog","Burrdog",Burrdogs,Common,18,95,100,350,46,60,165,560,ELoot::Wool),
    Wild("Bellwether","Bellwether",Burrdogs,Elite,28,100,100,360,60,82,205,640,ELoot::Elder),
    Wild("SnowHound","Snow hound",SnowHounds,Common,60,95,105,375,46,70,170,620,ELoot::Rime),
    Wild("SnowAlpha","Alpha of the following snow",SnowHounds,Elite,86,100,105,385,64,105,230,700,ELoot::Elder),
    Wild("Lynx","Icicle lynx",Lynxes,Common,42,85,110,380,42,64,155,520,ELoot::Rime),
    Wild("OldMilkstone","Old Milkstone",Lynxes,Elite,48,95,110,390,58,92,185,640,ELoot::Elder),
    Wild("ShaleGrazer","Shale grazer",Grazers,Common,38,140,95,250,62,92,190,0,ELoot::Stone),
    Wild("SlabCalf","Slab-backed bull",Grazers,Elite,50,120,105,270,88,135,240,620,ELoot::Elder),
    Wild("HollowBoar","Hollow boar",HollowBoars,Common,52,120,95,330,50,60,180,480,ELoot::Stone),
    Wild("Soloist","The Soloist",HollowBoars,Elite,60,110,105,350,70,88,230,680,ELoot::Elder),
    Wild("GlassStag","Glass stag",Stags,Common,52,90,105,370,48,112,180,0,ELoot::Glass),
    Wild("DawnStag","Dawn stag",Stags,Elite,64,95,110,380,68,150,230,620,ELoot::Elder),
    Wild("ShoreDrake","Shore drake",Drakes,Common,38,115,100,290,58,58,195,520,ELoot::Scale),
    Wild("TwinwakeMother","Twinwake mother",Drakes,Elite,45,115,100,300,84,80,265,680,ELoot::DrakeLord),
    Wild("GlassNewt","Glass newt",Newts,Common,42,90,95,270,44,44,150,460,ELoot::Scale),
    Wild("CollarNewt","Collared newt",Newts,Elite,52,105,100,280,70,64,190,600,ELoot::DrakeLord),
    Wild("GranaryRat","Granary rat",Rats,Common,24,80,95,345,36,38,145,520,ELoot::Rat),
    Wild("RatKing","The Rat King",Rats,Elite,33,110,100,330,58,66,190,640,ELoot::Elder),
    Wild("Bellmouth","Bellmouth",Frogs,Common,52,110,95,260,58,56,215,460,ELoot::Broth),
    Wild("GreatBass","The Great Bass",Frogs,Elite,62,120,100,240,92,86,290,620,ELoot::DrakeLord),
    Wild("BrothSlime","Broth slime",Slimes,Common,18,125,80,225,52,54,150,420,ELoot::Broth),
    Wild("Stockpot","The Stockpot",Slimes,Elite,26,130,90,215,78,125,180,580,ELoot::DrakeLord),
    Wild("AntlerBeetle","Antler beetle",Beetles,Common,60,120,95,240,60,56,165,440,ELoot::Chitin),
    Wild("BeetleQueen","Antler queen",Beetles,Elite,70,125,100,245,96,90,240,620,ELoot::Queen),
    Wild("SeedTick","Seed tick",Ticks,Common,20,75,95,300,42,40,125,420,ELoot::Chitin),
    Wild("BroodTick","Brood tick",Ticks,Elite,26,120,95,250,86,80,190,560,ELoot::Queen),
    Wild("SaltScorpion","Salt scorpion",Scorpions,Common,22,110,110,255,56,62,180,460,ELoot::Chitin),
    Wild("SaltKing","The Salt King",Scorpions,Elite,31,120,110,260,92,105,265,640,ELoot::Queen),
    Wild("NeedleBee","Needle bee",Stingers,Common,78,65,90,330,42,72,620,680,ELoot::Sting,Needle),
    Wild("NeedleQueen","Needle queen",Stingers,Elite,88,95,95,320,68,112,700,800,ELoot::Queen,Needle),
    Wild("AshWasp","Ash wasp",Stingers,Common,40,70,115,370,42,72,145,560,ELoot::Sting),
    Wild("AshQueen","Ash queen",Stingers,Elite,49,95,115,370,68,112,195,680,ELoot::Queen),
    Wild("PaperMoth","Paper moth",Moths,Common,38,70,95,300,42,70,150,460,ELoot::Moth),
    Wild("PowderMoth","Powder moth",Moths,Elite,45,100,100,300,72,115,200,620,ELoot::Storm),
    Wild("ChainKite","Chain kite",Kites,Common,55,85,105,340,50,74,165,560,ELoot::Kite),
    Wild("KiteMatriarch","Kite matriarch",Kites,Elite,64,105,105,345,84,120,220,720,ELoot::Storm),
    Wild("Bellbat","Bellbat",Bats,Common,18,70,100,355,38,74,135,480,ELoot::Feather),
    Wild("OldClapper","Old Clapper",Bats,Elite,28,95,105,350,66,130,180,640,ELoot::Storm),
    Wild("MirrorHawk","Mirror hawk",Hawks,Common,70,75,110,380,44,76,160,620,ELoot::Feather),
    Wild("MaskThief","The Mask Thief",Hawks,Elite,82,95,115,390,72,120,205,760,ELoot::Storm),
    Wild("Plover","Lost plover",Shorebirds,Common,18,75,95,340,36,80,145,380,ELoot::Feather),
    Wild("SaltGull","Salt gull",Shorebirds,Common,38,80,95,330,36,56,145,440,ELoot::Feather),
    Wild("BrassGull","Brass gull",Shorebirds,Elite,47,100,105,340,58,100,215,620,ELoot::Storm),
    Wild("IronGull","Iron gull",Shorebirds,Common,70,95,100,330,40,64,165,480,ELoot::Feather),
    Wild("BlankGull","The Blank Gull",Shorebirds,Elite,80,105,105,340,62,106,225,640,ELoot::Storm),
    Wild("SandSkate","Sand skate",Skates,Common,24,90,100,340,54,50,145,520,ELoot::Scale),
    Wild("OldSlosher","Old Slosher",Skates,Elite,29,115,100,330,92,84,205,680,ELoot::DrakeLord),
    Wild("InkEel","Ink eel",Eels,Common,68,90,110,330,42,44,150,520,ELoot::Ink),
    Wild("LockEel","The Lock Eel",Eels,Elite,68,115,105,330,70,68,200,680,ELoot::DrakeLord),
    Wild("SlagCrawler","Slag crawler",Slag,Common,66,115,100,265,46,44,150,460,ELoot::Slag),
    Wild("SlagMother","Slag mother",Slag,Elite,80,125,100,260,80,74,215,620,ELoot::Rune),
    Wild("CoralCrab","Coral crab",Reefcrabs,Common,60,125,95,235,58,70,185,420,ELoot::Shell),
    Wild("PrismCrab","Prism crab",Reefcrabs,Common,38,115,100,240,58,66,180,420,ELoot::Glass),
    Wild("Reefback","Reefback",Reefcrabs,Elite,80,140,95,230,100,120,290,560,ELoot::Rune),
    Wild("LedgerWraith","Ledger wraith",Wraiths,Common,74,80,95,290,38,92,640,720,ELoot::Ink,Ink),
    Wild("Postmaster","The Postmaster",Wraiths,Elite,90,105,95,290,58,140,700,820,ELoot::Page,Paper),
    Wild("Folio","Loose folio",Folios,Common,74,75,95,310,40,62,600,680,ELoot::Ink,Paper),
    Wild("GrandFolio","Grand folio",Folios,Elite,78,100,95,300,70,105,680,780,ELoot::Page,Ink),
    Wild("MaskSpirit","Mask spirit",Masks,Common,70,85,110,330,40,100,155,560,ELoot::Mask),
    Wild("LastJudge","The Last Judge",Masks,Elite,92,110,110,320,70,160,700,820,ELoot::Page,Star),
    Wild("IceClerk","Ice clerk",Clerks,Common,68,100,100,270,38,92,170,460,ELoot::Ice),
    Wild("HeadClerk","Head clerk",Clerks,Elite,78,105,100,275,56,140,680,760,ELoot::Page,Frost),
    Wild("Rootling","Rootling",Roots,Common,32,105,95,240,48,64,150,420,ELoot::Root),
    Wild("Rootwarden","Rootwarden",Roots,Elite,38,130,100,225,88,155,220,580,ELoot::Grove),
    Wild("SandMason","Sand mason",Giants,Elite,48,130,100,230,84,145,240,600,ELoot::Rune),
    Wild("OchreGolem","Ochre golem",Giants,Elite,42,140,95,215,82,135,205,560,ELoot::Rune),
    Wild("Hammerman","Flue hammerman",Giants,Elite,62,125,105,230,88,160,230,620,ELoot::Rune),
    Wild("DrumOni","Drum oni",Giants,Elite,78,125,110,260,88,160,245,680,ELoot::Rune),
    Wild("Sentinel","Sentinel",Sentinels,Common,54,130,95,230,52,82,160,460,ELoot::Glass),
    Wild("HighWatcher","High watcher",Sentinels,Elite,64,120,100,240,80,125,720,820,ELoot::Rune,Star),
    Wild("FenLantern","Fen lantern",Lanterns,Common,48,75,95,280,40,84,600,680,ELoot::Lantern,Flame),
    Wild("Ferryman","The Ferryman",Lanterns,Elite,56,110,100,270,64,150,680,780,ELoot::Grove,Flame),
    Wild("Strawman","Strawman",Strawmen,Common,20,85,100,310,40,96,160,420,ELoot::Root),
    Wild("Vintner","The Vintner",Strawmen,Elite,56,105,105,310,62,140,195,620,ELoot::Grove),
    Bones("Rattle","Rattle",Common,16,100,100,300,36,82,155,520,ELoot::Bone),
    Bones("Skitter","Skitter",Common,18,75,110,360,36,60,145,560,ELoot::Bone),
    Bones("Veil","Veil",Common,40,80,115,320,36,84,155,560,ELoot::Bone),
    Bones("Bastion","Bastion",Elite,55,130,100,250,60,102,190,620,ELoot::Crypt),
    Bones("Regent","The Regent",Elite,70,110,115,290,54,98,200,720,ELoot::Crypt),
    Wild("RimeAuditor","The Rime Auditor",Titans,Boss,100,100,100,210,150,250,430,1500,ELoot::Noon),
    Wild("KiteMother","The Kite Mother",Titans,Boss,90,95,105,330,160,230,400,1700,ELoot::Kitestorm),
    Wild("CloudRay","The Cloud Ray",Titans,Boss,100,100,95,300,160,235,400,1700,ELoot::Thunder),
    Wild("Archivore","The Archivore",Titans,Boss,100,105,105,270,160,220,520,1500,ELoot::Silence),
    Wild("WalkingKiln","The Walking Kiln",Titans,Boss,100,115,100,190,165,300,390,1500,ELoot::Kiln),
    Foot("Vale0","Moot footman"),Marksman("Vale1","Moot archer",Arrow),Captain("Vale2","Moot captain"),
    Foot("Rime0","Crown halberdier"),Marksman("Rime1","Crown crossbow",Arrow),Captain("Rime2","Crown captain"),
    Foot("Osric0","March spear"),Marksman("Osric1","March archer",Arrow),Captain("Osric2","Rider captain"),
    Foot("Toll0","Freehold hookman"),Marksman("Toll1","Freehold gunner",Bullet),Captain("Toll2","Pilot captain"),
    Foot("Enshu0","Court glaive"),Marksman("Enshu1","Court inkcaster",Ink),Captain("Enshu2","Court captain"),
    Foot("Ur0","Imperial spear"),Marksman("Ur1","Imperial firecaster",Flame),Captain("Ur2","Lancer captain"),
    Foot("Kai0","Reed spear"),Marksman("Kai1","Reed archer",Arrow),Captain("Kai2","Fleet captain"),
    Foot("Amat0","House spear"),Marksman("Amat1","House archer",Arrow),Captain("Amat2","House champion"),
    Foot("Nai0","Commons glaive"),Marksman("Nai1","Glass singer",Star),Captain("Nai2","Choir captain"),
    Foot("Sula0","Admiralty trident"),Marksman("Sula1","Admiralty gunner",Bullet),Captain("Sula2","Sister captain"),
    Foot("Keld0","Canton hammer"),Marksman("Keld1","Canton crossbow",Arrow),Captain("Keld2","Canton captain")
};

constexpr int RealmCount = 11;
/** A realm's fighter: rank 0 on foot, 1 at range, 2 the captain. */
constexpr int Soldier(int Realm, int Rank) { return FirstSoldier+std::clamp(Realm,0,RealmCount-1)*3+std::clamp(Rank,0,2); }

struct FStats
{
    int Level, Health, Damage, Xp;
};

/** In the vale every level past the first adds a fifth of the base numbers. Everything else follows the world's curve. */
constexpr FStats Stats(int Id, int Level)
{
    const auto& S = Species[Id];
    Level = std::max(Level,1);
    const bool Local = Id < Burrdog;
    const int From = Local ? ValeTop : S.First;
    const int Steps = Local ? std::max(5+std::min(Level,From)-S.First,1) : 5;
    const auto Scale = [=](int Base, int FGrade::* What) {
        long long Value = (Base*Steps+2)/5;
        if (!Local || Level > From) Value = (Value*Curve(What,Level)+Curve(What,From)/2)/Curve(What,From);
        return int(std::max(1ll,Value));
    };
    return {Level,Scale(S.Health,&FGrade::Health),Scale(S.Damage,&FGrade::Damage),Scale(S.Xp,&FGrade::Xp)};
}

constexpr float SwingSeconds = 1.2f;
constexpr float RestSeconds = 1.7f;
constexpr float FlinchSeconds = .32f;
/** How long a den stays empty after a kill. */
constexpr float RespawnSeconds(int Id) { return Species[Id].Rank == Common ? 60 : Species[Id].Rank == Elite ? 180 : 600; }

struct FCombat
{
    FStats Stats;
    float Contact;
    int Health;
    bool Engaged = false;
    float Cooldown = 0;
    float Swing = 0;
    float Hurt = 0;
    float Dead = 0;
    /** Elites of the wide world never flinch, or a whole party would pin them in place. */
    bool Steady;

    FCombat(int Id, int Level) : Stats(Beast::Stats(Id,Level)), Contact(Species[Id].Contact), Health(Stats.Health),
        Steady(Id >= Burrdog && Species[Id].Rank != Common) {}

    /** Takes a blow and returns the experience it is worth if it was the last. */
    int Strike(int Damage)
    {
        if (!Health || Damage <= 0) return 0;
        Health = std::max(0,Health-Damage);
        Engaged = Health > 0;
        if (!Engaged)
        {
            Hurt = Swing = 0;
            return Stats.Xp;
        }
        if (Swing <= 0 && Hurt <= 0 && !Steady) Hurt = FlinchSeconds;
        return 0;
    }

    /** Advances the fight and returns the damage dealt this moment. */
    int Tick(float Delta, bool InRange)
    {
        if (!Health)
        {
            Dead += Delta;
            return 0;
        }
        if (!Engaged) return 0;
        Hurt = std::max(0.f,Hurt-Delta);
        Cooldown = std::max(0.f,Cooldown-Delta);
        if (Swing > 0)
        {
            const float Blow = SwingSeconds-Contact;
            const bool Pending = Swing > Blow;
            Swing = std::max(0.f,Swing-Delta);
            if (Pending && Swing <= Blow && InRange) return Stats.Damage;
        }
        else if (InRange && Cooldown == 0 && Hurt == 0)
        {
            Swing = SwingSeconds;
            Cooldown = RestSeconds;
        }
        return 0;
    }
};
}
