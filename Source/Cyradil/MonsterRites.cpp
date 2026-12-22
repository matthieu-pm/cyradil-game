#include "Monster.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace
{
constexpr float DashSpeed = 1900;
constexpr float TileSize = 58;

/** The ground under a point, looking past everybody standing on it. */
FVector Footing(const UWorld* World, FVector At, const FCollisionQueryParams& Query)
{
    FHitResult Hit;
    if (World->LineTraceSingleByChannel(Hit,At+FVector(0,0,260),At-FVector(0,0,700),ECC_Visibility,Query)) At.Z = Hit.Location.Z;
    return At;
}

FCollisionQueryParams PastEverybody(const UWorld* World)
{
    FCollisionQueryParams Query;
    for (TActorIterator<ACharacter> It(World); It; ++It) Query.AddIgnoredActor(*It);
    return Query;
}
}

bool AMonster::Perform(float Delta, const AActor* Goal, TConstArrayView<AActor*> Targets, TArray<FBlow>& Blows)
{
    if (!Ritual.Count) return false;
    auto* Move = GetCharacterMovement();
    if (Running > 0)
    {
        Running = FMath::Max(0.f,Running-Delta);
        const float Whole = RiteLength/DashSpeed;
        const FVector Here = GetActorLocation();
        FVector Next = Footing(GetWorld(),RiteAt+RiteWay*RiteLength*(1-Running/Whole)+FVector(0,0,Here.Z-RiteAt.Z),PastEverybody(GetWorld()));
        Next.Z += Kind().Half+3;
        // Climbs and drops smoothly instead of snapping to every step.
        Next.Z = FMath::FInterpTo(Here.Z,Next.Z,Delta,14);
        SetActorLocation(Next,false,nullptr,ETeleportType::TeleportPhysics);
        for (auto* Who : Targets)
        {
            const FVector Gap = Who->GetActorLocation()-Next;
            if (Gap.Size2D()>Kind().Radius+70 || FMath::Abs(Gap.Z)>300 || Trampled.Contains(Who)) continue;
            Trampled.Add(Who);
            Blows.Add({Who,FMath::RoundToInt(Combat.Stats.Damage*Doing->Percent*.01f)});
        }
        if (Running <= 0)
        {
            Follow = .35f;
            ClearMark();
        }
        return true;
    }
    if (Follow > 0)
    {
        Follow = FMath::Max(0.f,Follow-Delta);
        Move->StopMovementImmediately();
        if (Follow <= 0) ClearMark();
        return Follow > 0;
    }
    const bool Before = Ritual.Announced()!=nullptr;
    const double Distance = FVector::Dist2D(Goal->GetActorLocation(),GetActorLocation());
    const auto* Done = Ritual.Tick(Delta,Distance,Combat.Swing<=0 && Combat.Cooldown<=.6f,Combat.Health*2<Combat.Stats.Health);
    if (Done)
    {
        Tread(*Done,Targets,Blows);
        return true;
    }
    const auto* Rite = Ritual.Announced();
    if (!Rite) return false;
    if (!Before) Announce(*Rite,Goal->GetActorLocation());
    Move->StopMovementImmediately();
    DrawMark(Ritual.Progress());
    return true;
}

bool AMonster::Menaces(const FVector& Here, float Alert, FVector& Safe) const
{
    constexpr double Room = 90;
    const auto* Rite = Running>0 ? Doing : Ritual.Announced();
    if (!Combat.Health || !Rite || Rite->Deed==Beast::Call) return false;
    // One in four is looking the other way each time, and has to run for it.
    const bool Late = FMath::Frac(Alert*7.3+FMath::Abs(RiteAt.X+RiteAt.Y)*.0137)<.25;
    if (Running<=0 && Ritual.Progress()<(Late ? .8f : .55f*(1-Alert))) return false;
    const FVector Gap(Here.X-RiteAt.X,Here.Y-RiteAt.Y,0);
    if (Rite->Deed!=Beast::Charge)
    {
        if (Gap.Size()>Rite->Range+Room) return false;
        Safe = RiteAt+(Gap.IsNearlyZero(1) ? -RiteWay : Gap.GetSafeNormal())*(Rite->Range+Room+40);
        Safe.Z = Here.Z;
        return true;
    }
    const FVector Side(-RiteWay.Y,RiteWay.X,0);
    const double Along = Gap|RiteWay, Across = Gap|Side, Clear = Rite->Breadth+Kind().Radius*.5+Room;
    if (Along<-Room || Along>RiteLength+Kind().Radius+Room || FMath::Abs(Across)>Clear) return false;
    Safe = Here+Side*((Across<0 ? -1 : 1)*(Clear+40)-Across);
    return true;
}

void AMonster::Announce(const Beast::FRite& Rite, const FVector& Goal)
{
    const auto Query = PastEverybody(GetWorld());
    const FVector Here = GetActorLocation();
    RiteWay = (Goal-Here).GetSafeNormal2D();
    SetActorRotation(RiteWay.Rotation());
    RiteAt = Footing(GetWorld(),Rite.Deed==Beast::Fall ? Goal : Here,Query);
    RiteLength = Rite.Range;
    if (Rite.Deed==Beast::Charge)
    {
        // Runs up to a wall, never through it.
        FHitResult Wall;
        const FVector Chest = Here+FVector(0,0,30);
        if (GetWorld()->LineTraceSingleByChannel(Wall,Chest,Chest+RiteWay*(Rite.Range+Kind().Radius),ECC_Visibility,Query) && Wall.Normal.Z<.6)
            RiteLength = FMath::Max(120.,Wall.Distance-Kind().Radius);
    }
    if (Rite.Deed!=Beast::Call) LayMark(Rite);
}

void AMonster::Tread(const Beast::FRite& Rite, TConstArrayView<AActor*> Targets, TArray<FBlow>& Blows)
{
    DrawMark(1);
    if (Rite.Deed==Beast::Call)
    {
        Helper = Rite.Helper;
        Helpers = Rite.Count;
    }
    else if (Rite.Deed==Beast::Charge)
    {
        Running = RiteLength/DashSpeed;
        Doing = &Rite;
        Trampled.Reset();
        return;
    }
    else for (auto* Who : Targets)
    {
        const FVector Gap = Who->GetActorLocation()-RiteAt;
        if (FMath::Abs(Gap.Z)<380 && Beast::Struck(Rite,Gap.X,Gap.Y,24)) Blows.Add({Who,Combat.Stats.Damage*Rite.Percent/100});
    }
    Follow = Beast::SwingSeconds-Kind().Contact;
}

void AMonster::LayMark(const Beast::FRite& Rite)
{
    const auto Query = PastEverybody(GetWorld());
    const FVector Side(-RiteWay.Y,RiteWay.X,0);
    Tiles.Reset();
    Shown = 0;
    // Flat tiles in the game's own blocky manner, each laid on the ground under it.
    const auto Lay=[&](const FVector& Middle, const FVector& U, const FVector& V, float Lit) {
        auto& Tile = Tiles.AddDefaulted_GetRef();
        Tile.Lit = Lit;
        const FVector Corners[]{Middle-U-V,Middle+U-V,Middle+U+V,Middle-U+V};
        const FVector Ground = Footing(GetWorld(),Middle,Query);
        const double Rise = (Footing(GetWorld(),Ground+U,Query).Z-Footing(GetWorld(),Ground-U,Query).Z)*.5;
        const double Lean = (Footing(GetWorld(),Ground+V,Query).Z-Footing(GetWorld(),Ground-V,Query).Z)*.5;
        for (int32 I=0; I<4; ++I)
        {
            Tile.Corner[I] = Corners[I];
            Tile.Corner[I].Z = Ground.Z+6+(I==1 || I==2 ? 1 : -1)*FMath::Clamp(Rise,-40,40)+(I>1 ? 1 : -1)*FMath::Clamp(Lean,-40,40);
        }
    };
    if (Rite.Deed==Beast::Charge)
    {
        const int32 Rows = FMath::Max(2,FMath::RoundToInt(RiteLength/TileSize)), Half = FMath::Max(1,FMath::RoundToInt(Rite.Breadth/TileSize));
        for (int32 I=0; I<Rows; ++I)
            for (int32 J=-Half; J<=Half; ++J)
            {
                const bool Edge = FMath::Abs(J)==Half;
                if (!Edge && (I+J)&1) continue;
                const float Size = Edge ? .42f : .3f;
                Lay(RiteAt+RiteWay*((I+.5)*RiteLength/Rows)+Side*(J*Rite.Breadth/Half),RiteWay*(TileSize*Size),
                    Side*(TileSize*(Edge ? .24f : .3f)),Edge ? 0 : (I+.5f)/Rows);
            }
    }
    else
    {
        const int32 Rings = FMath::Max(2,FMath::RoundToInt(Rite.Range/(TileSize*1.25)));
        for (int32 Ring=1; Ring<=Rings; ++Ring)
        {
            const bool Edge = Ring==Rings;
            const double Radius = Rite.Range*Ring/Rings;
            const int32 Count = FMath::Max(6,FMath::RoundToInt(UE_TWO_PI*Radius/(TileSize*(Edge ? 1.05 : 1.7))));
            for (int32 I=0; I<Count; ++I)
            {
                const double Angle = UE_TWO_PI*(I+.5*(Ring&1))/Count;
                const FVector Out(FMath::Cos(Angle),FMath::Sin(Angle),0), Along(-Out.Y,Out.X,0);
                Lay(RiteAt+Out*Radius,Out*(Edge ? 14 : 16),Along*(Edge ? TileSize*.42 : 16),Edge ? 0 : float(Ring)/Rings);
            }
        }
    }
    Tiles.StableSort([](const FTile& A, const FTile& B) { return A.Lit<B.Lit; });
    if (Mark) return;
    Mark = NewObject<UProceduralMeshComponent>(this);
    Mark->SetupAttachment(GetRootComponent());
    Mark->SetUsingAbsoluteLocation(true);
    Mark->SetUsingAbsoluteRotation(true);
    Mark->SetUsingAbsoluteScale(true);
    Mark->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mark->SetCastShadow(false);
    Mark->RegisterComponent();
    Mark->SetWorldTransform(FTransform::Identity);
}

void AMonster::DrawMark(float Progress)
{
    int32 Count = 0;
    while (Count<Tiles.Num() && Tiles[Count].Lit<=Progress) ++Count;
    if (!Mark || !Count || Count==Shown) return;
    Shown = Count;
    TArray<FVector> Points, Normals;
    TArray<int32> Indices;
    TArray<FLinearColor> Colors;
    const FLinearColor Warm = Progress<1 ? FLinearColor(.34f,.016f,.004f) : FLinearColor(.8f,.3f,.04f);
    for (int32 I=0; I<Count; ++I)
    {
        const int32 First = Points.Num();
        for (const auto& Corner : Tiles[I].Corner)
        {
            Points.Add(Corner);
            Normals.Add(FVector::UpVector);
            Colors.Add(Tiles[I].Lit>0 ? Warm*.7f : Warm);
        }
        Indices.Append({First,First+2,First+1,First,First+3,First+2});
    }
    Mark->CreateMeshSection_LinearColor(0,Points,Indices,Normals,{},{},{},{},Colors,{},false,false);
    Mark->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow")));
    Mark->SetVisibility(true);
}

void AMonster::ClearMark()
{
    Tiles.Reset();
    Shown = 0;
    if (Mark) Mark->SetVisibility(false);
}
