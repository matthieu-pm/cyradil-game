#include "Cyradil.h"
#include "WildWolf.h"
#include "ProceduralMeshComponent.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SComboButton.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
const FLinearColor Ink(.014,.019,.032,.96);
const FLinearColor Brass(.89,.59,.22);
const FLinearColor Parchment(.98,.89,.73);
const FLinearColor Muted(.61,.65,.68);
const FLinearColor Field(.05,.074,.092);
const FLinearColor Blood(.62,.07,.05);
const FLinearColor Danger(.95,.36,.28);
const TArray<FString> Classes = {TEXT("Mage"),TEXT("Warrior"),TEXT("Priest"),TEXT("Assassin"),TEXT("Archer")};
const TArray<FString> Races = {TEXT("Human"),TEXT("Elf"),TEXT("Dwarf"),TEXT("Demonic"),TEXT("Dark elf")};

TSharedRef<SWidget> Caption(const FString& Value, int32 Size, FLinearColor Color)
{
    return SNew(STextBlock).Text(FText::FromString(Value)).ColorAndOpacity(Color)
        .Font(FCoreStyle::GetDefaultFontStyle("Bold",Size));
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

FString AttackName(const Training::FSkill& Skill)
{
    return UTF8_TO_TCHAR(Skill.Name);
}

FString XpLabel(const UHeirSave& Look)
{
    return Look.Level >= Training::MaxLevel ? FString(TEXT("Max level")) :
        FString::Printf(TEXT("%d / %d XP"),Look.Xp,Training::XpToNext(Look.Level));
}

/** A thin bar filled by Fill (0 to 1) with a caption beneath it. */
TSharedRef<SWidget> Meter(FLinearColor Color, TFunction<float()> Fill, TFunction<FString()> Label)
{
    constexpr float Width = 220;
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            SNew(SBox).WidthOverride(Width).HeightOverride(8)
            [
                SNew(SOverlay)
                + SOverlay::Slot()
                [ SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(Field) ]
                + SOverlay::Slot().HAlign(HAlign_Left)
                [
                    SNew(SBox).WidthOverride_Lambda([Fill] { return FOptionalSize(Width*FMath::Clamp(Fill(),0.f,1.f)); })
                    [ SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(Color) ]
                ]
            ]
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0,4,0,0)
        [
            SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10)).ColorAndOpacity(Muted)
            .Text_Lambda([Label] { return FText::FromString(Label()); })
        ];
}

FString WornName(const UHeirSave& Look, int32 Slot)
{
    const int32 Index = Look.Worn(Slot);
    if (Index != INDEX_NONE) return Look.Items[Index].Name();
    return UTF8_TO_TCHAR((Slot == Loot::Head ? Training::Head : Training::Cape)[Loot::Nothing(Slot)].Name);
}

FString Kilograms(int32 Tenths)
{
    return FString::Printf(TEXT("%d.%d kg"),Tenths/10,Tenths%10);
}

FString WeightLabel(const UHeirSave& Look)
{
    return FString::Printf(TEXT("%s / %s"),*Kilograms(Look.Carried()).LeftChop(3),*Kilograms(Look.Capacity()));
}

/** Name with stack count, then details and weight, colored by rarity. */
TSharedRef<SWidget> ItemLabel(const FHeirItem& Item)
{
    const FString Title = Item.Count > 1 ? FString::Printf(TEXT("%s  ×%d"),*Item.Name(),Item.Count) : Item.Name();
    return SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [ Caption(Title,12,Item.Kind == Loot::Gear ? RarityColor(Item.Rarity) : Parchment) ]
        + SVerticalBox::Slot().AutoHeight().Padding(0,2,0,0)
        [
            SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10)).ColorAndOpacity(Muted).AutoWrapText(true)
            .Text(FText::FromString(Item.Details()+TEXT("    ·    ")+Kilograms(Item.Rule().Weight())))
        ];
}

FString StatEffect(const Training::FStats& Stats, int32 Stat)
{
    const int32 Points = Stats.Value[Stat];
    const int32 Damage = Training::DamagePercent(Stat)*Points;
    switch (Stat)
    {
    case Training::Vitality:
        return FString::Printf(TEXT("+%d HP  ·  %d max HP"),Training::HealthPerVitality*Points,Stats.MaxHealth());
    case Training::Intelligence: return FString::Printf(TEXT("+%d%% spell damage"),Damage);
    case Training::Agility: return FString::Printf(TEXT("+%d%% speed  ·  +%d%% bow damage"),Points,Damage);
    case Training::Strength: return FString::Printf(TEXT("+%d%% melee damage"),Damage);
    case Training::Luck: return FString::Printf(TEXT("+%d%% loot and loot rarity"),Stats.LootPercent());
    default: return FString::Printf(TEXT("+%d%% negotiation strength"),Stats.NegotiationPercent());
    }
}
}

TSharedRef<SWidget> ACyradilController::GearMenu(int32 Part)
{
    auto List = SNew(SScrollBox);
    for (const auto& Choice : Look->GearChoices(Part))
    {
        const auto& Item = Choice.Item;
        const bool Owned = Choice.Owned != INDEX_NONE && !Item.bCatalogPreview;
        const FString State = Item.bWorn ? TEXT("Worn") : Owned ? TEXT("Owned") : TEXT("");
        List->AddSlot()
        [
            SNew(SButton).ButtonStyle(FCoreStyle::Get(),"SimpleButton").ContentPadding(FMargin(8,6))
            .ToolTipText(FText::FromString(Item.Details()))
            .OnClicked_Lambda([this,Choice] {
                FSlateApplication::Get().DismissAllMenus();
                Look->ChooseGear(Choice);
                Hero->Dress(*Look);
                return FReply::Handled();
            })
            [
                SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1)[Caption(Item.Name(),11,RarityColor(Item.Rarity))]
                + SHorizontalBox::Slot().AutoWidth()[Caption(State,10,Item.bWorn ? Brass : Muted)]
            ]
        ];
    }
    return SNew(SBox).WidthOverride(320).MaxDesiredHeight(330)
        [SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(Ink)[List]];
}

TSharedRef<SWidget> ACyradilController::Creator()
{
    auto Rows = SNew(SVerticalBox);
    Rows->AddSlot().AutoHeight()[ Caption(TEXT("C Y R A D I L"),12,Brass) ];
    Rows->AddSlot().AutoHeight().Padding(0,6,0,15)[ Caption(TEXT("Heir to the guild"),26,Parchment) ];
    Rows->AddSlot().AutoHeight().Padding(0,0,0,14)
    [
        SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1).Padding(0,0,3,0)
        [Button(TEXT("Character"),[this] { Tab=CharacterTab; SetOverlay(Creator()); }, Tab==CharacterTab)]
        + SHorizontalBox::Slot().FillWidth(1.3f).Padding(0,0,3,0)
        [Button(TEXT("Equipment"),[this] { Tab=EquipmentTab; SetOverlay(Creator()); }, Tab==EquipmentTab)]
        + SHorizontalBox::Slot().FillWidth(.7f)
        [Button(TEXT("Stats"),[this] { Tab=StatsTab; SetOverlay(Creator()); }, Tab==StatsTab)]
    ];
    auto Choice = [this,Rows](const FString& Label, int32* Index, TArray<FString> Values) {
        auto Cycle = [this,Index,Count=Values.Num()](int Direction) {
            const int32 Next = (*Index+Direction+Count)%Count;
            if (Index == &Look->Job) Look->ChangeClass(Next);
            else *Index = Next;
            if (Index == &Look->Appearance && Look->IsEmber() && !Look->bTriedEmber) Look->RestoreEmber();
            Hero->Dress(*Look);
            if (Index == &Look->Appearance) SetOverlay(Creator());
        };
        Rows->AddSlot().AutoHeight().Padding(0,5)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(.68f).VAlign(VAlign_Center)[Caption(Label,11,Muted)]
            + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("‹"),[Cycle]{ Cycle(-1); }) ]
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).HAlign(HAlign_Center)
            [
                SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",12)).ColorAndOpacity(Parchment)
                .Text_Lambda([Values,Index]{ return FText::FromString(Values[*Index]); })
            ]
            + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("›"),[Cycle]{ Cycle(1); }) ]
        ];
    };
    if (Tab == CharacterTab)
    {
        Rows->AddSlot().AutoHeight().Padding(0,0,0,5)[ Caption(TEXT("Name"),11,Muted) ];
        Rows->AddSlot().AutoHeight().Padding(0,0,0,12)
        [
            SNew(SEditableTextBox)
            .Font(FCoreStyle::GetDefaultFontStyle("Regular",15))
            .Padding(FMargin(10,8))
            .Text(FText::FromString(Look->HeirName))
            .OnTextChanged_Lambda([this](const FText& Text) {
                Look->HeirName = Text.ToString();
                Error = Look->HeirName.Len()>24 ? TEXT("Use up to 24 characters.") : TEXT("");
            })
        ];
        Choice(TEXT("Appearance"),&Look->Appearance,{TEXT("Custom"),TEXT("Ember")});
        Choice(TEXT("Class"),&Look->Job,Classes);
        if (Look->IsEmber())
        {
            Rows->AddSlot().AutoHeight().Padding(0,8)
            [ Caption(TEXT("Change armor and weapons in Equipment."),10,Muted) ];
        }
        else
        {
            Choice(TEXT("Body"),&Look->Body,{TEXT("Male"),TEXT("Female")});
            Choice(TEXT("Race"),&Look->Race,Races);
            Choice(TEXT("Hair style"),&Look->Hair,UHeirSave::HairStyles);
            Choice(TEXT("Hair color"),&Look->Color,{TEXT("Chestnut"),TEXT("Raven"),TEXT("Honey"),TEXT("Copper"),TEXT("Silver"),TEXT("Indigo")});
            Choice(TEXT("Skin tone"),&Look->Tone,{TEXT("I"),TEXT("II"),TEXT("III"),TEXT("IV"),TEXT("V")});
        }
    }
    else if (Tab == EquipmentTab)
    {
        for (int32 Part = 0; Part < Loot::SlotCount; ++Part)
        {
            auto Cycle = [this,Part](int32 Direction) {
                Look->CycleGear(Part,Direction);
                Hero->Dress(*Look);
            };
            Rows->AddSlot().AutoHeight().Padding(0,5)
            [
                SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(.68f).VAlign(VAlign_Center)[Caption(UTF8_TO_TCHAR(Loot::SlotNames[Part]),11,Muted)]
                + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("‹"),[Cycle]{ Cycle(-1); }) ]
                + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).Padding(2,0)
                [
                    SNew(SComboButton).ButtonStyle(FCoreStyle::Get(),"NoBorder").ContentPadding(0)
                    .HasDownArrow(false).OnGetMenuContent_Lambda([this,Part] { return GearMenu(Part); })
                    .ButtonContent()
                    [
                        SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
                        .BorderBackgroundColor(Field).Padding(4,5).HAlign(HAlign_Center)
                        [
                            SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
                            [
                                SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",11))
                                .ColorAndOpacity_Lambda([this,Part] {
                                    const int32 Index = Look->Worn(Part);
                                    return FSlateColor(Index == INDEX_NONE ? Muted : RarityColor(Look->Items[Index].Rarity));
                                })
                                .Text_Lambda([this,Part] { return FText::FromString(WornName(*Look,Part)); })
                            ]
                        ]
                    ]
                ]
                + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("›"),[Cycle]{ Cycle(1); }) ]
            ];
        }
        if (Look->IsEmber())
            Rows->AddSlot().AutoHeight().Padding(0,4)
            [ Button(TEXT("Restore Ember outfit"),[this] {
                Look->RestoreEmber();
                Hero->Dress(*Look);
            }) ];
        Rows->AddSlot().AutoHeight().Padding(0,5)
            [ Caption(TEXT("Click a name to browse. Enter the hall to keep your gear."),10,Muted) ];
        Rows->AddSlot().AutoHeight().Padding(0,5)
        [
            SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",11)).AutoWrapText(true)
            .ColorAndOpacity_Lambda([this] {
                const unsigned Glow = Training::Weapon[Look->Held].Glow;
                return FSlateColor(Glow ? FLinearColor::FromSRGBColor(FColor(Glow>>16,Glow>>8,Glow)) : Brass);
            })
            .Text_Lambda([this] {
                if (Training::IsLegendary(Look->Held))
                {
                    const auto& Sword = Training::Weapon[Look->Held];
                    return FText::FromString(FString::Printf(TEXT("Legendary sword\n+%d power   ·   %+d%% haste   ·   %+d%% speed"),
                        Sword.Power,Sword.Haste,Sword.Speed));
                }
                const auto& Pair = Training::ClassWeapons[Look->Job];
                const FString First = UTF8_TO_TCHAR(Training::Weapon[Pair[0]].Name);
                const FString Second = UTF8_TO_TCHAR(Training::Weapon[Pair[1]].Name);
                return FText::FromString(Classes[Look->Job]+TEXT("   ·   ")+First+(Look->Job == Training::Warrior ?
                    TEXT(", ")+Second+TEXT(" or a legendary sword") : TEXT(" or ")+Second));
            })
        ];
    }
    else
    {
        Rows->AddSlot().AutoHeight().Padding(0,0,0,4)
        [
            SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",12)).ColorAndOpacity(Brass)
            .Text_Lambda([this] {
                const int32 Left = Look->Attributes().Unspent(Look->Level);
                return FText::FromString(FString::Printf(TEXT("Level %d   ·   %s   ·   %d to spend"),
                    Look->Level,*XpLabel(*Look),Left));
            })
        ];
        for (int32 Stat = 0; Stat < Training::StatCount; ++Stat)
        {
            auto Change = [this,Stat](int32 Direction) {
                if (Direction > 0 ? Look->Attributes().CanRaise(Stat,Look->Level) : Look->Stats[Stat] > 0)
                    Look->Stats[Stat] += Direction;
            };
            Rows->AddSlot().AutoHeight().Padding(0,4)
            [
                SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
                [
                    SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight()
                    [
                        SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",11)).ColorAndOpacity(Muted)
                        .Text_Lambda([this,Stat] {
                            const int32 Bonus = Look->Effective().Value[Stat]-Look->Stats[Stat];
                            FString Label = UTF8_TO_TCHAR(Training::StatNames[Stat]);
                            if (Bonus) Label += FString::Printf(TEXT("   +%d from gear"),Bonus);
                            return FText::FromString(Label);
                        })
                    ]
                    + SVerticalBox::Slot().AutoHeight().Padding(0,2,0,0)
                    [
                        SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10)).ColorAndOpacity(Parchment)
                        .Text_Lambda([this,Stat] { return FText::FromString(StatEffect(Look->Effective(),Stat)); })
                    ]
                ]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[ Button(TEXT("–"),[Change]{ Change(-1); }) ]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
                [
                    SNew(SBox).WidthOverride(80).HAlign(HAlign_Center)
                    [
                        SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",12)).ColorAndOpacity(Parchment)
                        .Text_Lambda([this,Stat] {
                            return FText::FromString(FString::Printf(TEXT("%d / %d"),Look->Stats[Stat],Training::StatCap));
                        })
                    ]
                ]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[ Button(TEXT("+"),[Change]{ Change(1); }) ]
            ];
        }
    }
    Rows->AddSlot().AutoHeight().Padding(0,8,0,0)
    [
        SNew(STextBlock).ColorAndOpacity(Muted).Font(FCoreStyle::GetDefaultFontStyle("Regular",11))
        .Text_Lambda([this] {
            auto Gear = Look->Gear();
            return FText::FromString(FString::Printf(TEXT("Recovery   %.2f s       Walk speed   %.2f m/s"),
                Gear.Skill.Recovery, Gear.Speed*2.7f));
        })
    ];
    Rows->AddSlot().AutoHeight().Padding(0,16,0,7)
    [
        SNew(STextBlock).ColorAndOpacity(Brass).Font(FCoreStyle::GetDefaultFontStyle("Regular",12))
        .Text_Lambda([this] {
            auto Skill = Look->Gear().Skill;
            return FText::FromString(FString::Printf(TEXT("%s    ·    %d damage    ·    %.1f m"),
                *AttackName(Skill),Skill.Damage,Skill.Reach/100));
        })
    ];
    Rows->AddSlot().AutoHeight().Padding(0,0,0,12)
    [
        SNew(STextBlock).ColorAndOpacity(Muted)
        .Text_Lambda([this] {
            return FText::FromString(!Error.IsEmpty() ? Error : bHasSave ?
                TEXT("Entering updates your saved heir.") : TEXT("Your character will be saved on this Mac."));
        })
    ];
    Rows->AddSlot().AutoHeight()
    [
        SNew(SBox).HeightOverride(46)
        [Button(TEXT("Enter the hall"),[this] { if (Look->HeirName.Len() <= 24) EnterHall(); },true)]
    ];
    return Canvas(SNew(SOverlay)
        + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(40,0)
        [
            SNew(SBox).WidthOverride(430)
            [
                SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
                .BorderBackgroundColor(Ink).Padding(30)[Rows]
            ]
        ]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(452,0,0,34)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().AutoWidth()[Button(TEXT("Turn left"),[this] { Hero->PreviewYaw -= 45; })]
            + SHorizontalBox::Slot().AutoWidth().Padding(8,0)[Button(TEXT("Turn right"),[this] { Hero->PreviewYaw += 45; })]
        ]);
}

TSharedRef<SWidget> ACyradilController::Hud()
{
    auto Panel = [](TSharedRef<SWidget> Child) {
        return SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(Ink).Padding(FMargin(20,14))[Child];
    };
    auto Info = SNew(SVerticalBox);
    Info->AddSlot().AutoHeight()[ Caption(PlaceName(),14,Parchment) ];
    if (RoomIndex == 0)
    {
        Info->AddSlot().AutoHeight().Padding(0,4)
            [ Caption(TEXT("North doors   ·   Briarwell"),11,Brass) ];
        Info->AddSlot().AutoHeight()
        [
            SNew(STextBlock).ColorAndOpacity(Muted).Text_Lambda([this] {
                return FText::FromString(FString::Printf(TEXT("Training dummy   %d / 100 HP   %s"),Target.Health,
                    Target.Reset>0 ? TEXT("Resetting") : Target.Flash>0 && AttackId==INDEX_NONE ? TEXT("Hit!") : TEXT("")));
            })
        ];
        for (int32 Id=0; Id<Goblins.Num(); ++Id)
        {
            Info->AddSlot().AutoHeight().Padding(0,5,0,0)
            [
                SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",11))
                .ColorAndOpacity_Lambda([this,Id] {
                    return FSlateColor(Goblins[Id].Fighter.Engaged && Goblins[Id].Fighter.Health ? Brass : Parchment);
                })
                .Text_Lambda([this,Id] { return FText::FromString(Goblins[Id].Status()); })
            ];
        }
    }

    if (RoomIndex == INDEX_NONE)
    {
        Info->AddSlot().AutoHeight().Padding(0,6,0,0)
        [
            SNew(SVerticalBox)
            .Visibility_Lambda([this] { return WolfTarget ? EVisibility::Visible : EVisibility::Collapsed; })
            + SVerticalBox::Slot().AutoHeight().Padding(0,0,0,6)
            [
                SNew(STextBlock).ColorAndOpacity(Brass).Font(FCoreStyle::GetDefaultFontStyle("Bold",12))
                .Text_Lambda([this] {
                    if (!WolfTarget) return FText::GetEmpty();
                    const auto* Name = WolfTarget->Rank==Wolves::ERank::Elite ? TEXT("Alpha wolf   ·   Elite") : TEXT("Wolf");
                    return FText::FromString(FString::Printf(TEXT("%s   ·   Level %d"),Name,WolfTarget->Combat.Stats.Level));
                })
            ]
            + SVerticalBox::Slot().AutoHeight()
            [
                Meter(Blood,[this] {
                    return WolfTarget ? float(WolfTarget->Combat.Health)/WolfTarget->Combat.Stats.Health : 0.f;
                },[this] {
                    if (!WolfTarget) return FString();
                    const auto& Combat = WolfTarget->Combat;
                    return FString::Printf(TEXT("%d / %d HP    ·    %s"),Combat.Health,Combat.Stats.Health,
                        !Combat.Health ? TEXT("Defeated") : Combat.Bite>0 ? TEXT("Biting") :
                        Combat.Engaged ? TEXT("In combat") : TEXT("Passive"));
                })
            ]
        ];
    }
    auto Action = SNew(SVerticalBox);
    if (Speaker != INDEX_NONE)
    {
        Action->AddSlot().AutoHeight()[ Caption(SpeakerName(),15,Brass) ];
        Action->AddSlot().AutoHeight().Padding(0,6)
            [ SNew(SBox).WidthOverride(610)[ SNew(STextBlock).Text(FText::FromString(Dialogue()))
                .Font(FCoreStyle::GetDefaultFontStyle("Regular",14)).ColorAndOpacity(Parchment).WrapTextAt(605) ] ];
        Action->AddSlot().AutoHeight()[ Caption(Line==2 ? TEXT("E   Say goodbye") : TEXT("E   Continue      Esc   Leave"),11,Muted) ];
    }
    else
    {
        Action->AddSlot().AutoHeight().HAlign(HAlign_Center)
        [
            SNew(STextBlock).ColorAndOpacity(Parchment).Font(FCoreStyle::GetDefaultFontStyle("Bold",14))
            .Visibility_Lambda([this] { return NoticeTime > 0 ? EVisibility::Visible : EVisibility::Collapsed; })
            .Text_Lambda([this] { return FText::FromString(Notice); })
        ];
        Action->AddSlot().AutoHeight().HAlign(HAlign_Center)
        [
            SNew(STextBlock).ColorAndOpacity(Brass).Font(FCoreStyle::GetDefaultFontStyle("Bold",13))
            .Text_Lambda([this] {
                const auto Message = Prompt();
                if (!Message.IsEmpty()) return FText::FromString(Message);
                const auto Skill = Look->Gear().Skill;
                if (Target.Impact>0 && !Target.HasTarget)
                    return FText::FromString(AttackName(Skill)+TEXT("    ·    Attacking"));
                const int32 Id = WolfTarget || Target.Impact > 0 ? AttackId : ClosestTarget();
                const bool Post = !WolfTarget && Id == INDEX_NONE;
                const FString Name = WolfTarget ? TEXT("Wolf") : Post ? TEXT("Training dummy") : Goblins[Id].Name;
                const FVector Goal = WolfTarget ? WolfTarget->GetActorLocation() :
                    Post ? Dummy->GetComponentLocation() : Goblins[Id].Position();
                FString Status = TEXT("Ready");
                if (Post && Target.Reset>0) Status = TEXT("Resetting");
                else if (Target.Recovery>0) Status = FString::Printf(TEXT("%.1f s"),Target.Recovery);
                else if (FVector::Dist2D(Hero->GetActorLocation(),Goal) > Skill.Reach) Status = TEXT("Move closer");
                return FText::FromString(AttackName(Skill)+TEXT("    ·    ")+Name+TEXT("    ·    ")+Status);
            })
        ];
        Action->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0,6,0,0)
            [ Caption(TEXT("Arrows  Move     Shift  Run     Scroll  Zoom     Click / Space  Attack     R  Draw / stow     I  Inventory     Q  Potion     C  Character"),10,Parchment) ];
    }
    return Canvas(SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(25)
        [
            Panel(SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Caption(Look->HeirName,16,Parchment)]
                + SVerticalBox::Slot().AutoHeight().Padding(0,4,0,0)
                [
                    SNew(STextBlock).ColorAndOpacity(Brass).Font(FCoreStyle::GetDefaultFontStyle("Bold",11))
                    .Text_Lambda([this] {
                        return FText::FromString((Look->IsEmber() ? FString(TEXT("Ember")) : Races[Look->Race])+TEXT("   /   ")+Classes[Look->Job]+
                            FString::Printf(TEXT("   ·   Level %d"),Look->Level));
                    })
                ]
                + SVerticalBox::Slot().AutoHeight().Padding(0,10,0,0)
                [
                    Meter(Blood,[this] { return float(Health)/Look->Effective().MaxHealth(); },
                        [this] { return FString::Printf(TEXT("%d / %d HP"),Health,Look->Effective().MaxHealth()); })
                ]
                + SVerticalBox::Slot().AutoHeight().Padding(0,8,0,0)
                [
                    Meter(Brass,[this] { return Look->Level >= Training::MaxLevel ? 1.f : float(Look->Xp)/Training::XpToNext(Look->Level); },
                        [this] { return XpLabel(*Look); })
                ]
                + SVerticalBox::Slot().AutoHeight().Padding(0,8,0,0)
                [
                    SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10))
                    .ColorAndOpacity_Lambda([this] { return FSlateColor(Look->Burdened() ? Danger : Muted); })
                    .Text_Lambda([this] {
                        FString Label = FString::Printf(TEXT("%d gold    ·    %s"),Look->Gold,*WeightLabel(*Look));
                        if (Look->Burdened()) Label += TEXT("    ·    Slowed");
                        return FText::FromString(Label);
                    })
                ]
                + SVerticalBox::Slot().AutoHeight().Padding(0,3,0,0)
                [
                    SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10)).ColorAndOpacity(Muted)
                    .Text_Lambda([this] {
                        FString Label = FString::Printf(TEXT("Q   Potions   %d minor   ·   %d greater"),
                            Look->Count(Loot::Potion,Loot::Minor),Look->Count(Loot::Potion,Loot::Greater));
                        if (PotionTime > 0) Label += FString::Printf(TEXT("   ·   %.0f s"),FMath::CeilToFloat(PotionTime));
                        return FText::FromString(Label);
                    })
                ]
                + SVerticalBox::Slot().AutoHeight()
                [
                    SNew(STextBlock).ColorAndOpacity(Brass).Font(FCoreStyle::GetDefaultFontStyle("Bold",12))
                    .Margin(FMargin(0,6,0,0))
                    .Visibility_Lambda([this] { return NoteTime>0 ? EVisibility::Visible : EVisibility::Collapsed; })
                    .Text_Lambda([this] { return FText::FromString(CombatNote); })
                ])
        ]
        + SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(25)
        [
            Panel(Info)
        ]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,24)
        [ Panel(Action) ]);
}

TSharedRef<SWidget> ACyradilController::Inventory()
{
    auto Worn = SNew(SVerticalBox);
    for (int32 Part = 0; Part < Loot::SlotCount; ++Part)
    {
        const int32 Index = Look->Worn(Part);
        TSharedRef<SWidget> Label = Index == INDEX_NONE ? Caption(WornName(*Look,Part),12,Muted) : ItemLabel(Look->Items[Index]);
        Worn->AddSlot().AutoHeight().Padding(0,0,0,10)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1)
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Caption(UTF8_TO_TCHAR(Loot::SlotNames[Part]),10,Brass)]
                + SVerticalBox::Slot().AutoHeight().Padding(0,2,0,0)[Label]
            ]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [
                Loot::Optional(Part) && Index != INDEX_NONE ?
                    Button(TEXT("Remove"),[this,Part] { Unequip(Part); }) : SNullWidget::NullWidget
            ]
        ];
    }
    auto Carried = SNew(SScrollBox);
    bool bEmpty = true;
    for (int32 Index = 0; Index < Look->Items.Num(); ++Index)
    {
        const auto& Item = Look->Items[Index];
        if (Item.bWorn) continue;
        bEmpty = false;
        auto Actions = SNew(SHorizontalBox);
        if (Item.Kind == Loot::Gear && (Item.Type != Loot::Weapon || Loot::Usable(Look->Job,Item.Base)))
            Actions->AddSlot().AutoWidth().Padding(0,0,6,0)[Button(TEXT("Equip"),[this,Index] { EquipItem(Index); })];
        else if (Item.Kind == Loot::Gear)
            Actions->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0,0,10,0)[Caption(TEXT("Other class"),10,Muted)];
        else if (Item.Kind == Loot::Potion)
            Actions->AddSlot().AutoWidth().Padding(0,0,6,0)[Button(TEXT("Drink"),[this,Type=Item.Type] { Drink(Type); })];
        Actions->AddSlot().AutoWidth()[Button(TEXT("Drop"),[this,Index] { DropItem(Index); })];
        Carried->AddSlot().Padding(0,0,8,10)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[ItemLabel(Item)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Actions]
        ];
    }
    if (bEmpty)
        Carried->AddSlot()[Caption(TEXT("Your pack is empty. Defeated goblins and wolves leave loot bags."),11,Muted)];

    TArray<FString> Bonuses;
    const auto Stats = Look->Effective();
    for (int32 Stat = 0; Stat < Training::StatCount; ++Stat)
        if (const int32 Bonus = Stats.Value[Stat]-Look->Stats[Stat])
            Bonuses.Add(FString::Printf(TEXT("+%d %s"),Bonus,UTF8_TO_TCHAR(Training::StatNames[Stat])));

    auto Body = SNew(SVerticalBox)
        + SVerticalBox::Slot().AutoHeight()
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[Caption(TEXT("Inventory"),22,Parchment)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0,0,24,0)
                [Caption(FString::Printf(TEXT("%d gold"),Look->Gold),13,Brass)]
            + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
            [
                Meter(Look->Burdened() ? Danger : Brass,[this] { return float(Look->Carried())/Look->Capacity(); },
                    [this] { return WeightLabel(*Look)+(Look->Burdened() ? TEXT("    ·    Over-encumbered, 40% slower") : TEXT("")); })
            ]
        ]
        + SVerticalBox::Slot().FillHeight(1).Padding(0,18,0,0)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(.42f).Padding(0,0,28,0)
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().Padding(0,0,0,10)[Caption(TEXT("Worn"),14,Parchment)]
                + SVerticalBox::Slot().AutoHeight()[Worn]
            ]
            + SHorizontalBox::Slot().FillWidth(.58f)
            [
                SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight().Padding(0,0,0,10)[Caption(TEXT("Pack"),14,Parchment)]
                + SVerticalBox::Slot().FillHeight(1)[Carried]
            ]
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0,12,0,0)
        [
            Caption(Bonuses.IsEmpty() ? FString(TEXT("Rarer gear adds bonus stat points while worn.")) :
                TEXT("Gear bonuses   ")+FString::Join(Bonuses,TEXT("   ")),11,Brass)
        ]
        + SVerticalBox::Slot().AutoHeight().Padding(0,6,0,0)
            [Caption(TEXT("I / Esc   Close      Q   Drink a potion"),10,Muted)];
    return Canvas(SNew(SOverlay)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
        [
            SNew(SBox).WidthOverride(960).HeightOverride(560)
            [
                SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
                .BorderBackgroundColor(Ink).Padding(28)[Body]
            ]
        ]);
}

TSharedRef<SWidget> ACyradilController::LootWindow()
{
    auto Rows = SNew(SVerticalBox);
    Rows->AddSlot().AutoHeight()
    [
        SNew(SHorizontalBox)
        + SHorizontalBox::Slot().FillWidth(1)[Caption(TEXT("Loot bag"),18,Parchment)]
        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
        [
            SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10)).ColorAndOpacity(Muted)
            .Text_Lambda([this] {
                if (!Bags.IsValidIndex(OpenBag)) return FText::GetEmpty();
                return FText::FromString(FString::Printf(TEXT("Vanishes in %d s"),
                    FMath::CeilToInt(Loot::BagSeconds-Bags[OpenBag].Age)));
            })
        ]
    ];
    if (Bags.IsValidIndex(OpenBag))
        for (int32 Index = 0; Index < Bags[OpenBag].Items.Num(); ++Index)
            Rows->AddSlot().AutoHeight().Padding(0,10,0,0)
            [
                SNew(SHorizontalBox)
                + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[ItemLabel(Bags[OpenBag].Items[Index])]
                + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[Button(TEXT("Take"),[this,Index] { TakeLoot(Index); })]
            ];
    Rows->AddSlot().AutoHeight().Padding(0,14,0,0)
    [
        SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",10))
        .ColorAndOpacity_Lambda([this] { return FSlateColor(Look->Burdened() ? Danger : Muted); })
        .Text_Lambda([this] { return FText::FromString(TEXT("Carrying   ")+WeightLabel(*Look)); })
    ];
    Rows->AddSlot().AutoHeight().Padding(0,12,0,0)
    [
        SNew(SBox).HeightOverride(40)[Button(TEXT("E   Take all"),[this] { TakeLoot(INDEX_NONE); },true)]
    ];
    Rows->AddSlot().AutoHeight().Padding(0,8,0,0).HAlign(HAlign_Center)[Caption(TEXT("Esc   Close"),10,Muted)];
    return Canvas(SNew(SOverlay)
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0,0,0,60)
        [
            SNew(SBox).WidthOverride(520)
            [
                SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
                .BorderBackgroundColor(Ink).Padding(24)[Rows]
            ]
        ]);
}
