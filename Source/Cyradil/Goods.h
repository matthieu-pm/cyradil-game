#pragma once

/** Everything the trades turn out besides gear and materials. Saves store positions, so add rows at the end only. */
namespace Loot
{
struct FGood
{
    const char* Name;
    /** Model in Content/Voxels/Props. */
    const char* Art;
    int Weight;
    int Value;
    const char* Note;
};

enum EGift { HoneyCask, StitchedBanner, SilverGoblet, LacquerBox, JewelledClasp, StarChart, GiftCount };
/** Value doubles as how far a gift warms an envoy's welcome. */
inline constexpr FGood Gifts[GiftCount] = {
    {"Cask of vale honey","HoneyCask",30,42,"A gift for an envoy to carry"},
    {"Stitched banner","StitchedBanner",12,82,"A gift for an envoy to carry"},
    {"Silver goblet","SilverGoblet",8,150,"A gift for an envoy to carry"},
    {"Lacquer box","LacquerBox",14,240,"A gift for an envoy to carry"},
    {"Jewelled clasp","JewelledClasp",3,430,"A gift for an envoy to carry"},
    {"Star chart","StarChart",6,820,"A gift fit for a capital"}
};

enum EMeal { TravelBread, BerryTart, FishStew, SaltedTrout, SunBroth, SpicedCurry, GlowPie, EmberHotpot, DreamCake, MealCount };
inline constexpr FGood Meals[MealCount] = {
    {"Travel bread","TravelBread",4,15,"A meal for the road"},
    {"Berry tart","BerryTart",4,18,"A meal for the road"},
    {"Fisher's stew","FishStew",6,24,"A meal for the road"},
    {"Salted trout","SaltedTrout",5,29,"A meal for the road"},
    {"Sunpetal broth","SunBroth",5,48,"A meal for the road"},
    {"Spiced curry","SpicedCurry",6,78,"A meal for the road"},
    {"Glowmoss pie","GlowPie",5,112,"A meal for the road"},
    {"Ember hotpot","EmberHotpot",7,165,"A meal for the road"},
    {"Dreamroot cake","DreamCake",4,290,"A meal for the road"}
};

/** Gems come first in Training::EStat order, then their flawless cuts, then runes. */
enum EInlay {
    Emerald, Sapphire, Topaz, Ruby, Opal, RoseQuartz,
    FineEmerald, FineSapphire, FineTopaz, FineRuby, FineOpal, FineRoseQuartz,
    RuneEdge, RuneHaste, RuneRoad, RuneDeepen, RuneWaken, InlayCount
};
inline constexpr FGood Inlays[InlayCount] = {
    {"Emerald","Emerald",1,70,"Set in gear: +3 Vitality"},
    {"Sapphire","Sapphire",1,70,"Set in gear: +3 Intelligence"},
    {"Topaz","Topaz",1,70,"Set in gear: +3 Agility"},
    {"Ruby","Ruby",1,70,"Set in gear: +3 Strength"},
    {"Opal","Opal",1,70,"Set in gear: +3 Luck"},
    {"Rose quartz","RoseQuartz",1,70,"Set in gear: +3 Charm"},
    {"Flawless emerald","Emerald",1,150,"Set in gear: +6 Vitality"},
    {"Flawless sapphire","Sapphire",1,150,"Set in gear: +6 Intelligence"},
    {"Flawless topaz","Topaz",1,150,"Set in gear: +6 Agility"},
    {"Flawless ruby","Ruby",1,150,"Set in gear: +6 Strength"},
    {"Flawless opal","Opal",1,150,"Set in gear: +6 Luck"},
    {"Flawless rose quartz","RoseQuartz",1,150,"Set in gear: +6 Charm"},
    {"Rune of the edge","RuneEdge",4,96,"Set in gear: +5 damage"},
    {"Rune of quick hands","RuneHaste",4,150,"Set in gear: +5% haste"},
    {"Rune of the road","RuneRoad",4,150,"Set in gear: +5% speed"},
    {"Rune of deepening","RuneDeepen",4,250,"Deepens a piece's bonuses toward its best, or 6"},
    {"Rune of waking","RuneWaken",4,480,"Raises a piece one rarity and adds a bonus"}
};
constexpr bool Sets(int Inlay) { return Inlay >= 0 && Inlay < RuneDeepen; }

enum ETool { Pick, Axe, Sickle, Rod, Knife, ToolCount };
enum EGrade { IronGrade, SteelGrade, CobaltGrade, StarGrade, GradeCount };
/** A tool's Type is its ETool and its Base the EGrade. */
inline constexpr const char* ToolNames[ToolCount] = {"pick","axe","sickle","fishing rod","skinning knife"};
inline constexpr const char* GradeNames[GradeCount] = {"Iron","Steel","Cobalt","Starmetal"};
inline constexpr int ToolWeight[ToolCount] = {25,22,8,10,5};
inline constexpr int GradeValue[GradeCount] = {28,90,250,560};
/** How much faster a grade works, and its chance of one more, both in percent. */
inline constexpr int GradeHaste[GradeCount] = {15,30,50,75};
inline constexpr int GradeMore[GradeCount] = {10,20,30,45};

enum EWare {
    Broadheads, Bodkins, StarArrows, Saddle, Harness, Ladder, FirePots, RamHead,
    Stool, GlazedJar, Rug, Mirror, Cabinet, Screen, WareCount
};
inline constexpr FGood Wares[WareCount] = {
    {"Broadhead arrows","Broadheads",10,22,"40 bow shots with +3 damage"},
    {"Bodkin arrows","Bodkins",10,66,"40 bow shots with +7 damage"},
    {"Starfall arrows","StarArrows",10,330,"40 bow shots with +12 damage"},
    {"Riding saddle","Saddle",60,95,"Your horse runs 10% faster"},
    {"Courser harness","Harness",70,370,"Your horse runs 20% faster"},
    {"Scaling ladder","Ladder",90,60,"A raid on a fort finds its defenders 12% weaker"},
    {"Fire pots","FirePots",40,95,"A raid on a fort finds its defenders 12% weaker"},
    {"Ram head","RamHead",160,330,"A raid on a fort finds its defenders 12% weaker"},
    {"Carved stool","Stool",40,36,"Furniture to sell"},
    {"Glazed jar","GlazedJar",25,34,"A trade good to sell"},
    {"Woven rug","Rug",45,92,"A trade good to sell"},
    {"Silver mirror","Mirror",20,175,"A trade good to sell"},
    {"Inlaid cabinet","Cabinet",120,310,"Furniture to sell"},
    {"Painted screen","Screen",80,560,"Furniture to sell"}
};
}
