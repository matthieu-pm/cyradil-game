#include "Cyradil.h"
#include "Voxel.h"
#include "HeirMotion.h"
#include "CombatPose.h"
#include "Camera/CameraTypes.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

const TArray<FString> UHeirSave::HairStyles = {
    TEXT("Tousled"), TEXT("Long"), TEXT("Braid"), TEXT("Topknot"), TEXT("Windswept"), TEXT("Feathered")
};

void UHeirSave::Validate()
{
    HeirName = HeirName.TrimStartAndEnd().Left(24);
    Appearance = FMath::Clamp(Appearance,0,1);
    Body = FMath::Clamp(Body,0,1);
    Race = FMath::Clamp(Race,0,4);
    Job = FMath::Clamp(Job,0,4);
    Hair = FMath::Clamp(Hair,0,HairStyles.Num()-1);
    Color = FMath::Clamp(Color,0,5);
    Hood = FMath::Clamp(Hood,0,Training::HeadCount-1);
    Cloak = FMath::Clamp(Cloak,0,Training::CapeCount-1);
    Coat = FMath::Clamp(Coat,0,Training::TorsoCount-1);
    Gloves = FMath::Clamp(Gloves,0,Training::HandsCount-1);
    Boots = FMath::Clamp(Boots,0,Training::FeetCount-1);
    Tone = FMath::Clamp(Tone,0,4);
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
    for (auto& Item : Items) Item.Bonus.SetNumZeroed(Training::StatCount);
    Items.RemoveAll([](const FHeirItem& Item) { return !Item.Rule().Valid(); });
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
    const float Back = Look.IsEmber() ? 32.f : Look.Cloak == 0 ? 34.f : Look.Cloak == Training::NoCape ? 17.f : 26.f;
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

    auto Joint = [this](USceneComponent* Parent) {
        auto* Part = NewObject<USceneComponent>(this);
        Part->SetupAttachment(Parent);
        Part->RegisterComponent();
        return Part;
    };
    Hips = Joint(Model);
    Hips->SetRelativeLocation(FVector(0,0,Pelvis));
    Torso = Joint(Hips);
    Torso->SetRelativeLocation(FVector(0,0,-Pelvis));
    Head = Joint(Torso);
    Head->SetRelativeLocation(FVector(0,0,Neck));

    Ember = nullptr;
    if (Look.IsEmber())
    {
        if (auto* Mesh = LoadObject<USkeletalMesh>(nullptr,TEXT("/Game/Art/Ember/SK_Ember.SK_Ember")))
        {
            Model->SetRelativeScale3D(FVector::OneVector);
            Ember = NewObject<UPoseableMeshComponent>(this);
            Ember->SetupAttachment(Model);
            Ember->SetSkinnedAssetAndUpdate(Mesh);
            Ember->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Ember->RegisterComponent();
            CapeTrain = Joint(Torso);
            CapeTrain->SetRelativeLocation(FVector(14,0,113));
        }
    }
    const bool OriginalCoat = Ember && Look.EmberPiece(Loot::Torso);
    const bool OriginalHands = Ember && Look.EmberPiece(Loot::Hands);
    const bool OriginalBoots = Ember && Look.EmberPiece(Loot::Feet);
    const bool OriginalCape = Ember && Look.EmberPiece(Loot::Cloak);
    bEmberPortrait = OriginalCoat && OriginalHands && OriginalBoots && OriginalCape && Look.Hood == Training::NoHead;
    if (Ember)
    {
        auto Show = [this](FName Name, bool Visible) {
            const int32 Slot = Ember->GetMaterialIndex(Name);
            check(Slot != INDEX_NONE);
            Ember->ShowMaterialSection(Slot,Slot,Visible,0);
        };
        Show(TEXT("EmberCoat"),OriginalCoat);
        Show(TEXT("EmberGloves"),OriginalHands);
        Show(TEXT("EmberBoots"),OriginalBoots);
        Show(TEXT("EmberCape"),OriginalCape);
        if (Look.Hood != Training::NoHead)
        {
            auto* Hat = Voxel::Add(Head,TEXT("Hood")+FString::FromInt(Look.Hood),FVector(0,0,-Neck+3));
            Hat->SetRelativeScale3D(FVector(1.05,1.05,1));
        }
        if (!OriginalCape && Look.Cloak != Training::NoCape)
        {
            const FString Cape = FString::FromInt(Look.Cloak);
            Voxel::Add(Torso,TEXT("Cape")+Cape);
            Voxel::Add(CapeTrain,TEXT("Train")+Cape);
        }
        if (!OriginalCoat)
        {
            Voxel::Add(Torso,TEXT("Tunic")+FString::FromInt(Look.Coat)+TEXT("1"));
            if (Look.Coat < Training::StarterTorsos) Voxel::Add(Torso,TEXT("Belt1"));
        }
    }
    else DressCustom(Look);

    auto Part = [&Joint](bool Hidden, USceneComponent* Parent, const FString& Name, FVector Offset) -> USceneComponent* {
        if (!Hidden) return Voxel::Add(Parent,Name,Offset);
        auto* Node = Joint(Parent);
        Node->SetRelativeLocation(Offset);
        return Node;
    };
    const FString Boots = FString::FromInt(Look.Boots);
    const FString Coat = FString::FromInt(Look.Coat);
    const int32 Shoulder = Ember ? 17 : 18-Look.Body;
    for (int32 S : {-1,1})
    {
        Panels.Add(Part(OriginalCoat,Hips,TEXT("Panel")+Coat+FString::FromInt(Panels.Num()),FVector(-10,0,104-Pelvis)));
        Legs.Add(Part(OriginalCoat,Hips,TEXT("Thigh"),FVector(0,S*11,0)));
        if (S < 0) Legs.Last()->SetRelativeScale3D(FVector(1,-1,1));
        Shins.Add(Part(OriginalBoots,Legs.Last(),TEXT("Boot")+Boots,FVector(0,0,-Thigh)));
        Feet.Add(Part(OriginalBoots,Shins.Last(),TEXT("Foot")+Boots,FVector(0,0,-Shin)));
        auto* Arm = Part(OriginalCoat,Torso,TEXT("Sleeve")+Coat,FVector(0,S*Shoulder,140));
        if (S < 0) Arm->SetRelativeScale3D(FVector(1,-1,1));
        Arms.Add(Arm);
        Forearms.Add(Part(OriginalHands,Arm,TEXT("Glove")+FString::FromInt(Look.Gloves),FVector(-2,5,-29)));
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

void AHeir::DressCustom(const UHeirSave& Look)
{
    static const TCHAR* Hair[] = {TEXT("733836"),TEXT("291f2c"),TEXT("f5c379"),TEXT("c64729"),TEXT("d9e3eb"),TEXT("384779")};
    static const TCHAR* Skin[] = {TEXT("ffdab3"),TEXT("eeb27c"),TEXT("be774e"),TEXT("885237"),TEXT("522e29")};
    static const TCHAR* Fiend[] = {TEXT("f59a81"),TEXT("d96a56"),TEXT("ba3d40"),TEXT("872735"),TEXT("532338")};
    static const TCHAR* Ash[] = {TEXT("c6bddf"),TEXT("978bc2"),TEXT("786498"),TEXT("584979"),TEXT("39334e")};
    const FColor Dye = FColor::FromHex(Hair[Look.Color]);
    const FColor Flesh = FColor::FromHex((Look.Race == 3 ? Fiend : Look.Race == 4 ? Ash : Skin)[Look.Tone]);
    const FString Coat = FString::FromInt(Look.Coat);
    const FString Shape = FString::FromInt(Look.Body);
    const FVector Skull(0,0,-Neck);
    Model->SetRelativeScale3D(Look.Race == 2 ? FVector(1.09,1.14,1) : FVector::OneVector);
    Voxel::Add(Head,TEXT("Face"),Skull,Flesh);
    Voxel::Add(Head,TEXT("Eyes"),Skull);
    FString HairMesh = TEXT("Hair")+FString::FromInt(Look.Hair);
    if (Look.Hood != Training::NoHead && Look.Hair >= 4) HairMesh += TEXT("Tucked");
    Voxel::Add(Head,HairMesh,Skull,Dye);
    if (Look.Race == 1 || Look.Race == 4) Voxel::Add(Head,TEXT("Ears"),Skull,Flesh);
    if (Look.Race == 2 && Look.Body == 0) Voxel::Add(Head,TEXT("Beard"),Skull,Dye);
    if (Look.Race == 3) Voxel::Add(Head,TEXT("Horns"),Skull);
    Voxel::Add(Torso,TEXT("Tunic")+Coat+Shape);
    // Newer torso pieces model their own waist, so the starter belt and straps would hide their shape.
    if (Look.Coat < Training::StarterTorsos) Voxel::Add(Torso,TEXT("Belt")+Shape);
    if (Look.Hood != Training::NoHead) Voxel::Add(Head,TEXT("Hood")+FString::FromInt(Look.Hood),Skull);
    if (Look.Cloak != Training::NoCape)
    {
        const FString Cape = FString::FromInt(Look.Cloak);
        Voxel::Add(Torso,TEXT("Cape")+Cape);
        CapeTrain = Voxel::Add(Torso,TEXT("Train")+Cape,FVector(14,0,113));
    }
}

void AHeir::PoseEmber(bool bPortrait)
{
    // The source hand touches the coat. Switch to the free sleeve for gameplay.
    if (bPortrait)
    {
        if (Ember->GetBoneScaleByName(TEXT("Arm0"),EBoneSpaces::ComponentSpace).IsNearlyZero()) return;
        Ember->BoneSpaceTransforms = Ember->GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose();
        Ember->SetBoneScaleByName(TEXT("Arm0"),FVector::ZeroVector,EBoneSpaces::ComponentSpace);
        return;
    }
    auto Match = [this](FName Name, USceneComponent* Part) {
        FTransform Pose = Part->GetComponentTransform().GetRelativeTransform(Model->GetComponentTransform());
        Pose.SetScale3D(FVector::OneVector);
        if (Part == Torso) Pose.SetLocation(Hips->GetRelativeLocation());
        Ember->SetBoneTransformByName(Name,Pose,EBoneSpaces::ComponentSpace);
    };
    Match(TEXT("Hips"),Hips);
    Match(TEXT("Torso"),Torso);
    Match(TEXT("Head"),Head);
    Match(TEXT("Cape"),CapeTrain);
    Ember->SetBoneScaleByName(TEXT("Portrait"),FVector::ZeroVector,EBoneSpaces::ComponentSpace);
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

void AHeir::ToggleWeapon()
{
    bKeepDrawn = !bKeepDrawn && DrawRemaining <= 0;
    DrawRemaining = 0;
}

void AHeir::StartAttack(const Training::FSkill& Skill)
{
    DrawWeapon(FMath::RandHelper(Training::AttackCount));
    bReleased = false;
    Effect->SetLightColor(FLinearColor::FromSRGBColor(FColor(Skill.Color>>16,Skill.Color>>8,Skill.Color)));
}

void AHeir::AnimateAttack(float Delta, const Training::FAttack& Attack, const Training::FSkill& Skill, FVector AimPoint)
{
    const bool bCasting = Attack.Impact > 0;
    const bool bHit = Attack.Flash > 0;
    const float Phase = Attack.MotionPhase(Skill,WeaponId);
    Animate(Delta,Phase);
    if (bCasting && !Attack.HasTarget)
        AimPoint = GetActorLocation()+GetActorForwardVector()*Skill.Reach;
    const bool Bow = WeaponKind == Training::Bow;
    const bool Magic = WeaponKind == Training::Staff || WeaponKind == Training::Scepter;
    const bool Flying = Phase >= 1.f;
    Arrow->SetVisibility(Bow && bCasting && Phase > .28f);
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

void AHeir::Animate(float Delta, float AttackPhase)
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
        Library->Sample(Clip(Chore == INDEX_NONE ? TEXT("Listen") : TEXT("Talk")),Clock,Layer);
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

    Combat::FPose BowPose{};
    if (Bow)
    {
        BowPose = Combat::BowSample(AttackVariant,AttackPhase);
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

    if (Ember && bCreating && Weapon && !Drawing && DrawAmount == 0)
    {
        // Keep the fitting pose still so mixed sleeves and boots line up while browsing.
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
    if (Tool) Tool->SetRelativeRotation(R(EHeirPart::Hand1));
    if (Weapon)
    {
        if (Bow)
        {
            Reach(1,BowPose.Grip,DrawAmount);
            Reach(0,BowPose.FreeHand,DrawAmount);
            const FQuat Local = TorsoInModel().GetRotation().Inverse()*BowPose.Weapon.Quaternion();
            PoseWeapon(AtGrip(WeaponKind,Hand(1),Local.Rotator()),AttackPhase);
        }
        else
        {
            const FTransform Wrist(R(EHeirPart::Hand1),Palm);
            const FTransform Grip(Library->Grip,-Library->Grip.RotateVector(FVector(-5,0,0)));
            PoseWeapon(Grip*Wrist*Forearms[1]->GetRelativeTransform()*Arms[1]->GetRelativeTransform(),AttackPhase);
        }
    }
    if (Ember) PoseEmber(bEmberPortrait && bCreating && Weapon && !Drawing && DrawAmount == 0);
    const float Yaw = bCreating ? PreviewYaw + (bEmberPortrait ? 30 : 0) : 180;
    Model->SetRelativeRotation(FRotator(0,Yaw,0));
    Model->SetRelativeLocation(FVector(0,0,-100));
}


void AHeir::CalcCamera(float DeltaTime, FMinimalViewInfo& View)
{
    const float Desired = bTalking ? 1070.f : Distance*(bOutside ? 1.88f : 1.f);
    CurrentDistance = FMath::FInterpTo(CurrentDistance,Desired,DeltaTime,9);
    View.FOV = bCreating ? 46 : 54;
    View.Rotation = FRotator(bCreating ? -12 : -49,0,0);
    const FVector Offset = bCreating ? FVector(0,-90,0) : FVector(0,0,-12);
    View.Location = GetActorLocation()+Offset-View.Rotation.Vector()*(bCreating ? 645 : CurrentDistance);
}
