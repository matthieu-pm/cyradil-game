#pragma once

#include "Creatures.h"

/** The eight adventurers to be met around the vale, and what each needs before they will join. */
namespace Recruit
{
enum EWho { Sera, Juniper, Bastian, Nyx, Orla, Tobb, Ilse, Wren, Count };
/** Party numbers from here up belong to them; lower ones are guild members. */
constexpr int First = 1000;
constexpr int Party = 4;

enum EDeed { SlayFamily, SlayOne, Bring };

struct FAdventurer
{
    const char* Name;
    const char* Look;
    int Job, Held;
    const char* Where;
    EDeed Deed;
    int Target, Need;
    /** What they say on meeting, while waiting, and on joining. */
    const char* Greeting;
    const char* Asking;
    const char* Joining;
};

inline constexpr FAdventurer Band[Count] = {
    {"Sera Holt","Sera",Training::Warrior,Training::Longsword,"Toll Camp",SlayOne,Beast::Knuckle,1,
     "Keep your voice down. The big one, Knuckle, wears the key to this cage round his neck.",
     "I would do it myself, but he took my sword. Put Knuckle down and I am yours to command.",
     "That is the sound I was waiting for. You have a sword arm, if you will have it."},
    {"Juniper Vane","Juniper",Training::Archer,Training::Bow,"Tallow Copse",SlayFamily,Beast::Wolves,3,
     "Hush. Three nights I have sat here with nine arrows. The wolves can count, I think.",
     "Thin the pack by three and I can finally climb down and stretch my legs.",
     "Quiet at last! I shoot straighter in company. Lead on."},
    {"Bastian Crook","Bastian",Training::Priest,Training::Scepter,"Fallen Chapel",SlayFamily,Beast::Wicks,3,
     "These candles were lit for the dead. Now they get up and walk. It is terribly rude.",
     "Snuff three of the wicks for me. I will say the words for them after.",
     "Rest, little lights. The chapel can keep itself now. May I walk with you?"},
    {"Nyx Marrow","Nyx",Training::Assassin,Training::Dirk,"Crock Meadow",SlayOne,Beast::Glazeback,1,
     "See the big jug with the shining handle? It is not a jug. It ate my supper and my good boots.",
     "Break the Glazeback. I will hold your coat. And, yes, watch and learn.",
     "Ha! Look at it, all over the grass. Fine. I go where you go."},
    {"Orla Finch","Orla",Training::Mage,Training::Staff,"Bramble Kiln",Bring,Loot::BlueClay,4,
     "Do not touch that, it is either cooling or about to explode. I need blue clay to tell which!",
     "Four lumps of blue clay. The seam runs behind the kiln, and all through the Swallow Pit.",
     "It was about to explode! You saved the kiln and most of my eyebrows. I am coming with you."},
    {"Tobb Ironkettle","Tobb",Training::Warrior,Training::Longsword,"Quarry Yard",SlayFamily,Beast::Clay,4,
     "Forty years I dug that pit. Now the pit digs back. Clay men, would you credit it?",
     "Knock four of the claykin to bits and I will call it a fair day and down tools.",
     "That is honest work, that is. My pick is yours. I snore, mind."},
    {"Ilse Mere","Ilse",Training::Mage,Training::Staff,"Mirror Mere",Bring,Loot::Herbs,4,
     "The mere shows me faces. Yours has been in it since the thaw, carrying a bunch of moor herbs.",
     "Bring me four moor herbs, as you did in the water. They grow all along these banks.",
     "Just as it was. The rest of the picture has us walking away together. Shall we?"},
    {"Wren Ashdown","Wren",Training::Archer,Training::Bow,"Lone Oak",SlayFamily,Beast::Boars,3,
     "I walked here from the coast to see this tree. Now the boars will not let me leave it.",
     "Drive off three of the thornboars. I have a map, and nobody to read it to.",
     "Clear road! I know every stile from here to the sea. Which way first?"}
};

struct FState
{
    bool operator==(const FState&) const = default;
    bool Met[Count]{};
    bool Joined[Count]{};
    int Have[Count]{};

    bool Ready(int I) const { return Have[I] >= Band[I].Need; }

    /** Deeds count from the first blow, so nobody asks for a beast that is already dead. */
    bool Slay(int Species)
    {
        bool Any = false;
        for (int I = 0; I < Count; ++I)
        {
            const auto& A = Band[I];
            const bool Fits = A.Deed == SlayOne ? A.Target == Species : A.Deed == SlayFamily && A.Target == Beast::Species[Species].Family;
            if (!Fits || Joined[I] || Have[I] >= A.Need || (!Met[I] && A.Deed == SlayFamily)) continue;
            ++Have[I];
            Any |= Met[I];
        }
        return Any;
    }

    bool Join(int I)
    {
        if (Joined[I] || !Ready(I)) return false;
        return Met[I] = Joined[I] = true;
    }
};
}
