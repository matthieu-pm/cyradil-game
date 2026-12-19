#include "Cyradil.h"
#include "WildWolf.h"
#include "ProceduralMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"

void UHeirSave::FitSpells()
{
    SpellCasts.SetNumZeroed(Spells::Classes*Spells::Count);
    for (int32& Count : SpellCasts) Count = FMath::Clamp(Count,0,Spells::Mastery[2]);
    SpellSlots.SetNumZeroed(Spells::Classes*Spells::Slots);
    for (int32 ClassId=0; ClassId<Spells::Classes; ++ClassId)
    {
        bool Used[Spells::Count]{};
        for (int32 Key=0; Key<Spells::Slots; ++Key)
        {
            int32& Id = SpellSlots[ClassId*Spells::Slots+Key];
            if (Id < 0 || Id >= Spells::Count || Used[Id])
            {
                Id = 0;
                while (Used[Id]) ++Id;
            }
            Used[Id] = true;
        }
    }
}

void UHeirSave::BindSpell(int32 Key, int32 Id)
{
    if (Key < 0 || Key >= Spells::Slots || !Spells::Available(Id,Level)) return;
    for (int32 I=0; I<Spells::Slots; ++I)
    {
        if (BoundSpell(I) != Id) continue;
        SpellSlots[Job*Spells::Slots+I] = BoundSpell(Key);
        break;
    }
    SpellSlots[Job*Spells::Slots+Key] = Id;
}

void ACyradilController::ToggleSpellbook()
{
    if (!Hero || Hero->bCreating || Dying>0 || Speaker!=INDEX_NONE) return;
    if (bSpellbook) { ClosePanels(); return; }
    if (Busy() || Target.Impact>0) return;
    bSpellbook = true;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    ShowPanel(Spellbook());
}

void ACyradilController::PrepareSpell(int32 Key)
{
    if (!bSpellbook || !Spells::Available(SelectedSpell,Look->Level)) return;
    Look->BindSpell(Key,SelectedSpell);
    Save();
    ShowPanel(Spellbook());
}

void ACyradilController::CastSlot(int32 Key)
{
    if (!Hero || Hero->bCreating || Busy() || Dying>0 || Target.Recovery>0) return;
    const int32 Job = Look->Job;
    const int32 Id = Look->BoundSpell(Key);
    const auto& Spell = Spells::Book[Job][Id];
    const int32 Rank = Spells::Rank(Look->CastCount(Id));
    const auto& R = Spell.Ranks[Rank];
    auto Fail = [this](const FString& Reason) {
        Notice = Reason;
        NoticeTime = 1.1f;
    };
    if (!Spells::Available(Id,Look->Level))
        return Fail(FString::Printf(TEXT("Unlocks at level %d"),Spells::Levels[Id]));
    if (Resources.Cooldown[Job][Id] > 0) return Fail(TEXT("Still cooling down"));
    if (Resources.Pool(Job) < Spell.Cost()) return Fail(Spells::Magic(Job) ? TEXT("Not enough mana") : TEXT("Not enough stamina"));
    const bool Personal = R.Shape == Spells::Self;
    if (Personal && R.Effect == Spells::Mend && Health >= Look->Effective().MaxHealth())
        return Fail(TEXT("Already at full health"));
    const FVector Here = Hero->GetActorLocation();
    FVector Aim = Here;
    int32 GoblinId = INDEX_NONE;
    AWildWolf* Wolf = nullptr;
    if (!Personal)
    {
        if (RoomIndex == 0)
        {
            GoblinId = ClosestTarget();
            if (GoblinId == INDEX_NONE && Target.Reset > 0) return Fail(TEXT("Dummy is resetting"));
            Aim = GoblinId == INDEX_NONE ? Dummy->GetComponentLocation() : Goblins[GoblinId].Position();
        }
        else if (RoomIndex == INDEX_NONE && (Wolf = NearestWolf())) Aim = Wolf->GetActorLocation();
        else return Fail(TEXT("No target nearby"));
        if (FVector::Dist2D(Aim,Here) > R.Reach) return Fail(TEXT("Move closer"));
    }
    const float Delay = Spell.Windup*.01f;
    const int32 Power = R.Damage(Look->Gear().Skill.Damage)*(100+Boons.Amount[Spells::Empower])/100;
    CastSkill = {Spell.Name,Power,float(R.Reach),Delay,Delay+.52f,Spell.Color};
    if (!Resources.Spend(Job,Id)) return;
    Casting = Id;
    CastRank = Rank;
    Shown = {Job,Id,Rank};
    AttackId = GoblinId;
    WolfTarget = Wolf;
    SpellPoint = Aim;
    Target.Attack(CastSkill,0.,false);
    if (!Personal) Hero->SetActorRotation((Aim-Here).GetSafeNormal2D().Rotation());
    Hero->StartAttack(CastSkill,Job*Spells::Count+Id);
    NoticeTime = 0;
}

void ACyradilController::DamageDummy(int32 Damage)
{
    Target.Health = FMath::Max(0,Target.Health-Damage);
    if (!Target.Health)
    {
        Target.Reset = 1.8f;
        DummyEffects = {};
    }
}

void ACyradilController::ResolveSpell()
{
    const auto& Spell = Spells::Book[Look->Job][Casting];
    const auto& R = Spell.Ranks[CastRank];
    const FVector Here = Hero->GetActorLocation();
    const bool Personal = R.Shape == Spells::Self;
    const bool DummyTarget = RoomIndex==0 && AttackId==INDEX_NONE;
    if (Personal) SpellPoint = Here;
    else if (WolfTarget) SpellPoint = WolfTarget->GetActorLocation();
    else if (!DummyTarget && Goblins.IsValidIndex(AttackId)) SpellPoint = Goblins[AttackId].Position();
    const FVector Axis = (SpellPoint-Here).GetSafeNormal2D();
    const auto Covers = [&](FVector Where, bool Primary) {
        if (Primary) return FVector::Dist2D(Here,Where) <= R.Reach;
        const FVector Gap = Where-Here;
        return R.Covers(Gap.X*Axis.X+Gap.Y*Axis.Y,Gap.X*Axis.Y-Gap.Y*Axis.X,FVector::Dist2D(SpellPoint,Where));
    };
    const int32 PreviousLevel = Look->Level;
    const int32 PreviousXp = Look->Xp;
    int32 Total = 0;
    int32 Hits = 0;
    auto Strike = [&](Spells::FStatus& Status, int32 HP, int32 MaxHP) {
        int32 Bonus = Status.Amount[Spells::Mark];
        if (R.Effect==Spells::Execute && HP*2<MaxHP) Bonus += R.Potency;
        const int32 Amount = CastSkill.Damage*(100+Bonus)/100;
        if (R.Effect >= Spells::Burn) Status.Apply(R,Amount);
        Total += FMath::Min(Amount,HP);
        ++Hits;
        return Amount;
    };
    if (!Personal && RoomIndex==0)
    {
        if (Target.Reset<=0 && Covers(Dummy->GetComponentLocation(),DummyTarget))
            DamageDummy(Strike(DummyEffects,Target.Health,100));
        for (int32 I=0; I<Goblins.Num(); ++I)
        {
            auto& Enemy = Goblins[I];
            const auto& Foe = Enemy.Fighter;
            if (Foe.Health && Covers(Enemy.Position(),I==AttackId) && ClearStrike(Enemy.Position()))
                DamageGoblin(I,Strike(Enemy.Ailments,Foe.Health,Foe.Attributes.Health));
        }
    }
    if (!Personal && RoomIndex==INDEX_NONE)
    {
        for (auto& Wolf : Pack)
        {
            const auto& Foe = Wolf->Combat;
            if (Foe.Health && Covers(Wolf->GetActorLocation(),Wolf==WolfTarget) && Wolf->CanSee(Hero))
                DamageWolf(Wolf,Strike(Wolf->Ailments,Foe.Health,Foe.Stats.Health));
        }
    }
    if (!Personal && !Hits)
    {
        Target.Flash = 0;
        Notice = TEXT("Missed");
        NoticeTime = 1;
        return;
    }
    if (R.Effect==Spells::Ward || R.Effect==Spells::Empower || R.Effect==Spells::Haste) Boons.Apply(R,0);
    const int32 Heal = R.Effect==Spells::Mend ? R.Potency : R.Effect==Spells::Leech ? Total*R.Potency/100 : 0;
    const int32 Gained = FMath::Min(Heal,Look->Effective().MaxHealth()-Health);
    Health += Gained;
    int32& Count = Look->SpellCasts[Look->Job*Spells::Count+Casting];
    if (RoomIndex==INDEX_NONE && (PreviousLevel!=Look->Level || PreviousXp!=Look->Xp))
    {
        Notice = CombatNote;
        NoticeTime = 3;
    }
    CombatNote = UTF8_TO_TCHAR(Spell.Name);
    if (Hits) CombatNote += FString::Printf(TEXT("   ·   %d damage"),Total);
    if (Hits>1) CombatNote += FString::Printf(TEXT(" to %d targets"),Hits);
    if (Gained) CombatNote += FString::Printf(TEXT("   ·   +%d HP"),Gained);
    if (Count < Spells::Mastery[2])
    {
        ++Count;
        if (Spells::Rank(Count) > CastRank) CombatNote += CastRank ? TEXT("   ·   Rank III!") : TEXT("   ·   Rank II!");
        Save();
    }
    NoteTime = 2;
}

void ACyradilController::ResetSpells()
{
    Casting = INDEX_NONE;
    Shown = {};
    Boons = {};
    DummyEffects = {};
    if (SpellMesh) SpellMesh->SetVisibility(false);
    for (auto& Enemy : Goblins) Enemy.Ailments = {};
    for (auto& Wolf : Pack) Wolf->Ailments = {};
}

void ACyradilController::TickSpells(float Delta)
{
    Boons.Tick(Delta);
    if (Hero->bCreating || Dying>0) return;
    if (RoomIndex==0)
    {
        if (const int32 Damage = DummyEffects.Tick(Delta)) DamageDummy(Damage);
        for (int32 I=0; I<Goblins.Num(); ++I)
        {
            auto& Foe = Goblins[I];
            if (!Foe.Fighter.Health) Foe.Ailments = {};
            if (const int32 Damage = Foe.Ailments.Tick(Delta)) DamageGoblin(I,Damage);
        }
    }
    else if (RoomIndex==INDEX_NONE)
    {
        for (auto& Wolf : Pack)
        {
            if (!Wolf->Combat.Health) Wolf->Ailments = {};
            if (const int32 Damage = Wolf->Ailments.Tick(Delta)) DamageWolf(Wolf,Damage);
        }
    }
}
