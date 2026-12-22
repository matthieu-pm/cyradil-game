#pragma once

#include "Creatures.h"
#include <cmath>
#include <cstddef>

/** How creatures fight more than one opponent: whom they pick, what they throw and the big blows they give away first. */
namespace Beast
{
struct FFoe
{
    float Distance = 0;
    /** Damage it has done to this creature. */
    int Threat = 0;
    bool Current = false;
};

/** A tank's blows anger creatures this many times as much. */
inline constexpr int TankPull = 4;

/** The nearest opponent, unless somebody else hurts a lot more. Sticks with the current one when it is close. -1 with none. */
inline int Choose(const FFoe* Foes, int Count)
{
    long long All = 0;
    for (int I = 0; I < Count; ++I) All += Foes[I].Threat;
    int Pick = -1;
    float Least = 0;
    for (int I = 0; I < Count; ++I)
    {
        const float Share = All ? float(Foes[I].Threat)/All : 0;
        const float Score = (Foes[I].Distance+100)*(Foes[I].Current ? .75f : 1)/(1+3*Share);
        if (Pick >= 0 && Score >= Least) continue;
        Pick = I;
        Least = Score;
    }
    return Pick;
}

/** Something thrown. It flies straight at where its target stood, so stepping aside dodges it. */
struct FBolt
{
    float At[3]{}, Way[3]{};
    float Life = 0;
    int Damage = 0;

    static FBolt Loose(const float (&From)[3], const float (&To)[3], float Speed, float Range, int Damage)
    {
        FBolt Bolt;
        float Length = 0;
        for (int I = 0; I < 3; ++I) Length += (To[I]-From[I])*(To[I]-From[I]);
        Length = std::max(std::sqrt(Length),1.f);
        for (int I = 0; I < 3; ++I)
        {
            Bolt.At[I] = From[I];
            Bolt.Way[I] = (To[I]-From[I])/Length*Speed;
        }
        Bolt.Life = Range*1.25f/Speed;
        Bolt.Damage = Damage;
        return Bolt;
    }

    void Step(float Delta)
    {
        for (int I = 0; I < 3; ++I) At[I] += Way[I]*Delta;
        Life -= Delta;
    }

    /** Whether the last Step passed through a standing body: a cylinder around Body, Half tall each way. */
    bool Meets(const float (&Body)[3], float Radius, float Half, float Delta) const
    {
        const float X = Body[0]-At[0], Y = Body[1]-At[1];
        const float Flat = Way[0]*Way[0]+Way[1]*Way[1];
        const float Back = Flat > 0 ? std::clamp(-(X*Way[0]+Y*Way[1])/Flat,0.f,Delta) : 0;
        const float DX = X+Way[0]*Back, DY = Y+Way[1]*Back, DZ = Body[2]-At[2]+Way[2]*Back;
        return DX*DX+DY*DY <= Radius*Radius && std::abs(DZ) <= Half;
    }
};

/** Slam hits all around, Fall lands where its target stood, Charge runs down a lane, Call brings helpers. */
enum EDeed { Slam, Fall, Charge, Call };
struct FRite
{
    int Who;
    const char* Name;
    EDeed Deed;
    /** Seconds between two of them, and of warning before each. */
    float Every, Warn;
    /** Radius of the ring, or length of the lane. */
    float Range;
    /** Half the lane's breadth. */
    float Breadth;
    /** Of an ordinary blow. */
    int Percent;
    int Helper = 0, Count = 0;
};
/** Helpers arrive this many levels below whoever calls them. */
constexpr int HelperGap = 5;
/** Nobody calls helpers once this many creatures are awake. */
constexpr int MostAwake = 24;

inline constexpr FRite Rites[] = {
    {Rootwarden,"The roots heave",Slam,10,1.1f,330,0,170},
    {SandMason,"The trowel falls",Slam,10,1.1f,320,0,170},
    {OchreGolem,"The ground jumps",Slam,10,1.2f,310,0,170},
    {Hammerman,"Hammer down",Slam,9,1.1f,340,0,180},
    {DrumOni,"All drums at once",Slam,9,1.2f,380,0,180},
    {GreatBass,"One low note",Slam,10,1.1f,340,0,160},
    {Reefback,"The reef shrugs",Slam,11,1.2f,360,0,170},
    {SlagMother,"The crust splits",Slam,10,1.1f,320,0,170},
    {SlabCalf,"Head down",Charge,9,1.1f,900,110,190},
    {Soloist,"The solo",Charge,9,1.f,950,90,180},
    {DawnStag,"First light",Charge,9,1.f,950,90,170},
    {RatKing,"Everybody eats",Call,24,1.2f,0,0,0,GranaryRat,3},
    {BroodTick,"The brood stirs",Call,24,1.2f,0,0,0,SeedTick,3},
    {RimeAuditor,"Noon strikes",Slam,13,1.7f,620,0,240},
    {RimeAuditor,"Struck from the record",Fall,7,1.4f,300,0,190},
    {RimeAuditor,"Call the clerks",Call,30,1.6f,0,0,0,IceClerk,3},
    {KiteMother,"She stoops",Charge,10,1.5f,1500,190,220},
    {KiteMother,"Ballast away",Fall,7,1.5f,330,0,200},
    {KiteMother,"Loose every string",Call,28,1.6f,0,0,0,ChainKite,3},
    {CloudRay,"The rain lands",Slam,13,1.7f,640,0,230},
    {CloudRay,"Thunderhead",Fall,6,1.4f,320,0,190},
    {CloudRay,"Low pass",Charge,11,1.5f,1500,230,210},
    {Archivore,"Not a sound",Charge,10,1.5f,1400,180,230},
    {Archivore,"Slam the book",Slam,12,1.6f,560,0,220},
    {Archivore,"Loose pages",Call,28,1.6f,0,0,0,Folio,4},
    {WalkingKiln,"All four feet",Slam,12,1.7f,600,0,240},
    {WalkingKiln,"Slag rain",Fall,7,1.4f,330,0,190},
    {WalkingKiln,"Spill the hearth",Call,30,1.6f,0,0,0,SlagCrawler,3}
};
constexpr int MostRites = 3;

constexpr int FirstRite(int Id)
{
    for (int I = 0; I < int(std::size(Rites)); ++I)
        if (Rites[I].Who == Id) return I;
    return -1;
}
constexpr int RiteCount(int Id)
{
    int Count = 0;
    for (const auto& R : Rites) Count += R.Who == Id;
    return Count;
}

/** Whether a spot X, Y from the blow's centre is struck. A lane starts at its centre and runs along X. */
constexpr bool Struck(const FRite& R, float X, float Y, float Body = 0)
{
    if (R.Deed == Charge) return X >= -R.Breadth-Body && X <= R.Range+Body && Y <= R.Breadth+Body && -Y <= R.Breadth+Body;
    return R.Deed != Call && X*X+Y*Y <= (R.Range+Body)*(R.Range+Body);
}

/** Paces a creature's rites. It stands still from the warning until the blow has landed. */
struct FRitual
{
    int First = -1, Count = 0;
    float Wait[MostRites]{};
    /** The rite being announced, an index into Rites, or -1. */
    int Now = -1;
    float Left = 0;

    explicit FRitual(int Id = 0) : First(FirstRite(Id)), Count(RiteCount(Id))
    {
        for (int I = 0; I < Count; ++I) Wait[I] = Rites[First+I].Every*(.35f+.15f*I);
    }

    const FRite* Announced() const { return Now >= 0 ? &Rites[Now] : nullptr; }
    float Progress() const { return Now >= 0 ? 1-Left/Rites[Now].Warn : 0; }

    /** Returns the rite that lands this moment, or null. Ready means it is free to begin one. Below half health they come faster. */
    const FRite* Tick(float Delta, float Distance, bool Ready, bool Low)
    {
        for (int I = 0; I < Count; ++I) Wait[I] = std::max(0.f,Wait[I]-Delta*(Low ? 1.4f : 1.f));
        if (Now >= 0)
        {
            if ((Left -= Delta) > 0) return nullptr;
            const auto* Done = &Rites[Now];
            Wait[Now-First] = Done->Every;
            for (int I = 0; I < Count; ++I) Wait[I] = std::max(Wait[I],1.5f);
            Now = -1;
            return Done;
        }
        for (int I = 0; I < Count && Ready; ++I)
        {
            const auto& R = Rites[First+I];
            const float Far = R.Deed == Slam ? R.Range*.9f : R.Deed == Charge ? R.Range*.85f : 1400;
            if (Wait[I] > 0 || Distance > Far) continue;
            Now = First+I;
            Left = R.Warn;
            break;
        }
        return nullptr;
    }
};
}
