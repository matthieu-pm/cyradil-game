#include "Cyradil.h"
#include "SpellIcon.h"
#include "GuildLayout.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace SpellUI
{
const FLinearColor Ink(.014,.019,.032,.96);
const FLinearColor Brass(.89,.59,.22);
const FLinearColor Parchment(.98,.89,.73);
const FLinearColor Muted(.61,.65,.68);
const FLinearColor Field(.05,.074,.092);
const FLinearColor Danger(.95,.36,.28);
const TArray<FString> Classes = {TEXT("Mage"),TEXT("Warrior"),TEXT("Priest"),TEXT("Assassin"),TEXT("Archer")};

TSharedRef<SWidget> Caption(const FString& Value, int32 Size, FLinearColor Color)
{
    return SNew(STextBlock).Text(FText::FromString(Value)).ColorAndOpacity(Color)
        .Font(Size>=18 ? Guild::Font(Size*1.25f) : FCoreStyle::GetDefaultFontStyle("Regular",Size));
}

TSharedRef<SWidget> Button(FString Text, TFunction<void()> Action, bool bMain = false)
{
    return SNew(SButton)
        .ButtonStyle(FCoreStyle::Get(), "NoBorder")
        .ContentPadding(0)
        .IsFocusable(false)
        .OnClicked_Lambda([Action] { Action(); return FReply::Handled(); })
        [
            SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(bMain ? Brass : Field)
            .HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(FMargin(12,6))
            [ Caption(Text,14,bMain ? Ink : Parchment) ]
        ];
}

TSharedRef<SWidget> Canvas(TSharedRef<SWidget> Child)
{
    return SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
        [ SNew(SBox).WidthOverride(1280).HeightOverride(720)[ Child ] ];
}

const TCHAR* RankNames[] = {TEXT("I"),TEXT("II"),TEXT("III")};

FLinearColor SpellColor(const Spells::FSpell& Spell)
{
    const unsigned C = Spell.Color;
    return FLinearColor::FromSRGBColor(FColor(C>>16,C>>8,C));
}

FString SpellTarget(const Spells::FRank& R)
{
    switch (R.Shape)
    {
    case Spells::Self: return TEXT("Self");
    case Spells::Single: return FString::Printf(TEXT("Single target   ·   %.1f m"),R.Reach*.01);
    case Spells::Burst: return FString::Printf(TEXT("%.1f m reach   ·   %.1f m blast"),R.Reach*.01,R.Spread*.01);
    case Spells::Line: return FString::Printf(TEXT("%.1f m line   ·   %.1f m wide"),R.Reach*.01,R.Spread*.02);
    case Spells::Cone: return FString::Printf(TEXT("%d° cone   ·   %.1f m"),2*R.Spread,R.Reach*.01);
    case Spells::Nova: return FString::Printf(TEXT("%.1f m around you"),R.Reach*.01);
    }
    return {};
}

FString SpellEffect(const Spells::FRank& R, int32 Damage)
{
    const int32 P = R.Potency;
    switch (R.Effect)
    {
    case Spells::Mend: return FString::Printf(TEXT("Restore %d HP"),P);
    case Spells::Ward: return FString::Printf(TEXT("Shield %d HP for %ds"),P,R.Seconds);
    case Spells::Haste: return FString::Printf(TEXT("+%d%% speed for %ds"),P,R.Seconds);
    case Spells::Empower: return FString::Printf(TEXT("+%d%% damage for %ds"),P,R.Seconds);
    case Spells::Leech: return FString::Printf(TEXT("Drain %d%% of damage"),P);
    case Spells::Execute: return FString::Printf(TEXT("+%d%% vs. foes below half HP"),P);
    case Spells::Burn: return FString::Printf(TEXT("+%d per second for %ds"),FMath::Max(1,(Damage*P+50)/100),R.Seconds);
    case Spells::Slow: return FString::Printf(TEXT("Slow by %d%% for %ds"),P,R.Seconds);
    case Spells::Mark: return FString::Printf(TEXT("Foes take +%d%% for %ds"),P,R.Seconds);
    case Spells::Weaken: return FString::Printf(TEXT("Foes deal −%d%% for %ds"),P,R.Seconds);
    case Spells::Stun: return FString::Printf(TEXT("Stun for %ds"),R.Seconds);
    default: return {};
    }
}

TSharedRef<SWidget> SpellButton(TSharedRef<SWidget> Content, TFunction<void()> Action)
{
    return SNew(SButton).IsFocusable(false).ContentPadding(0)
        .ButtonStyle(FCoreStyle::Get(),"NoBorder")
        .OnClicked_Lambda([Action] { Action(); return FReply::Handled(); })[Content];
}
}

TSharedRef<SWidget> ACyradilController::Hotbar()
{
    using namespace SpellUI;
    auto Bar = SNew(SHorizontalBox);
    for (int32 Key=0; Key<Spells::Slots; ++Key)
    {
        const int32 Id = Look->BoundSpell(Key);
        const auto& Spell = Spells::Book[Look->Job][Id];
        const auto Color = SpellColor(Spell);
        auto Tile = SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor_Lambda([this,Id,Color] {
                if (!Spells::Available(Id,Look->Level) || Resources.Cooldown[Look->Job][Id]>0) return Ink;
                return bSpellbook && SelectedSpell==Id ? FLinearColor(Color.R*.25f,Color.G*.25f,Color.B*.25f) : Field;
            }).Padding(FMargin(7,5))
            [
                SNew(SHorizontalBox)
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Caption(FString::FromInt(Key+1),13,Brass)]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(5,0)
                [ SNew(SSpellIcon).Size(28).Job(Look->Job).SpellId(Id).Tint(Color) ]
                + SHorizontalBox::Slot().FillWidth(1)
                [
                    SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight()
                    [ SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
                        .HAlign(HAlign_Left)[Caption(UTF8_TO_TCHAR(Spell.Name),10,Parchment)] ]
                    + SVerticalBox::Slot().AutoHeight().Padding(0,2,0,0)
                    [
                        SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",9))
                        .ColorAndOpacity_Lambda([this,Id,Color] {
                            if (!Spells::Available(Id,Look->Level)) return FSlateColor(Muted);
                            return FSlateColor(Resources.Pool(Look->Job)<Spells::Book[Look->Job][Id].Cost() ? Danger : Color);
                        })
                        .Text_Lambda([this,Id] {
                            if (!Spells::Available(Id,Look->Level))
                                return FText::FromString(FString::Printf(TEXT("Level %d"),Spells::Levels[Id]));
                            const float Left = Resources.Cooldown[Look->Job][Id];
                            if (Left>0) return FText::FromString(FString::Printf(TEXT("%.1f s"),Left));
                            return FText::FromString(FString::Printf(TEXT("%s   ·   %d %s"),RankNames[Spells::Rank(Look->CastCount(Id))],
                                Spells::Book[Look->Job][Id].Cost(),Spells::Magic(Look->Job) ? TEXT("mana") : TEXT("stamina")));
                        })
                    ]
                ]
            ];
        Bar->AddSlot().FillWidth(1).Padding(2,0)
            [SpellButton(Tile,[this,Key] { PrepareSpell(Key); })];
    }
    return SNew(SBox).WidthOverride(940)[Bar];
}

TSharedRef<SWidget> ACyradilController::Spellbook()
{
    using namespace SpellUI;
    auto Body = SNew(SVerticalBox);
    auto List = SNew(SHorizontalBox);
    const int32 Job = Look->Job;
    const auto& Chosen = Spells::Book[Job][SelectedSpell];
    const int32 Count = Look->CastCount(SelectedSpell);
    const int32 Current = Spells::Rank(Count);
    const bool Learned = Spells::Available(SelectedSpell,Look->Level);
    const FLinearColor Accent = SpellColor(Chosen);
    const auto* White = FCoreStyle::Get().GetBrush("WhiteBrush");
    Body->AddSlot().AutoHeight().Padding(0,0,0,15)
    [
        SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Caption(TEXT("Spellbook"),24,Parchment)]
        + SHorizontalBox::Slot().FillWidth(1).Padding(16,0).VAlign(VAlign_Center)
        [ Caption(Classes[Job]+FString::Printf(TEXT("    /    Level %d"),Look->Level),13,Brass) ]
        + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("Close    Esc"),[this] { ClosePanels(); }) ]
    ];
    for (int32 Column=0; Column<2; ++Column)
    {
        auto Rows = SNew(SVerticalBox);
        for (int32 Row=0; Row<10; ++Row)
        {
            const int32 Id = Column*10+Row;
            const auto& Spell = Spells::Book[Job][Id];
            const bool Known = Spells::Available(Id,Look->Level);
            const int32 Rank = Spells::Rank(Look->CastCount(Id));
            const FLinearColor Color = SpellColor(Spell);
            const bool Selected = SelectedSpell==Id;
            const FString Label = Known ? FString(RankNames[Rank]) : FString::Printf(TEXT("Lv %d"),Spells::Levels[Id]);
            auto Tile = SNew(SBorder).BorderImage(White).BorderBackgroundColor(Selected ? Brass : Field)
                .Padding(FMargin(9,4))
                [
                    SNew(SHorizontalBox)
                    + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
                    [ SNew(SSpellIcon).Size(27).Job(Job).SpellId(Id).Tint(Selected ? Ink : Color) ]
                    + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).Padding(7,0)
                    [ Caption(UTF8_TO_TCHAR(Spell.Name),11,Selected ? Ink : Known ? Parchment : Muted) ]
                    + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
                    [ Caption(Label,10,Selected ? Ink : Known ? Brass : Muted) ]
                ];
            Rows->AddSlot().AutoHeight().Padding(0,2)
            [ SpellButton(Tile,[this,Id] {
                SelectedSpell = Id;
                ShowPanel(Spellbook());
            }) ];
        }
        List->AddSlot().FillWidth(1).Padding(0,0,9,0)[Rows];
    }
    auto Details = SNew(SVerticalBox);
    Details->AddSlot().AutoHeight()
    [
        SNew(SHorizontalBox)
        + SHorizontalBox::Slot().AutoWidth()[SNew(SSpellIcon).Size(46).Job(Job).SpellId(SelectedSpell).Tint(Accent)]
        + SHorizontalBox::Slot().FillWidth(1).Padding(9,0).VAlign(VAlign_Center)[Caption(UTF8_TO_TCHAR(Chosen.Name),18,Parchment)]
    ];
    Details->AddSlot().AutoHeight().Padding(0,6,0,10)
    [Caption(FString::Printf(TEXT("%d %s    ·    %d s cooldown    ·    %.2f s cast"),
        Chosen.Cost(),Spells::Magic(Job) ? TEXT("mana") : TEXT("stamina"),Chosen.Cooldown,Chosen.Windup*.01),11,Accent)];
    for (int32 Rank=0; Rank<3; ++Rank)
    {
        const auto& R = Chosen.Ranks[Rank];
        const int32 Damage = R.Damage(Look->Gear().Skill.Damage);
        FString Result = SpellEffect(R,Damage);
        if (Damage) Result = FString::Printf(TEXT("%d damage"),Damage)+(Result.IsEmpty() ? FString() : TEXT("   ·   ")+Result);
        const bool Active = Rank==Current && Learned;
        Details->AddSlot().AutoHeight().Padding(0,5)
        [
            SNew(SBorder).BorderImage(White).BorderBackgroundColor(Active ? Field : Ink).Padding(FMargin(12,9))
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()
                [Caption(FString(TEXT("Rank "))+RankNames[Rank]+TEXT("     ")+SpellTarget(R),11,Active ? Accent : Muted)]
                + SVerticalBox::Slot().AutoHeight().Padding(0,5,0,0)[Caption(Result,11,Parchment)]
            ]
        ];
    }
    const FString Progress = !Learned ? FString::Printf(TEXT("Unlocks at level %d"),Spells::Levels[SelectedSpell]) :
        Current==2 ? FString(TEXT("Mastered   ·   Rank III")) :
        FString::Printf(TEXT("%d / %d successful casts   ·   Next rank %s"),Count,Spells::Mastery[Current+1],RankNames[Current+1]);
    Details->AddSlot().AutoHeight().Padding(0,10)[Caption(Progress,12,Brass)];
    List->AddSlot().AutoWidth().Padding(8,2,0,2)
    [
        SNew(SBox).WidthOverride(422)[SNew(SBorder).BorderImage(White)
            .BorderBackgroundColor(FLinearColor(.025,.037,.057)).Padding(16)[Details]]
    ];
    Body->AddSlot().AutoHeight()[List];
    Body->AddSlot().AutoHeight().Padding(0,16,0,9)
        [ Caption(Learned ? TEXT("Choose a slot below or press 1–5 to assign this spell.") :
            TEXT("Reach the required level to assign this spell."),12,Brass) ];
    Body->AddSlot().AutoHeight()[Hotbar()];
    return Canvas(SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SNew(SBox).WidthOverride(1056)[SNew(SBorder).BorderImage(White).BorderBackgroundColor(Ink).Padding(26)[Body]]]);
}
