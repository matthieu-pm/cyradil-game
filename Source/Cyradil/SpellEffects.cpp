#include "Cyradil.h"
#include "SpellKit.h"
#include "ProceduralMeshComponent.h"

namespace
{
using namespace SpellFx;

/** Seconds an effect keeps playing after its release. */
constexpr float Linger = 1.25f;

struct FSpellVisual : FFxKit
{
    Spells::FRank R{};
    /** 1, 1.16 or 1.32 with rank. */
    float K = 1;
    /** Caster's centre, the floor under them, the hit (the caster for self spells) and the floor under it. */
    FVector O, Foot, H, HitFoot;
    /** Weapon tip. */
    FVector Tip;
    FLinearColor C, Pale, Deep;

    void Mage();
    void Warrior();
    void Priest();
    void Assassin();
    void Archer();
};

#include "Spells/MageVisuals.inl"
#include "Spells/WarriorVisuals.inl"
#include "Spells/PriestVisuals.inl"
#include "Spells/AssassinVisuals.inl"
#include "Spells/ArcherVisuals.inl"
}

void ACyradilController::RenderSpell()
{
    if (!SpellMesh) SpellMesh = FFxCanvas::CreateMesh(Stage->GetOwner(),Stage,Hero ? Hero->GetActorLocation() : FVector::ZeroVector);
    const float Delay = CastSkill.Delay;
    if (Shown.Id==INDEX_NONE || !Hero || Shown.Clock-Delay>Linger)
    {
        Shown.Id = INDEX_NONE;
        SpellMesh->SetVisibility(false);
        return;
    }
    const auto& R = Spells::Book[Shown.Job][Shown.Id].Ranks[Shown.Rank];
    const bool Charging = Shown.Clock<Delay;
    if (Charging || !Shown.bAnchored)
    {
        // The windup follows the caster; from the release on the effect stays where it was cast.
        Shown.bAnchored = !Charging;
        Shown.Origin = Hero->GetActorLocation();
        Shown.Tip = Hero->WeaponPoint();
        Shown.Hit = R.Shape==Spells::Self ? Shown.Origin : SpellPoint+FVector(0,0,WolfTarget ? 0 : 80);
        Shown.Direction = (Shown.Hit-Shown.Origin).GetSafeNormal2D();
        if (Shown.Direction.IsNearlyZero()) Shown.Direction = Hero->GetActorForwardVector().GetSafeNormal2D();
    }
    FVector Camera;
    FRotator Rotation;
    GetPlayerViewPoint(Camera,Rotation);
    FSpellVisual Visual;
    Visual.View(Camera,Rotation);
    Visual.Id = Shown.Id;
    Visual.Rank = Shown.Rank;
    Visual.R = R;
    Visual.Charging = Charging;
    Visual.Q = Charging && Delay>0 ? Shown.Clock/Delay : 1.f;
    Visual.S = Shown.Clock-Delay;
    Visual.Clock = Shown.Clock;
    Visual.K = 1+.16f*Shown.Rank;
    Visual.O = Shown.Origin;
    Visual.Foot = Shown.Origin-FVector(0,0,77);
    Visual.H = Shown.Hit;
    Visual.HitFoot = FVector(Shown.Hit.X,Shown.Hit.Y,Visual.Foot.Z);
    Visual.Tip = Shown.Tip;
    Visual.D = Shown.Direction;
    Visual.Y = FVector::CrossProduct(FVector::UpVector,Shown.Direction);
    Visual.C = FSpellVisual::RGB(Spells::Book[Shown.Job][Shown.Id].Color);
    Visual.Pale = FLinearColor::LerpUsingHSV(Visual.C,FLinearColor::White,.55f);
    Visual.Deep = Visual.C*.3f;
    Visual.Deep.A = 1;
    switch (Shown.Job)
    {
    case Training::Mage: Visual.Mage(); break;
    case Training::Warrior: Visual.Warrior(); break;
    case Training::Priest: Visual.Priest(); break;
    case Training::Assassin: Visual.Assassin(); break;
    case Training::Archer: Visual.Archer(); break;
    }
    Visual.Submit(SpellMesh);
}
