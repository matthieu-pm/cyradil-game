#include "Cyradil.h"
#include "GuildLayout.h"
#include "Widgets/Input/SEditableText.h"
#include "Widgets/SOverlay.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/Input/SComboButton.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SBorder.h"

namespace Guild
{
const TCHAR* StatIcons[] = {TEXT("heart"),TEXT("mana"),TEXT("stamina"),TEXT("longsword"),TEXT("coins"),TEXT("mend")};

FString EffectLabel(const Training::FStats& Stats,int32 Id)
{
    const int32 V = Stats.Value[Id];
    switch (Id)
    {
    case Training::Vitality: return FString::Printf(TEXT("%d max HP"),Stats.MaxHealth());
    case Training::Intelligence: return FString::Printf(TEXT("+%d%% spell damage"),V*5);
    case Training::Agility: return FString::Printf(TEXT("+%d%% speed  +%d%% bow"),V,V*3);
    case Training::Strength: return FString::Printf(TEXT("+%d%% melee damage"),V*5);
    case Training::Luck: return FString::Printf(TEXT("+%d%% loot and rarity"),Stats.LootPercent());
    default: return FString::Printf(TEXT("+%d%% negotiation"),Stats.NegotiationPercent());
    }
}

class SFigure : public SImage
{
public:
    SLATE_BEGIN_ARGS(SFigure) {}
    SLATE_END_ARGS()
    void Construct(const FArguments&,AHeir* Model,float* Direction,GuildArt::EView Mode)
    {
        Look = Model;
        Angle = Direction;
        View = Mode;
        SImage::Construct(SImage::FArguments().Image(nullptr));
        RegisterActiveTimer(0,AfterDress([this,Start=FPlatformTime::Seconds()] {
            return Render(FPlatformTime::Seconds()-Start < 2.);
        }));
    }
    bool Render(bool WaitForTextures=false)
    {
        if (!Look.IsValid()) return true;
        if (auto Shot = GuildArt::Character(*Look,View,*Angle,WaitForTextures))
        {
            Brush = Shot;
            SetImage(Brush->GetSlateBrush());
            return true;
        }
        return false;
    }
    FReply OnMouseButtonDown(const FGeometry&,const FPointerEvent& Event) override
    {
        if (Event.GetEffectingButton()!=EKeys::LeftMouseButton) return FReply::Unhandled();
        return FReply::Handled().CaptureMouse(SharedThis(this));
    }
    FReply OnMouseMove(const FGeometry&,const FPointerEvent& Event) override
    {
        if (!HasMouseCapture() || !Look.IsValid()) return FReply::Unhandled();
        if (Event.GetCursorDelta().X != 0)
        {
            *Angle += Event.GetCursorDelta().X;
            Render();
        }
        return FReply::Handled();
    }
    FReply OnMouseButtonUp(const FGeometry&,const FPointerEvent&) override
    {
        return FReply::Handled().ReleaseMouseCapture();
    }
private:
    TWeakObjectPtr<AHeir> Look;
    float* Angle = nullptr;
    GuildArt::EView View;
    GuildArt::FImage Brush;
};

TSharedRef<SWidget> Figure(AHeir* Hero,float* Degrees,GuildArt::EView View)
{
    return SNew(SFigure,Hero,Degrees,View);
}
}

TSharedRef<SWidget> ACyradilController::Creator()
{
    using namespace Guild;
    FLayout UI;
    auto Refresh = [this] { SetOverlay(Creator()); };
    auto Dress = [this,Refresh] { Hero->Dress(*Look); Refresh(); };
    UI.Art(-180,0,1800,900,GuildArt::Icon(TEXT("gallery")));
    UI.Box(-180,0,1800,900,FLinearColor(.01f,.01f,.04f,.12f));
    UI.Art(495,40,70,35,GuildArt::Icon(TEXT("wing")));
    UI.Art(875,40,70,35,GuildArt::Icon(TEXT("wingR")));
    UI.Text(565,28,310,60,TEXT("Heir to the Guild"),34,Gold);
    if (PreviousHeir) UI.Button(38,35,142,46,TEXT("Back to hall"),[this] { CancelCreator(); });
    UI.Button(1247,35,155,46,TEXT("Randomize"),[this,Dress] {
        Look->Body = FMath::RandHelper(2);
        Look->SelectAppearance(1+FMath::RandHelper(UHeirSave::Appearances.Num()));
        Dress();
    });
    UI.Button(38,811,150,46,bNewDraft ? TEXT("Reset heir") : TEXT("New heir"),[this] { StartHeir(); });
    if (bCloseup)
    {
        UI.Plate(520,175,400,433,Color(0x9b514d),true);
        UI.Put(528,182,384,420,Figure(Hero,&Hero->PreviewYaw,GuildArt::EView::Face));
    }
    else UI.Put(533,171,374,495,Figure(Hero,&Hero->PreviewYaw,GuildArt::EView::Full));
    UI.Button(612,707,46,46,TEXT("<"),[this,Refresh] { Hero->PreviewYaw -= 45; Refresh(); });
    UI.Button(660,707,120,46,bCloseup ? TEXT("Full body") : TEXT("Close-up"),[this,Refresh] {
        bCloseup = !bCloseup;
        Hero->PreviewYaw = 18;
        Refresh();
    });
    UI.Button(782,707,46,46,TEXT(">"),[this,Refresh] { Hero->PreviewYaw += 45; Refresh(); });
    UI.Plate(602,797,236,65,Gold,true);
    UI.Box(608,806,224,45,Color(0xffbf55));
    UI.Box(608,848,224,5,Color(0xba662f));
    UI.Put(608,806,224,45,SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
        [SNew(STextBlock).Text(FText::FromString(TEXT("Enter hall  >"))).Font(Font(22)).ColorAndOpacity(Edge)]);
    UI.Hit(602,797,236,65,[this] { EnterHall(); },{},TEXT("EnterHall"));
    UI.Live(455,865,530,28,[this] { return Error; },16,Gold);

    UI.Panel(38,145,388,610,TEXT("Appearance"));
    UI.Text(68,222,70,44,TEXT("Name"),16,Paper,HAlign_Left);
    UI.Box(123,222,270,42,Edge);
    UI.Put(133,222,250,42,SNew(SBox).VAlign(VAlign_Center)
        [SNew(SEditableText).Text(FText::FromString(Look->HeirName)).HintText(FText::FromString(TEXT("Name your heir")))
        .Font(Font(17)).ColorAndOpacity(Paper).OnTextChanged_Lambda([this](FText Value) {
            Look->HeirName = Value.ToString();
            Error = Look->HeirName.Len()>24 ? TEXT("Use up to 24 characters.") : TEXT("");
        })]);
    const int32 Faces[] = {3,4,1,2};
    for (int32 I=0; I<4; ++I)
    {
        const int32 Id = Faces[I], X = 66+I%2*167, Y = 285+I/2*167;
        const auto& Title = UHeirSave::Appearances[Id-1];
        const bool Active = Look->Appearance==Id;
        UI.Plate(X,Y,160,161,Active ? Color(0x794133) : Edge,Active);
        const FString Model = Id==1 ? FString(UHeirSave::EmberCostumes[Look->EmberCostume].Model) :
            Title+(Id<3 ? TEXT("") : Look->Body ? TEXT("Female") : TEXT("Male"));
        UI.Art(X+25,Y+6,110,120,GuildArt::Icon(TEXT("SK_")+Model));
        UI.Text(X+4,Y+124,152,28,Title,18,Active ? Gold : Paper);
        UI.Hit(X,Y,160,161,[this,Id,Dress]{ Look->SelectAppearance(Id); Dress(); },{},FName(*Title));
    }
    if (Look->IsEmber())
    {
        const auto& Costumes = UHeirSave::EmberCostumes;
        UI.Text(68,629,92,44,TEXT("Costume"),16,Paper,HAlign_Left);
        UI.Plate(206,629,138,44,Edge);
        UI.Text(206,629,138,44,Costumes[Look->EmberCostume].Label,16,Gold);
        for (int32 Step : {-1,1})
        {
            const int32 X = Step<0 ? 160 : 348;
            UI.Plate(X,629,44,44,Color(0x322940));
            UI.Text(X,629,44,42,Step<0 ? TEXT("<") : TEXT(">"),18,Gold);
            UI.Hit(X,629,44,44,[this,Step,Dress] {
                const int32 Count = UHeirSave::EmberCostumes.Num();
                Look->EmberCostume = (Look->EmberCostume+Count+Step)%Count;
                Dress();
            },Step<0 ? TEXT("Previous costume") : TEXT("Next costume"),
                Step<0 ? TEXT("PreviousCostume") : TEXT("NextCostume"));
        }
    }
    else if (Look->HasBodyVariants())
    {
        UI.Text(68,629,80,44,TEXT("Body"),16,Paper,HAlign_Left);
        for (int32 I=0; I<2; ++I)
            UI.Button(151+I*124,629,120,44,I ? TEXT("Female") : TEXT("Male"),[this,I,Dress]{ Look->Body=I; Dress(); },Look->Body==I);
    }
    UI.Button(66,681,327,44,TEXT("Reset ")+Look->AppearanceName()+TEXT(" gear"),[this,Refresh]{
        Look->RestoreOutfit();
        Refresh();
    });
    UI.Panel(1014,145,388,610,FString::Printf(TEXT("Class    Lv. %d"),Look->Level));
    for (int32 I=0; I<5; ++I)
    {
        const int32 X = 1042+I*66;
        UI.Plate(X,218,64,86,Look->Job==I ? Color(0x794133) : Edge,Look->Job==I);
        UI.Art(X+8,224,48,48,GuildArt::Weapon(I));
        UI.Text(X+4,272,56,22,Classes[I],12);
        UI.Hit(X,218,64,86,[this,I,Dress] {
            if (Look->Job==I) return;
            Look->ChangeClass(I);
            Dress();
        },{},FName(Classes[I]));
    }
    const auto Loadout = Look->Gear();
    const auto& Skill = Loadout.Skill;
    UI.Text(1044,305,147,32,UTF8_TO_TCHAR(Skill.Name),17,Gold,HAlign_Left);
    UI.Text(1190,305,182,32,FString::Printf(TEXT("%d dmg · %.1f m"),Skill.Damage,Skill.Reach/100),16,Soft,HAlign_Right);
    const int32 Left = Look->Attributes().Unspent(Look->Level);
    UI.Button(1042,339,164,44,FString::Printf(TEXT("Stats  %d"),Left),[this,Refresh]{ Tab=StatsTab; Refresh(); },Tab==StatsTab);
    UI.Button(1208,339,164,44,TEXT("Equipment"),[this,Refresh]{ Tab=EquipmentTab; Refresh(); },Tab==EquipmentTab);
    if (Tab==StatsTab)
    {
        UI.Text(1045,383,184,34,FString::Printf(TEXT("%d points left"),Left),16,Gold,HAlign_Left);
        UI.Hit(1260,383,110,34,[this,Refresh] { Look->Stats.Init(0,Training::StatCount); Refresh(); });
        UI.Text(1260,383,110,34,TEXT("Reset points"),14,Soft,HAlign_Right);
        const auto Stats = Look->Effective();
        for (int32 I=0; I<Training::StatCount; ++I)
        {
            const int32 Y=417+I*52;
            UI.Box(1045,Y,326,2,Color(0x49394d));
            UI.Icon(1046,Y+13,26,StatIcons[I]);
            FString Title = UTF8_TO_TCHAR(Training::StatNames[I]);
            const int32 Bonus = Stats.Value[I]-Look->Stats[I];
            if (Bonus) Title += FString::Printf(TEXT(" +%d gear"),Bonus);
            UI.Text(1081,Y+4,181,24,Title,16,Paper,HAlign_Left);
            UI.Text(1081,Y+26,181,20,EffectLabel(Stats,I),13,Soft,HAlign_Left);
            UI.Button(1270,Y+8,34,36,TEXT("-"),[this,I,Refresh] { if (Look->Stats[I]>0) --Look->Stats[I]; Refresh(); },false,Look->Stats[I]>0);
            UI.Text(1305,Y+6,32,38,FString::FromInt(Look->Stats[I]),16,Gold);
            UI.Button(1338,Y+8,34,36,TEXT("+"),[this,I,Refresh] {
                if (Look->Attributes().CanRaise(I,Look->Level)) ++Look->Stats[I];
                Refresh();
            },false,Look->Attributes().CanRaise(I,Look->Level));
        }
    }
    else
    {
        UI.Text(1045,383,326,34,FString::Printf(TEXT("%.2f s recovery   ·   %.2f m/s"),Skill.Recovery,Loadout.Speed*2.7f),15,Gold);
        for (int32 I=0; I<Loot::SlotCount; ++I)
        {
            const int32 Part = (I+Loot::Weapon)%Loot::SlotCount, Y = 417+I*52;
            const int32 Worn = Look->Worn(Part);
            const auto* Item = Worn==INDEX_NONE ? nullptr : &Look->Items[Worn];
            UI.Box(1045,Y,326,2,Color(0x49394d));
            if (Item) UI.Art(1046,Y+7,38,38,GuildArt::Item(*Item,Look->Body));
            UI.Text(1124,Y+5,210,18,UTF8_TO_TCHAR(Loot::SlotNames[Part]),13,Soft);
            UI.Box(1124,Y+22,210,26,Edge);
            UI.Text(1128,Y+23,200,24,Item ? Item->Name() : TEXT("None"),16,Item ? RarityColor(Item->Rarity) : Soft);
            UI.Put(1124,Y+22,210,26,SNew(SComboButton).ButtonStyle(FCoreStyle::Get(),"NoBorder")
                .HasDownArrow(false).OnGetMenuContent_Lambda([this,Part]{ return GearMenu(Part); }));
            for (int32 Step : {-1,1})
                UI.Button(Step<0 ? 1087 : 1338,Y+8,34,36,Step<0 ? TEXT("<") : TEXT(">"),[this,Part,Step,Refresh] {
                    Look->CycleGear(Part,Step);
                    if (Part == Loot::Weapon) Hero->Dress(*Look);
                    Refresh();
                });
        }
        UI.Text(1014,760,388,26,TEXT("Armor affects stats only. Click a name to browse."),14,Soft);
    }
    if (bConfirmReplacement)
    {
        UI.Put(0,0,1440,900,SNew(SButton).ButtonStyle(FCoreStyle::Get(),"NoBorder").IsFocusable(false));
        UI.Box(0,0,1440,900,FLinearColor(0,0,.01f,.77f));
        UI.Panel(455,341,530,218,TEXT("Replace saved heir?"));
        UI.Text(478,411,484,35,PreviousHeir ?
            FString::Printf(TEXT("Replace %s with %s?"),*PreviousHeir->HeirName,*Look->HeirName) :
            FString(TEXT("An existing save could not be loaded.")),18);
        UI.Text(478,448,484,26,TEXT("The previous heir and inventory will be lost."),15,Soft);
        UI.Button(506,483,206,48,TEXT("Cancel"),[this]{ CancelCreator(); });
        UI.Button(728,483,206,48,TEXT("Replace and enter"),[this]{ EnterHall(); },true);
    }
    return SNew(SOverlay)
        + SOverlay::Slot()[SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush")).ColorAndOpacity(Edge)]
        + SOverlay::Slot()[UI.Fit(1440,900)];
}

TSharedRef<SWidget> ACyradilController::GearMenu(int32 Part)
{
    using namespace Guild;
    auto List = SNew(SScrollBox);
    for (const auto& Choice : Look->GearChoices(Part))
    {
        FLayout Row;
        const auto& Item = Choice.Item;
        const bool Owned = Choice.Owned!=INDEX_NONE && !Item.bCatalogPreview;
        const FString State = Item.bWorn ? TEXT("Worn") : Owned ? TEXT("Owned") : TEXT("");
        Row.Text(8,0,234,32,Item.Name(),15,RarityColor(Item.Rarity),HAlign_Left);
        Row.Text(243,0,61,32,State,13,Item.bWorn ? Gold : Soft);
        Row.Hit(0,0,304,32,[this,Choice] {
            FSlateApplication::Get().DismissAllMenus();
            Look->ChooseGear(Choice);
            if (Choice.Item.Type == Loot::Weapon) Hero->Dress(*Look);
            SetOverlay(Creator());
        },Item.Details());
        List->AddSlot()[SNew(SBox).HeightOverride(32)[Row.Canvas]];
    }
    return SNew(SBox).WidthOverride(328).MaxDesiredHeight(330)
        [SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(Edge)[List]];
}
