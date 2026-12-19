#include "Cyradil.h"
#include "ProceduralMeshComponent.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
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
const FLinearColor Tiers[] = {Parchment,FLinearColor(.42,.7,1),FLinearColor(.78,.52,1),FLinearColor(1,.5,.13)};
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
        [Button(TEXT("Character"),[this] { bGear=false; SetOverlay(Creator()); }, !bGear)]
        + SHorizontalBox::Slot().FillWidth(1)
        [Button(TEXT("Equipment"),[this] { bGear=true; SetOverlay(Creator()); }, bGear)]
    ];
    auto Choice = [this,Rows](const FString& Label, int32* Index, TArray<FString> Values, TArray<int32> Tier = {}) {
        auto Cycle = [this,Index,Count=Values.Num()](int Direction) {
            if (Index == &Look->Held)
                Look->Held = Training::CycleWeapon(Look->Job,Look->Held,Direction);
            else
                *Index = (*Index+Direction+Count)%Count;
            if (Index == &Look->Job)
                Look->Held = Training::Equip(Look->Job,Look->Held);
            Hero->Dress(*Look);
        };
        Rows->AddSlot().AutoHeight().Padding(0,5)
        [
            SNew(SHorizontalBox)
            + SHorizontalBox::Slot().FillWidth(.68f).VAlign(VAlign_Center)[Caption(Label,11,Muted)]
            + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("‹"),[Cycle]{ Cycle(-1); }) ]
            + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).HAlign(HAlign_Center)
            [
                SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",12))
                .ColorAndOpacity_Lambda([Tier,Index]{ return FSlateColor(Tier.IsValidIndex(*Index) ? Tiers[Tier[*Index]] : Parchment); })
                .Text_Lambda([Values,Index]{ return FText::FromString(Values[*Index]); })
            ]
            + SHorizontalBox::Slot().AutoWidth()[ Button(TEXT("›"),[Cycle]{ Cycle(1); }) ]
        ];
    };
    if (!bGear)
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
        Choice(TEXT("Body"),&Look->Body,{TEXT("Male"),TEXT("Female")});
        Choice(TEXT("Race"),&Look->Race,Races);
        Choice(TEXT("Class"),&Look->Job,Classes);
        Choice(TEXT("Hair style"),&Look->Hair,{TEXT("Tousled"),TEXT("Long"),TEXT("Braid"),TEXT("Topknot")});
        Choice(TEXT("Hair color"),&Look->Color,{TEXT("Chestnut"),TEXT("Raven"),TEXT("Honey"),TEXT("Copper"),TEXT("Silver"),TEXT("Indigo")});
        Choice(TEXT("Skin tone"),&Look->Tone,{TEXT("I"),TEXT("II"),TEXT("III"),TEXT("IV"),TEXT("V")});
    }
    else
    {
        auto Items = [&Choice](const TCHAR* Label, int32* Index, const auto& Options) {
            TArray<FString> Names;
            TArray<int32> Tier;
            for (const auto& Item : Options)
            {
                Names.Add(UTF8_TO_TCHAR(Item.Name));
                Tier.Add(Item.Tier);
            }
            Choice(Label,Index,Names,Tier);
        };
        Items(TEXT("Head"),&Look->Hood,Training::Head);
        Items(TEXT("Cloak"),&Look->Cloak,Training::Cape);
        Items(TEXT("Torso"),&Look->Coat,Training::Torso);
        Items(TEXT("Hands"),&Look->Gloves,Training::Hands);
        Items(TEXT("Feet"),&Look->Boots,Training::Feet);
        Items(TEXT("Weapon"),&Look->Held,Training::Weapon);
        const auto& Pair = Training::ClassWeapons[Look->Job];
        const FString First = UTF8_TO_TCHAR(Training::Weapon[Pair[0]].Name);
        const FString Second = UTF8_TO_TCHAR(Training::Weapon[Pair[1]].Name);
        Rows->AddSlot().AutoHeight().Padding(0,5)
            [ Caption(Classes[Look->Job]+TEXT("   ·   ")+First+TEXT(" or ")+Second,11,Brass) ];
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
            SNew(SBox).WidthOverride(398)
            [
                SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
                .BorderBackgroundColor(Ink).Padding(30)[Rows]
            ]
        ]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(420,0,0,34)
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
                    Target.Reset>0 ? TEXT("Resetting") : Target.Flash>0 ? TEXT("Hit!") : TEXT("")));
            })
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
            SNew(STextBlock).ColorAndOpacity(Brass).Font(FCoreStyle::GetDefaultFontStyle("Bold",13))
            .Text_Lambda([this] {
                const auto Message = Prompt();
                if (!Message.IsEmpty()) return FText::FromString(Message);
                const auto Skill = Look->Gear().Skill;
                FString Status = TEXT("Ready");
                if (Target.Reset>0) Status = TEXT("Resetting");
                else if (Target.Recovery>0) Status = FString::Printf(TEXT("%.1f s"),Target.Recovery);
                else if (FVector::Dist2D(Hero->GetActorLocation(),Dummy->GetComponentLocation()) > Skill.Reach)
                    Status = TEXT("Move closer to the dummy");
                return FText::FromString(AttackName(Skill)+TEXT("    ·    ")+Status);
            })
        ];
        Action->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0,6,0,0)
            [ Caption(RoomIndex==0 ?
                TEXT("Arrow keys  Move      Shift  Run      Scroll  Zoom      Click / Space  Attack      C  Character & gear") :
                TEXT("Arrow keys  Move      Shift  Run      Scroll  Zoom      C  Character & gear"),10,Parchment) ];
    }
    return Canvas(SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
        + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(25)
        [
            Panel(SNew(SVerticalBox)
                + SVerticalBox::Slot().AutoHeight()[Caption(Look->HeirName,16,Parchment)]
                + SVerticalBox::Slot().AutoHeight().Padding(0,4,0,0)
                [Caption(Races[Look->Race]+TEXT("   /   ")+Classes[Look->Job],11,Brass)])
        ]
        + SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(25)
        [
            Panel(Info)
        ]
        + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,24)
        [ Panel(Action) ]);
}
