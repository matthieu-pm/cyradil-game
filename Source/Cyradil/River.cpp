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
    WaterLevel = -78;
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Village/river.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> Words;
        Row.ParseIntoArrayWS(Words);
        auto Number = [&](int32 I) { return FCString::Atod(*Words[I]); };
        if (Words.Num()==6) Banks.Add(FMath::RoundToInt(Number(1)),{Number(2),Number(3),Number(4),Number(5)});
        else if (Words.Num()==5) Pools.Add({FVector(Number(1),Number(2),Number(4)),Number(3)});
    }
    // Ripples stay in world space while the current follows the channel around bends.
    for (auto& Vertex : Section.ProcVertexBuffer)
    {
        const auto& P = Vertex.Position;
        const auto* Row = Banks.Find(FMath::RoundToInt(P.X/100)*100);
        const bool Pool = P.Z>WaterLevel+200;
        Vertex.UV0 = FVector2D(P.X,P.Y)*.01;
        Vertex.UV1 = Pool ? FVector2D(P.Y*.01,1) : FVector2D(Row ? Row->Across(P.Y) : 0,0);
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
        double Surface = WaterLevel;
        bool Wet = Row && Row->Across(Foot.Y)<100 && Foot.Z<WaterLevel;
        for (const auto& Pool : Pools)
            if (FVector::Dist2D(Foot,Pool.At)<Pool.Radius && Foot.Z<Pool.At.Z && Foot.Z>Pool.At.Z-300)
            {
                Surface = Pool.At.Z;
                Wet = true;
            }
        if (Wet && !bWet[Leg] && Hero->GetVelocity().SizeSquared2D()>2500)
        {
            Foot.Z = Surface;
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
