#pragma once

#include "Creatures.h"
#include "Terra.h"

/** Who lives where in the wide world. Levels come from the place itself. */
namespace Beast
{
constexpr int Nobody = -1;
struct FHome
{
    /** Row of the place in Content/World/sites.txt. */
    int Place;
    /** Two or three common creatures, Nobody in an unused third spot. */
    int Kinds[3];
    /** Lives here once: an elite, or the world boss at its own place. */
    int Elite;
    /** Dens of common creatures. */
    int Dens;
};
inline constexpr FHome Homes[] = {
    {2,{Bellbat,Claykin,Nobody},OldClapper,7},{3,{Rattle,Skitter,Briarling},Bellwether,6},
    {4,{Rootling,FenLantern,Nobody},Rootwarden,6},{8,{Rootling,Burrdog,Nobody},Rootwarden,7},
    {10,{AshWasp,Rootling,Nobody},Vintner,5},{11,{Strawman,FenLantern,Nobody},Vintner,6},
    {14,{IceClerk,LedgerWraith,Nobody},RimeAuditor,5},{15,{IceClerk,LedgerWraith,Nobody},HeadClerk,6},
    {17,{AntlerBeetle,Lynx,Nobody},BeetleQueen,8},{20,{Sentinel,Rattle,Nobody},Bastion,7},
    {21,{ChainKite,MirrorHawk,Nobody},KiteMother,5},{27,{CoralCrab,InkEel,Nobody},Reefback,6},
    {28,{SaltGull,ShoreDrake,Nobody},BrassGull,7},{30,{SnowHound,FenLantern,Nobody},DrumOni,7},
    {32,{InkEel,PaperMoth,Nobody},LockEel,6},{33,{MaskSpirit,Rattle,Nobody},LastJudge,5},
    {36,{SandSkate,SaltScorpion,Nobody},SandMason,7},{42,{FenLantern,Bellmouth,Nobody},Ferryman,8},
    {44,{InkEel,FenLantern,Nobody},CloudRay,5},{45,{CoralCrab,Veil,InkEel},Reefback,7},
    {46,{CoralCrab,Claykin,Nobody},OchreGolem,6},{50,{SeedTick,Claykin,Nobody},OchreGolem,7},
    {52,{ShaleGrazer,MirrorHawk,Nobody},SlabCalf,7},{53,{InkEel,CoralCrab,Nobody},LockEel,6},
    {56,{GlassStag,HollowBoar,Nobody},DawnStag,8},{58,{Folio,LedgerWraith,Nobody},GrandFolio,8},
    {59,{Folio,SnowHound,Nobody},Archivore,5},{60,{Folio,ChainKite,Nobody},MaskThief,5},
    {64,{Thorn,Bog,Kettle},Knuckle,8},{65,{SlagCrawler,Bellbat,Nobody},OldClapper,4},
    {66,{CoralCrab,InkEel,ShoreDrake},Reefback,6},{67,{AshWasp,BrothSlime,Nobody},AshQueen,7},
    {71,{GlassNewt,SlagCrawler,Claykin},Hammerman,8},{72,{SlagCrawler,Claykin,Nobody},SlagMother,7},
    {73,{SlagCrawler,Cinderling,Nobody},WalkingKiln,5},{74,{LedgerWraith,IceClerk,SnowHound},HeadClerk,6},
    {80,{Burrdog,Plover,Nobody},Bellwether,7},{81,{Bellbat,Claykin,Nobody},PitGolem,6},
    {82,{Burrdog,Rattle,Bellbat},Bellwether,7},{84,{Wick,IceClerk,Nobody},HeadClerk,6},
    {85,{Lynx,SnowHound,Nobody},OldMilkstone,7},{86,{IceClerk,Lynx,Veil},HeadClerk,7},
    {88,{ChainKite,Sentinel,Nobody},KiteMatriarch,6},{89,{ChainKite,HollowBoar,Nobody},KiteMatriarch,7},
    {90,{Sentinel,Rattle,Veil},HighWatcher,8},{92,{NeedleBee,AntlerBeetle,Nobody},NeedleQueen,6},
    {93,{NeedleBee,Lynx,Nobody},NeedleQueen,8},{94,{NeedleBee,Wick,LedgerWraith},NeedleQueen,8},
    {96,{SaltScorpion,SeedTick,Nobody},SaltKing,6},{97,{SandSkate,SaltScorpion,Nobody},OldSlosher,7},
    {98,{SaltScorpion,SandSkate,Skitter},SaltKing,7},{100,{PaperMoth,FenLantern,Nobody},PowderMoth,7},
    {101,{PaperMoth,AntlerBeetle,Bellbat},OldClapper,6},{102,{Folio,PaperMoth,Nobody},GrandFolio,7},
    {104,{CoralCrab,Bellmouth,Nobody},GreatBass,6},{105,{Bellmouth,InkEel,Nobody},GreatBass,8},
    {106,{Bellmouth,InkEel,Veil},LockEel,8},{108,{MirrorHawk,PaperMoth,Nobody},MaskThief,7},
    {109,{MaskSpirit,Claykin,Nobody},OchreGolem,6},{110,{MaskSpirit,LedgerWraith,Nobody},LastJudge,8},
    {112,{SeedTick,Plover,Nobody},BroodTick,8},{113,{SeedTick,Claykin,Nobody},OchreGolem,6},
    {114,{GranaryRat,SeedTick,Nobody},RatKing,8},{116,{PrismCrab,GlassNewt,Nobody},Reefback,6},
    {117,{ShoreDrake,SaltGull,Nobody},TwinwakeMother,7},{118,{PrismCrab,ShoreDrake,Veil},TwinwakeMother,7},
    {120,{HollowBoar,GlassStag,Nobody},Soloist,7},{121,{HollowBoar,Claykin,Nobody},Soloist,6},
    {122,{MaskSpirit,Veil,Rattle},Regent,8},{124,{SnowHound,Folio,Nobody},SnowAlpha,6},
    {125,{SnowHound,LedgerWraith,Nobody},SnowAlpha,8},{126,{SnowHound,IceClerk,Veil},Regent,8},
    {128,{BrothSlime,KilnCrab,Nobody},Stockpot,6},{129,{BrothSlime,AshWasp,Nobody},Stockpot,7},
    {130,{BrothSlime,Skitter,GranaryRat},Ferryman,7},{132,{GlassNewt,Claykin,Nobody},CollarNewt,6},
    {133,{GlassNewt,IronGull,Nobody},CollarNewt,7},{134,{GlassNewt,BrothSlime,Nobody},CollarNewt,7},
    {136,{IronGull,ChainKite,Nobody},BlankGull,7},{137,{IronGull,SlagCrawler,Nobody},SlagMother,6},
    {138,{LedgerWraith,Folio,IronGull},Postmaster,8}
};

constexpr const FHome* HomeOf(int Place)
{
    for (const auto& H : Homes)
        if (H.Place == Place) return &H;
    return nullptr;
}

/** The common creature of a place's den, going round its kinds. */
constexpr int Dweller(const FHome& H, int Den) { return H.Kinds[Den%(H.Kinds[2] == Nobody ? 2 : 3)]; }

/** What wanders each biome between places, by Terra::EBiome. */
inline constexpr int Roamers[Terra::BiomeCount][3] = {
    {Burrdog,Strawman,GranaryRat}, // Meadow
    {Rootling,NeedleBee,Burrdog}, // Orchard
    {Burrdog,Bellbat,Rootling}, // Dalewood
    {ChainKite,HollowBoar,Plover}, // Steppe
    {AntlerBeetle,NeedleBee,Lynx}, // Taiga
    {SnowHound,Lynx,LedgerWraith}, // Snow
    {IceClerk,SnowHound,Lynx}, // Ice
    {Strawman,AshWasp,Burrdog}, // Vineyard
    {PaperMoth,FenLantern,Bellbat}, // Cedar
    {MaskSpirit,PaperMoth,MirrorHawk}, // Maple
    {SaltScorpion,SandSkate,SeedTick}, // Desert
    {SandSkate,MirrorHawk,SaltScorpion}, // Oasis
    {Bellmouth,InkEel,FenLantern}, // Mangrove
    {ShaleGrazer,SeedTick,MirrorHawk}, // Savanna
    {GlassStag,HollowBoar,PrismCrab}, // Glasswood
    {Folio,GlassNewt,LedgerWraith}, // Moss
    {BrothSlime,SlagCrawler,AshWasp}, // Volcanic
    {GlassNewt,IronGull,ChainKite}, // Heath
    {SaltGull,CoralCrab,ShoreDrake} // Reef
};
}
