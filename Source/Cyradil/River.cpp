#include "Cyradil.h"
#include "Voxel.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

namespace
{
constexpr int32 SpraySize = 6;
}

void ACyradilController::BuildRiver(USceneComponent* Root)
{
    auto* Surface = Voxel::Add(Root,TEXT("Village/River"));
    auto* Material = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_River.M_River"));
    if (!ensure(Material && Surface->GetNumSections())) return;

    FProcMeshSection Section = *Surface->GetProcMeshSection(0);
    WaterLevel = Section.ProcVertexBuffer[0].Position.Z;
    for (const auto& Vertex : Section.ProcVertexBuffer)
    {
        const auto& P = Vertex.Position;
        auto& Row = Banks.FindOrAdd(FMath::RoundToInt(P.X),FVector2D(P.Y,P.Y));
        Row.X = FMath::Min(Row.X,P.Y);
        Row.Y = FMath::Max(Row.Y,P.Y);
    }
    // Ripples stay in world space while the current follows the channel around bends.
    for (auto& Vertex : Section.ProcVertexBuffer)
    {
        const auto& P = Vertex.Position;
        const auto& Row = Banks.FindChecked(FMath::RoundToInt(P.X));
        Vertex.UV0 = FVector2D(P.X,P.Y)*.01;
        Vertex.UV1 = FVector2D((P.Y-(Row.X+Row.Y)*.5)*.01,0);
    }
    Surface->SetProcMeshSection(0,Section);
    Surface->SetCastShadow(false);
    Water = Surface->CreateDynamicMaterialInstance(0,Material);

    for (int32 I=0; I<SpraySize*UE_ARRAY_COUNT(Splashes); ++I)
    {
        auto* Drop = Voxel::Add(Root,TEXT("Village/Droplet"));
        Drop->SetCastShadow(false);
        Drop->SetVisibility(false);
        Droplets.Add(Drop);
    }
}

void ACyradilController::TickRiver()
{
    if (!Water) return;
    const float Now = GetWorld()->GetTimeSeconds();
    for (int32 Leg=0; Leg<2; ++Leg)
    {
        FVector Foot = Hero->Sole(Leg)-Square;
        const auto* Row = Banks.Find(FMath::RoundToInt(Foot.X/100)*100);
        const bool Wet = Row && Foot.Y>Row->X && Foot.Y<Row->Y && Foot.Z<WaterLevel;
        if (Wet && !bWet[Leg] && Hero->GetVelocity().SizeSquared2D()>2500)
        {
            Foot.Z = WaterLevel;
            const int32 SlotId = SplashCount++ % UE_ARRAY_COUNT(Splashes);
            Splashes[SlotId] = {Foot,Now};
            const FName Param(*FString::Printf(TEXT("Wake%d"),SlotId));
            Water->SetVectorParameterValue(Param,FLinearColor(Foot.X*.01,Foot.Y*.01,Now,1));
        }
        bWet[Leg] = Wet;
    }
    for (int32 I=0; I<Droplets.Num(); ++I)
    {
        auto* Drop = Droplets[I].Get();
        const auto& Splash = Splashes[I/SpraySize];
        const float Age = Now-Splash.Start;
        if (Age>.5f && !Drop->IsVisible()) continue;
        const float Height = Age*(155+33*(I%3)-490*Age);
        Drop->SetVisibility(Height>0);
        if (Height<=0) continue;
        const float Angle = I*2.4f;
        const FVector Drift = FVector(FMath::Cos(Angle),FMath::Sin(Angle),0)*(Age*(80+17*(I%4)));
        Drop->SetRelativeLocation(Splash.Origin+Drift+FVector(0,0,Height));
        Drop->SetRelativeScale3D(FVector(1.3f-2*Age));
    }
}
