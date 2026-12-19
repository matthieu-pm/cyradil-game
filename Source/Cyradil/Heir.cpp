#include "Cyradil.h"
#include "Voxel.h"
#include "Stride.h"
#include "CombatPose.h"
#include "Camera/CameraTypes.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

const TArray<FString> UHeirSave::HairStyles = {
    TEXT("Tousled"), TEXT("Long"), TEXT("Braid"), TEXT("Topknot"), TEXT("Windswept"), TEXT("Feathered")
};

void UHeirSave::Validate()
{
    HeirName = HeirName.TrimStartAndEnd().Left(24);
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
FTransform AtGrip(int32 Kind, FVector Position, FRotator Rotation)
{
    const FVector Pivot(Kind == Training::Bow ? -6 : -5,0,0);
    return FTransform(Rotation,Position - Rotation.RotateVector(Pivot));
}

FTransform CarryPose(const UHeirSave& Look)
{
    const float Back = Look.Cloak == 0 ? 34.f : Look.Cloak == Training::NoCape ? 17.f : 26.f;
    const int32 Kind = Training::Form(Look.Held);
    switch (Kind)
    {
    case Training::Longsword: return AtGrip(Kind,FVector(Back,29,155),FRotator(0,0,-144));
    case Training::Dirk: return AtGrip(Kind,FVector(-4,21,119),FRotator(28,0,173));
    case Training::Bow: return AtGrip(Kind,FVector(Back+1,0,119),FRotator(0,0,43));
    default: return AtGrip(Kind,FVector(Back,-5,98),FRotator(0,0,24));
    }
}
}

void AHeir::Dress(const UHeirSave& Look)
{
    Phase = Motion = Sprint = 0;
    Strings.Reset();
    Arms.Reset();
    Forearms.Reset();
    Shins.Reset();
    Feet.Reset();
    Legs.Reset();
    Panels.Reset();
    CapeTrain = nullptr;
    TArray<USceneComponent*> Old;
    Model->GetChildrenComponents(true, Old);
    for (int32 I = Old.Num()-1; I >= 0; --I) Old[I]->DestroyComponent();

    Torso = NewObject<USceneComponent>(this);
    Torso->SetupAttachment(Model);
    Torso->RegisterComponent();

    static const TCHAR* Hair[] = {TEXT("733836"),TEXT("291f2c"),TEXT("f5c379"),TEXT("c64729"),TEXT("d9e3eb"),TEXT("384779")};
    static const TCHAR* Skin[] = {TEXT("ffdab3"),TEXT("eeb27c"),TEXT("be774e"),TEXT("885237"),TEXT("522e29")};
    static const TCHAR* Fiend[] = {TEXT("f59a81"),TEXT("d96a56"),TEXT("ba3d40"),TEXT("872735"),TEXT("532338")};
    static const TCHAR* Ash[] = {TEXT("c6bddf"),TEXT("978bc2"),TEXT("786498"),TEXT("584979"),TEXT("39334e")};
    const FColor Dye = FColor::FromHex(Hair[Look.Color]);
    const FColor Flesh = FColor::FromHex((Look.Race == 3 ? Fiend : Look.Race == 4 ? Ash : Skin)[Look.Tone]);
    const FString Coat = FString::FromInt(Look.Coat);
    const FString Shape = FString::FromInt(Look.Body);
    Model->SetRelativeScale3D(Look.Race == 2 ? FVector(1.09,1.14,1) : FVector::OneVector);
    Voxel::Add(Torso,TEXT("Face"),{},Flesh);
    Voxel::Add(Torso,TEXT("Eyes"));
    FString HairMesh = TEXT("Hair")+FString::FromInt(Look.Hair);
    if (Look.Hood != Training::NoHead && Look.Hair >= 4) HairMesh += TEXT("Tucked");
    Voxel::Add(Torso,HairMesh,{},Dye);
    if (Look.Race == 1 || Look.Race == 4) Voxel::Add(Torso,TEXT("Ears"),{},Flesh);
    if (Look.Race == 2 && Look.Body == 0) Voxel::Add(Torso,TEXT("Beard"),{},Dye);
    if (Look.Race == 3) Voxel::Add(Torso,TEXT("Horns"));
    Voxel::Add(Torso,TEXT("Tunic")+Coat+Shape);
    // Newer torso pieces model their own waist, so the starter belt and straps would hide their shape.
    if (Look.Coat < Training::StarterTorsos) Voxel::Add(Torso,TEXT("Belt")+Shape);
    if (Look.Hood != Training::NoHead) Voxel::Add(Torso,TEXT("Hood")+FString::FromInt(Look.Hood));
    if (Look.Cloak != Training::NoCape)
    {
        const FString Cape = FString::FromInt(Look.Cloak);
        Voxel::Add(Torso,TEXT("Cape")+Cape);
        CapeTrain = Voxel::Add(Torso,TEXT("Train")+Cape,FVector(14,0,113));
    }
    const FString Boots = FString::FromInt(Look.Boots);
    for (int32 S : {-1,1})
    {
        Panels.Add(Voxel::Add(Model,TEXT("Panel")+Coat+FString::FromInt(Panels.Num()),FVector(-10,0,104)));
        Legs.Add(Voxel::Add(Model,TEXT("Thigh"),FVector(0,S*11,101)));
        if (S < 0) Legs.Last()->SetRelativeScale3D(FVector(1,-1,1));
        Shins.Add(Voxel::Add(Legs.Last(),TEXT("Boot")+Boots,FVector(0,0,-Stride::Thigh)));
        Feet.Add(Voxel::Add(Shins.Last(),TEXT("Foot")+Boots,FVector(0,0,-Stride::Shin)));
        auto* Arm = Voxel::Add(Torso,TEXT("Sleeve")+Coat,FVector(0,S*(18-Look.Body),140));
        if (S < 0) Arm->SetRelativeScale3D(FVector(1,-1,1));
        Arms.Add(Arm);
        Forearms.Add(Voxel::Add(Arm,TEXT("Glove")+FString::FromInt(Look.Gloves),FVector(-2,5,-29)));
    }
    if (Chore != INDEX_NONE)
    {
        Voxel::Add(Forearms.Last(),TEXT("Village/Tool")+FString::FromInt(Chore),FVector(-7,7,-22));
        return;
    }
    WeaponId = Look.Held;
    WeaponKind = Training::Form(WeaponId);
    DrawRemaining = DrawAmount = 0;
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
    PoseWeapon(FRotator::ZeroRotator,2);
    // Legendary swords ride bare on the back.
    if ((WeaponKind == Training::Longsword || WeaponKind == Training::Dirk) && !Training::IsLegendary(WeaponId))
        Voxel::Add(Torso,TEXT("Scabbard")+Id)->SetRelativeTransform(StowedPose);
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

namespace
{
const FVector Palm(-7,7,-22);
}

FVector AHeir::Hand(int32 Side) const
{
    const FVector Local = Forearms[Side]->GetRelativeTransform().TransformPosition(Palm);
    return Arms[Side]->GetRelativeTransform().TransformPosition(Local);
}

void AHeir::Reach(int32 Side, const FVector& Goal, float Weight)
{
    if (Weight <= 0) return;
    auto* Arm = Arms[Side].Get();
    auto* Forearm = Forearms[Side].Get();
    const FVector Scale = Arm->GetRelativeScale3D();
    const FVector Upper = Scale*Forearm->GetRelativeLocation();
    const FVector Lower = Scale*Palm;
    const FVector Target = Torso->GetRelativeTransform().InverseTransformPosition(Goal)-Arm->GetRelativeLocation();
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

void AHeir::PoseWeapon(FRotator Rotation, float AttackPhase)
{
    const FVector Grip = Hand(1);
    const bool Blade = WeaponKind == Training::Longsword || WeaponKind == Training::Dirk;
    const FQuat Local = Torso->GetRelativeTransform().GetRotation().Inverse()*Rotation.Quaternion();
    const auto Ready = AtGrip(WeaponKind,Grip,Local.Rotator());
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

void AHeir::Animate(float Delta, float AttackPhase)
{
    const bool Drawing = DrawRemaining > 0;
    DrawRemaining = FMath::Max(0.f,DrawRemaining-Delta);
    DrawAmount = FMath::Clamp(DrawAmount + Delta*(Drawing ? 12.f : -3.5f),0.f,1.f);
    const float Speed = bCreating ? 0.f : GetVelocity().Size2D();
    Motion = FMath::FInterpConstantTo(Motion,FMath::Clamp(Speed/165.f,0.f,1.f),Delta,8.f);
    Sprint = FMath::FInterpConstantTo(Sprint,FMath::SmoothStep(340.f,420.f,Speed),Delta,6.f);
    const auto Pose = Combat::Sample(WeaponKind,AttackVariant,AttackPhase);
    Stride::FCycle Cycle{Phase,Motion,Sprint,Pose.Crouch*DrawAmount*(1-Motion)};
    Phase = Motion == 0 ? 0 : FMath::Fmod(Phase+Delta*Speed/Cycle.Length(),1.f);
    Cycle.Phase = Phase;
    const float Beat = FMath::Sin(Cycle.Beat())*Motion;
    const FVector Hip(0,0,101);
    const FRotator Travel(Motion*(4+Sprint*10),-Beat*(4+Sprint*5),Beat*2);
    FRotator Lean = Travel*(1-.75f*DrawAmount)+Pose.Body*DrawAmount;
    Lean.Pitch += Effort*(Chore == 1 ? 27 : 10);
    Torso->SetRelativeLocationAndRotation(Hip-Lean.RotateVector(Hip),Lean);
    if (CapeTrain)
    {
        const float Lift = Motion*(6+Sprint*18+3*FMath::Sin(2*Cycle.Beat()));
        CapeTrain->SetRelativeRotation(FRotator(Lift,0,-Beat*3));
    }
    for (int32 I = 0; I < Arms.Num(); ++I)
    {
        const auto Step = Cycle.Leg(I);
        Panels[I]->SetRelativeRotation(FRotator(FMath::Min(6.f,Step.Hip),0,0));
        Legs[I]->SetRelativeRotation(FRotator(Step.Hip,0,0));
        Shins[I]->SetRelativeRotation(FRotator(Step.Knee,0,0));
        Feet[I]->SetRelativeRotation(FRotator(Step.Ankle,0,0));
        const float Swing = I ? Beat : -Beat;
        const float Shoulder = Motion*(6+Sprint*14)+Swing*(22+Sprint*24);
        const float Elbow = Motion*(18+Sprint*49)-Swing*9;
        Arms[I]->SetRelativeRotation(FRotator(Shoulder-(I ? (Chore==2 ? 48 : 16)*Effort : 8*Effort),0,0));
        Forearms[I]->SetRelativeRotation(FRotator(-Elbow-(I ? 27 : 9)*Effort,0,0));
        Reach(I,I ? Pose.Grip : Pose.FreeHand,DrawAmount);
    }
    if (Weapon) PoseWeapon(Pose.Weapon,AttackPhase);
    const float Yaw = bCreating ? PreviewYaw : 180;
    Model->SetRelativeRotation(FRotator(0,Yaw,0));
    Model->SetRelativeLocation(FVector(0,0,-100+Cycle.Height()-Stride::Thigh-Stride::Shin));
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
