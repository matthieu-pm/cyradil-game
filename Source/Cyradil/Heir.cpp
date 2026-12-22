#include "Cyradil.h"
#include "Voxel.h"
#include "SharedVoxel.h"
#include "HeirMotion.h"
#include "VoxelMotion.h"
#include "SpellMotion.h"
#include "CombatPose.h"
#include "Camera/CameraTypes.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

const TArray<FString> UHeirSave::Appearances = {TEXT("Ember"),TEXT("Ash"),TEXT("Human"),TEXT("Elf")};
const TArray<UHeirSave::FCostume> UHeirSave::EmberCostumes = {
    {TEXT("Angel Elf"), TEXT("Ember")},
    {TEXT("Wayfarer"), TEXT("EmberWayfarer")},
    {TEXT("Celestial"), TEXT("EmberCelestial")},
    {TEXT("Swimwear"), TEXT("EmberSwimwear")},
    {TEXT("Adventurer"), TEXT("EmberAdventurer")}
};
const TArray<UHeirSave::FCostume> UHeirSave::AshCostumes = {
    {TEXT("Basic Adventurer"), TEXT("AshBasic")},
    {TEXT("Apprentice Adventurer"), TEXT("AshApprentice")},
    {TEXT("Original"), TEXT("Ash")},
    {TEXT("Divine Angel"), TEXT("AshDivine")},
    {TEXT("Arcane Sovereign"), TEXT("AshArcane")}
};

FString UHeirSave::ModelForAppearance(int32 Id) const
{
    if (Id == 1) return EmberCostumes[EmberCostume].Model;
    if (Id == 2) return AshCostumes[AshCostume].Model;
    return Appearances[Id-1] + (Body ? TEXT("Female") : TEXT("Male"));
}

void UHeirSave::CycleCostume(int32 Step)
{
    check(IsAsh() || IsEmber());
    int32& Index = IsAsh() ? AshCostume : EmberCostume;
    const int32 Count = Costumes().Num();
    Index = (Index + Count + Step) % Count;
}

void UHeirSave::Validate()
{
    HeirName = HeirName.TrimStartAndEnd().Left(24);
    if (!AshCostumes.IsValidIndex(AshCostume)) AshCostume = 0;
    if (!EmberCostumes.IsValidIndex(EmberCostume)) EmberCostume = 0;
    Body = FMath::Clamp(Body,0,1);
    if (!HasOutfit())
    {
        Appearance = Race == 3 ? (Body ? 1 : 2) : (Race == 1 || Race == 4) ? 4 : 3;
        TriedOutfit() = true;
    }
    Job = FMath::Clamp(Job,0,4);
    FitSpells();
    Hood = FMath::Clamp(Hood,0,Training::HeadCount-1);
    Cloak = FMath::Clamp(Cloak,0,Training::CapeCount-1);
    Coat = FMath::Clamp(Coat,0,Training::TorsoCount-1);
    Gloves = FMath::Clamp(Gloves,0,Training::HandsCount-1);
    Boots = FMath::Clamp(Boots,0,Training::FeetCount-1);
    if (Version < 1)
    {
        const int32 Old[Loot::SlotCount] = {Hood,Cloak,Coat,Gloves,Boots,Training::Equip(Job,Held)};
        Items.Reset();
        for (int32 Slot = 0; Slot < Loot::SlotCount; ++Slot)
            if (Old[Slot] != Loot::Nothing(Slot))
                Items.Add_GetRef(FHeirItem::From(Loot::FItem::Make(Slot,Old[Slot]))).bWorn = true;
        Version = 1;
    }
    Gold = FMath::Max(Gold,0);
    for (auto& Item : Items)
    {
        if (Item.bEmberPiece) Item.Outfit = 1;
        Item.bEmberPiece = false;
        if (Item.Outfit < 0 || Item.Outfit > Appearances.Num()) Item.Outfit = 0;
        Item.Bonus.SetNumZeroed(Training::StatCount);
    }
    Items.RemoveAll([](const FHeirItem& Item) { return !Item.Rule().Valid(); });
    Craft.State.Fit();
    Refit();
    Level = FMath::Clamp(Level,1,Training::MaxLevel);
    Xp = FMath::Clamp(Xp,0,FMath::Max(0,Training::XpToNext(Level)-1));
    auto Fitted = Attributes();
    Fitted.Fit(Level);
    Stats.SetNum(Training::StatCount);
    for (int32 I = 0; I < Training::StatCount; ++I) Stats[I] = Fitted.Value[I];
}

AHeir::AHeir()
{
    GetCapsuleComponent()->InitCapsuleSize(40,100);
    Model = CreateDefaultSubobject<USceneComponent>(TEXT("Model"));
    Model->SetupAttachment(GetRootComponent());
    Model->SetRelativeLocation(FVector(0,0,-100));
    bUseControllerRotationYaw = false;
    auto* Move = GetCharacterMovement();
    Move->RotationRate = FRotator(0,780,0);
    Move->BrakingDecelerationWalking = 2400;
    Move->MaxStepHeight = 16;
}

namespace
{
constexpr double Pelvis = 101;
constexpr double Neck = 144;
constexpr double Thigh = 48;
constexpr double Shin = 42;
const FVector Palm(-7,7,-22);

FTransform AtGrip(int32 Kind, FVector Position, FRotator Rotation)
{
    const FVector Pivot(Kind == Training::Bow ? -6 : -5,0,0);
    return FTransform(Rotation,Position - Rotation.RotateVector(Pivot));
}

FTransform CarryPose(const UHeirSave& Look)
{
    const float Back = Look.HasBodyVariants() ? (Look.Body ? 46.f : 17.f) : 32.f;
    const int32 Kind = Training::Form(Look.Held);
    switch (Kind)
    {
    case Training::Longsword: return AtGrip(Kind,FVector(Back,29,155),FRotator(0,0,-144));
    case Training::Dirk: return AtGrip(Kind,FVector(-4,21,119),FRotator(28,0,173));
    case Training::Bow: return AtGrip(Kind,FVector(Back+1,0,119),FRotator(43,-90,0));
    default: return AtGrip(Kind,FVector(Back,-5,98),FRotator(0,0,24));
    }
}
}

void AHeir::Dress(const UHeirSave& Look, const FString& ToolMesh)
{
    Stride = Gait = Motion = Sprint = TalkWeight = WorkWeight = 0;
    FlinchTime = FallTime = NodTime = -1;
    Strings.Reset();
    Arms.Reset();
    Forearms.Reset();
    Shins.Reset();
    Feet.Reset();
    Legs.Reset();
    Panels.Reset();
    CapeTrain = nullptr;
    Tool = nullptr;
    TArray<USceneComponent*> Old;
    Model->GetChildrenComponents(true, Old);
    for (int32 I = Old.Num()-1; I >= 0; --I) Old[I]->DestroyComponent();

    auto Joint = [this](USceneComponent* Parent, FVector Offset = FVector::ZeroVector) {
        auto* Part = NewObject<USceneComponent>(this);
        Part->SetupAttachment(Parent);
        Part->SetRelativeLocation(Offset);
        Part->RegisterComponent();
        return Part;
    };
    Hips = Joint(Model,FVector(0,0,Pelvis));
    Torso = Joint(Hips,FVector(0,0,-Pelvis));
    Head = Joint(Torso,FVector(0,0,Neck));

    OutfitMesh = nullptr;
    const bool Skinned = Look.Folk.IsEmpty() || FPackageName::DoesPackageExist(TEXT("/Game/Art/Recruits/SK_")+Look.Folk);
    if (Skinned)
    {
        check(Look.HasOutfit() || !Look.Folk.IsEmpty());
        const FString ModelName = Look.Folk.IsEmpty() ? Look.OutfitModel() : Look.Folk;
        const FString Folder = Look.Folk.IsEmpty() ? Look.AppearanceName() : FString(TEXT("Recruits"));
        const FString PathName = FString::Printf(TEXT("/Game/Art/%s/SK_%s.SK_%s"),*Folder,*ModelName,*ModelName);
        auto* Skin = LoadObject<USkeletalMesh>(nullptr,*PathName);
        checkf(Skin,TEXT("Missing character mesh %s"),*PathName);
        OutfitMesh = NewObject<UPoseableMeshComponent>(this);
        OutfitMesh->SetupAttachment(Model);
        OutfitMesh->SetSkinnedAssetAndUpdate(Skin);
        OutfitMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        OutfitMesh->RegisterComponent();
        if (bCreating) OutfitMesh->PrestreamTextures(5.f,true);
    }
    CapeTrain = Joint(Torso,FVector(14,0,113));

    for (int32 S : {-1,1})
    {
        Panels.Add(Joint(Hips,FVector(-10,0,104-Pelvis)));
        Legs.Add(Joint(Hips,FVector(0,S*11,0)));
        if (S < 0) Legs.Last()->SetRelativeScale3D(FVector(1,-1,1));
        Shins.Add(Joint(Legs.Last(),FVector(0,0,-Thigh)));
        Feet.Add(Joint(Shins.Last(),FVector(0,0,-Shin)));
        auto* Arm = Joint(Torso,FVector(0,S*17,140));
        if (S < 0) Arm->SetRelativeScale3D(FVector(1,-1,1));
        Arms.Add(Arm);
        Forearms.Add(Joint(Arm,FVector(-2,5,-29)));
    }
    if (!Skinned)
    {
        const auto Piece = [&Look](USceneComponent* Bone, const TCHAR* Name, FVector At = FVector::ZeroVector) {
            Voxel::AddShared(Bone,TEXT("Folk/")+Look.Folk+TEXT(".")+Name,At);
        };
        Piece(Hips,TEXT("Hips"));
        Piece(Torso,TEXT("Torso"),FVector(0,0,Pelvis));
        Piece(Head,TEXT("Head"));
        for (int32 I = 0; I < 2; ++I)
        {
            Piece(Arms[I],TEXT("Arm"));
            Piece(Forearms[I],TEXT("Forearm"));
            Piece(Legs[I],TEXT("Thigh"));
            Piece(Shins[I],TEXT("Shin"));
            Piece(Feet[I],TEXT("Foot"));
        }
    }
    if (Look.bUnarmed && Chore == INDEX_NONE)
    {
        Weapon = nullptr;
        Animate(0,2);
        return;
    }
    if (Chore != INDEX_NONE || !ToolMesh.IsEmpty())
    {
        Weapon = nullptr;
        const FString Path = ToolMesh.IsEmpty() ? TEXT("Village/Tool")+FString::FromInt(Chore) : ToolMesh;
        Tool = Voxel::Add(Forearms.Last(),Path,Palm);
        Animate(0,2);
        return;
    }
    WeaponId = Look.Held;
    WeaponKind = Training::Form(WeaponId);
    if (bCreating) bKeepDrawn = false;
    bSunstrike = Look.Job == Training::Priest;
    DrawRemaining = 0;
    DrawAmount = bKeepDrawn ? 1.f : 0.f;
    StowedPose = CarryPose(Look);
    const FString Id = FString::FromInt(WeaponId);
    Weapon = Voxel::Add(Torso,TEXT("Weapon")+Id);
    if (Training::IsLegendary(WeaponId))
    {
        auto* Glow = Voxel::Add(Weapon,TEXT("Weapon")+Id+TEXT("Glow"));
        if (auto* Bright = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow")))
            Glow->SetMaterial(0,Bright);
        TipHeight = FMath::Max(Weapon->CalcBounds(FTransform::Identity).GetBox().Max.Z,
                               Glow->CalcBounds(FTransform::Identity).GetBox().Max.Z);
        const unsigned Color = Training::Weapon[WeaponId].Glow;
        auto* Light = NewObject<UPointLightComponent>(this);
        Light->SetupAttachment(Weapon);
        Light->SetRelativeLocation(FVector(-5,0,TipHeight*.55));
        Light->SetLightColor(FLinearColor::FromSRGBColor(FColor(Color>>16,Color>>8,Color)));
        Light->SetIntensity(550);
        Light->SetAttenuationRadius(160);
        Light->SetCastShadows(false);
        Light->RegisterComponent();
    }
    if (WeaponKind == Training::Bow)
        for (int32 I=0; I<2; ++I) Strings.Add(Voxel::Add(Weapon,TEXT("Bowstring")));
    Animate(0,2);
    // Legendary swords ride bare on the back.
    if ((WeaponKind == Training::Longsword || WeaponKind == Training::Dirk) && !Training::IsLegendary(WeaponId))
        Voxel::Add(Torso,TEXT("Scabbard")+Id)->SetRelativeTransform(StowedPose);
}

void AHeir::PoseOutfit()
{
    auto Match = [this](FName Name, USceneComponent* Part) {
        FTransform Pose = Part->GetComponentTransform().GetRelativeTransform(Model->GetComponentTransform());
        Pose.SetScale3D(FVector::OneVector);
        if (Part == Torso) Pose.SetLocation(Hips->GetRelativeLocation());
        OutfitMesh->SetBoneTransformByName(Name,Pose,EBoneSpaces::ComponentSpace);
    };
    Match(TEXT("Hips"),Hips);
    Match(TEXT("Torso"),Torso);
    Match(TEXT("Head"),Head);
    Match(TEXT("Cape"),CapeTrain);
    Match(TEXT("Panel0"),Panels[0]);
    Match(TEXT("Panel1"),Panels[1]);
    Match(TEXT("Arm0"),Arms[0]);
    Match(TEXT("Arm1"),Arms[1]);
    Match(TEXT("Forearm0"),Forearms[0]);
    Match(TEXT("Forearm1"),Forearms[1]);
    Match(TEXT("Thigh0"),Legs[0]);
    Match(TEXT("Thigh1"),Legs[1]);
    Match(TEXT("Shin0"),Shins[0]);
    Match(TEXT("Shin1"),Shins[1]);
    Match(TEXT("Foot0"),Feet[0]);
    Match(TEXT("Foot1"),Feet[1]);
}

void AHeir::InitAttackEffects(USceneComponent* Root)
{
    Bolt = Voxel::Add(Root,TEXT("Spell"));
    Arrow = Voxel::Add(Root,TEXT("Arrow"));
    Arrow->SetVisibility(false);
    Bolt->SetVisibility(false);
    Effect = NewObject<UPointLightComponent>(Root->GetOwner());
    Effect->SetupAttachment(Root);
    Effect->SetAttenuationRadius(210);
    Effect->SetIntensity(3600);
    Effect->SetCastShadows(false);
    Effect->SetVisibility(false);
    Effect->RegisterComponent();
}

void AHeir::Hold(const FString& Mesh, bool bCast)
{
    if (Tool) Tool->DestroyComponent();
    Tool = nullptr;
    if (Mesh.IsEmpty() || Forearms.IsEmpty()) return;
    bKeepDrawn = false;
    DrawRemaining = 0;
    Tool = Voxel::Add(Forearms.Last(),Mesh,Palm);
    // The trade tools are drawn blade to the side for their icons.
    ToolTurn = Mesh.StartsWith(TEXT("Props/")) ? FRotator(0,90,0).Quaternion() : FQuat::Identity;
    bCastRod = bCast;
}

void AHeir::ToggleWeapon()
{
    bKeepDrawn = !bKeepDrawn && DrawRemaining <= 0;
    DrawRemaining = 0;
}

void AHeir::StartAttack(const Training::FSkill& Skill, int32 SpellIndex)
{
    DrawWeapon(SpellIndex == INDEX_NONE ? FMath::RandHelper(Training::AttackCount) :
        SpellMotion::Moves[SpellIndex/Spells::Count][SpellIndex%Spells::Count].Clip);
    bReleased = false;
    Effect->SetLightColor(FLinearColor::FromSRGBColor(FColor(Skill.Color>>16,Skill.Color>>8,Skill.Color)));
}

void AHeir::AnimateAttack(float Delta, const Training::FAttack& Attack, const Training::FSkill& Skill, FVector AimPoint, int32 SpellIndex)
{
    const bool bCasting = Attack.Impact > 0;
    const bool bHit = Attack.Flash > 0;
    const float Phase = Attack.MotionPhase(Skill,WeaponId);
    Animate(Delta,Phase,SpellIndex);
    if (SpellIndex != INDEX_NONE)
    {
        Arrow->SetVisibility(false);
        Bolt->SetVisibility(false);
        Effect->SetVisibility(bHit || bCasting);
        if (bCasting || bHit) Effect->SetWorldLocation(bCasting ? WeaponPoint() : AimPoint);
        return;
    }
    if (bCasting && !Attack.HasTarget)
        AimPoint = GetActorLocation()+GetActorForwardVector()*Skill.Reach;
    const bool Bow = WeaponKind == Training::Bow;
    const bool Magic = WeaponKind == Training::Staff || WeaponKind == Training::Scepter;
    const bool Flying = Phase >= 1.f;
    Arrow->SetVisibility(Bow && Skill.Damage>0 && bCasting && Phase > .28f);
    Bolt->SetVisibility(Magic && bCasting);
    Effect->SetVisibility(bHit || (bCasting && (Magic || (!Bow && Phase > .65f))));
    if (bCasting)
    {
        const FVector Tip = WeaponPoint();
        if (!bReleased)
        {
            Origin = Tip;
            bReleased = Flying;
        }
        const float Travel = FMath::Clamp(1.f-Attack.Impact/(.32f*Skill.Delay),0.f,1.f);
        FVector Point = Tip;
        if (Bow)
        {
            const FRotator Aim = (AimPoint-Origin).Rotation();
            Point = FMath::Lerp(Origin,AimPoint-Aim.Vector()*69,Travel);
            Arrow->SetWorldLocationAndRotation(Point,Aim);
        }
        else if (Magic)
        {
            if (Flying)
            {
                const FVector Start = bSunstrike ? AimPoint+FVector(0,0,350) : Origin;
                Point = FMath::Lerp(Start,AimPoint,Travel);
            }
            Bolt->SetWorldLocationAndRotation(Point,FRotator(0,Phase*280,0));
            Bolt->SetWorldScale3D(FVector(FMath::Min(1.f,Phase)*1.3f));
        }
        Effect->SetWorldLocation(Point);
    }
    else if (bHit) Effect->SetWorldLocation(AimPoint+FVector(-50,0,0));
}

void AHeir::DrawWeapon(int32 Variant)
{
    AttackVariant = Variant;
    DrawRemaining = 1.6f;
}

bool AHeir::IsWeaponStowed() const
{
    return Weapon && Weapon->IsVisible() && Weapon->GetRelativeTransform().Equals(StowedPose);
}

void AHeir::Flinch()
{
    FlinchTime = 0;
    FlinchClip = FMath::RandBool() ? FName(TEXT("HitChest")) : FName(TEXT("HitHead"));
}

void AHeir::Fall()
{
    FallTime = 0;
}

void AHeir::Rise()
{
    FallTime = FlinchTime = -1;
}

void AHeir::Nod()
{
    NodTime = 0;
}

FVector AHeir::Hand(int32 Side) const
{
    const FVector Local = Forearms[Side]->GetRelativeTransform().TransformPosition(Palm);
    return Arms[Side]->GetRelativeTransform().TransformPosition(Local);
}

FTransform AHeir::TorsoInModel() const
{
    return Torso->GetRelativeTransform()*Hips->GetRelativeTransform();
}

void AHeir::Reach(int32 Side, const FVector& Goal, float Weight)
{
    if (Weight <= 0) return;
    auto* Arm = Arms[Side].Get();
    auto* Forearm = Forearms[Side].Get();
    const FVector Scale = Arm->GetRelativeScale3D();
    const FVector Upper = Scale*Forearm->GetRelativeLocation();
    const FVector Lower = Scale*Palm;
    const FVector Target = TorsoInModel().InverseTransformPosition(Goal)-Arm->GetRelativeLocation();
    const FVector Axis = Target.GetSafeNormal();
    const double Span = FMath::Clamp(Target.Size(),Upper.Size()-Lower.Size()+.1,Upper.Size()+Lower.Size()-.1);
    const double Along = (Upper.SizeSquared()-Lower.SizeSquared()+Span*Span)/(2*Span);
    const FVector Pole(.45,Side ? .85 : -.85,-1);
    const FVector Out = FVector::VectorPlaneProject(Pole,Axis).GetSafeNormal();
    const FVector Elbow = Axis*Along+Out*FMath::Sqrt(FMath::Max(0.,Upper.SizeSquared()-Along*Along));
    const FQuat Shoulder = FQuat::FindBetweenNormals(Upper.GetSafeNormal(),Elbow.GetSafeNormal());
    const FVector Wrist = Shoulder.UnrotateVector(Axis*Span-Elbow)*Scale;
    const FQuat Bend = FQuat::FindBetweenNormals(Palm.GetSafeNormal(),Wrist.GetSafeNormal());
    Arm->SetRelativeRotation(FQuat::Slerp(Arm->GetRelativeTransform().GetRotation(),Shoulder,Weight));
    Forearm->SetRelativeRotation(FQuat::Slerp(Forearm->GetRelativeTransform().GetRotation(),Bend,Weight));
}

FVector AHeir::WeaponPoint() const
{
    if (WeaponKind == Training::Bow)
        return Strings[0]->GetComponentTransform().TransformPosition(FVector::UpVector);
    const double Height = Training::IsLegendary(WeaponId) ? TipHeight : WeaponKind == Training::Longsword ? 86 :
                          WeaponKind == Training::Dirk ? 45 : 110;
    return Weapon->GetComponentTransform().TransformPosition(FVector(-5,0,Height));
}

void AHeir::PoseWeapon(const FTransform& Ready, float AttackPhase)
{
    const bool Blade = WeaponKind == Training::Longsword || WeaponKind == Training::Dirk;
    const float T = FMath::SmoothStep(0.f,1.f,DrawAmount);
    FTransform Pose;
    Pose.Blend(StowedPose,Ready,T);
    if (T < 1.f)
    {
        const float Arc = 4*T*(1-T);
        Pose.AddToTranslation(FVector(0,WeaponKind == Training::Dirk ? 8 : 24,Blade ? 24 : 9)*Arc);
        if (WeaponKind == Training::Longsword)
        {
            // Sweep the blade outside the shoulder instead of through the head.
            const FQuat Side = FRotator(0,0,105).Quaternion();
            Pose.SetRotation(T < .5f ? FQuat::Slerp(StowedPose.GetRotation(),Side,T*2)
                                     : FQuat::Slerp(Side,Ready.GetRotation(),T*2-1));
        }
    }
    Weapon->SetRelativeTransform(Pose);
    if (WeaponKind == Training::Bow)
    {
        const float Pull = DrawAmount*FMath::SmoothStep(.25f,.72f,AttackPhase)*
                           (1-FMath::SmoothStep(1.f,1.12f,AttackPhase));
        const FVector Nock = FMath::Lerp(FVector(10,0,0),Pose.InverseTransformPosition(Hand(0)),Pull);
        for (int32 I=0; I<2; ++I)
        {
            const FVector Tip(10,0,I ? 56 : -56);
            const FVector ToNock = Nock-Tip;
            Strings[I]->SetRelativeTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector,ToNock.GetSafeNormal()),
                Tip,FVector(1,1,ToNock.Size())));
        }
    }
}

namespace
{
/** Weight of a one-shot overlay Time seconds into a clip of Length seconds. */
float Envelope(float Time, float Length, float In, float Out)
{
    return FMath::Clamp(Time/In,0.f,1.f)*FMath::Clamp((Length-Time)/Out,0.f,1.f);
}

FName AttackClip(int32 Weapon, int32 Variant)
{
    static const FName Names[3][Training::AttackCount] = {
        {TEXT("Sword0"),TEXT("Sword1"),TEXT("Sword2"),TEXT("Sword3"),TEXT("Sword4")},
        {TEXT("Dirk0"),TEXT("Dirk1"),TEXT("Dirk2"),TEXT("Dirk3"),TEXT("Dirk4")},
        {TEXT("Spell0"),TEXT("Spell1"),TEXT("Spell2"),TEXT("Spell3"),TEXT("Spell4")}};
    return Names[Weapon == Training::Longsword ? 0 : Weapon == Training::Dirk ? 1 : 2][Variant];
}
}

void AHeir::Animate(float Delta, float AttackPhase, int32 SpellIndex)
{
    const auto* Library = FHeirMotion::Get();
    if (!Library || !Hips) return;
    auto Clip = [Library](const TCHAR* Name) { return Library->Find(Name); };
    const bool Drawing = bKeepDrawn || DrawRemaining > 0;
    DrawRemaining = FMath::Max(0.f,DrawRemaining-Delta);
    DrawAmount = FMath::Clamp(DrawAmount + Delta*(Drawing ? 12.f : -3.5f),0.f,1.f);
    const bool Bow = WeaponKind == Training::Bow && Weapon;
    const float Speed = bCreating ? 0.f : GetVelocity().Size2D();
    Clock += Delta;
    Motion = FMath::FInterpConstantTo(Motion,FMath::Clamp(Speed/60.f,0.f,1.f),Delta,5.f);
    Sprint = FMath::FInterpConstantTo(Sprint,FMath::SmoothStep(340.f,420.f,Speed),Delta,6.f);

    // Walk, jog and sprint share one phase so their footfalls line up while blending.
    const int32 Gaits[] = {Clip(TEXT("Walk")),Clip(TEXT("Jog")),Clip(TEXT("Sprint"))};
    float Natural[3], Cycle[3];
    for (int32 I = 0; I < 3; ++I)
    {
        Natural[I] = Library->Clip(Gaits[I]).Speed;
        Cycle[I] = Natural[I]*Library->Duration(Gaits[I]);
    }
    const float Target = Speed < Natural[1] ? FMath::GetRangePct(Natural[0],Natural[1],Speed) :
                         1+FMath::GetRangePct(Natural[1],Natural[2],Speed);
    Gait = FMath::FInterpTo(Gait,FMath::Clamp(Target,0.f,2.f),Delta,6.f);
    const int32 Low = FMath::Min(int32(Gait),1);
    const float Mix = Gait-Low;
    const float Span = FMath::Lerp(Cycle[Low],Cycle[Low+1],Mix);
    Stride = FMath::Fmod(Stride+Delta*FMath::Max(Speed,30.f*Motion)/Span,1.f);
    FHeirPose Pose, Layer;
    Library->Sample(Gaits[Low],Stride*Library->Duration(Gaits[Low]),Pose);
    Library->Sample(Gaits[Low+1],Stride*Library->Duration(Gaits[Low+1]),Layer);
    Pose.Blend(Layer,Mix);
    const FHeirPose Moving = Pose;

    Library->Sample(Clip(TEXT("Idle")),Clock,Pose);
    if (Weapon && !Bow && DrawAmount > 0)
    {
        const bool Spell = WeaponKind == Training::Staff || WeaponKind == Training::Scepter;
        Library->Sample(Clip(Spell ? TEXT("SpellReady") : TEXT("SwordReady")),Clock,Layer);
        Pose.Blend(Layer,FMath::SmoothStep(0.f,1.f,DrawAmount));
    }
    TalkWeight = FMath::FInterpConstantTo(TalkWeight,bTalking ? 1.f : 0.f,Delta,3.f);
    if (TalkWeight > 0)
    {
        Library->Sample(Clip(Chore == INDEX_NONE && !bTalksBack ? TEXT("Listen") : TEXT("Talk")),Clock,Layer);
        Pose.Blend(Layer,FMath::SmoothStep(0.f,1.f,TalkWeight));
    }
    if (NodTime >= 0)
    {
        const int32 Id = Clip(TEXT("Nod"));
        NodTime += Delta;
        Library->Sample(Id,NodTime,Layer);
        Pose.Blend(Layer,Envelope(NodTime,Library->Duration(Id),.3f,.4f)*TalkWeight,HeirMask::Upper);
        if (NodTime > Library->Duration(Id)) NodTime = -1;
    }
    if (!Work.IsNone() && Work != LastWork && WorkWeight <= 0)
    {
        LastWork = Work;
        WorkClock = 0;
    }
    WorkWeight = FMath::FInterpConstantTo(WorkWeight,Work.IsNone() || Work != LastWork ? 0.f : 1.f,Delta,2.5f);
    if (WorkWeight > 0)
    {
        const int32 Id = Clip(*LastWork.ToString());
        WorkClock = FMath::Fmod(WorkClock+Delta,Library->Duration(Id));
        Library->Sample(Id,WorkClock,Layer);
        Pose.Blend(Layer,FMath::SmoothStep(0.f,1.f,WorkWeight));
    }
    Pose.Blend(Moving,FMath::SmoothStep(0.f,1.f,Motion));

    if (Steed) PoseSteed(Delta,Pose);

    const auto* Move = SpellIndex==INDEX_NONE ? nullptr : &SpellMotion::Moves[SpellIndex/Spells::Count][SpellIndex%Spells::Count];
    const bool DrawingString = !Move || SpellMotion::DrawsBow(*Move);
    Combat::FPose BowPose{};
    if (Bow)
    {
        BowPose = Combat::BowSample(AttackVariant,DrawingString ? AttackPhase : 2.f);
        Library->Sample(Clip(TEXT("SwordReady")),Clock,Layer);
        Pose.Blend(Layer,FMath::Clamp(BowPose.Crouch/15.f,0.f,1.f)*DrawAmount*(1-Motion),HeirMask::Legs);
    }
    else if (Weapon && AttackPhase < 2)
    {
        const int32 Id = Clip(*AttackClip(WeaponKind,AttackVariant).ToString());
        const auto& Strike = Library->Clip(Id);
        const float Length = Library->Duration(Id);
        const float Time = AttackPhase < 1 ? AttackPhase*Strike.Contact :
                           Strike.Contact+(AttackPhase-1)*(Length-Strike.Contact);
        Library->Sample(Id,Time,Layer);
        const float Weight = FMath::SmoothStep(0.f,.15f,AttackPhase)*(1-FMath::SmoothStep(1.55f,2.f,AttackPhase));
        Pose.Blend(Layer,Weight,HeirMask::Upper);
        Pose.Blend(Layer,Weight*(1-Motion),HeirMask::Legs);
    }
    SpellMotion::FGesture Gesture{};
    if (Move)
    {
        Gesture = SpellMotion::Sample(*Move,AttackPhase);
        SpellMotion::Pose(*Move,Gesture,Pose,BowPose,Bow);
    }
    if (FlinchTime >= 0)
    {
        const int32 Id = Clip(*FlinchClip.ToString());
        FlinchTime += Delta;
        Library->Sample(Id,FlinchTime,Layer);
        const float Weight = Envelope(FlinchTime,Library->Duration(Id)+.15f,.05f,.2f);
        Pose.Blend(Layer,Weight,HeirMask::Upper);
        Pose.Blend(Layer,Weight*.5f*(1-Motion),HeirMask::Legs);
        if (FlinchTime > Library->Duration(Id)+.15f) FlinchTime = -1;
    }
    if (FallTime >= 0)
    {
        FallTime += Delta;
        Library->Sample(Clip(TEXT("Death")),FallTime,Layer);
        Pose.Blend(Layer,FMath::Clamp(FallTime/.12f,0.f,1.f));
    }

    if (OutfitMesh && bCreating && Weapon && !Drawing && DrawAmount == 0)
    {
        Pose.Shift = FVector::ZeroVector;
        for (auto& Q : Pose.Rotation) Q = FQuat::Identity;
        Pose.Rotation[int32(EHeirPart::Head)] = FRotator(-4,0,0).Quaternion();
        Pose.Rotation[int32(EHeirPart::Thigh0)] = FRotator(2,0,3).Quaternion();
        Pose.Rotation[int32(EHeirPart::Thigh1)] = FRotator(-2,0,3).Quaternion();
    }
    auto R = [&Pose](EHeirPart Part) { return Pose.Rotation[int32(Part)]; };
    Hips->SetRelativeLocationAndRotation(FVector(0,0,Pelvis)+Pose.Shift,R(EHeirPart::Hips));
    FQuat Lean = R(EHeirPart::Torso);
    if (Bow && DrawAmount > 0)
    {
        const FQuat Aim = R(EHeirPart::Hips).Inverse()*BowPose.Body.Quaternion();
        Lean = FQuat::Slerp(Lean,Aim,DrawAmount);
    }
    Torso->SetRelativeLocationAndRotation(Lean.RotateVector(FVector(0,0,-Pelvis)),Lean);
    Head->SetRelativeRotation(R(EHeirPart::Head));
    for (int32 I = 0; I < 2; ++I)
    {
        const auto& Q = Pose.Rotation;
        const int32 Arm = int32(I ? EHeirPart::Arm1 : EHeirPart::Arm0);
        const int32 Leg = int32(I ? EHeirPart::Thigh1 : EHeirPart::Thigh0);
        Arms[I]->SetRelativeRotation(Q[Arm]);
        Forearms[I]->SetRelativeRotation(Q[Arm+1]);
        Legs[I]->SetRelativeRotation(Q[Leg]);
        Shins[I]->SetRelativeRotation(Q[Leg+1]);
        Feet[I]->SetRelativeRotation(Q[Leg+2]);
        const FVector Knee = Q[Leg].RotateVector(FVector(0,0,-1));
        Panels[I]->SetRelativeRotation(FRotator(FMath::Min(6.f,FMath::RadiansToDegrees(FMath::Atan2(Knee.X,-Knee.Z))),0,0));
    }
    if (CapeTrain)
    {
        const float Beat = FMath::Sin(2*PI*Stride)*Motion;
        const float Lift = Motion*(6+Sprint*18+3*FMath::Sin(4*PI*Stride));
        CapeTrain->SetRelativeRotation(FRotator(Lift,0,-Beat*3));
    }
    if (Tool && bCastRod)
        Tool->SetWorldRotation(FRotationMatrix::MakeFromZY(GetActorForwardVector()*.8f+FVector::UpVector*.6f,FVector::DownVector).ToQuat());
    else if (Tool) Tool->SetRelativeRotation(R(EHeirPart::Hand1)*ToolTurn);
    if (Weapon)
    {
        if (Bow)
        {
            Reach(1,BowPose.Grip,DrawAmount);
            Reach(0,BowPose.FreeHand,DrawAmount);
            const FQuat Local = TorsoInModel().GetRotation().Inverse()*BowPose.Weapon.Quaternion();
            PoseWeapon(AtGrip(WeaponKind,Hand(1),Local.Rotator()),DrawingString ? AttackPhase : 2.f);
        }
        else
        {
            if (Move && FallTime < 0 && FlinchTime < 0)
                Reach(0,Gesture.Palm,Gesture.OffHand);
            const FTransform Wrist(R(EHeirPart::Hand1),Palm);
            const FTransform Grip(Library->Grip,-Library->Grip.RotateVector(FVector(-5,0,0)));
            FTransform Ready = Grip*Wrist*Forearms[1]->GetRelativeTransform()*Arms[1]->GetRelativeTransform();
            FVector HandGoal, StaffAxis;
            const bool Focus = WeaponKind == Training::Staff || WeaponKind == Training::Scepter;
            if (Focus && Move && FallTime < 0 && FlinchTime < 0 && SpellMotion::StaffPose(*Move,Gesture,HandGoal,StaffAxis))
            {
                Reach(1,HandGoal,Gesture.Weight);
                const FVector LocalAxis = TorsoInModel().InverseTransformVectorNoScale(StaffAxis).GetSafeNormal();
                const auto Rotation = FQuat::FindBetweenNormals(FVector::UpVector,LocalAxis);
                const auto Angles = FQuat::Slerp(Ready.GetRotation(),Rotation,Gesture.Weight);
                Ready = AtGrip(WeaponKind,Hand(1),Angles.Rotator());
            }
            PoseWeapon(Ready,AttackPhase);
        }
    }
    if (OutfitMesh) PoseOutfit();
    const float Yaw = bCreating ? PreviewYaw : 180;
    Model->SetRelativeRotation(FRotator(0,Yaw,0));
    Model->SetRelativeLocation(FVector(0,0,-100));
    if (Steed) Model->SetRelativeTransform(FTransform(FVector(0,0,-Pelvis))*SteedParts[Saddle]->GetRelativeTransform()*Steed->GetRelativeTransform());
}

void AHeir::Mount(const FString& Coat)
{
    auto* Move = GetCharacterMovement();
    if (Steed)
    {
        for (const auto& Part : SteedParts) Part->DestroyComponent();
        SteedParts.Reset();
        Steed->DestroyComponent();
        Steed = nullptr;
        const auto* Usual = GetDefault<AHeir>()->GetCharacterMovement();
        Move->RotationRate = Usual->RotationRate;
        Move->BrakingDecelerationWalking = Usual->BrakingDecelerationWalking;
        Move->MaxAcceleration = Usual->MaxAcceleration;
        Move->MaxStepHeight = Usual->MaxStepHeight;
    }
    if (Coat.IsEmpty() || !FHeirMotion::Riding()) return;
    static TMap<FString,TSharedPtr<const FVoxelMotion>> Stable;
    auto& Known = Stable.FindOrAdd(Coat);
    if (!Known)
    {
        auto Fresh = MakeShared<FVoxelMotion>();
        if (!Fresh->Load(TEXT("Horse")/Coat,4)) return;
        Known = Fresh;
    }
    SteedMotion = Known;
    Saddle = SteedMotion->Names.IndexOfByKey(Coat+TEXT(".saddle"));
    if (Saddle==INDEX_NONE) return;
    Steed = NewObject<USceneComponent>(this);
    Steed->SetupAttachment(GetRootComponent());
    Steed->SetRelativeLocationAndRotation(FVector(0,0,-100),FRotator(0,180,0));
    Steed->RegisterComponent();
    for (const auto& Name : SteedMotion->Names) SteedParts.Add(Voxel::Add(Steed,TEXT("Horse")/Name));
    bKeepDrawn = false;
    DrawRemaining = Canter = Hoof = 0;
    Move->RotationRate = FRotator(0,330,0);
    Move->BrakingDecelerationWalking = 1700;
    Move->MaxAcceleration = 1500;
    Move->MaxStepHeight = 32;
}

/** Runs the horse's gaits and the rider's with one stride, so the seat follows the back beneath it. */
void AHeir::PoseSteed(float Delta, FHeirPose& Pose)
{
    enum { Stand, Walk, Gallop };
    constexpr float Ground[] = {0,180,500};
    const auto* Library = FHeirMotion::Riding();
    const float Speed = GetVelocity().Size2D();
    // Standing, walking and galloping are 0, 1 and 2, with anything between a mix of its neighbours.
    const float Goal = Speed<20 ? 0 : Speed<260 ? FMath::GetRangePct(20.f,160.f,Speed) : 1+FMath::GetRangePct(260.f,640.f,Speed);
    Canter = FMath::FInterpTo(Canter,FMath::Clamp(Goal,0.f,2.f),Delta,5);
    const int32 Low = FMath::Min(int32(Canter),1);
    const float Mix = Canter-Low, Length = Low==Stand ? Ground[Walk] : FMath::Lerp(Ground[Walk],Ground[Gallop],Mix);
    Hoof = FMath::Fmod(Hoof+Delta*FMath::Min(Speed/Length,2.5f),1.f);
    HoofIdle += Delta;
    auto Beat=[&](int32 Clip) {
        const float End = SteedMotion->Frames[Clip]-1;
        return Clip==Stand ? FMath::Fmod(HoofIdle*SteedMotion->Fps,End) : Hoof*End;
    };
    const int32 Count = SteedParts.Num();
    auto At=[&](int32 Clip, float Sample, int32 Part) {
        const int32 First = FMath::Min(FMath::FloorToInt(Sample),SteedMotion->Frames[Clip]-2), Offset = (SteedMotion->Start[Clip]+First)*Count+Part;
        FTransform Mixed;
        Mixed.Blend(SteedMotion->Poses[Offset],SteedMotion->Poses[Offset+Count],Sample-First);
        return Mixed;
    };
    const float A = Beat(Low), B = Beat(Low+1);
    for (int32 I=0; I<Count; ++I)
    {
        FTransform Mixed;
        Mixed.Blend(At(Low,A,I),At(Low+1,B,I),Mix);
        SteedParts[I]->SetRelativeTransform(Mixed);
    }
    const TCHAR* const Names[] = {TEXT("Ride"),TEXT("RideWalk"),TEXT("RideGallop")};
    FHeirPose Layer;
    auto Seat=[&](int32 Clip, FHeirPose& Out) {
        const int32 Id = Library->Find(Names[Clip]);
        Library->Sample(Id,Clip==Stand ? HoofIdle : Hoof*Library->Duration(Id),Out);
    };
    Seat(Low,Pose);
    Seat(Low+1,Layer);
    Pose.Blend(Layer,Mix);
}


void AHeir::ZoomBy(float Steps, float MaxDistance, float MinDistance)
{
    // Keep the first wheel step at 80 cm from the default view.
    constexpr float Ratio = 980.f/1060.f;
    if (Steps != 0) Distance *= FMath::Pow(Ratio,Steps);
    Distance = FMath::Clamp(Distance,MinDistance,MaxDistance);
}

void AHeir::CalcCamera(float DeltaTime, FMinimalViewInfo& View)
{
    const float Desired = bTalking ? 1070.f : Distance*(bOutside ? 1.88f : 1.f);
    CurrentDistance = FMath::FInterpTo(CurrentDistance,Desired,DeltaTime,9);
    View.FOV = bCreating ? 46 : 54;
    View.Rotation = FRotator(bCreating ? -12 : -49,0,0);
    const float Close = 1.f-FMath::SmoothStep(230.f,500.f,CurrentDistance);
    const FVector Offset = bCreating ? FVector(0,-90,0) : FVector(0,0,-12+56*Close);
    View.Location = GetActorLocation()+Offset-View.Rotation.Vector()*(bCreating ? 645 : CurrentDistance);
    Voxel::FitSun(bCreating ? 645 : CurrentDistance);
}
