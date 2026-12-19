#include "Cyradil.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "ProceduralMeshComponent.h"
#include "Voxel.h"
#include "WildWolf.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SOverlay.h"

namespace
{
Training::FItem BaseItem(int32 Slot, int32 Base)
{
    switch (Slot)
    {
    case Loot::Head: return Training::Head[Base];
    case Loot::Cloak: return Training::Cape[Base];
    case Loot::Torso: return Training::Torso[Base];
    case Loot::Hands: return Training::Hands[Base];
    case Loot::Feet: return Training::Feet[Base];
    default:
        const auto& Weapon = Training::Weapon[Base];
        return {Weapon.Name,Weapon.Power,Weapon.Haste,Weapon.Speed,Weapon.Tier};
    }
}

const TCHAR* OutfitPart(int32 Slot)
{
    switch (Slot)
    {
    case Loot::Cloak: return TEXT(" cape");
    case Loot::Torso: return TEXT(" tunic");
    case Loot::Hands: return TEXT(" cuffs");
    case Loot::Feet: return TEXT(" boots");
    default: return nullptr;
    }
}

FHeirItem Original(int32 Slot, int32 Appearance)
{
    auto Item = FHeirItem::From(Loot::FItem::Make(Slot,Slot == Loot::Cloak ? 2 : 0));
    Item.Outfit = Appearance;
    return Item;
}

void DiscardPreviews(TArray<FHeirItem>& Items)
{
    Items.RemoveAll([](const FHeirItem& Item) { return Item.bCatalogPreview && !Item.bWorn; });
}

FString Signed(int32 Value)
{
    return Value < 0 ? FString::Printf(TEXT("−%d"),-Value) : FString::Printf(TEXT("+%d"),Value);
}
}

FLinearColor RarityColor(int32 Rarity)
{
    switch (Rarity)
    {
    case Loot::Uncommon: return FLinearColor(.36f,.86f,.4f);
    case Loot::Rare: return FLinearColor(.34f,.62f,1.f);
    case Loot::Epic: return FLinearColor(.78f,.45f,1.f);
    default: return FLinearColor(.98f,.89f,.73f);
    }
}

Loot::FItem FHeirItem::Rule() const
{
    Loot::FItem Item;
    Item.Kind = Kind;
    Item.Type = Type;
    Item.Base = Base;
    Item.Rarity = Rarity;
    Item.Count = Count;
    for (int32 I = 0; I < FMath::Min(Bonus.Num(),Training::StatCount); ++I) Item.Bonus[I] = Bonus[I];
    return Item;
}

FHeirItem FHeirItem::From(const Loot::FItem& Item)
{
    FHeirItem Result;
    Result.Kind = Item.Kind;
    Result.Type = Item.Type;
    Result.Base = Item.Base;
    Result.Rarity = Item.Rarity;
    Result.Count = Item.Count;
    Result.Bonus.Append(Item.Bonus.data(),Training::StatCount);
    return Result;
}

FString FHeirItem::Name() const
{
    if (Kind == Loot::Material) return UTF8_TO_TCHAR(Loot::MaterialNames[Type]);
    if (Kind == Loot::Potion) return UTF8_TO_TCHAR(Loot::PotionNames[Type]);
    if (Outfit > 0 && Outfit <= UHeirSave::Appearances.Num() && OutfitPart(Type))
        return UHeirSave::Appearances[Outfit-1]+OutfitPart(Type);
    const FString Label = UTF8_TO_TCHAR(BaseItem(Type,Base).Name);
    if (Rarity == Loot::Common || (Type == Loot::Weapon && Training::IsLegendary(Base))) return Label;
    return FString(UTF8_TO_TCHAR(Loot::RarityNames[Rarity]))+TEXT(" ")+Label;
}

FString FHeirItem::Details() const
{
    if (Kind == Loot::Material) return TEXT("Crafting material");
    if (Kind == Loot::Potion) return FString::Printf(TEXT("Restores %d%% of max HP"),Loot::PotionHeal[Type]);
    const auto& Item = BaseItem(Type,Base);
    TArray<FString> Parts;
    if (Item.Power) Parts.Add(Signed(Item.Power)+TEXT(" damage"));
    if (Item.Haste) Parts.Add(Signed(Item.Haste)+TEXT("% haste"));
    if (Item.Speed) Parts.Add(Signed(Item.Speed)+TEXT("% speed"));
    for (int32 Stat = 0; Stat < FMath::Min(Bonus.Num(),Training::StatCount); ++Stat)
        if (Bonus[Stat]) Parts.Add(Signed(Bonus[Stat])+TEXT(" ")+UTF8_TO_TCHAR(Training::StatNames[Stat]));
    return Parts.IsEmpty() ? FString(TEXT("No bonuses")) : FString::Join(Parts,TEXT("   "));
}

Training::FStats UHeirSave::Effective() const
{
    auto Result = Attributes();
    for (const auto& Item : Items)
        if (Item.bWorn)
            for (int32 Stat = 0; Stat < FMath::Min(Item.Bonus.Num(),Training::StatCount); ++Stat)
                Result.Value[Stat] += Item.Bonus[Stat];
    return Result;
}

void UHeirSave::StartKit()
{
    FitSpells();
    if (!HasOutfit()) Appearance = 3;
    Items.Reset();
    bTriedEmber = bTriedAsh = bTriedHuman = bTriedElf = false;
    Gold = 0;
    Version = 1;
    Hood = Loot::Nothing(Loot::Head);
    Cloak = Loot::Nothing(Loot::Cloak);
    Refit();
}

void UHeirSave::Refit()
{
    int32* Mirror[Loot::SlotCount] = {&Hood,&Cloak,&Coat,&Gloves,&Boots,&Held};
    for (auto& Item : Items)
        if (Item.Kind != Loot::Gear) Item.bWorn = false;
    for (int32 Slot = 0; Slot < Loot::SlotCount; ++Slot)
    {
        const auto Fits = [this,Slot](const FHeirItem& Item) {
            return Item.Kind == Loot::Gear && Item.Type == Slot && (Slot != Loot::Weapon || Loot::Usable(Job,Item.Base));
        };
        int32 Wearing = INDEX_NONE;
        for (int32 I = 0; I < Items.Num(); ++I)
        {
            auto& Item = Items[I];
            if (!Item.bWorn || Item.Type != Slot) continue;
            if (Wearing == INDEX_NONE && Fits(Item)) Wearing = I;
            else Item.bWorn = false;
        }
        if (Wearing == INDEX_NONE && !Loot::Optional(Slot))
        {
            for (int32 I = 0; I < Items.Num(); ++I)
                if (Fits(Items[I]) && (Wearing == INDEX_NONE || Items[I].Rarity > Items[Wearing].Rarity)) Wearing = I;
            if (Wearing == INDEX_NONE)
                Wearing = Items.Add(FHeirItem::From(Loot::FItem::Make(Slot,Slot == Loot::Weapon ? Training::ClassWeapons[Job][0] : 0)));
            Items[Wearing].bWorn = true;
        }
        *Mirror[Slot] = Wearing == INDEX_NONE ? Loot::Nothing(Slot) : Items[Wearing].Base;
    }
}

int32 UHeirSave::Worn(int32 Slot) const
{
    return Items.IndexOfByPredicate([Slot](const FHeirItem& Item) {
        return Item.bWorn && Item.Kind == Loot::Gear && Item.Type == Slot;
    });
}

bool UHeirSave::OriginalPiece(int32 Slot) const
{
    const int32 Index = Worn(Slot);
    return HasOutfit() && Index != INDEX_NONE && Items[Index].Outfit == Appearance;
}

void UHeirSave::ChangeClass(int32 NewJob)
{
    Job = NewJob;
    const int32 Previous = Items.Num();
    Refit();
    for (int32 I = Previous; I < Items.Num(); ++I) Items[I].bCatalogPreview = true;
    DiscardPreviews(Items);
}

void UHeirSave::SelectAppearance(int32 Next)
{
    if (Next < 1 || Next > Appearances.Num()) return;
    const bool Changed = Appearance != Next;
    Appearance = Next;
    if (!TriedOutfit())
    {
        RestoreOutfit();
        return;
    }
    if (!Changed) return;
    for (int32 Slot : {Loot::Cloak,Loot::Torso,Loot::Hands,Loot::Feet})
    {
        const int32 Index = Worn(Slot);
        if (Index != INDEX_NONE && Items[Index].Outfit && !OriginalPiece(Slot))
            EquipOriginal(Slot);
    }
}

void UHeirSave::EquipOriginal(int32 Slot)
{
    if (Slot == Loot::Cloak && !HasOriginalCape())
    {
        TakeOff(Slot);
        DiscardPreviews(Items);
        return;
    }
    const int32 Index = Items.IndexOfByPredicate([this,Slot](const FHeirItem& Item) {
        return Item.Kind == Loot::Gear && Item.Type == Slot && Item.Outfit == Appearance;
    });
    ChooseGear({Original(Slot,Appearance),Index});
}

void UHeirSave::RestoreOutfit()
{
    if (!HasOutfit()) return;
    TriedOutfit() = true;
    TakeOff(Loot::Head);
    for (int32 Slot : {Loot::Cloak,Loot::Torso,Loot::Hands,Loot::Feet})
        EquipOriginal(Slot);
}

TArray<FGearChoice> UHeirSave::GearChoices(int32 Slot) const
{
    TArray<FGearChoice> Choices;
    if (Loot::Optional(Slot))
    {
        auto Empty = FHeirItem::From(Loot::FItem::Make(Slot,Loot::Nothing(Slot)));
        Empty.bWorn = Worn(Slot) == INDEX_NONE;
        Choices.Add({Empty});
    }
    // Preserve individual rolled copies. Add a catalog entry only for missing designs.
    auto AddDesign = [&](const FHeirItem& Design) {
        const int32 Before = Choices.Num();
        for (int32 I = 0; I < Items.Num(); ++I)
        {
            const auto& Item = Items[I];
            if (Item.Kind != Loot::Gear || Item.Type != Slot || Item.Base != Design.Base ||
                Item.Outfit != Design.Outfit) continue;
            Choices.Add({Item,I});
        }
        if (Before == Choices.Num()) Choices.Add({Design});
    };
    if (OutfitPart(Slot))
    {
        if (HasOutfit() && (Slot != Loot::Cloak || HasOriginalCape())) AddDesign(Original(Slot,Appearance));
        const int32 Index = Worn(Slot);
        if (Index != INDEX_NONE && Items[Index].Outfit && !OriginalPiece(Slot))
            AddDesign(Original(Slot,Items[Index].Outfit));
    }
    for (int32 Base = 0; Base < Loot::Bases[Slot]; ++Base)
    {
        if (Base == Loot::Nothing(Slot) || (Slot == Loot::Weapon && !Loot::Usable(Job,Base))) continue;
        AddDesign(FHeirItem::From(Loot::FItem::Make(Slot,Base)));
    }
    return Choices;
}

void UHeirSave::ChooseGear(FGearChoice Choice)
{
    const int32 Slot = Choice.Item.Type;
    if (Choice.Item.Base == Loot::Nothing(Slot)) TakeOff(Slot);
    else if (Choice.Owned != INDEX_NONE) Wear(Choice.Owned);
    else
    {
        Choice.Item.bCatalogPreview = true;
        Wear(Items.Add(Choice.Item));
    }
    DiscardPreviews(Items);
}

void UHeirSave::CycleGear(int32 Slot, int32 Direction)
{
    const auto Choices = GearChoices(Slot);
    const int32 Current = Choices.IndexOfByPredicate([](const FGearChoice& Choice) { return Choice.Item.bWorn; });
    ChooseGear(Choices[(Current+Direction+Choices.Num())%Choices.Num()]);
}

void UHeirSave::Wear(int32 Index)
{
    if (!Items.IsValidIndex(Index) || Items[Index].Kind != Loot::Gear) return;
    const int32 Slot = Items[Index].Type;
    if (Slot == Loot::Weapon && !Loot::Usable(Job,Items[Index].Base)) return;
    for (auto& Item : Items)
        if (Item.Kind == Loot::Gear && Item.Type == Slot) Item.bWorn = false;
    Items[Index].bWorn = true;
    Refit();
}

void UHeirSave::TakeOff(int32 Slot)
{
    const int32 Index = Worn(Slot);
    if (!Loot::Optional(Slot) || Index == INDEX_NONE) return;
    Items[Index].bWorn = false;
    Refit();
}

void UHeirSave::Outfit(int32 Slot, int32 Base)
{
    if (Base == Loot::Nothing(Slot))
    {
        TakeOff(Slot);
        return;
    }
    int32 Index = Items.IndexOfByPredicate([Slot,Base](const FHeirItem& Item) {
        return Item.Kind == Loot::Gear && Item.Type == Slot && Item.Base == Base && !Item.Outfit && Item.Rarity == Loot::Tier(Slot,Base);
    });
    if (Index == INDEX_NONE) Index = Items.Add(FHeirItem::From(Loot::FItem::Make(Slot,Base)));
    Wear(Index);
}

void UHeirSave::Add(const FHeirItem& Item)
{
    const auto Rule = Item.Rule();
    for (auto& Owned : Items)
        if (Owned.Rule().Stacks(Rule))
        {
            Owned.Count += Item.Count;
            return;
        }
    Items.Add_GetRef(Item).bWorn = false;
}

FHeirItem UHeirSave::Remove(int32 Index)
{
    if (!Items.IsValidIndex(Index) || Items[Index].bWorn)
    {
        FHeirItem Nothing;
        Nothing.Count = 0;
        return Nothing;
    }
    const FHeirItem Item = Items[Index];
    Items.RemoveAt(Index);
    return Item;
}

int32 UHeirSave::Count(int32 Kind, int32 Type) const
{
    int32 Total = 0;
    for (const auto& Item : Items)
        if (Item.Kind == Kind && Item.Type == Type) Total += Item.Count;
    return Total;
}

int32 UHeirSave::Carried() const
{
    int32 Total = 0;
    for (const auto& Item : Items) Total += Item.Rule().Weight();
    return Total;
}

bool ACyradilController::Save()
{
    if (UGameplayStatics::SaveGameToSlot(Look,Slot,0)) return true;
    Notice = TEXT("Could not save your inventory");
    NoticeTime = 3;
    return false;
}

void ACyradilController::Changed()
{
    Look->Refit();
    Health = FMath::Min(Health,Look->Effective().MaxHealth());
    Hero->Dress(*Look);
    Save();
    if (bInventory) ShowPanel(Inventory());
    else if (OpenBag != INDEX_NONE) ShowPanel(LootWindow());
}

void ACyradilController::DropLoot(Loot::ESource Source, int32 Level, FVector Where)
{
    Where += (Hero->GetActorLocation()-Where).GetSafeNormal2D()*55;
    Loot::FRandom Random(FMath::Rand32());
    const auto Drop = Loot::Roll(Source,Level,Look->Effective().Value[Training::Luck],Random);
    auto& Bag = Bags[PlaceBag(Where)];
    Bag.Gold = Drop.Gold;
    for (const auto& Item : Drop.Items) Bag.Items.Add(FHeirItem::From(Item));
    LightBag(Bag);
}

int32 ACyradilController::PlaceBag(FVector Where)
{
    FHitResult Floor;
    FCollisionQueryParams Query(NAME_None,false,Hero);
    for (auto& Wolf : Pack) Query.AddIgnoredActor(Wolf.Get());
    if (GetWorld()->LineTraceSingleByChannel(Floor,Where+FVector(0,0,60),Where-FVector(0,0,400),ECC_Visibility,Query))
        Where = Floor.ImpactPoint;
    FLootBag Bag;
    Bag.Position = Where;
    Bag.Mesh = Voxel::Add(Stage,TEXT("Bag"));
    Bag.Mesh->SetWorldLocation(Where);
    Bag.Mesh->SetWorldScale3D(FVector(1.35));
    Bag.Glow = NewObject<UPointLightComponent>(Stage->GetOwner());
    Bag.Glow->SetupAttachment(Stage);
    Bag.Glow->SetWorldLocation(Where+FVector(0,0,70));
    Bag.Glow->SetAttenuationRadius(220);
    Bag.Glow->SetIntensity(900);
    Bag.Glow->SetCastShadows(false);
    Bag.Glow->RegisterComponent();
    return Bags.Add(MoveTemp(Bag));
}

void ACyradilController::LightBag(FLootBag& Bag)
{
    int32 Best = INDEX_NONE;
    for (const auto& Item : Bag.Items)
        if (Item.Kind == Loot::Gear) Best = FMath::Max(Best,Item.Rarity);
    Bag.Glow->SetLightColor(Best == INDEX_NONE ? FLinearColor(1.f,.7f,.3f) : RarityColor(Best));
}

void ACyradilController::RemoveBag(int32 Id)
{
    Bags[Id].Mesh->DestroyComponent();
    Bags[Id].Glow->DestroyComponent();
    Bags.RemoveAt(Id);
    if (OpenBag == Id) ClosePanels();
    else if (OpenBag > Id) --OpenBag;
}

int32 ACyradilController::NearbyBag() const
{
    if (!Hero || Hero->bCreating) return INDEX_NONE;
    const FVector Feet = Hero->GetActorLocation()-FVector(0,0,100);
    int32 Best = INDEX_NONE;
    double Closest = Loot::BagReach;
    for (int32 I = 0; I < Bags.Num(); ++I)
    {
        const double Distance = FVector::Dist2D(Feet,Bags[I].Position);
        if (Distance < Closest && FMath::Abs(Feet.Z-Bags[I].Position.Z) < 200)
        {
            Closest = Distance;
            Best = I;
        }
    }
    return Best;
}

void ACyradilController::OpenLoot(int32 Id)
{
    auto& Bag = Bags[Id];
    bInventory = false;
    OpenBag = Id;
    if (Bag.Gold)
    {
        Look->Gold += Bag.Gold;
        Notice = FString::Printf(TEXT("+%d gold"),Bag.Gold);
        NoticeTime = 2;
        Bag.Gold = 0;
        Save();
    }
    if (Bag.Items.IsEmpty())
    {
        RemoveBag(Id);
        return;
    }
    Hero->GetCharacterMovement()->StopMovementImmediately();
    ShowPanel(LootWindow());
}

void ACyradilController::TakeLoot(int32 Item)
{
    if (!Bags.IsValidIndex(OpenBag)) return;
    auto& Bag = Bags[OpenBag];
    if (Item == INDEX_NONE)
    {
        for (const auto& Each : Bag.Items) Look->Add(Each);
        Bag.Items.Reset();
    }
    else if (Bag.Items.IsValidIndex(Item))
    {
        Look->Add(Bag.Items[Item]);
        Bag.Items.RemoveAt(Item);
    }
    if (Look->Burdened())
    {
        Notice = TEXT("Over-encumbered    ·    Drop items to move at full speed");
        NoticeTime = 3;
    }
    if (Bag.Items.IsEmpty()) RemoveBag(OpenBag);
    else LightBag(Bag);
    Changed();
}

void ACyradilController::DropItem(int32 Index)
{
    const FHeirItem Item = Look->Remove(Index);
    if (Item.Count <= 0) return;
    int32 Id = NearbyBag();
    if (Id == INDEX_NONE) Id = PlaceBag(Hero->GetActorLocation()-FVector(0,0,90)+Hero->GetActorForwardVector()*60);
    auto& Bag = Bags[Id];
    const auto Rule = Item.Rule();
    auto* Stack = Bag.Items.FindByPredicate([&Rule](const FHeirItem& Other) { return Other.Rule().Stacks(Rule); });
    if (Stack) Stack->Count += Item.Count;
    else Bag.Items.Add(Item);
    Bag.Age = 0;
    LightBag(Bag);
    Changed();
}

void ACyradilController::EquipItem(int32 Index)
{
    Look->Wear(Index);
    Changed();
}

void ACyradilController::Unequip(int32 Part)
{
    Look->TakeOff(Part);
    Changed();
}

void ACyradilController::Drink(int32 Potion)
{
    if (!Hero || Hero->bCreating) return;
    const int32 Max = Look->Effective().MaxHealth();
    if (PotionTime > 0)
        Notice = FString::Printf(TEXT("Potion ready in %.1f s"),PotionTime);
    else if (Potion == INDEX_NONE)
        Notice = Health >= Max ? TEXT("Already at full health") : TEXT("No health potions");
    else if (Health >= Max)
        Notice = TEXT("Already at full health");
    else
    {
        const int32 Index = Look->Items.IndexOfByPredicate([Potion](const FHeirItem& Item) {
            return Item.Kind == Loot::Potion && Item.Type == Potion;
        });
        if (Index == INDEX_NONE) return;
        if (--Look->Items[Index].Count <= 0) Look->Items.RemoveAt(Index);
        const int32 Before = Health;
        Health = FMath::Min(Max,Health+Loot::Heal(Potion,Max));
        PotionTime = Loot::PotionCooldown;
        Notice = FString::Printf(TEXT("%s    +%d HP"),UTF8_TO_TCHAR(Loot::PotionNames[Potion]),Health-Before);
        Changed();
    }
    NoticeTime = 2;
}

void ACyradilController::QuickDrink()
{
    Drink(Loot::ChoosePotion(Health,Look->Effective().MaxHealth(),
        {Look->Count(Loot::Potion,Loot::Minor),Look->Count(Loot::Potion,Loot::Greater)}));
}

void ACyradilController::ToggleInventory()
{
    if (!Hero || Hero->bCreating || Speaker != INDEX_NONE) return;
    if (bInventory || bSpellbook)
    {
        ClosePanels();
        return;
    }
    OpenBag = INDEX_NONE;
    bInventory = true;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    ShowPanel(Inventory());
}

void ACyradilController::ShowPanel(TSharedRef<SWidget> Panel)
{
    SetOverlay(SNew(SOverlay)
        + SOverlay::Slot()[Hud()]
        + SOverlay::Slot()
        [
            SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
            .BorderBackgroundColor(FLinearColor(0,0,0,(bInventory || bSpellbook) ? .65f : 0))
        ]
        + SOverlay::Slot()[Panel]);
    bShowMouseCursor = true;
    SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
}

void ACyradilController::ClosePanels()
{
    if (!Busy() || Speaker != INDEX_NONE) return;
    bSpellbook = false;
    bInventory = false;
    OpenBag = INDEX_NONE;
    bShowMouseCursor = false;
    SetOverlay(Hud());
    SetInputMode(FInputModeGameOnly());
    FSlateApplication::Get().SetAllUserFocusToGameViewport();
}

void ACyradilController::Back()
{
    if (Speaker != INDEX_NONE) LeaveConversation();
    else ClosePanels();
}

void ACyradilController::TickBags(float Delta)
{
    PotionTime = FMath::Max(0.f,PotionTime-Delta);
    const double Time = GetWorld()->GetTimeSeconds();
    for (int32 I = Bags.Num()-1; I >= 0; --I)
    {
        auto& Bag = Bags[I];
        if ((Bag.Age += Delta) >= Loot::BagSeconds)
        {
            RemoveBag(I);
            continue;
        }
        Bag.Mesh->SetWorldRotation(FRotator(0,Time*40+I*70,0));
        Bag.Glow->SetIntensity(700+300*FMath::Sin(Time*3+I));
    }
    const FVector Feet = Hero->GetActorLocation()-FVector(0,0,100);
    if (Bags.IsValidIndex(OpenBag) && FVector::Dist2D(Feet,Bags[OpenBag].Position) > Loot::BagReach*1.4) ClosePanels();
}
