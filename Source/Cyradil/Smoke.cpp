#include "Cyradil.h"

#if !UE_BUILD_SHIPPING
#include "Kismet/GameplayStatics.h"
#include "WildWolf.h"
#include "UnrealClient.h"
#include "Engine/GameViewportClient.h"
#include "InputKeyEventArgs.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Widgets/Input/SButton.h"
#include "Components/PoseableMeshComponent.h"
#include "PackFx.h"

void ACyradilController::SmokeSpells(float Delta)
{
    SmokeTime += Delta;
    if (SmokeStep>=11 && FParse::Param(FCommandLine::Get(),TEXT("CyradilPackFx")))
    {
        // Each standalone effect in turn: play it, take three shots, stop the loops, check it frees itself.
        constexpr int32 Effects = int32(EPackFx::WindAura)+1;
        const int32 Index = (SmokeStep-11)/4;
        const int32 Phase = (SmokeStep-11)%4;
        const FVector Floor(60,320,26);
        if (SmokePack.IsValid() && SmokePack->Effect==EPackFx::Boulder && !SmokePack->IsStopped())
            SmokePack->SetActorLocation(Floor+FVector(-120+450*SmokeTime,0,90));
        if (Phase==0)
        {
            if (Index>0 && SmokeTime<2.4f) return;
            checkf(!SmokePack.IsValid(),TEXT("Effect %d did not free itself"),Index-1);
            if (Index==Effects)
            {
                UGameplayStatics::DeleteGameInSlot(Slot,0);
                UE_LOG(LogTemp,Display,TEXT("CYRADIL PACK FX PASS"));
                FPlatformMisc::RequestExit(false);
                return;
            }
            ResetSpells();
            Hero->Distance = 930;
            Hero->SetActorLocation(FVector(-260,320,103));
            const EPackFx Effect = EPackFx(Index);
            const FVector At = Effect==EPackFx::Boulder ? Floor+FVector(-120,0,90)
                             : Effect==EPackFx::WaterImpact ? Floor+FVector(0,0,150)
                             : Effect==EPackFx::WindAura ? FVector(-260,320,26) : Floor;
            SmokePack = ACyradilPackFx::Play(GetWorld(),Effect,At,FVector::ForwardVector,Effect==EPackFx::WindAura ? 1.3f : 1.6f);
            check(SmokePack.IsValid());
            SmokeTime = 0;
        }
        else
        {
            static constexpr float Shots[] = {0,.1f,.3f,.55f};
            if (SmokeTime<Shots[Phase]) return;
            check(SmokePack.IsValid());
            auto* Mesh = SmokePack->FindComponentByClass<UProceduralMeshComponent>();
            check(Mesh && Mesh->IsVisible() && Mesh->GetProcMeshSection(0) && !Mesh->GetProcMeshSection(0)->ProcVertexBuffer.IsEmpty());
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Pack%d_%d.png"),Index,Phase),true,false);
            if (Phase==3) SmokePack->Stop();
        }
        ++SmokeStep;
        return;
    }
    if (SmokeStep>=11 && FParse::Param(FCommandLine::Get(),TEXT("CyradilSpellGallery")))
    {
        int32 OnlyClass = INDEX_NONE;
        FParse::Value(FCommandLine::Get(),TEXT("SpellClass="),OnlyClass);
        const int32 Index = (SmokeStep-11)/3+(OnlyClass==INDEX_NONE ? 0 : OnlyClass*Spells::Count);
        const int32 Job = Index/Spells::Count;
        const int32 Id = Index%Spells::Count;
        const int32 Phase = (SmokeStep-11)%3;
        if (Job==Spells::Classes || (OnlyClass!=INDEX_NONE && Job!=OnlyClass))
        {
            UGameplayStatics::DeleteGameInSlot(Slot,0);
            UE_LOG(LogTemp,Display,TEXT("CYRADIL SPELL GALLERY PASS"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Phase==0)
        {
            if (SmokeTime<.42f) return;
            ResetSpells();
            Resources = {};
            Target = {};
            Health = 30;
            if (Id==0 || SmokeStep==11)
            {
                Look->ChangeClass(Job);
                Look->Outfit(Loot::Weapon,Training::ClassWeapons[Job][0]);
                Hero->Dress(*Look);
            }
            const auto& R = Spells::Book[Job][Id].Ranks[2];
            Hero->Distance = 930;
            Hero->SetActorLocation(FVector(R.Shape==Spells::Self ? -80 : 130-FMath::Min(330,R.Reach-25),320,103));
            Look->BindSpell(0,Id);
            SetOverlay(Hud());
            CastSlot(0);
            checkf(Casting==Id,TEXT("Gallery cast %d failed"),Index);
            SmokeTime = 0;
        }
        else
        {
            if (SmokeTime<(Phase==1 ? CastSkill.Delay*.57f : CastSkill.Delay+.2f)) return;
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Vfx%d_%02d.png"),Phase,Index),true,false);
            if (Phase==2) SmokeTime = 0;
        }
        ++SmokeStep;
        return;
    }
    if (SmokeStep>=11)
    {
        const int32 Job = (SmokeStep-11)/4;
        const int32 Phase = (SmokeStep-11)%4;
        if (Job==Spells::Classes)
        {
            UGameplayStatics::DeleteGameInSlot(Slot,0);
            UE_LOG(LogTemp,Display,TEXT("CYRADIL SPELLS PASS"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (SmokeTime<(Phase==3 ? CastSkill.Delay+.17f : .7f)) return;
        SmokeTime = 0;
        ++SmokeStep;
        if (Phase==0)
        {
            Target = {};
            ResetSpells();
            Resources = {};
            Look->ChangeClass(Job);
            Look->Outfit(Loot::Weapon,Training::ClassWeapons[Job][0]);
            Hero->Dress(*Look);
            Hero->SetActorLocation(FVector(Job==1 || Job==3 ? -40 : -180,320,103));
            Hero->Distance = 880;
            SelectedSpell = Job==0 ? 0 : Job==2 ? 11 : 1;
            Look->BindSpell(0,SelectedSpell);
            ToggleSpellbook();
        }
        if (Phase==1) FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("SpellBook%d.png"),Job),true,false);
        if (Phase==2)
        {
            ClosePanels();
            CastSlot(0);
            check(Casting==SelectedSpell);
        }
        if (Phase==3) FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("SpellHit%d.png"),Job),true,false);
        return;
    }
    if (SmokeTime < (SmokeStep==0 ? 4.f : SmokeStep==7 ? .41f : .85f)) return;
    SmokeTime = 0;
    auto Press = [this](const FKey& Key) {
        for (auto Event : {IE_Pressed,IE_Released})
            InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,
                FInputDeviceId::CreateFromInternalId(0),Key,Event,FPlatformTime::Cycles64()));
    };
    switch (SmokeStep++)
    {
    case 0:
        Look = NewObject<UHeirSave>(this);
        Look->Appearance = 2;
        Look->Job = Training::Mage;
        Look->StartKit();
        Look->RestoreOutfit();
        Look->SpellSlots.Reset();
        Look->Validate();
        Look->BindSpell(0,19);
        check(Look->BoundSpell(0)==0);
        Hero->Dress(*Look);
        EnterHall();
        Hero->Distance = 700;
        Hero->SetActorLocation(FVector(-40,300,103));
        Press(EKeys::K);
        break;
    case 1:
        check(bSpellbook && Busy());
        FScreenshotRequest::RequestScreenshot(TEXT("Spellbook.png"),true,false);
        break;
    case 2:
        Look->Level = 50;
        SelectedSpell = 0;
        Look->SpellCasts[0] = 9;
        Press(EKeys::Two);
        break;
    case 3:
        check(Look->BoundSpell(1)==0 && Look->BoundSpell(0)==1);
        FScreenshotRequest::RequestScreenshot(TEXT("SpellMastery.png"),true,false);
        break;
    case 4:
        Press(EKeys::K);
        break;
    case 5:
        check(!Busy());
        FScreenshotRequest::RequestScreenshot(TEXT("SpellBar.png"),true,false);
        break;
    case 6:
        Press(EKeys::Two);
        break;
    case 7:
        check(Casting==0 && Target.Health<100 && Resources.Mana<100 && Look->CastCount(0)==10);
        FScreenshotRequest::RequestScreenshot(TEXT("SpellCast.png"),true,false);
        break;
    case 8:
    {
        const auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->BoundSpell(1)==0 && Saved->CastCount(0)==10);
        CastSlot(1);
        check(Casting==INDEX_NONE && Resources.Cooldown[0][0]>0);
        TSet<uint32> Effects, SpellMotions;
        for (int32 Job=0; Job<Spells::Classes; ++Job)
        {
            Look->ChangeClass(Job);
            Look->Outfit(Loot::Weapon,Training::ClassWeapons[Job][0]);
            Hero->Dress(*Look);
            if (Job) check(Look->BoundSpell(0)==0 && Look->CastCount(0)==0);
            for (int32 Id=0; Id<Spells::Count; ++Id)
            for (int32 Rank=0; Rank<3; ++Rank)
            {
                const auto& R = Spells::Book[Job][Id].Ranks[Rank];
                Target = {};
                ResetSpells();
                Resources = {};
                Health = 30;
                Hero->SetActorLocation(FVector(30,320,103));
                Look->BindSpell(0,Id);
                Look->SpellCasts[Job*Spells::Count+Id] = Spells::Mastery[Rank];
                CastSlot(0);
                checkf(Casting==Id && CastRank==Rank,TEXT("Casting %d / %d / %d failed"),Job,Id,Rank);
                uint32 Signature = 0, MotionHash = 0;
                for (float Time : {.65f*CastSkill.Delay,CastSkill.Delay+.16f})
                {
                    const auto Before = Target;
                    Target.Advance(Time);
                    Hero->AnimateAttack(.1f,Target,CastSkill,SpellPoint,Job*Spells::Count+Id);
                    MotionHash = HashCombineFast(MotionHash,GetTypeHash(Hero->WeaponPoint()));
                    Shown.Clock = Time;
                    Shown.bAnchored = false;
                    RenderSpell();
                    static const TCHAR* Materials[] = {TEXT("M_Spell"),TEXT("M_SpellLight"),TEXT("M_SpellSolid")};
                    for (int32 Layer : {0,1,2})
                    {
                        const auto* Section = SpellMesh->GetProcMeshSection(Layer);
                        const auto* Material = SpellMesh->GetMaterial(Layer);
                        check(Material && Material->GetName()==Materials[Layer]);
                        if (!Layer)
                            checkf(SpellMesh->IsVisible() && Section && !Section->ProcVertexBuffer.IsEmpty(),
                                TEXT("No cartoon layer for %d / %d / %d at %.3f"),Job,Id,Rank,Time);
                        if (!Section) continue;
                        for (const auto& Vertex : Section->ProcVertexBuffer)
                        {
                            check(!Vertex.Position.ContainsNaN() && !Vertex.UV0.ContainsNaN() && !Vertex.UV1.ContainsNaN() &&
                                  !Vertex.UV2.ContainsNaN() && !Vertex.UV3.ContainsNaN());
                            checkf(FVector::Dist(Vertex.Position,Hero->GetActorLocation())<2500,
                                TEXT("Stray vertex for %d / %d / %d at %.3f"),Job,Id,Rank,Time);
                            if (!Layer) Signature = HashCombineFast(Signature,GetTypeHash(Vertex.Position));
                        }
                    }
                    Target = Before;
                }
                checkf(!Effects.Contains(Signature),TEXT("Duplicate geometry for %d / %d / %d"),Job,Id,Rank);
                Effects.Add(Signature);
                if (Rank==1)
                {
                    checkf(!SpellMotions.Contains(MotionHash),TEXT("Duplicate weapon path for class %d spell %d"),Job,Id);
                    SpellMotions.Add(MotionHash);
                }
                check(Target.Advance(1));
                ResolveSpell();
                check(Look->CastCount(Id)==FMath::Min(30,Spells::Mastery[Rank]+1));
                if (R.Shape!=Spells::Self) { check(Target.Health<100); }
                else if (R.Effect==Spells::Mend) { check(Health==30+R.Potency); }
                else { check(Boons.Amount[R.Effect]==R.Potency); }
            }
        }
        check(Look->BoundSpell(0)==19);
        Look->ChangeClass(Training::Mage);
        check(Look->CastCount(0)==30);
        Target = {};
        ResetSpells();
        Resources = {};
        Look->BindSpell(0,0);
        Hero->Dress(*Look);
        Hero->SetActorLocation(Goblins[0].Position()+FVector(-130,0,103));
        CastSlot(0);
        check(AttackId==0 && Casting==0);
        break;
    }
    case 9:
        check(Goblins[0].Fighter.Health<Goblins[0].Fighter.Attributes.Health);
        Travel(INDEX_NONE);
        check(Casting==INDEX_NONE && Pack.Num()>0);
        Hero->SetActorLocation(Pack[0]->GetActorLocation()+FVector(0,-320,80));
        Resources = {};
        CastSlot(0);
        check(WolfTarget==Pack[0] && Casting==0);
        break;
    case 10:
        check(Pack[0]->Combat.Health<Pack[0]->Combat.Stats.Health);
        Travel(0);
        break;
    }
}

void ACyradilController::Smoke(float Delta)
{
    if (FParse::Param(FCommandLine::Get(),TEXT("CostumeCheck"))) return SmokeCostumes(Delta);
    if (FParse::Param(FCommandLine::Get(),TEXT("BriarwellCheck"))) return SmokeBriarwell(Delta);
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilSpells")))
    {
        SmokeSpells(Delta);
        return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilGuildkeeper")))
    {
        SmokeGuildkeeper(Delta);
        return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilCombat")))
    {
        SmokeCombat(Delta);
        return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilWolves")))
    {
        SmokeWolves(Delta);
        return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilLoot")))
    {
        SmokeLoot(Delta);
        return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("CyradilAttacks")))
    {
        const int32 Id = SmokeStep/Training::AttackCount;
        const int32 Move = SmokeStep%Training::AttackCount;
        // The starters and legendary swords; the rest share their forms and are covered by the equipment pass.
        if (Id == Training::FirstLegendary+Training::LegendaryCount)
        {
            UE_LOG(LogTemp,Display,TEXT("CYRADIL ATTACKS PASS"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (SmokeTime == 0)
        {
            Target = {};
            Resources = {};
            if (Move == 0)
            {
                Look->Held = Id;
                Look->Job = Training::IsLegendary(Id) ? Training::Warrior : Id;
                check(Training::Equip(Look->Job,Id) == Id);
                Look->Hood = Look->Cloak = Id == 0 ? 1 : 0;
                Look->Coat = Id == 0 ? 1 : Training::Form(Id) == Training::Longsword ? 2 : 0;
                Hero->Dress(*Look);
                Hero->Distance = 690;
                Hero->bCreating = false;
                // Goblins stand closer than the dummy, so take them out of the way.
                for (auto& Enemy : Goblins) Enemy.Fighter.Health = 0;
                SetOverlay(Hud());
                const bool Melee = Training::Form(Id) == Training::Longsword || Id == Training::Dirk;
                Hero->SetActorLocation(Melee ? FVector(198,199,102) : FVector(241,62,102));
            }
            Attack();
            check(Target.Impact > 0);
            Hero->DrawWeapon(Move);
        }
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Basic%d%d_%04d.png"),Id,Move,FMath::RoundToInt(SmokeTime*1000)),true,false);
        SmokeTime += Delta;
        if (SmokeTime >= Look->Gear().Skill.Recovery)
        {
            check(Target.Health == 100-Look->Gear().Skill.Damage);
            SmokeTime = 0;
            ++SmokeStep;
        }
        return;
    }
    SmokeTime += Delta;
    auto SetBody = [this](int32 Rig) {
        constexpr int32 Appearances[] = {1,2,3,3,4,4};
        Look->Appearance = Appearances[Rig];
        Look->Body = Rig%2;
    };
    if (FParse::Param(FCommandLine::Get(),TEXT("GearGallery")))
    {
        if (SmokeTime < (SmokeStep ? .4f : 5.f)) return;
        SmokeTime = 0;
        const int32 Shot = SmokeStep / 2;
        if (Shot == 60)
        {
            UE_LOG(LogTemp,Display,TEXT("CYRADIL GALLERY PASS"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (SmokeStep++ % 2)
        {
            FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Gear%02d.png"),Shot),true,false);
            return;
        }
        SetBody(Shot%6);
        Look->Job = Training::Archer;
        Look->StartKit();
        if (Shot < 48)
        {
            const int32 Style = Shot < 36 ? Shot : (Shot-36)*3;
            const int32 Base = Style < 4 ? Style%3 : Style-1;
            for (int32 Part : {Loot::Torso,Loot::Hands,Loot::Feet}) Look->Outfit(Part,Base);
            Look->Outfit(Loot::Head,Style);
            Look->Outfit(Loot::Cloak,Style);
            Hero->PreviewYaw = Shot < 36 ? 15 : 160;
        }
        else
        {
            Look->RestoreOutfit();
            if (Shot < 54)
            {
                Look->Outfit(Loot::Hands,19);
                Look->Outfit(Loot::Feet,19);
                Look->Outfit(Loot::Cloak,21);
            }
            else Look->Outfit(Loot::Torso,12);
            Hero->PreviewYaw = -24;
        }
        Hero->Dress(*Look);
        Tab = EquipmentTab;
        SetOverlay(Creator());
        return;
    }
    if (SmokeStep == 10 && FParse::Param(FCommandLine::Get(),TEXT("CyradilFrames")))
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Run%04d.png"),FMath::RoundToInt(SmokeTime*1000)),true,false);
    if (FParse::Param(FCommandLine::Get(),TEXT("WaterFrames")) && SmokeStep>=37 && SmokeStep<51)
    {
        if (SmokeStep==44) Hero->Distance = 690;
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Water%02d_%04d.png"),SmokeStep,FMath::RoundToInt(SmokeTime*1000)),true,false);
    }
    if (SmokeTime < (SmokeStep == 0 ? 6.f : 1.f)) return;
    SmokeTime = 0;
    auto Key = [this](const FKey& Button, EInputEvent Event) {
        InputKey(FInputKeyEventArgs(GetWorld()->GetGameViewport()->Viewport,
            FInputDeviceId::CreateFromInternalId(0), Button, Event, FPlatformTime::Cycles64()));
    };
    if (Speaker != INDEX_NONE && SmokeStep%2==0)
    {
        Use();
        check(Line==1);
        Use();
        check(Line==2);
        Use();
        check(Speaker==INDEX_NONE);
    }
    auto CheckAppearance = [this] {
        auto* Skin = Hero->FindComponentByClass<UPoseableMeshComponent>();
        check(Skin);
        const bool Single = !Look->HasBodyVariants() && Look->OutfitModel()!=Look->AppearanceName();
        for (const TCHAR* Part : {TEXT("Body"),TEXT("Coat"),TEXT("Gloves"),TEXT("Boots"),TEXT("Cape")})
        {
            const int32 SlotIndex = Skin->GetMaterialIndex(FName(*(Look->OutfitModel()+Part)));
            const bool Present = Single ? FCString::Strcmp(Part,TEXT("Body")) == 0 :
                Look->HasOriginalCape() || FCString::Strcmp(Part,TEXT("Cape")) != 0;
            check((SlotIndex != INDEX_NONE) == Present);
            check(!Present || Skin->IsMaterialSectionShown(SlotIndex,0));
        }

        const auto* Model = CastChecked<USceneComponent>(Hero->GetDefaultSubobjectByName(TEXT("Model")));
        TArray<USceneComponent*> Children;
        Model->GetChildrenComponents(true,Children);
        int32 Parts = 0;
        for (auto* Child : Children)
            if (auto* Mesh = Cast<UProceduralMeshComponent>(Child))
            {
                check(Mesh->GetNumSections() > 0);
                ++Parts;
            }
        const int32 Kind = Training::Form(Look->Held);
        const bool Blade = Kind == Training::Longsword || Kind == Training::Dirk;
        // A blade has a sheath or glow. A bow has two strings.
        check(Parts == (Blade ? 2 : Kind == Training::Bow ? 3 : 1));
    };
    switch (SmokeStep++)
    {
    case 0:
        for (int32 Race = 0; Race < 5; ++Race)
        for (int32 Body = 0; Body < 2; ++Body)
        {
            auto* Old = NewObject<UHeirSave>(this);
            Old->StartKit();
            Old->Appearance = 0;
            Old->Race = Race;
            Old->Body = Body;
            Old->Gold = 73;
            Old->Level = 5;
            Old->Outfit(Loot::Torso,7);
            const int32 Count = Old->Items.Num();
            const int32 Weapon = Old->Held;
            Old->Validate();
            Old->SelectAppearance(Old->Appearance);
            const int32 Expected[] = {3,4,3,Body ? 1 : 2,4};
            check(Old->Appearance == Expected[Race] && Old->Body == Body);
            check(Old->Gold == 73 && Old->Level == 5 && Old->Held == Weapon && Old->Coat == 7 && Old->Items.Num() == Count);
        }
        if (FParse::Param(FCommandLine::Get(),TEXT("Ash")))
        {
            auto* Legacy = NewObject<UHeirSave>(this);
            Legacy->StartKit();
            Legacy->SelectAppearance(1);
            for (auto& Item : Legacy->Items)
            {
                Item.bEmberPiece = Item.Outfit == 1;
                Item.Outfit = 0;
                Item.bCatalogPreview = false;
            }
            Legacy->Validate();
            const int32 Count = Legacy->Items.Num();
            check(Legacy->OriginalPiece(Loot::Cloak));
            const int32 Weapon = Legacy->Held;
            for (int32 Next : {2,1,2,1})
            {
                Legacy->SelectAppearance(Next);
                check(Legacy->Held == Weapon && Legacy->Items.Num() == Count+(Next == 2 ? 4 : 0));
                for (int32 Part : {Loot::Cloak,Loot::Torso,Loot::Hands,Loot::Feet})
                {
                    check(Legacy->OriginalPiece(Part));
                    check(Legacy->Items[Legacy->Worn(Part)].Name().StartsWith(Legacy->AppearanceName()));
                }
            }
        }
        Look->EmberCostume = Look->AshCostume = 0;
        Look->Appearance = FParse::Param(FCommandLine::Get(),TEXT("Elf")) ? 4 :
            FParse::Param(FCommandLine::Get(),TEXT("Human")) ? 3 :
            FParse::Param(FCommandLine::Get(),TEXT("Ash")) ? 2 :
            FParse::Param(FCommandLine::Get(),TEXT("Ember")) ? 1 : 3;
        if (Look->HasBodyVariants()) Look->Body = FParse::Param(FCommandLine::Get(),TEXT("Female")) ? 1 : 0;
        Look->HeirName = TEXT("Rowan");
        Look->Job = 4;
        Look->StartKit();
        Look->RestoreOutfit();
        Look->Held = Training::Longsword;
        Look->Level = 1;
        Look->Xp = 40;
        Look->Stats = {0,0,Training::StartingPoints,0,0,0};
        Look->Validate();
        check(Look->Gear().Skill.Damage == (Training::FLoadout(4,Look->Hood,Look->Cloak,Look->Coat,Look->Gloves,Look->Boots,Training::Bow).Skill.Damage*115+50)/100);
        check(Look->Held == Training::Bow);
        Hero->Dress(*Look);
        SetOverlay(Creator());
        break;
    case 1:
        {
            auto* Skin = Hero->FindComponentByClass<UPoseableMeshComponent>();
            check(Skin && Skin->GetMaterial(0) && Skin->GetBoneIndex(TEXT("Head")) != INDEX_NONE);
            check(!Skin->GetBoneScaleByName(TEXT("Arm0"),EBoneSpaces::ComponentSpace).IsNearlyZero());
            check(!Skin->GetBoneScaleByName(TEXT("Arm1"),EBoneSpaces::ComponentSpace).IsNearlyZero());
            check(Skin->GetBoneIndex(TEXT("Portrait")) == INDEX_NONE);
        }
        FScreenshotRequest::RequestScreenshot(TEXT("Creator.png"),true,false);
        SmokeStep = 100;
        break;
    case 100:
        if (!Look->HasOriginalCape()) SmokeStep = 103;
        Hero->PreviewYaw = 180;
        Tab = EquipmentTab;
        SetOverlay(Creator());
        break;
    case 101:
    case 103:
    case 105:
    {
        CheckAppearance();
        const TCHAR* Shot = Look->OriginalPiece(Loot::Cloak) ? TEXT("Cape.png") :
            Look->Cloak == Training::NoCape ? TEXT("Bare.png") : TEXT("Mantle.png");
        FScreenshotRequest::RequestScreenshot(Look->AppearanceName()+Shot,true,false);
        break;
    }
    case 102:
        Look->CycleGear(Loot::Cloak,-1);
        check(Look->Cloak == Training::NoCape);
        Hero->Dress(*Look);
        SetOverlay(Creator());
        break;
    case 104:
        Look->CycleGear(Loot::Cloak,Look->HasOriginalCape() ? 3 : 2);
        check(Look->Cloak == 1);
        Hero->Dress(*Look);
        SetOverlay(Creator());
        break;
    case 106:
        Hero->PreviewYaw = 0;
        Look->CycleGear(Loot::Cloak,Look->HasOriginalCape() ? -3 : -2);
        Hero->Dress(*Look);
        SetOverlay(Creator());
        break;
    case 107:
        FScreenshotRequest::RequestScreenshot(Look->AppearanceName()+TEXT("Fitting.png"),true,false);
        break;
    case 108:
        Look->RestoreOutfit();
        Hero->Dress(*Look);
        SmokeStep = 2;
        break;
    case 2:
        checkf(Hero->IsWeaponStowed(),TEXT("Weapon drawn in creator"));
        Hero->PreviewYaw = 155;
        {
            const int32 Count = Look->Items.Num();
            for (int32 Part = 0; Part < Loot::SlotCount; ++Part)
            {
                const auto Choices = Look->GearChoices(Part);
                TSet<int32> Seen;
                for (int32 I=0; I<Choices.Num(); ++I)
                {
                    Look->CycleGear(Part,1);
                    const int32 Index = Look->Worn(Part);
                    if (Index != INDEX_NONE) Seen.Add(Look->Items[Index].Base);
                    check(Training::CanWield(Look->Job,Look->Held));
                    check(Look->Items.Num() <= Count+1);
                }
                for (int32 Base = 0; Base < Loot::Bases[Part]; ++Base)
                    if (Base != Loot::Nothing(Part) && (Part != Loot::Weapon || Loot::Usable(Look->Job,Base)))
                        check(Seen.Contains(Base));
            }
            check(Look->Items.Num() == Count);
            Look->ChangeClass(Training::Warrior);
            check(Training::CanWield(Look->Job,Look->Held));
            Look->ChangeClass(4);
            check(Look->Held == Training::Bow && Look->Items.Num() == Count);
            Look->RestoreOutfit();
            for (int32 Part = 0; Part < Loot::Weapon; ++Part)
            {
                const auto Choices = Look->GearChoices(Part);
                Look->ChooseGear(Choices[Choices.Num()-5]);
            }
            Hero->PreviewYaw = 18;
            Hero->Dress(*Look);
        }
        Tab = EquipmentTab;
        SetOverlay(Creator());
        break;
    case 3:
        {
            CheckAppearance();
            if (Look->HasBodyVariants())
            {
                const int32 Tunic = Look->Worn(Loot::Torso);
                for (int32 I=0; I<2; ++I)
                {
                    Look->Body = 1-Look->Body;
                    Hero->Dress(*Look);
                    CheckAppearance();
                    check(Look->Worn(Loot::Torso) == Tunic);
                }
            }
        }
        FScreenshotRequest::RequestScreenshot(TEXT("Equipment.png"),true,false);
        break;
    case 4:
        {
            Look->RestoreOutfit();
            Look->CycleGear(Loot::Feet,1);
            Look->CycleGear(Loot::Feet,1);
            Hero->Dress(*Look);
        }
        EnterHall();
        break;
    case 5:
    {
        const auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        checkf(Saved && Saved->Appearance == Look->Appearance && Saved->Job == 4 && Saved->HeirName == TEXT("Rowan") &&
            Saved->Stats[Training::Agility] == Training::StartingPoints && Saved->Xp == 40,TEXT("Save failed"));
        {
            check(Saved->OriginalPiece(Loot::Torso) && Saved->Body == Look->Body);
            check(Saved->HasOriginalCape() ? Saved->OriginalPiece(Loot::Cloak) : Saved->Cloak == Training::NoCape);
            check(Saved->Boots == 1 && !Saved->OriginalPiece(Loot::Feet));
            check(Saved->Items.Num() == Look->Items.Num() && Saved->Items.Num() == (Saved->HasOriginalCape() ? 8 : 7));
            check(!Saved->Items.ContainsByPredicate([](const FHeirItem& Item) { return Item.bCatalogPreview; }));
        }
        CheckAppearance();
        checkf(Health == Training::BaseHealth,TEXT("Health not restored"));
        checkf(!Hero->bCreating && Hero->GetActorLocation().Z > 90,TEXT("Spawn failed"));
        if (FParse::Param(FCommandLine::Get(),TEXT("ZoomCheck")))
        {
            Zoom(1);
            Zoom(-1);
            check(FMath::IsNearlyEqual(Hero->Distance,1060.f,.001f));
            Zoom(100);
            SmokeStep = 110;
            break;
        }
        FScreenshotRequest::RequestScreenshot(TEXT("Hall.png"),true,false);
        Key(EKeys::Up,IE_Pressed);
        Key(EKeys::MouseWheelAxis,IE_Axis);
        break;
    }
    case 110:
        check(Hero->Distance == 230);
        FScreenshotRequest::RequestScreenshot(TEXT("ZoomClose.png"),true,false);
        break;
    case 111:
        Zoom(-100);
        break;
    case 112:
        check(Hero->Distance == 4500);
        FScreenshotRequest::RequestScreenshot(TEXT("ZoomHall.png"),true,false);
        break;
    case 113:
        Travel(INDEX_NONE);
        Zoom(-100);
        break;
    case 114:
        check(Hero->Distance == 9300);
        FScreenshotRequest::RequestScreenshot(TEXT("ZoomVillage.png"),true,false);
        break;
    case 115:
        Zoom(100);
        break;
    case 116:
        check(Hero->Distance == 230);
        FScreenshotRequest::RequestScreenshot(TEXT("ZoomOutside.png"),true,false);
        break;
    case 117:
        UE_LOG(LogTemp,Display,TEXT("CYRADIL ZOOM PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    case 6:
        Key(EKeys::Up,IE_Released);
        UE_LOG(LogTemp, Display, TEXT("Test position %s, camera %.2f"), *Hero->GetActorLocation().ToString(),Hero->Distance);
        checkf(Hero->GetActorLocation().X > -200 && Hero->Distance == 980,TEXT("Movement failed"));
        checkf(Hero->IsWeaponStowed(),TEXT("Weapon drawn while walking"));
        Key(EKeys::SpaceBar,IE_Pressed);
        break;
    case 7:
        Key(EKeys::SpaceBar,IE_Released);
        checkf(Target.Health == 100-Look->Gear().Skill.Damage,TEXT("Attack failed"));
        checkf(!Hero->IsWeaponStowed(),TEXT("Attack failed to draw weapon"));
        {
            auto* Skin = Hero->FindComponentByClass<UPoseableMeshComponent>();
            check(Skin);
            check(!Skin->GetBoneScaleByName(TEXT("Arm1"),EBoneSpaces::ComponentSpace).IsNearlyZero());
            check(!Skin->GetBoneScaleByName(TEXT("Arm0"),EBoneSpaces::ComponentSpace).IsNearlyZero());
        }
        FScreenshotRequest::RequestScreenshot(TEXT("Attack.png"),true,false);
        Key(EKeys::LeftMouseButton,IE_Pressed);
        break;
    case 8:
        Key(EKeys::LeftMouseButton,IE_Released);
        checkf(Target.Health == 100-2*Look->Gear().Skill.Damage && !Hero->IsWeaponStowed(),TEXT("Chained attack failed"));
        break;
    case 9:
        checkf(Hero->IsWeaponStowed(),TEXT("Weapon did not return to scabbard"));
        Hero->Distance = 690;
        Key(EKeys::LeftShift,IE_Pressed);
        Key(EKeys::Left,IE_Pressed);
        break;
    case 10:
        check(Resources.Stamina<90);
        checkf(Hero->GetVelocity().Y < -400 && Hero->IsWeaponStowed(),TEXT("Stowed sprint failed"));
        FScreenshotRequest::RequestScreenshot(TEXT("Sprint.png"),true,false);
        Key(EKeys::Left,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        break;
    case 11:
        Key(EKeys::Down,IE_Pressed);
        Key(EKeys::Right,IE_Pressed);
        break;
    case 12:
        checkf(Hero->GetVelocity().X < -100 && Hero->GetVelocity().Y > 100,TEXT("Diagonal movement failed"));
        Key(EKeys::Down,IE_Released);
        Key(EKeys::Right,IE_Released);
        Key(EKeys::C,IE_Pressed);
        break;
    case 13:
        Key(EKeys::C,IE_Released);
        for (int32 I = 0; I < Training::FirstLegendary+Training::LegendaryCount; ++I)
        {
            Look->Hood = I < 6 ? Training::NoHead : I%3;
            Look->Cloak = I%4;
            Look->Held = I;
            Look->Coat = Look->Boots = Look->Gloves = I%3;
            Look->Body = I%2;
            Look->Job = Training::IsLegendary(I) ? Training::Warrior : I;
            Hero->Dress(*Look);
            check(Hero->IsWeaponStowed());
            TArray<FVector> Contacts;
            for (int32 Variant = 0; Variant < Training::AttackCount; ++Variant)
            {
                Hero->DrawWeapon(Variant);
                for (int32 Frame = 0; Frame <= 32; ++Frame)
                {
                    Hero->Animate(1.f/60,Frame/16.f);
                    const FVector Point = Hero->WeaponPoint();
                    check(!Point.ContainsNaN() && !Hero->IsWeaponStowed());
                    if (Frame == 16)
                    {
                        for (const auto& Prev : Contacts) check(!Point.Equals(Prev,.1));
                        Contacts.Add(Point);
                    }
                }
            }
            for (int32 Frame = 0; Frame < 120; ++Frame) Hero->Animate(1.f/60,2);
            checkf(Hero->IsWeaponStowed(),TEXT("Weapon %d failed to stow"),Look->Held);
            const auto* Model = CastChecked<USceneComponent>(Hero->GetDefaultSubobjectByName(TEXT("Model")));
            checkf(FMath::IsNearlyEqual(Model->GetComponentScale().Z, 1.0), TEXT("Unexpected height scale for %s"), *Look->OutfitModel());
        }
        {
            const auto Owned = Look->Items;
            const int32 Previous = Look->Appearance;
            const int32 Body = Look->Body;
            constexpr int32 Combinations = 6 * Training::HeadCount;
            static_assert(Combinations >= Training::WeaponCount);
            for (int32 Set = 0; Set < Combinations; ++Set)
            {
                SetBody(Set/Training::HeadCount);
                const int32 I = Set%Training::WeaponCount;
                Look->Job = Training::Form(I);
                const int32 Pieces[Loot::SlotCount] = {Set%Training::HeadCount,Set%Training::CapeCount,Set%Training::TorsoCount,
                    Set%Training::HandsCount,Set%Training::FeetCount,I};
                for (int32 Part = 0; Part < Loot::SlotCount; ++Part) Look->Outfit(Part,Pieces[Part]);
                check(Look->Held == I && Look->Hood == Pieces[Loot::Head] && Look->Coat == Pieces[Loot::Torso]);
                Hero->Dress(*Look);
                CheckAppearance();
                Hero->DrawWeapon(I%Training::AttackCount);
                for (int32 Frame = 0; Frame <= 32; ++Frame) Hero->Animate(1.f/60,Frame/16.f);
                check(!Hero->WeaponPoint().ContainsNaN());
                for (int32 Frame = 0; Frame < 120; ++Frame) Hero->Animate(1.f/60,2);
                checkf(Hero->IsWeaponStowed(),TEXT("Weapon %d failed to stow"),I);
            }
            Look->Appearance = Previous;
            Look->Body = Body;
            Look->Items = Owned;
            Look->Refit();
        }
        check(Hero->bCreating && Target.Health == 100);
        if (FParse::Param(FCommandLine::Get(),TEXT("OutfitCheck")))
        {
            UE_LOG(LogTemp,Display,TEXT("CYRADIL OUTFIT PASS"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        // Continue as the archer the loop ended with before legendary swords joined it.
        Look->Job = Training::Archer;
        Look->Held = Training::Bow;
        Look->Boots = Look->Gloves = 1;
        Look->Body = 0;
        Look->Hood = Look->Cloak = Look->Coat = 0;
        Hero->Dress(*Look);
        Hero->Distance = 1060;
        EnterHall();
        Key(EKeys::Up,IE_Pressed);
        Key(EKeys::LeftShift,IE_Pressed);
        break;
    case 14:
        break;
    case 15:
        Key(EKeys::Up,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        check(NearbyDoor()==0);
        FScreenshotRequest::RequestScreenshot(TEXT("Threshold.png"),true,false);
        Key(EKeys::E,IE_Pressed);
        break;
    case 16:
        Key(EKeys::E,IE_Released);
        check(RoomIndex == INDEX_NONE && Family.Num()==4);
        check(Hero->GetActorLocation().Z>90 && Hero->IsWeaponStowed());
        Key(EKeys::SpaceBar,IE_Pressed);
        Key(EKeys::SpaceBar,IE_Released);
        FScreenshotRequest::RequestScreenshot(TEXT("Briarwell.png"),true,false);
        Key(EKeys::Down,IE_Pressed);
        break;
    case 17:
        check(!Hero->IsWeaponStowed() && !Target.HasTarget && Target.Health==100);
        Key(EKeys::Down,IE_Released);
        Hero->Distance = 1500;
        break;
    case 18:
        check(Hero->GetActorLocation().X < Square.X+2100);
        check(Hero->IsWeaponStowed());
        Key(EKeys::R,IE_Pressed);
        Key(EKeys::R,IE_Released);
        FScreenshotRequest::RequestScreenshot(TEXT("VillageWide.png"),true,false);
        break;
    case 19:
        Hero->SetActorLocation(Square+FVector(-380,36,103));
        Hero->Distance = 1060;
        break;
    case 20:
        check(!Hero->IsWeaponStowed() && Target.Recovery==0);
        FScreenshotRequest::RequestScreenshot(TEXT("Well.png"),true,false);
        break;
    case 21:
        check(Family[0]->GetActorLocation().X>Square.X+400);
        check(Family[1]->GetActorLocation().X>Square.X-100);
        check(Family[2]->GetActorLocation().Y>-2460);
        [[fallthrough]];
    case 23: case 25: case 27:
    {
        if (RoomIndex != INDEX_NONE) Use();
        check(RoomIndex==INDEX_NONE);
        const int32 Id = (SmokeStep-20)/2;
        const FVector Thresholds[] = {{1153,-1840,103},{1773,1540,103},{-298,-2330,103},{-1390,2050,103}};
        Hero->SetActorLocation(Square+FVector(-174,0,0)+Thresholds[Id-1]);
        checkf(NearbyDoor()==Id,TEXT("Missing exterior %d"),Id);
        Use();
        break;
    }
    case 22: case 24: case 26: case 28:
        check(RoomIndex == (SmokeStep-21)/2 && NearbyDoor()==RoomIndex && Hero->GetActorLocation().Z>90);
        check(!Hero->IsWeaponStowed());
        Attack();
        check(Target.Impact>0 && !Target.HasTarget);
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Interior%d.png"),RoomIndex),true,false);
        break;
    case 29:
        check(Target.Health==100 && !Target.Flash && !Hero->IsWeaponStowed());
        Key(EKeys::R,IE_Pressed);
        Key(EKeys::R,IE_Released);
        Use();
        check(RoomIndex==INDEX_NONE);
        break;
    case 30: case 32: case 34:
    {
        const int32 Id = (SmokeStep-31)/2;
        const FVector Offset = Id==0 ? FVector(0,132,0) : FVector(-116,0,0);
        Hero->SetActorLocation(Family[Id]->GetActorLocation()+Offset);
        check(NearbyVillager()==Id);
        Use();
        check(Speaker==Id);
        break;
    }
    case 31: case 33: case 35:
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Family%d.png"),Speaker),true,false);
        break;
    case 36:
        check(Plots.Num()==Briar::West && Crowns.Num()==4);
        check(Water && WaterLevel==-78 && Droplets.Num()==24);
        for (int Id=0; Id<Briar::Parcels; ++Id)
        {
            const FBox& Plot=Plots[Id];
            FHitResult Hit;
            const auto Ground = Square+Plot.GetCenter();
            check(GetWorld()->LineTraceSingleByChannel(Hit,Ground+FVector(0,0,350),Ground-FVector(0,0,50),ECC_Visibility));
            checkf(FMath::Abs(Hit.Location.Z-Ground.Z)<1,TEXT("Plot height mismatch %s hit %s on %s"),*Ground.ToString(),*Hit.Location.ToString(),*GetNameSafe(Hit.GetComponent()));
        }
        Hero->SetActorLocation(Square+FVector(635,2450,103));
        Hero->Distance = 1500;
        Key(EKeys::Right,IE_Pressed);
        Key(EKeys::LeftShift,IE_Pressed);
        break;
    case 39:
        UE_LOG(LogTemp,Display,TEXT("CYRADIL bridge %s"),*(Hero->GetActorLocation()-Square).ToString());
        check(Hero->GetActorLocation().Z>170);
        FScreenshotRequest::RequestScreenshot(TEXT("StoneBridge.png"),true,false);
        break;
    case 42:
        Key(EKeys::Right,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        check(Hero->GetActorLocation().Y>4770 && SplashCount==0);
        FScreenshotRequest::RequestScreenshot(TEXT("Orchard.png"),true,false);
        break;
    case 43: case 47: case 51: case 55:
    {
        constexpr int32 Fords[][2]={{-13100,4400},{-5400,3300},{6700,4400},{13700,3600}};
        const auto& Ford = Fords[(SmokeStep-44)/4];
        Resources = {};
        Hero->SetActorLocation(Square+FVector(Ford[0],Ford[1]-850,103));
        Key(EKeys::Right,IE_Pressed);
        Key(EKeys::LeftShift,IE_Pressed);
        break;
    }
    case 45: case 49: case 53: case 57:
        check(Hero->GetActorLocation().Z<35);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL WAKE %d"),SplashCount);
        check(SplashCount>0);
        check(GetWorld()->GetTimeSeconds()-Splashes[(SplashCount-1)%UE_ARRAY_COUNT(Splashes)].Start<.5f);
        check(Droplets.ContainsByPredicate([](const auto& Drop) { return Drop->IsVisible(); }));
        if (SmokeStep==50) FScreenshotRequest::RequestScreenshot(TEXT("Ford.png"),true,false);
        break;
    case 46: case 50: case 54: case 58:
        Key(EKeys::Right,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        check(Hero->GetActorLocation().Z>60 && Hero->GetCharacterMovement()->IsMovingOnGround());
        break;
    case 59:
        Hero->SetActorLocation(Square+FVector(0,3000,103));
        Key(EKeys::Right,IE_Pressed);
        Key(EKeys::LeftShift,IE_Pressed);
        break;
    case 61:
        Key(EKeys::Right,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        check(Hero->GetActorLocation().Y<3400);
        check(!Droplets.ContainsByPredicate([](const auto& Drop) { return Drop->IsVisible(); }));
        Hero->GetCharacterMovement()->StopMovementImmediately();
        Hero->SetActorLocation(Square+Plots[5].GetCenter()+FVector(0,0,103));
        break;
    case 62:
        check(CurrentPlot()==5 && Prompt().Contains(TEXT("12 × 12 m")));
        FScreenshotRequest::RequestScreenshot(TEXT("HillPlot.png"),true,false);
        break;
    case 63:
        Resources = {};
        Hero->SetActorLocation(Square+FVector(8800,-12700,718));
        Key(EKeys::Up,IE_Pressed);
        Key(EKeys::LeftShift,IE_Pressed);
        break;
    case 67:
        Key(EKeys::Up,IE_Released);
        Key(EKeys::LeftShift,IE_Released);
        check(Hero->GetActorLocation().Z>1120 && Hero->GetCharacterMovement()->IsMovingOnGround());
        Hero->GetCharacterMovement()->StopMovementImmediately();
        FScreenshotRequest::RequestScreenshot(TEXT("Farmland.png"),true,false);
        break;
    case 68:
        Hero->SetActorLocation(Square+FVector(1400,5100,155));
        Key(EKeys::Right,IE_Pressed);
        break;
    case 69:
        Key(EKeys::Right,IE_Released);
        check(Hero->GetActorLocation().Y>5230 && Hero->GetCharacterMovement()->IsMovingOnGround());
        Hero->SetActorLocation(Square+FVector(3640,-500,103));
        break;
    case 70:
        check(!Buildings[0]->IsVisible());
        FScreenshotRequest::RequestScreenshot(TEXT("BehindHall.png"),true,false);
        break;
    case 71:
        check(CurrentPlot()==INDEX_NONE);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL HILLS PASS"));
        Hero->SetActorLocation(Square+FVector(-1800,-845,103));
        Hero->Distance = 1110;
        break;
    case 72:
        check(Hero->GetCharacterMovement()->IsMovingOnGround());
        FScreenshotRequest::RequestScreenshot(TEXT("MarketWalk.png"),true,false);
        break;
    case 73:
        Hero->SetActorLocation(Square+FVector(-2260,-1560,103));
        Hero->Distance = 1500;
        break;
    case 74:
        FScreenshotRequest::RequestScreenshot(TEXT("TownHall.png"),true,false);
        Key(EKeys::Up,IE_Pressed);
        break;
    case 75:
        Key(EKeys::Up,IE_Released);
        Hero->GetCharacterMovement()->StopMovementImmediately();
        check(NearbyDoor()==5 && Hero->GetActorLocation().Z>129);
        check(Prompt()==TEXT("E   Enter Town hall"));
        Hero->SetActorLocation(Square+FVector(-2115,-1810,123));
        break;
    case 76:
        check(NearbyDoor()==INDEX_NONE && NearbyVillager()==3);
        check(Prompt()==TEXT("E   Talk to Mayor Alden"));
        Use();
        check(Speaker==3 && Line==0);
        break;
    case 77:
        check(Family[3]->bTalking);
        FScreenshotRequest::RequestScreenshot(TEXT("Mayor.png"),true,false);
        break;
    case 78:
        check(Speaker==INDEX_NONE);
        Hero->SetActorLocation(Square+FVector(-2025,-1560,133));
        Use();
        break;
    case 79:
        check(RoomIndex==5 && NearbyDoor()==5 && !Hero->bOutside);
        Hero->SetActorLocation(Square+FVector(-32100,12800,103));
        Hero->Distance = 1500;
        break;
    case 80:
        check(Hero->GetCharacterMovement()->IsMovingOnGround() && NearbyDoor()==INDEX_NONE);
        FScreenshotRequest::RequestScreenshot(TEXT("Council.png"),true,false);
        break;
    case 81:
        Hero->SetActorLocation(Inside(5)+FVector(-220,0,103));
        Use();
        break;
    case 82:
        check(RoomIndex==INDEX_NONE && NearbyDoor()==5 && Hero->GetActorLocation().Z>129);
        check(FVector::Dist2D(Family[3]->GetActorLocation(),Square+FVector(-1990,-1870,0))<5);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL TOWN HALL PASS"));
        Hero->SetActorLocation(Square+FVector(2278,-500,103));
        Use();
        break;
    case 83:
        check(RoomIndex==0 && !Hero->bOutside && Hero->IsWeaponStowed());
        check(Hero->GetActorLocation().Z>90 && Hero->GetActorLocation().X<600);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL VILLAGE PASS"));
        check(!NearMissionBoard());
        Hero->SetActorLocation(FVector(395,-400,103));
        break;
    case 84:
        check(Prompt()==TEXT("E   Inspect mission board"));
        Key(EKeys::E,IE_Pressed);
        break;
    case 85:
        Key(EKeys::E,IE_Released);
        check(bBoard && Busy());
        FScreenshotRequest::RequestScreenshot(TEXT("MissionBoard.png"),true,false);
        break;
    case 86:
        Back();
        Key(EKeys::M,IE_Pressed);
        break;
    case 87:
        Key(EKeys::M,IE_Released);
        check(bWorldMap && Busy());
        Use();
        check(bWorldMap && RoomIndex==0);
        FScreenshotRequest::RequestScreenshot(TEXT("WorldMap.png"),true,false);
        break;
    case 88:
        Key(EKeys::Escape,IE_Pressed);
        break;
    case 89:
        Key(EKeys::Escape,IE_Released);
        check(!bWorldMap && !Busy());
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp, Display, TEXT("CYRADIL SMOKE PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}

void ACyradilController::SmokeWolves(float Delta)
{
    SmokeTime = Dying > 0 ? 0 : SmokeTime+Delta;
    if (SmokeTime < (SmokeStep==0 ? 3.f : 1.f)) return;
    SmokeTime = 0;
    switch (SmokeStep++)
    {
    case 0:
        Look = NewObject<UHeirSave>(this);
        Look->Validate();
        Hero->Dress(*Look);
        EnterHall();
        Travel(INDEX_NONE);
        check(Pack.Num()==3);
        Hero->SetActorLocation(Pack[0]->GetActorLocation()+FVector(0,-480,100));
        Hero->Distance = 690;
        break;
    case 1:
        check(WolfTarget==Pack[0] && Health==100 && !WolfTarget->Combat.Engaged);
        check(WolfTarget->Combat.Health==50 && Look->Gear().Skill.Damage==32);
        FScreenshotRequest::RequestScreenshot(TEXT("Timber.png"),true,false);
        Attack();
        check(Target.Impact>0);
        break;
    case 2:
        check(Pack[0]->Combat.Health==18 && Pack[0]->Combat.Engaged);
        check(!Pack[1]->Combat.Engaged && !Pack[2]->Combat.Engaged);
        FScreenshotRequest::RequestScreenshot(TEXT("WolfChase.png"),true,false);
        break;
    case 4:
        check(Health==93 && Look->Xp==0);
        Attack();
        break;
    case 5:
        check(!Pack[0]->Combat.Health && Look->Xp==30);
        FScreenshotRequest::RequestScreenshot(TEXT("WolfKill.png"),true,false);
        break;
    case 6:
        Hero->SetActorLocation(Pack[2]->GetActorLocation()+FVector(0,350,100));
        break;
    case 7:
        check(WolfTarget==Pack[2] && WolfTarget->Combat.Health==120 && Health==93);
        FScreenshotRequest::RequestScreenshot(TEXT("Brindle.png"),true,false);
        Attack();
        break;
    case 9:
        check(Health==80 && WolfTarget==Pack[2]);
        Attack();
        break;
    case 10: case 11:
        Attack();
        break;
    case 12:
    {
        check(!Pack[2]->Combat.Health && Look->Level==2 && Look->Xp==80);
        const auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->Level==2 && Saved->Xp==80);
        FScreenshotRequest::RequestScreenshot(TEXT("WolfLevel.png"),true,false);
        break;
    }
    case 13:
        Health = 1;
        Hero->SetActorLocation(Pack[1]->GetActorLocation()+FVector(0,220,100));
        break;
    case 14:
        check(WolfTarget==Pack[1]);
        Attack();
        break;
    case 17:
        check(RoomIndex==0 && !Hero->bOutside && Health==100 && Look->Level==2 && Look->Xp==80);
        check(!WolfTarget && !Pack[1]->Combat.Engaged && Pack[1]->Combat.Health==70);
        FScreenshotRequest::RequestScreenshot(TEXT("WolfDefeat.png"),true,false);
        break;
    case 30:
        check(!Pack[0]->Combat.Health && !Pack[2]->Combat.Health);
        break;
    case 36:
        check(Pack[0]->Combat.Health>0 && !Pack[2]->Combat.Health);
        break;
    case 43:
        check(Pack[2]->Combat.Health>=120 && Pack[2]->Combat.Stats.Level<=7);
        check(!Pack[2]->IsHidden() && Pack[2]->GetActorEnableCollision());
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL WOLVES PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}

void ACyradilController::SmokeCombat(float Delta)
{
    check(Goblins.Num()==3);
    auto& Thorn = Goblins[0];
    auto& Bog = Goblins[1];
    auto& Elite = Goblins[2];
    if (Dying > 0 && Dying <= .8f && Dying+Delta > .8f)
        FScreenshotRequest::RequestScreenshot(TEXT("CombatFall.png"),true,false);
    // Hold the script while the heir falls; steps resume a second after they wake.
    SmokeTime = Dying > 0 ? 0 : SmokeTime+Delta;
    if (SmokeTime < (SmokeStep == 0 ? 2.f : 1.f)) return;
    SmokeTime = 0;
    switch (SmokeStep++)
    {
    case 0:
        Look->Job = Training::Bow;
        Look->Level = 1;
        Look->Xp = 85;
        Look->Stats = {2,0,0,0,0,0};
        for (int32 Part = 0; Part < Loot::SlotCount; ++Part)
            Look->Outfit(Part,Part == Loot::Weapon ? Training::Bow : 0);
        Look->Validate();
        check(Look->Hood == 0 && Look->Cloak == 0 && Look->Held == Training::Bow);
        Hero->Dress(*Look);
        EnterHall();
        Hero->Distance = 1350;
        check(Health == 110 && RoomIndex == 0);
        for (auto& Enemy : Goblins)
        {
            const auto& F = Enemy.Fighter;
            check(F.Attributes.Level >= Goblin::Minimum(F.Kind) && F.Attributes.Level <= Goblin::Maximum(F.Kind));
            check(Enemy.Model.Pivot->IsVisible());
        }
        break;
    case 1:
        FScreenshotRequest::RequestScreenshot(TEXT("CombatHall.png"),true,false);
        Hero->SetActorLocation(FVector(-660,430,103));
        Target.Reset = .1f;
        Attack();
        check(Target.Impact>0 && !Target.HasTarget && Hero->GetActorForwardVector().X<-.99);
        break;
    case 2:
        check(Target.Health==100 && !Target.Flash && !Hero->IsWeaponStowed());
        check(!Thorn.Fighter.Engaged && !Bog.Fighter.Engaged && !Elite.Fighter.Engaged);
        Thorn.Fighter = Goblin::FFighter(Goblin::EKind::Thorn,1);
        Hero->SetActorLocation(Thorn.Home+FVector(-145,95,103));
        check(Health==110 && !Thorn.Fighter.Engaged && ClosestTarget()==0);
        Attack();
        check(AttackId==0 && Target.Impact>0);
        break;
    case 3:
    {
        check(!Thorn.Fighter.Health && Look->Level==2 && Look->Xp==15 && Target.Health==100);
        const auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->Level==2 && Saved->Xp==15);
        FScreenshotRequest::RequestScreenshot(TEXT("CombatLevel.png"),true,false);
        break;
    }
    case 4:
        check(Thorn.Fighter.Dead>1.5f && Look->Xp==15);
        Hero->SetActorLocation(Bog.Home+FVector(0,320,103));
        Bog.Fighter = Goblin::FFighter(Goblin::EKind::Bog,5);
        check(ClosestTarget()==1);
        Attack();
        break;
    case 5:
        check(Bog.Fighter.Engaged && Bog.Fighter.Health==54-Look->Gear().Skill.Damage);
        check(!Elite.Fighter.Engaged && !Thorn.Model.Pivot->IsVisible());
        break;
    case 6:
        check(FVector::Dist2D(Bog.Position(),Hero->GetActorLocation()) <= 136);
        break;
    case 7:
        check(Health==101);
        FScreenshotRequest::RequestScreenshot(TEXT("CombatHit.png"),true,false);
        Attack();
        break;
    case 8:
        check(!Bog.Fighter.Health && Look->Xp==69);
        Hero->SetActorLocation(Elite.Home+FVector(-115,0,103));
        Health = 1;
        break;
    case 9:
        check(Health==1 && ClosestTarget()==2);
        Attack();
        break;
    case 10:
        check(Elite.Fighter.Engaged && Elite.Fighter.Health<Elite.Fighter.Attributes.Health);
        FScreenshotRequest::RequestScreenshot(TEXT("CombatElite.png"),true,false);
        break;
    case 11:
        check(Health==110 && !Elite.Fighter.Engaged && Look->Level==2 && Look->Xp==69);
        check(FVector::Dist2D(Hero->GetActorLocation(),FVector(-240,0,103))<2);
        check(!Thorn.Fighter.Health && !Bog.Fighter.Health);
        FScreenshotRequest::RequestScreenshot(TEXT("CombatRevive.png"),true,false);
        break;
    case 12:
        Look->Job = Training::Longsword;
        Look->Outfit(Loot::Weapon,Training::Longsword);
        check(Look->Held == Training::Longsword);
        Hero->Dress(*Look);
        Elite.Fighter = Goblin::FFighter(Goblin::EKind::Knuckle,4);
        Hero->SetActorLocation(Elite.Home+FVector(-125,0,103));
        Attack();
        break;
    case 13: case 14:
        check(Elite.Fighter.Health==100-(SmokeStep-13)*Look->Gear().Skill.Damage);
        Attack();
        break;
    case 15:
        check(Elite.Fighter.Health==0 && Look->Level==2 && Look->Xp==219);
        FScreenshotRequest::RequestScreenshot(TEXT("CombatReward.png"),true,false);
        break;
    case 16:
        if (!Thorn.Fighter.Health)
        {
            check(Thorn.Fighter.Dead < Goblin::RespawnSeconds);
            --SmokeStep;
            break;
        }
        check(Thorn.Fighter.Health==Thorn.Fighter.Attributes.Health && !Thorn.Fighter.Engaged);
        check(Thorn.Model.Pivot->IsVisible() && !Bog.Fighter.Health);
        check(Thorn.Fighter.Attributes.Level>=1 && Thorn.Fighter.Attributes.Level<=5);
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL GOBLIN COMBAT PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}
void ACyradilController::SmokeLoot(float Delta)
{
    auto& Thorn = Goblins[0];
    SmokeTime += Delta;
    if (SmokeTime < (SmokeStep == 0 ? 2.f : 1.f)) return;
    SmokeTime = 0;
    const auto Index = [this](int32 Kind, int32 Type) {
        return Look->Items.IndexOfByPredicate([Kind,Type](const FHeirItem& Item) { return Item.Kind == Kind && Item.Type == Type; });
    };
    switch (SmokeStep++)
    {
    case 0:
    {
        auto* Old = NewObject<UHeirSave>(this);
        Old->Job = 1;
        Old->Held = Training::Dirk;
        Old->Hood = 1;
        Old->Cloak = 3;
        Old->Coat = 2;
        Old->Validate();
        check(Old->Version == 1 && Old->Items.Num() == 5 && Old->Held == Training::Dirk && Old->Hood == 1 && Old->Cloak == 3);
        check(Old->Coat == 2 && Old->Worn(Loot::Cloak) == INDEX_NONE && Old->Items[Old->Worn(Loot::Torso)].Base == 2);

        Look = NewObject<UHeirSave>(this);
        Look->Job = 4;
        Look->StartKit();
        Look->Validate();
        check(Look->Items.Num() == 4 && Look->Hood == 3 && Look->Cloak == 3 && Look->Held == Training::Bow && Look->Gold == 0);
        Look->Job = 1;
        Look->Refit();
        check(Look->Held == Training::Longsword && Look->Items.Num() == 5 && Look->Worn(Loot::Weapon) == 4);
        Look->Job = 4;
        Look->Refit();
        check(Look->Held == Training::Bow);
        Hero->Dress(*Look);
        EnterHall();
        Thorn.Fighter = Goblin::FFighter(Goblin::EKind::Thorn,1);
        Hero->SetActorLocation(Thorn.Home+FVector(-145,95,103));
        Attack();
        break;
    }
    case 1:
    {
        check(!Thorn.Fighter.Health && Bags.Num() == 1);
        auto& Bag = Bags[0];
        check(Bag.Gold > 0 && Bag.Items[0].Kind == Loot::Material && Bag.Items[0].Type == Loot::GoblinTooth);
        auto Plate = Loot::FItem::Make(Loot::Torso,2,Loot::Rare);
        Plate.Bonus[Training::Strength] = 3;
        Plate.Bonus[Training::Vitality] = 2;
        Bag.Items.Add(FHeirItem::From(Plate));
        Bag.Items.Add(FHeirItem::From(Loot::FItem::Stack(Loot::Potion,Loot::Minor,2)));
        LightBag(Bag);
        Hero->SetActorLocation(Bag.Position+FVector(0,-130,103));
        Hero->Distance = 690;
        break;
    }
    case 2:
        check(Prompt() == TEXT("E   Open loot bag"));
        break;
    case 3:
        FScreenshotRequest::RequestScreenshot(TEXT("LootDrop.png"),true,false);
        break;
    case 4:
        Use();
        check(OpenBag == 0 && Busy() && Look->Gold > 0 && !Bags[0].Gold);
        break;
    case 5:
        FScreenshotRequest::RequestScreenshot(TEXT("LootBag.png"),true,false);
        break;
    case 6:
    {
        Use();
        check(Bags.IsEmpty() && OpenBag == INDEX_NONE && !Busy());
        check(Index(Loot::Material,Loot::GoblinTooth) != INDEX_NONE && Look->Count(Loot::Potion,Loot::Minor) >= 2);
        const int32 Plate = Look->Items.IndexOfByPredicate([](const FHeirItem& Item) { return Item.Rarity == Loot::Rare; });
        check(Plate != INDEX_NONE);
        ToggleInventory();
        check(bInventory);
        auto* Skin = Hero->FindComponentByClass<UPoseableMeshComponent>();
        EquipItem(Plate);
        check(Skin && Hero->FindComponentByClass<UPoseableMeshComponent>() == Skin);
        check(Look->Coat == 2 && Look->Effective().Value[Training::Strength] == 3 && Look->Effective().MaxHealth() == 110);
        check(Look->Capacity() == 530 && !Look->Burdened());
        break;
    }
    case 7:
        FScreenshotRequest::RequestScreenshot(TEXT("Inventory.png"),true,false);
        break;
    case 8:
        Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::AlphaPelt,12)));
        check(Look->Burdened());
        ShowPanel(Inventory());
        break;
    case 9:
    {
        const auto* Move = Hero->GetCharacterMovement();
        check(FMath::IsNearlyEqual(Move->MaxWalkSpeed,Look->Gear().Speed*270*Loot::BurdenSpeed,.1f));
        FScreenshotRequest::RequestScreenshot(TEXT("Burdened.png"),true,false);
        break;
    }
    case 10:
        DropItem(Index(Loot::Material,Loot::AlphaPelt));
        check(!Look->Burdened() && Bags.Num() == 1 && Bags[0].Items[0].Count == 12);
        check(Look->Remove(Look->Worn(Loot::Torso)).Count == 0);
        break;
    case 11:
        check(FMath::IsNearlyEqual(Hero->GetCharacterMovement()->MaxWalkSpeed,Look->Gear().Speed*270,.1f));
        Back();
        check(!Busy());
        Look->Items.RemoveAll([](const FHeirItem& Item) { return Item.Kind == Loot::Potion && Item.Type == Loot::Greater; });
        Health = 40;
        QuickDrink();
        check(Health == 73 && PotionTime > 0 && Look->Count(Loot::Potion,Loot::Minor) >= 1);
        QuickDrink();
        check(Health == 73);
        break;
    case 12:
    {
        const auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->Gold == Look->Gold && Saved->Items.Num() == Look->Items.Num() && Saved->Coat == 2);
        check(Saved->Items[Saved->Worn(Loot::Torso)].Bonus[Training::Strength] == 3);
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL LOOT PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
    }
}

namespace
{
TSharedPtr<SButton> FindControl(const TSharedRef<SWidget>& Root,FName Name)
{
    if (Root->GetType()==FName("SButton") && Root->GetTag()==Name)
        return StaticCastSharedRef<SButton>(Root);
    FChildren* Children = Root->GetChildren();
    for (int32 I=0; Children && I<Children->Num(); ++I)
        if (auto Found = FindControl(Children->GetChildAt(I),Name)) return Found;
    return {};
}
}

void ACyradilController::SmokeCostumes(float Delta)
{
    SmokeTime += Delta;
    if (SmokeTime < (SmokeStep%6==1 ? 3.f : 1.f)) return;
    SmokeTime = 0;
    auto Click = [this](const TCHAR* Name) {
        auto Button = FindControl(Overlay.ToSharedRef(),FName(Name));
        checkf(Button,TEXT("Missing control %s"),Name);
        Button->SimulateClick();
    };
    const int32 Number = SmokeStep / 6;
    const int32 Phase = SmokeStep++ % 6;
    const bool Ash = Number >= UHeirSave::EmberCostumes.Num();
    const int32 Index = Ash ? Number - UHeirSave::EmberCostumes.Num() : Number;
    if (Ash && Index == UHeirSave::AshCostumes.Num())
    {
        Click(TEXT("NextCostume"));
        check(Look->OutfitModel() == TEXT("AshBasic"));
        Click(TEXT("PreviousCostume"));
        check(Look->AshCostume == Index-1);
        Click(TEXT("Human"));
        check(!FindControl(Overlay.ToSharedRef(),TEXT("NextCostume")));
        Click(TEXT("Ember"));
        check(Look->EmberCostume == UHeirSave::EmberCostumes.Num()-1);
        Click(TEXT("NextCostume"));
        check(Look->OutfitModel() == TEXT("Ember"));
        Click(TEXT("Ash"));
        check(Look->AshCostume == Index-1);
        Look->AshCostume = -1;
        Look->EmberCostume = UHeirSave::EmberCostumes.Num();
        Look->Validate();
        check(Look->AshCostume == 0 && Look->EmberCostume == 0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL COSTUMES PASS"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (Phase == 0)
    {
        if (Number == 0)
        {
            StartHeir();
            Click(TEXT("Ember"));
            Click(TEXT("Archer"));
        }
        else if (Index == 0) Click(TEXT("Ash"));
        else
        {
            const int32 Items = Look->Items.Num(), Weapon = Look->Held;
            Click(TEXT("NextCostume"));
            check(Look->Items.Num()==Items && Look->Held==Weapon);
        }
    }
    check((Ash ? Look->IsAsh() : Look->IsEmber()) && Look->CostumeIndex()==Index);
    auto* Skin = Hero->FindComponentByClass<UPoseableMeshComponent>();
    const FString Model = Look->Costumes()[Index].Model;
    check(Skin && Skin->GetMaterialIndex(FName(*(Model+TEXT("Body")))) != INDEX_NONE);
    if (Phase == 1) FScreenshotRequest::RequestScreenshot(Model+TEXT("Creator.png"),true,false);
    if (Phase == 2) Click(TEXT("Close-up"));
    if (Phase == 3)
    {
        Click(TEXT("EnterHall"));
        if (bConfirmReplacement) Click(TEXT("Replace and enter"));
        auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(!Hero->bCreating && Saved && Saved->OutfitModel()==Model && Saved->Held==Look->Held);
        check(Saved->EmberCostume==Look->EmberCostume && Saved->AshCostume==Look->AshCostume);
        Hero->Distance = 400;
        Attack();
    }
    if (Phase == 4) FScreenshotRequest::RequestScreenshot(Model+TEXT("Hall.png"),true,false);
    if (Phase == 5) Edit();
}

void ACyradilController::SmokeBriarwell(float Delta)
{
    using namespace Briar;
    if (SmokeStep==32) Forward(1);
    SmokeTime+=Delta;
    if (SmokeTime<(SmokeStep==0 ? 2.f : SmokeStep==32 ? 2.3f : .8f)) return;
    SmokeTime=0;
    auto Click=[this](FString Name){
        auto Button=FindControl(Overlay.ToSharedRef(),FName(*Name));
        checkf(Button,TEXT("Missing planning button %s"),*Name);
        Button->SimulateClick();
    };
    auto& G=Look->Village.State;
    switch (SmokeStep++)
    {
    case 0:
        StartHeir();
        bConfirmReplacement=true;
        EnterHall();
        Travel(INDEX_NONE);
        for (int I=0; I<Parcels; ++I)
        {
            FHitResult Hit;
            const auto Ground=Square+Plots[I].GetCenter();
            const bool Found=GetWorld()->LineTraceSingleByChannel(Hit,Ground+FVector(0,0,350),Ground-FVector(0,0,50),ECC_Visibility);
            checkf(Found && FMath::Abs(Hit.Location.Z-Ground.Z)<1,TEXT("Ground mismatch at plot %d, hit %s"),I,*Hit.Location.ToString());
        }
        Travel(0);
        Hero->SetActorLocation({186,-720,103});
        break;
    case 1:
        check(AtTable());
        FScreenshotRequest::RequestScreenshot(TEXT("Charter.png"),true,false);
        break;
    case 2:
        Use();
        check(bPlanning && Look->Gold==90);
        break;
    case 3:
        FScreenshotRequest::RequestScreenshot(TEXT("Plan.png"),true,false);
        break;
    case 4:
    {
        Click(TEXT(">"));
        Click(TEXT("Build"));
        auto* Loaded=Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Loaded && Loaded->Village.State.Site[0].Work==10 && Loaded->Village.State.Site[0].Style==1);
        check(Loaded->Gold==78 && !G.Recruit());
        Selection=1;
        Ledger();
        Click(TEXT("Farm"));
        Click(TEXT("Build"));
        Selection=Parcels;
        Ledger();
        Click(TEXT("Repair home"));
        TickSettlement(11);
        check(G.Site[Parcels].Beds()==2 && G.Beds()==2);
        Click(TEXT("Members"));
        Click(TEXT("Recruit   /   Kit Moss"));
        Click(TEXT("Farmer"));
        check(G.People[0].Job==Farm);
        break;
    }
    case 5:
        FScreenshotRequest::RequestScreenshot(TEXT("Roster.png"),true,false);
        break;
    case 6:
        Back();
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Square+Front(0)+FVector(-205,0,103));
        Hero->Distance=1420;
        break;
    case 7:
        check(NearbyDoor()==6 && Walkers.Num()>0);
        FScreenshotRequest::RequestScreenshot(TEXT("Willow1.png"),true,false);
        break;
    case 8:
        Use();
        check(RoomIndex==6);
        Hero->SetActorLocation(Inside(6)+FVector(-400,0,103));
        break;
    case 9:
        check(Hero->GetCharacterMovement()->IsMovingOnGround());
        FScreenshotRequest::RequestScreenshot(TEXT("Beds.png"),true,false);
        break;
    case 10:
        Travel(0);
        Hero->SetActorLocation({186,-720,103});
        Use();
        Click(TEXT("Village plan"));
        Selection=0;
        Ledger();
        Click(TEXT("Upgrade"));
        TickSettlement(20);
        check(G.Site[0].Level==2 && G.Beds()==4);
        Back();
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Square+Front(0)+FVector(-205,0,103));
        Hero->Distance=1420;
        break;
    case 11:
        FScreenshotRequest::RequestScreenshot(TEXT("Willow2.png"),true,false);
        break;
    case 12:
    {
        Travel(0);
        Look->Gold=6000;
        G.Stock[Lumber]=1500;
        G.Stock[Briar::Mine]=900;
        for (int Level=1; Level<=3; ++Level)
        {
            for (int I=0; I<Sites; ++I)
            {
                if (I==Briar::Guild || G.Site[I].Level>=Level) continue;
                const int Kind=I>=Parcels ? G.Site[I].Kind : I>=16 || I==0 ? House : I+1;
                check(G.Start(I,Kind,I%8,Look->Gold));
            }
            TickSettlement(30);
        }
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Square+Front(Briar::Guild)+FVector(-130,0,103));
        Hero->Distance=3100;
        break;
    }
    case 13:
    {
        const int Next=G.Rank()+1;
        check(G.Start(Briar::Guild,Hall,0,Look->Gold));
        if (Next==5) Hero->SetActorLocation(Square+Front(Briar::Guild)+FVector(658,1230,103));
        TickSettlement(53);
        check(NearbyDoor()==0);
        check(G.Rank()==Next);
        for (int Side : {-1,1})
        {
            FHitResult Hit;
            const auto Ground=Square+Front(Briar::Guild)+FVector(658,Side*1230.,0);
            const bool Found=GetWorld()->LineTraceSingleByChannel(Hit,Ground+FVector(0,0,900),Ground+FVector(0,0,100),ECC_Visibility);
            check(Found==(Next>=5));
            if (Found) check(FMath::IsNearlyEqual(Hit.Location.Z-Ground.Z,Next>=7 ? 736. : 420.,1.));
        }
        break;
    }
    case 14:
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("Guild%d.png"),G.Rank()),true,false);
        if (G.Rank()<10) SmokeStep=13;
        break;
    case 15:
    {
        Travel(0);
        while (G.Recruit()) {}
        for (int Job=Farm; Job<=Market; ++Job) check(G.Assign(Job,Job));
        check(G.Size==48 && G.Rank()==10);
        TickSettlement(60);
        check(G.Stock[Tailor]>0 && G.Stock[Apothecary]>0);
        check(Save());
        const auto* Full=Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Full && G==Full->Village.State);
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Square+Front(0)+FVector(-205,0,103));
        Hero->Distance=1420;
        break;
    }
    case 16:
        FScreenshotRequest::RequestScreenshot(TEXT("Willow3.png"),true,false);
        break;
    case 17:
        for (int Id=0; Id<West; ++Id)
        {
            Hero->SetActorLocation(Square+Front(Id)+FVector(-180,0,103));
            checkf(NearbyDoor()==6+Id,TEXT("Missing site %d"),Id);
            Use();
            check(RoomIndex==6+Id && NearbyDoor()==RoomIndex);
            Use();
            check(RoomIndex==-1);
        }
        Hero->SetActorLocation(Square+Front(Briar::Guild)+FVector(-160,0,103));
        check(NearbyDoor()==0);
        Hero->SetActorLocation(Square+Front(Briar::Guild)+FVector(1160,1230,103));
        break;
    case 18:
        check(!Facades.FindChecked(Briar::Guild)->IsVisible());
        break;
    case 19:
        Travel(0);
        Hero->SetActorLocation({-633,0,103});
        check(AnnexSite()==Briar::Guild);
        Use();
        check(InAnnex());
        break;
    case 20:
    {
        Use();
        check(RoomIndex==0);
        check(G.Swap(0,4) && G.Swap(1,19));
        for (int I : {0,1,4,19}) UpdateSite(I);
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Square+FVector(700,3800,204));
        bool Crossed=false;
        for (G.Time=0; G.Time<54; ++G.Time)
        {
            WalkVillage(.016f);
            const int Index=WalkerIds.Find(0);
            if (Index==INDEX_NONE) continue;
            const auto Gap=Walkers[Index]->GetActorLocation()-Square;
            if (FMath::Abs(Gap.Y-3800)>500) continue;
            check(FMath::Abs(Gap.X-700)<170 && Gap.Z>150);
            Crossed=true;
        }
        check(Crossed);
        Travel(0);
        Hero->SetActorLocation({-200,0,103});
        Hero->Distance=2100;
        break;
    }
    case 21:
        check(bRestored);
        FScreenshotRequest::RequestScreenshot(TEXT("RestoredHall.png"),true,false);
        break;
    case 22:
        Hero->SetActorLocation({395,-400,103});
        Use();
        check(bBoard && Poster==-1);
        Click(TEXT("The north hunt"));
        check(Poster==1);
        break;
    case 23:
        FScreenshotRequest::RequestScreenshot(TEXT("HuntPoster.png"),true,false);
        break;
    case 24:
        Click(TEXT("Accept mission"));
        check(G.Kills==0);
        Click(TEXT("Supply the valley"));
        Click(TEXT("Accept mission"));
        check(G.Progress(false)==0);
        TickSettlement(60);
        Click(TEXT("Supply the valley"));
        Click(TEXT("Deliver goods"));
        check(G.Orders==1 && G.Supplies==-1);
        Back();
        Hero->SetActorLocation({-120,190,103});
        Use();
        check(RecruitSpeaker==1);
        break;
    case 25:
        FScreenshotRequest::RequestScreenshot(TEXT("Invite.png"),true,false);
        break;
    case 26:
    {
        Use();
        check(Look->Party.Num()==1);
        for (const FVector At : {FVector(-120,-252,103),FVector(38,501,103),FVector(-300,226,103)})
        {
            Hero->SetActorLocation(At);
            Use();
            check(RecruitSpeaker>=0);
            Use();
        }
        check(Look->Party.Num()==3);
        auto* Loaded=Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Loaded && Loaded->Party==Look->Party && Loaded->Village.State==G);
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Pack[0]->GetActorLocation()+FVector(0,-320,60));
        Hero->Distance=850;
        break;
    }
    case 27:
        for (int Id : Look->Party)
            check(FVector::Dist2D(Walkers[WalkerIds.Find(Id)]->GetActorLocation(),Hero->GetActorLocation())<360);
        DamageWolf(Pack[0],Pack[0]->Combat.Health-1);
        break;
    case 28:
        if (Pack[0]->Combat.Health && Health>80) { --SmokeStep; break; }
        check(!Pack[0]->Combat.Health && G.Kills==1);
        FScreenshotRequest::RequestScreenshot(TEXT("PartyHunt.png"),true,false);
        break;
    case 29:
        Travel(0);
        Hero->SetActorLocation({80,-240,103});
        Hero->Distance=1450;
        break;
    case 30:
        DamageGoblin(0,Goblins[0].Fighter.Health-1);
        break;
    case 31:
        if (Goblins[0].Fighter.Health && Health>70) { --SmokeStep; break; }
        check(!Goblins[0].Fighter.Health && G.Kills==2);
        DamageGoblin(1,Goblins[1].Fighter.Health);
        check(G.Kills==3);
        Hero->SetActorLocation({395,-400,103});
        Use();
        Click(TEXT("The north hunt"));
        Click(TEXT("Claim bounty"));
        check(G.Kills==-1);
        Back();
        Hero->SetActorLocation({-630,790,103});
        break;
    case 32:
        checkf(AtStairs() && Hero->GetActorLocation().Z>260,TEXT("Stair climb stopped at %s"),*Hero->GetActorLocation().ToString());
        Use();
        check(Upstairs()==1);
        Hero->SetActorLocation(Inside(6)+FVector(-423,-350,103));
        Health=50;
        break;
    case 33:
        check(AtBed() && Hero->GetCharacterMovement()->IsMovingOnGround());
        Use();
        check(Health==Look->Effective().MaxHealth());
        FScreenshotRequest::RequestScreenshot(TEXT("SleepingQuarters.png"),true,false);
        break;
    case 34:
        Hero->SetActorLocation(Inside(6)+FVector(-618,500,103));
        check(AtStairs());
        Use();
        check(Upstairs()==2 && !AtBed());
        break;
    case 35:
        FScreenshotRequest::RequestScreenshot(TEXT("Study.png"),true,false);
        break;
    case 36:
        Hero->SetActorLocation(Inside(6)+FVector(-618,500,103));
        Use();
        check(Upstairs()==3 && !AtStairs());
        for (int Floor=2; Floor>=0; --Floor)
        {
            Hero->SetActorLocation(Inside(6)+FVector(-205,0,103));
            check(NearbyDoor()==RoomIndex);
            Use();
            check(Upstairs()==Floor);
        }
        check(RoomIndex==0 && AtStairs());
        Travel(INDEX_NONE);
        G.Time=0;
        Hero->SetActorLocation(Square+Front(G.People[1].Home)+FVector(-420,0,103));
        break;
    case 37:
    {
        const int Id=Look->Party[0];
        const FVector Friend=Walkers[WalkerIds.Find(Id)]->GetActorLocation();
        Hero->SetActorLocationAndRotation(Friend-FVector(60,0,0),FRotator::ZeroRotator);
        Use();
        check(RecruitSpeaker==Id);
        Use();
        check(Look->Party.Num()==2);
        G.Time=105;
        WalkVillage(.016f);
        const int Patrol=WalkerIds.Find(Id);
        check(Patrol>=0);
        const FVector At=Walkers[Patrol]->GetActorLocation();
        Hero->SetActorLocation(At+FVector(-90,0,0));
        check(NearbyDoor()==INDEX_NONE);
        Use();
        check(RecruitSpeaker==Id);
        Back();
        check(RecruitSpeaker<0 && Look->Party.Num()==2);
        Use();
        Use();
        check(Look->Party.Contains(Id));
        break;
    }
    case 38:
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL BRIARWELL PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}

void ACyradilController::SmokeGuildkeeper(float Delta)
{
    SmokeTime += Delta;
    if (SmokeTime < (SmokeStep==0 ? 2.f : .65f)) return;
    SmokeTime = 0;
    auto Click = [this](const TCHAR* Name) {
        auto Button = FindControl(Overlay.ToSharedRef(),FName(Name));
        checkf(Button,TEXT("Missing control %s"),Name);
        Button->SimulateClick();
    };
    switch (SmokeStep++)
    {
    case 0:
        StartHeir();
        Click(TEXT("Female"));
        Click(TEXT("Mage"));
        check(Look->Job==0 && Look->Body==1 && Look->Attributes().Unspent(1)==5);
        break;
    case 1:
        FScreenshotRequest::RequestScreenshot(TEXT("GuildCreator.png"),true,false);
        break;
    case 2:
        for (int32 I=0; I<5; ++I) Click(TEXT("+"));
        check(!FindControl(Overlay.ToSharedRef(),TEXT("+")) && Look->Effective().MaxHealth()==125);
        Click(TEXT("-"));
        check(Look->Attributes().Unspent(1)==1);
        Click(TEXT("Close-up"));
        break;
    case 3:
        FScreenshotRequest::RequestScreenshot(TEXT("GuildFace.png"),true,false);
        break;
    case 4:
        Look->HeirName = TEXT("Ash");
        Click(TEXT("EnterHall"));
        if (bConfirmReplacement) Click(TEXT("Replace and enter"));
        check(!Hero->bCreating && Health==120);
        Hero->SetActorLocation(FVector(-160,60,103));
        Attack();
        check(Resources.Mana==88 && Resources.Stamina==100);
        break;
    case 5:
        FScreenshotRequest::RequestScreenshot(TEXT("GuildHud.png"),true,false);
        break;
    case 6:
        Edit();
        Click(TEXT("New heir"));
        check(Look->Level==1 && Look->Items.Num()==4 && Look->Gold==0);
        Click(TEXT("EnterHall"));
        check(bConfirmReplacement && Hero->bCreating);
        break;
    case 7:
        FScreenshotRequest::RequestScreenshot(TEXT("GuildConfirm.png"),true,false);
        break;
    case 8:
    {
        Click(TEXT("Cancel"));
        Click(TEXT("Back to hall"));
        auto* Saved = Cast<UHeirSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
        check(Saved && Saved->HeirName==TEXT("Ash") && Look->HeirName==Saved->HeirName && Health==120);
        Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Head,23)));
        Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Weapon,5)));
        Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Torso,25)));
        Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Feet,20)));
        Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Cloak,17)));
        Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Hands,21)));
        Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Potion,Loot::Minor,3)));
        Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Material,Loot::GoblinTooth,6)));
        ToggleInventory();
        break;
    }
    case 9:
        FScreenshotRequest::RequestScreenshot(TEXT("GuildPack.png"),true,false);
        break;
    case 10:
        Click(TEXT("Equip"));
        check(Look->Hood==23);
        Click(TEXT("Remove"));
        check(Look->Hood==Training::NoHead);
        Click(TEXT("Materials"));
        Click(TEXT("Drop"));
        check(Look->Count(Loot::Material,Loot::GoblinTooth)==0);
        Click(TEXT("Undo drop"));
        check(Bags.IsEmpty() && Look->Count(Loot::Material,Loot::GoblinTooth)==6);
        Health = 42;
        Click(TEXT("Potions"));
        Click(TEXT("Drink"));
        check(Health==78 && Look->Count(Loot::Potion,Loot::Minor)==2);
        Click(TEXT("Esc  Close"));
        Edit();
        Click(TEXT("New heir"));
        Click(TEXT("Warrior"));
        Click(TEXT("EnterHall"));
        Click(TEXT("Replace and enter"));
        check(!Hero->bCreating && Look->Items.Num()==4 && Health==100);
        for (int32 I=0; I<Training::LegendaryCount; ++I)
            Look->Add(FHeirItem::From(Loot::FItem::Make(Loot::Weapon,Training::FirstLegendary+I)));
        ToggleInventory();
        break;
    case 11:
        FScreenshotRequest::RequestScreenshot(TEXT("GuildSwords.png"),true,false);
        break;
    case 12:
        Click(TEXT("Equip"));
        Click(TEXT("Esc  Close"));
        check(Look->Held==Training::FirstLegendary);
        Hero->SetActorLocation(FVector(30,265,103));
        Attack();
        check(Resources.Stamina==92 && Resources.Mana==100);
        break;
    case 13:
        Travel(INDEX_NONE);
        Hero->SetActorLocation(Square+FVector(490,0,103));
        Family[0]->SetActorLocation(Square+FVector(610,80,103));
        Family[1]->SetActorLocation(Square+FVector(560,-280,103));
        Family[2]->SetActorLocation(Square+FVector(500,350,103));
        check(Family[0]->Allegiance==AHeir::EAllegiance::Villager);
        Family[1]->Allegiance = AHeir::EAllegiance::Recruitable;
        Family[2]->Allegiance = AHeir::EAllegiance::Recruited;
        break;
    case 14:
        check(NearbyVillager()==0 && Prompt().Contains(TEXT("Talk to")));
        FScreenshotRequest::RequestScreenshot(TEXT("GuildResidents.png"),true,false);
        break;
    case 15:
        UGameplayStatics::DeleteGameInSlot(Slot,0);
        UE_LOG(LogTemp,Display,TEXT("CYRADIL GUILDKEEPER PASS"));
        FPlatformMisc::RequestExit(false);
        break;
    }
}
#endif
