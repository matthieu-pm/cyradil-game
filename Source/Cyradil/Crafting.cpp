#include "Crafting.h"
#include "Cyradil.h"
#include "Kismet/GameplayStatics.h"

// What crafted things do once somebody owns them.

namespace
{
FString Text(const char* Value) { return UTF8_TO_TCHAR(Value); }

FString Minutes(int32 Seconds)
{
    return Seconds%60 ? FString::Printf(TEXT("%d s"),Seconds) : FString::Printf(TEXT("%d min"),Seconds/60);
}

FString Describe(const Trades::FMealBuff& Buff)
{
    FString Line=Buff.Stat<0 ? FString::Printf(TEXT("+%d to every stat"),Buff.Points) :
        FString::Printf(TEXT("+%d %s"),Buff.Points,*Text(Training::StatNames[Buff.Stat]));
    if (Buff.Second>=0) Line+=FString::Printf(TEXT("   +%d %s"),Buff.More,*Text(Training::StatNames[Buff.Second]));
    return Line+TEXT("   for ")+Minutes(Buff.Seconds);
}
}

FString Trades::Describe(const Loot::FItem& Item)
{
    switch (Item.Kind)
    {
    case Loot::Meal: return ::Describe(MealBuffs[Item.Type]);
    case Loot::Tool:
    {
        const TCHAR* Jobs[Loot::ToolCount]={TEXT("Mining"),TEXT("Woodcutting"),TEXT("Herbalism and farming"),TEXT("Fishing"),TEXT("Hunting")};
        return FString::Printf(TEXT("%s   %d%% faster   +%d%% chance of more"),Jobs[Item.Type],Loot::GradeHaste[Item.Base],Loot::GradeMore[Item.Base]);
    }
    case Loot::Potion:
    {
        const auto Brew=BrewOf(Item.Type);
        const FString For=TEXT("   for ")+Minutes(Brew.Seconds);
        switch (Item.Type)
        {
        case Loot::StaminaDraught: return TEXT("Fills your stamina");
        case Loot::ManaDraught: return TEXT("Fills your mana");
        case Loot::Might: return FString::Printf(TEXT("%d%% more damage"),Brew.Amount)+For;
        case Loot::Stoneskin: return FString::Printf(TEXT("%d%% less harm taken"),Brew.Amount)+For;
        case Loot::Swiftness: return FString::Printf(TEXT("%d%% faster on foot"),Brew.Amount)+For;
        case Loot::Fortune: return FString::Printf(TEXT("+%d Luck"),Brew.Amount)+For;
        case Loot::Antidote: return TEXT("Restores 10% of max HP and mends a guild member's wounds");
        default: return FString::Printf(TEXT("Restores %d%% of max HP"),Loot::PotionHeal[Item.Type]);
        }
    }
    default: return Text(Item.Good().Note);
    }
}

FString Trades::Title(const Loot::FItem& Item)
{
    return Item.Kind==Loot::Tool ? Text(Loot::GradeNames[Item.Base])+TEXT(" ")+Text(Loot::ToolNames[Item.Type]) : Text(Item.Good().Name);
}

int32 UHeirSave::Boost(int32 Stat) const
{
    int32 Points=Trades::MealPoints(Craft.State.Meal,Stat);
    if (Stat==Training::Luck) Points+=Craft.State.Brewed(Loot::Fortune);
    for (const auto& Item : Items)
        if (Item.bWorn) Points+=Trades::GemPoints(Item.Inlay,Stat);
    return Points;
}

Training::FLoadout UHeirSave::Worked(Training::FLoadout Base) const
{
    const auto& S=Craft.State;
    int32 Damage=0, Haste=0, Speed=S.Brewed(Loot::Swiftness);
    for (const auto& Item : Items)
        if (Item.bWorn)
        {
            Damage+=Trades::RuneDamage(Item.Inlay);
            Haste+=Trades::RuneHastePercent(Item.Inlay);
            Speed+=Trades::RuneSpeedPercent(Item.Inlay);
        }
    if (S.Arrows>=0 && S.Shots>0 && Training::Form(Held)==Training::Bow) Damage+=Trades::ArrowDamage[S.Arrows];
    Base.Skill.Damage=(Base.Skill.Damage+Damage)*(100+S.Brewed(Loot::Might))/100;
    Base.Skill.Recovery*=1-Haste*.01f;
    Base.Skill.Delay=FMath::Min(Base.Skill.Delay,Base.Skill.Recovery*.58f);
    Base.Speed+=Speed*.01f;
    return Base;
}

int32 UHeirSave::ToolGrade(int32 Tool) const
{
    int32 Best=-1;
    for (const auto& Item : Items)
        if (Item.Kind==Loot::Tool && Item.Type==Tool) Best=FMath::Max(Best,Item.Base);
    return Best;
}

bool ACyradilController::SpendItem(int32 Kind, int32 Type, int32 Count)
{
    if (Look->Count(Kind,Type)<Count) return false;
    for (int32 I=Look->Items.Num()-1; I>=0 && Count>0; --I)
    {
        auto& Item=Look->Items[I];
        if (Item.Kind!=Kind || Item.Type!=Type) continue;
        const int32 Share=FMath::Min(Count,Item.Count);
        Count-=Share;
        if (!(Item.Count-=Share)) Look->Items.RemoveAt(I);
    }
    LastStack=INDEX_NONE;
    return true;
}

void ACyradilController::DrinkBrew(int32 Potion)
{
    NoticeTime=2;
    if (PotionTime>0)
    {
        Notice=FString::Printf(TEXT("Potion ready in %.1f s"),PotionTime);
        return;
    }
    const bool Stamina=Potion==Loot::StaminaDraught, Mana=Potion==Loot::ManaDraught;
    if ((Stamina && Resources.Stamina>=100) || (Mana && Resources.Mana>=100))
    {
        Notice=Stamina ? TEXT("Your stamina is full") : TEXT("Your mana is full");
        return;
    }
    if (!SpendItem(Loot::Potion,Potion,1)) return;
    PotionTime=Loot::PotionCooldown;
    if (Stamina) Resources.Stamina=100;
    else if (Mana) Resources.Mana=100;
    else Look->Craft.State.Drink(Potion);
    Notice=Text(Loot::PotionNames[Potion])+TEXT("    ·    ")+Trades::Describe(Loot::FItem::Stack(Loot::Potion,Potion,1));
    Changed();
}

void ACyradilController::UseGood(int32 Index)
{
    if (!Look->Items.IsValidIndex(Index)) return;
    const auto Item=Look->Items[Index].Rule();
    auto& S=Look->Craft.State;
    NoticeTime=3;
    if (Item.Kind==Loot::Meal)
    {
        S.Eat(Item.Type);
        Notice=Trades::Title(Item)+TEXT("    ·    ")+Trades::Describe(Item);
    }
    else if (Item.Kind==Loot::Ware && Item.Type<=Loot::StarArrows)
    {
        if (S.Arrows!=Item.Type) S.Shots=0;
        S.Arrows=Item.Type;
        S.Shots+=Trades::ArrowShots;
        Notice=FString::Printf(TEXT("%s in the quiver    ·    %d shots"),*Trades::Title(Item),S.Shots);
    }
    else if (Item.Kind==Loot::Ware && (Item.Type==Loot::Saddle || Item.Type==Loot::Harness))
    {
        const int32 Tack=Item.Type==Loot::Harness ? 2 : 1;
        if (S.Tack>=Tack)
        {
            Notice=TEXT("Your horse already wears as good");
            return;
        }
        S.Tack=Tack;
        Notice=Trades::Title(Item)+TEXT(" fitted    ·    ")+Text(Item.Good().Note);
    }
    else return;
    SpendItem(Item.Kind,Item.Type,1);
    if (!Look->Items.IsValidIndex(Index) || !Look->Items[Index].Rule().Stacks(Item)) SelectedItem=INDEX_NONE;
    Changed();
}

void ACyradilController::SetInlay(int32 Index, int32 Part)
{
    const int32 Worn=Look->Worn(Part);
    if (!Look->Items.IsValidIndex(Index) || Look->Items[Index].Kind!=Loot::Inlay || Worn==INDEX_NONE) return;
    const int32 Inlay=Look->Items[Index].Type;
    auto& Piece=Look->Items[Worn];
    auto Rule=Piece.Rule();
    Loot::FRandom Random(FMath::Rand32());
    NoticeTime=3;
    if (!Trades::Apply(Inlay,Rule,Random))
    {
        Notice=Loot::Sets(Inlay) ? TEXT("That is already set there") : Inlay==Loot::RuneDeepen ? TEXT("It has no bonus left to deepen") :
            TEXT("It is as fine as it can be");
        return;
    }
    Piece.Rarity=Rule.Rarity;
    Piece.Inlay=Rule.Set;
    Piece.Bonus=TArray<int32>(Rule.Bonus.data(),Training::StatCount);
    Notice=Piece.Name()+TEXT("    ·    ")+Piece.Details();
    SpendItem(Loot::Inlay,Inlay,1);
    SelectedItem=Look->Worn(Part);
    Changed();
}
