#include "Cyradil.h"
#include "GuildLayout.h"
#include "Widgets/Layout/SScrollBox.h"

TSharedRef<SWidget> ACyradilController::LootWindow()
{
    using namespace Guild;
    FLayout UI;
    const auto& Items = Bags[OpenBag].Items;
    const int32 Height = 162+76*FMath::Min(6,Items.Num());
    UI.Panel(0,0,660,Height,TEXT("Loot bag"));
    UI.Icon(28,18,32,TEXT("bag"));
    UI.Live(480,13,160,40,[this] {
        if (!Bags.IsValidIndex(OpenBag)) return FString();
        return FString::Printf(TEXT("Vanishes in %d s"),FMath::CeilToInt(Loot::BagSeconds-Bags[OpenBag].Age));
    },15,Gold);
    auto Rows = SNew(SScrollBox);
    for (int32 I=0; I<Items.Num(); ++I)
    {
        const auto& Item = Items[I];
        FLayout Row;
        Row.Box(0,0,593,70,Edge);
        Row.Art(8,7,56,56,GuildArt::Item(Item,Look->Body));
        const auto Name = Item.Count>1 ? FString::Printf(TEXT("%s  x%d"),*Item.Name(),Item.Count) : Item.Name();
        Row.Text(78,6,322,29,Name,18,Item.Kind==Loot::Gear ? RarityColor(Item.Rarity) : Paper,HAlign_Left);
        Row.Text(405,6,74,29,FString::Printf(TEXT("%.1f kg"),.1f*Item.Rule().Weight()),14,Soft,HAlign_Right);
        Row.Text(78,34,401,28,Item.Details(),15,Soft,HAlign_Left);
        Row.Button(497,13,86,44,TEXT("Take"),[this,I]{ TakeLoot(I); });
        Rows->AddSlot()[SNew(SBox).HeightOverride(76)[Row.Canvas]];
    }
    UI.Put(26,76,608,Height-162,Rows);
    UI.Text(27,Height-74,253,47,FString::Printf(TEXT("Carrying  %.1f / %d kg"),Look->Carried()*.1f,Look->Capacity()/10),
        16,Look->Burdened() ? Red : Soft,HAlign_Left);
    UI.Button(300,Height-74,145,47,TEXT("Esc   Close"),[this] { ClosePanels(); });
    UI.Button(456,Height-74,176,47,TEXT("E   Take all"),[this] { TakeLoot(INDEX_NONE); },true);
    return SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
        [SNew(SBox).WidthOverride(1440).HeightOverride(900).HAlign(HAlign_Center).VAlign(VAlign_Center)
            [SNew(SBox).WidthOverride(660).HeightOverride(Height)[UI.Canvas]]];
}
