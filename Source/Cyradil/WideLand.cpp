#include "WideWorld.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "WalkableVoxel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Hash/xxhash.h"
#include "HAL/FileManager.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "MeshDescriptionBuilder.h"
#include "StaticMeshAttributes.h"

namespace
{
constexpr int32 Span = Terra::Tile;
constexpr double Sight = 178, Forget = 236;
constexpr double PlaceSight = 230, PlaceForget = 300;
constexpr double WaterZ = Terra::Water*100;

std::string LoadText(const FString& Path)
{
    TArray<uint8> Data;
    FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/Path),FILEREAD_Silent);
    return std::string(reinterpret_cast<const char*>(Data.GetData()),Data.Num());
}

TArray<FColor> Hexes(const TArray<FString>& Words, int32 From)
{
    TArray<FColor> List;
    for (int32 I=From; I<Words.Num(); ++I) List.Add(FColor::FromHex(Words[I]));
    return List;
}

UStaticMesh* BuildMesh(const TArray<uint8>& Data, UMaterialInterface* Material, bool Solid)
{
    FMeshDescription Mesh;
    FStaticMeshAttributes(Mesh).Register();
    FMeshDescriptionBuilder Builder;
    Builder.SetMeshDescription(&Mesh);
    Builder.SetNumUVLayers(1);
    FStaticMaterial Paint(Material);
    Paint.UVChannelData = FMeshUVChannelInfo(1.f);
    const auto Slot = Builder.AppendPolygonGroup(Paint.MaterialSlotName);
    for (int32 Byte=4; Byte<Data.Num(); Byte+=sizeof(Voxel::FMeshFaceRecord))
    {
        Voxel::FMeshFaceRecord Face;
        FMemory::Memcpy(&Face,Data.GetData()+Byte,sizeof(Face));
        const auto* P = Face.Coordinates;
        const FVector Points[] = {{P[0],P[1],P[2]},{P[3],P[4],P[5]},{P[6],P[7],P[8]}};
        const auto Tangent = (Points[1]-Points[0]).GetSafeNormal();
        const auto Normal = FVector::CrossProduct(Points[2]-Points[0],Tangent).GetSafeNormal();
        const auto Color = FLinearColor::FromSRGBColor(FColor(Face.Color[0],Face.Color[1],Face.Color[2]));
        FVertexInstanceID Corners[3];
        for (int32 I=0; I<3; ++I)
        {
            Corners[I] = Builder.AppendInstance(Builder.AppendVertex(Points[I]));
            Builder.SetInstanceTangentSpace(Corners[I],Normal,Tangent,1.f);
            Builder.SetInstanceColor(Corners[I],FVector4f(Color.R,Color.G,Color.B,1));
        }
        Builder.AppendTriangle(Corners[0],Corners[1],Corners[2],Slot);
    }
    auto* Asset = NewObject<UStaticMesh>();
    Asset->AddToRoot();
    Asset->bAllowCPUAccess = Solid;
    Asset->GetStaticMaterials().Add(Paint);
    UStaticMesh::FBuildMeshDescriptionsParams Params;
    Params.bFastBuild = true;
    Params.bCommitMeshDescription = false;
    Params.bMarkPackageDirty = false;
    Params.bBuildSimpleCollision = Solid;
    Asset->BuildFromMeshDescriptions({&Mesh},Params);
    return Asset;
}

/** A metre cube round the origin, for collision. */
TArray<uint8> Cube()
{
    TArray<uint8> Data;
    Data.Append(reinterpret_cast<const uint8*>("VXM2"),4);
    auto Side=[&](FVector A, FVector B, FVector C, FVector D) {
        for (const auto& T : {TArray<FVector>{A,B,C},TArray<FVector>{A,C,D}})
        {
            Voxel::FMeshFaceRecord Face;
            for (int32 I=0; I<3; ++I)
                for (int32 K=0; K<3; ++K) Face.Coordinates[I*3+K] = float(T[I][K]*50);
            FMemory::Memset(Face.Color,170,4);
            Data.Append(reinterpret_cast<const uint8*>(&Face),sizeof(Face));
        }
    };
    Side({-1,-1,1},{-1,1,1},{1,1,1},{1,-1,1});
    Side({-1,-1,-1},{1,-1,-1},{1,1,-1},{-1,1,-1});
    Side({-1,-1,-1},{-1,1,-1},{-1,1,1},{-1,-1,1});
    Side({1,-1,-1},{1,-1,1},{1,1,1},{1,1,-1});
    Side({-1,-1,-1},{-1,-1,1},{1,-1,1},{1,-1,-1});
    Side({-1,1,-1},{1,1,-1},{1,1,1},{-1,1,1});
    return Data;
}
}

UMaterialInterface* FWideWorld::Paint(const TCHAR* Name)
{
    static TMap<FString,TWeakObjectPtr<UMaterialInterface>> Known;
    if (const auto* Found = Known.Find(Name); Found && Found->IsValid()) return Found->Get();
    const FString File = FString(TEXT("/Game/Art/"))+Name;
    UMaterialInterface* Material = nullptr;
    if (FPackageName::DoesPackageExist(File)) Material = LoadObject<UMaterialInterface>(nullptr,*(File+TEXT(".")+Name));
    // Anything not painted yet falls back on the plain voxel look.
    if (!Material) Material = LoadObject<UMaterialInterface>(nullptr,FCString::Strstr(Name,TEXT("Glow")) ?
        TEXT("/Game/Art/M_VoxelGlow.M_VoxelGlow") : TEXT("/Game/Art/M_Voxel.M_Voxel"));
    Material->AddToRoot();
    Known.Add(Name,Material);
    return Material;
}

void FNature::Read()
{
    static const TCHAR* Palettes[Terra::BiomeCount] = {
        TEXT("697e3e 6e8541 778f44 819246 839b4d 889e52 91a554"),TEXT("6f8a3c 7a9440 87a046 93aa4a 9db052 a8b85a b3c062"),
        TEXT("4c6332 546d36 5d783a 66823f 6f8a45 78934c 819b53"),TEXT("a08f42 ab9a48 b6a44e c0ae55 c9b75d d0bf66 d8c770"),
        TEXT("50664e 5a7056 647b5e 6e8566 78906f 839a79 8ea584"),TEXT("c3cfd8 ccd8e0 d5e0e7 dde7ed e4edf2 ebf2f6 f2f7fa"),
        TEXT("9dbfd4 a9c9dc b5d3e3 c1dcea cce4ef d7ebf4 e2f2f8"),TEXT("83803a 8f8b40 9a9646 a5a04d afaa55 b9b35e c3bc68"),
        TEXT("6f8a80 7a958a 859f94 90a99d 9bb3a7 a6bcb1 b2c6bb"),TEXT("8a4c2c 985532 a65f38 b36a3f c07646 cb834f d59059"),
        TEXT("c29a5c cda566 d6b071 deba7c e4c388 eacc95 f0d5a3"),TEXT("7c933f 879e45 92a84c 9db254 a8bb5d b3c467 becd72"),
        TEXT("3c6a4c 447354 4d7c5c 568664 5f8f6d 699876 74a180"),TEXT("a9782f b48338 bf8e41 c9994b d2a456 dbaf62 e3ba6f"),
        TEXT("5fa09a 6aaaa4 76b4ae 82beb8 8ec7c1 9bd0ca a8d9d4"),TEXT("5a7a42 658548 70904f 7b9a57 86a460 91ad6a 9cb775"),
        TEXT("3a3432 443d3a 4e4643 58504c 625955 6c625e 776c67"),TEXT("75607a 806b84 8b768e 968198 a18ca2 ab97ac b6a3b6"),
        TEXT("bfb07c c9bb87 d3c592 dccf9d e4d8a9 ebe0b5 f1e8c2")
    };
    for (int32 B=0; B<Terra::BiomeCount; ++B)
    {
        TArray<FString> Words;
        FString(Palettes[B]).ParseIntoArrayWS(Words);
        Ground[B] = Hexes(Words,0);
        Cliff[B] = {FColor(0x73,0x73,0x75),FColor(0x8d,0x89,0x7d),FColor(0x99,0x91,0x82),FColor(0x81,0x7d,0x76)};
        Shore[B] = {FColor(0xd9,0xc9,0x95),FColor(0xe2,0xd4,0xa3),FColor(0xcf,0xbe,0x8a)};
    }
    TMap<FString,int32> Ids;
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/World/Nature/nature.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> Words;
        if (Row.ParseIntoArrayWS(Words)<3) continue;
        const int32 B = FCString::Atoi(*Words[1]);
        if (Words[0]==TEXT("plant") && Words.Num()>=5)
        {
            FPlant P{TEXT("World/Nature/")+Words[1]};
            const TCHAR* Kinds[] = {TEXT("tree"),TEXT("bush"),TEXT("cover"),TEXT("rock"),TEXT("node")};
            for (int32 K=0; K<5; ++K)
                if (Words[2]==Kinds[K]) P.Kind = K;
            P.Trunk = FCString::Atod(*Words[3]);
            P.Height = FCString::Atod(*Words[4]);
            P.bGlow = IFileManager::Get().FileExists(*(FPaths::ProjectContentDir()/TEXT("Voxels")/P.Name+TEXT("Glow.vxm")));
            Ids.Add(Words[1],Plants.Add(P));
        }
        else if (B<0 || B>=Terra::BiomeCount) continue;
        else if (Words[0]==TEXT("ground") && Words.Num()>=9) Ground[B] = Hexes(Words,2);
        else if (Words[0]==TEXT("cliff") && Words.Num()>=6) Cliff[B] = Hexes(Words,2);
        else if (Words[0]==TEXT("shore") && Words.Num()>=5) Shore[B] = Hexes(Words,2);
        else if (Words[0]==TEXT("grow") && Words.Num()>=5)
            if (const int32* Id = Ids.Find(Words[2])) Growth[B].Add({*Id,FCString::Atod(*Words[3]),FCString::Atod(*Words[4])});
    }
    // Barley for the fields comes from the vale's own.
    Plants.Add({TEXT("Village/Barley"),Cover,0,90});
}

FWideWorld::FWideWorld(ACyradilController& InOwner) : Owner(InOwner)
{
    TArray<uint8> Data;
    FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("World/land.bin")));
    checkf(Land.ReadLand(Data.GetData(),Data.Num()),TEXT("Content/World/land.bin is missing or broken"));
    for (const TCHAR* Name : {TEXT("rim"),TEXT("places"),TEXT("ways")})
        verify(Land.ReadText(LoadText(FString(TEXT("World/"))+Name+TEXT(".txt"))));
    Land.Finish();
    ReadKits();
    Nature.Read();
    Plans.SetNum(int32(Land.Places.size()));
    for (int32 I=0; I<Plans.Num(); ++I)
    {
        Plans[I] = Burg::Lay(Land,I,Kits[Land.Places[I].Realm],Sites);
    }
    for (const auto& Plan : Plans)
        for (const auto& Way : Plan.Ways) Land.Ways.push_back(Way);
    Land.Finish();
    Dig();
    Reserve();
    Actor = Owner.GetWorld()->SpawnActor<AActor>();
    Root = NewObject<USceneComponent>(Actor);
    Actor->SetRootComponent(Root);
    Root->RegisterComponent();
    Actor->SetActorLocation(ACyradilController::Square);
    Block = BuildMesh(Cube(),Paint(TEXT("M_Voxel")),true);
    Begin();
    Sketch = UE::Tasks::Launch(UE_SOURCE_LOCATION,[this] { Draw(); });
}

FWideWorld::~FWideWorld()
{
    for (auto& Entry : Coming) Entry.Value->Work.Wait();
    if (Sketch.IsValid()) Sketch.Wait();
}

void FWideWorld::ReadKits()
{
    auto Load=[this](const FString& Folder, Burg::FKit& Kit) {
        const auto Text = LoadText(TEXT("Voxels/World/")+Folder+TEXT("/kit.txt"));
        Kit = Burg::ReadKit(Text);
        TArray<FString> Rows;
        FString(UTF8_TO_TCHAR(Text.c_str())).ParseIntoArrayLines(Rows);
        for (const auto& Row : Rows)
        {
            TArray<FString> W;
            Row.ParseIntoArrayWS(W);
            auto Number=[&](int32 I) { return FCString::Atod(*W[I]); };
            if (W.Num()>=8 && W[0]==TEXT("box"))
                Info.FindOrAdd(Folder/W[1]).Boxes.Add({FVector(Number(2),Number(3),Number(4)),FVector(Number(5),Number(6),Number(7))});
            else if (W.Num()>=6 && W[0]==TEXT("light"))
                Info.FindOrAdd(Folder/W[1]).Lights.Emplace(FVector(Number(2),Number(3),Number(4)),FColor::FromHex(W[5]));
            else if (W.Num()>=7 && W[0]==TEXT("spot"))
                Info.FindOrAdd(Folder/W[1]).Spots.Add({W[2],FVector(Number(3),Number(4),Number(5)),float(Number(6))});
        }
    };
    for (int32 R=0; R<Burg::RealmCount; ++R) Load(UTF8_TO_TCHAR(Burg::Realms[R]),Kits[R]);
    Load(TEXT("Sites"),Sites);
}

FVector2D FWideWorld::Meters(FVector At)
{
    return {(At.Y-ACyradilController::Square.Y)*.01,(At.X-ACyradilController::Square.X)*.01};
}

FVector FWideWorld::Spot(double East, double North, double Up)
{
    return ACyradilController::Square+FVector(North,East,Up)*100;
}

double FWideWorld::Height(FVector At) const
{
    const auto M = Meters(At);
    return Land.Height(M.X,M.Y)*100+ACyradilController::Square.Z;
}

bool FWideWorld::InVale(FVector At) const
{
    const auto M = Meters(At);
    return Terra::InVale(M.X,M.Y);
}

int32 FWideWorld::PlaceAt(FVector At) const
{
    const auto M = Meters(At);
    int32 Best = INDEX_NONE;
    double Closest = 1;
    for (int32 I=0; I<int32(Land.Places.size()); ++I)
    {
        const auto& P = Land.Places[I];
        const double Gap = std::hypot(P.X-M.X,P.Y-M.Y)/(P.Radius+12);
        if (Gap<Closest) Closest = Gap, Best = I;
    }
    return Best;
}

/** Notes where nothing may grow, and lays out farmland round the settled places. */
void FWideWorld::Reserve()
{
    auto Each=[](double X, double Y, double Reach, auto&& Do) {
        for (int32 I=FMath::FloorToInt((X-Reach)/Span); I<=FMath::FloorToInt((X+Reach)/Span); ++I)
            for (int32 J=FMath::FloorToInt((Y-Reach)/Span); J<=FMath::FloorToInt((Y+Reach)/Span); ++J) Do(FIntPoint(I,J));
    };
    static const TSet<int32> Farmed = {Terra::Meadow,Terra::Orchard,Terra::Dalewood,Terra::Steppe,Terra::Vineyard,Terra::Cedar,Terra::Maple,
        Terra::Oasis,Terra::Savanna,Terra::Glasswood,Terra::Heath};
    for (int32 Id=0; Id<Plans.Num(); ++Id)
    {
        const auto& P = Land.Places[Id];
        for (const auto& B : Plans[Id].Pieces)
        {
            const auto& Part = Burg::Find(B.Sites ? Sites : Kits[P.Realm],B.Name);
            const FClear Room{B.X,B.Y,Part.Wide+1.2,Part.Deep+1.2,B.Yaw/57.29578};
            Each(B.X,B.Y,FMath::Max(Room.W,Room.D),[&](FIntPoint Key) { Clear.FindOrAdd(Key).Add(Room); });
        }
        if (Plans[Id].Plaza>0)
        {
            const FClear Room{P.X,P.Y,Plans[Id].Plaza*2,Plans[Id].Plaza*2,0};
            Each(P.X,P.Y,Room.W,[&](FIntPoint Key) { Clear.FindOrAdd(Key).Add(Room); });
        }
        for (const auto& Mark : Plans[Id].Marks)
            if (Mark.Kind=="under" || Mark.Kind=="enter")
            {
                const FClear Room{Mark.X,Mark.Y-3,9,11,0};
                Each(Mark.X,Mark.Y,12,[&](FIntPoint Key) { Clear.FindOrAdd(Key).Add(Room); });
            }
        if (P.Kind==Terra::Fort || P.Kind==Terra::Pass)
        {
            // Nobody lets a wood grow up inside their walls.
            const FClear Room{P.X,P.Y,P.Radius*1.15,P.Radius*1.15,0};
            Each(P.X,P.Y,P.Radius,[&](FIntPoint Key) { Clear.FindOrAdd(Key).Add(Room); });
        }
        if (P.Kind==Terra::Boss)
        {
            const FClear Room{P.X,P.Y,58,58,0};
            Each(P.X,P.Y,40,[&](FIntPoint Key) { Clear.FindOrAdd(Key).Add(Room); });
        }
        if (!Terra::Settled(P.Kind) || !Farmed.Contains(P.Biome)) continue;
        const int32 Count = P.Kind==Terra::Capital ? 13 : P.Kind==Terra::Village ? 6 : 8;
        FRandomStream Dice(Id*77+5);
        for (int32 K=0; K<Count; ++K)
        {
            const double A = Dice.FRand()*UE_TWO_PI, R = P.Radius*Dice.FRandRange(1.12,1.75)+12;
            FField F{P.X+R*FMath::Cos(A),P.Y+R*FMath::Sin(A),double(Dice.FRandRange(16,34)),double(Dice.FRandRange(12,22)),Dice.FRandRange(-.25,.25),0};
            const auto S = Land.At(F.X,F.Y,false);
            if (S.Bank<24 || S.Height<Terra::Water+2.4 || S.Gap<9 || Terra::InVale(F.X,F.Y)) continue;
            Each(F.X,F.Y,30,[&](FIntPoint Key) { Fields.FindOrAdd(Key).Add(F); });
        }
    }
}

namespace
{
bool Within(double X, double Y, double CX, double CY, double W, double D, double Turn)
{
    const double DX = X-CX, DY = Y-CY, C = FMath::Cos(Turn), S = FMath::Sin(Turn);
    return FMath::Abs(DX*C-DY*S)<W/2 && FMath::Abs(DX*S+DY*C)<D/2;
}
}

void FWideWorld::Shape(const FWideWorld& World, FLandTile& Out)
{
    using namespace Terra;
    constexpr int32 N = ::Span;
    const auto& Land = World.Land;
    const double X0 = Out.Key.X*N, Y0 = Out.Key.Y*N;
    TArray<FSample> Grid;
    Grid.SetNumUninitialized((N+1)*(N+1));
    double Low = 1e9;
    for (int32 J=0; J<=N; ++J)
        for (int32 I=0; I<=N; ++I)
        {
            Grid[J*(N+1)+I] = Land.At(X0+I,Y0+J);
            Low = FMath::Min(Low,Grid[J*(N+1)+I].Height);
            // Market squares are laid like the streets that lead to them.
            auto& S = Grid[J*(N+1)+I];
            if (S.Place<0 || S.Bank<1 || !Settled(Land.Places[S.Place].Kind)) continue;
            const auto& P = Land.Places[S.Place];
            const double Gap = std::hypot(X0+I-P.X,Y0+J-P.Y)-World.Plans[S.Place].Plaza;
            if (World.Plans[S.Place].Plaza<=0 || Gap>=S.Gap) continue;
            S.Gap = Gap;
            S.Way = P.Kind==Village ? Road : Paved;
        }
    const auto* Rooms = World.Clear.Find(Out.Key);
    const auto* Farms = World.Fields.Find(Out.Key);
    Out.Vertices.Reserve(N*N*4);
    Out.Normals.Reserve(N*N*4);
    Out.Colors.Reserve(N*N*4);
    Out.Meters.Reserve(N*N*4);
    Out.Surface.Reserve(N*N*4);
    Out.Triangles.Reserve(N*N*6);
    static const FColor Soil[] = {FColor(0xac,0x81,0x53),FColor(0xba,0x90,0x5d),FColor(0xb8,0x87,0x50),FColor(0xad,0x86,0x58)};
    static const FColor Cobble[] = {FColor(0x99,0x8f,0x7d),FColor(0xbf,0xb3,0x99),FColor(0xb6,0xa3,0x87),FColor(0x91,0x89,0x82),FColor(0xad,0xa1,0x8d)};
    static const FColor Bed[] = {FColor(0x73,0x73,0x75),FColor(0x8d,0x89,0x7d),FColor(0x99,0x91,0x82),FColor(0x81,0x7d,0x76)};
    static const FColor Furrow[] = {FColor(0x8d,0x6f,0x3f),FColor(0x98,0x78,0x46),FColor(0x84,0x66,0x3b)};
    for (int32 J=0; J<N; ++J)
        for (int32 I=0; I<N; ++I)
        {
            const auto &A = Grid[J*(N+1)+I], &B = Grid[J*(N+1)+I+1], &C = Grid[(J+1)*(N+1)+I+1], &D = Grid[(J+1)*(N+1)+I];
            const int32 WX = int32(X0)+I, WY = int32(Y0)+J;
            const double X = WX+.5, Y = WY+.5;
            const double Gap = (A.Gap+B.Gap+C.Gap+D.Gap)*.25, Bank = (A.Bank+B.Bank+C.Bank+D.Bank)*.25;
            const double H = (A.Height+B.Height+C.Height+D.Height)*.25;
            const double Slope = FMath::Max(FMath::Abs(B.Height-A.Height),FMath::Abs(D.Height-A.Height));
            const int32 Biome = Land.BiomeAt(X,Y);
            const std::uint32_t Roll = Hash(WX,WY,3);
            const double Luck = Chance(WX,WY,4);
            const bool Cold = Biome==Snow || Biome==Ice;
            int32 Kind = Cold ? 6 : 0;
            FColor Tint;
            const int32 Way = A.Way>=0 ? A.Way : C.Way;
            if (H<Water-.12 || Bank<.3) Tint = Bank<30 || H<Water-3 ? Bed[Roll%4] : World.Nature.Shore[Biome][Roll%3];
            else if (Way>=0 && Way!=Bridge && Gap<-.35+Luck*(Way==Paved || Way==Alley ? .4 : 1.05))
            {
                const bool Stone = Way==Paved || Way==Alley;
                Tint = Stone ? Cobble[Roll%5] : Soil[Roll%4];
            }
            else if (H<Water+1.05+Luck*.5 && Bank>20) Tint = World.Nature.Shore[Biome][Roll%3], Kind = 5;
            else
            {
                const FField* Farm = nullptr;
                if (Farms && Gap>1.2)
                    Farm = Farms->FindByPredicate([&](const FField& F) { return Within(X,Y,F.X,F.Y,F.W,F.D,F.Turn); });
                if (Farm) Tint = Furrow[Roll%3], Kind = 7;
                else if (Slope>.62 && Luck<(Slope-.5)*2.4) Tint = World.Nature.Cliff[Biome][Roll%4];
                else
                {
                    const double Wave = FMath::Sin(WX/9.+WY/13.)+FMath::Cos(WY/5.-WX/16.)+FMath::Sin(WX/27.-WY/30.);
                    // The vale's own grass runs out into the woods around it.
                    const double Beyond = std::hypot(X-FMath::Clamp(X,double(West),double(East)),Y-FMath::Clamp(Y,double(South),double(North)));
                    const bool Kin = Beyond<70 && Chance(WX,WY,9)*.45+(1+Noise(X/13,Y/13,74))*.275>Beyond/70;
                    const auto& Shades = World.Nature.Ground[Kin ? 0 : Biome];
                    Tint = Shades[FMath::Clamp(FMath::RoundToInt((Shades.Num()-1)*.5+Wave*.75+(Luck-.5)*2.6),0,Shades.Num()-1)];
                }
            }
            if (Way>=0 && Way!=Bridge && Gap<4 && H>Water-.1) Kind = Way==Trail ? 1 : Way==Road ? 2 : Way==Paved ? 3 : 4;
            const FColor Stain = FLinearColor::FromSRGBColor(Tint).ToFColor(false);
            const int32 V = Out.Vertices.Num();
            const FSample* Corner[] = {&A,&B,&C,&D};
            const int32 DI[] = {0,1,1,0}, DJ[] = {0,0,1,1};
            const FVector Normal = FVector(-(D.Height+C.Height-A.Height-B.Height)*.5,-(B.Height+C.Height-A.Height-D.Height)*.5,1).GetSafeNormal();
            for (int32 K=0; K<4; ++K)
            {
                Out.Vertices.Emplace((J+DJ[K])*100.,(I+DI[K])*100.,Corner[K]->Height*100);
                Out.Normals.Add(Normal);
                Out.Colors.Add(Stain);
                Out.Meters.Emplace(I+DI[K],J+DJ[K]);
                Out.Base.Emplace(X0,Y0);
                Out.Surface.Emplace(Kind,FMath::Min(Corner[K]->Way==Bridge ? 50. : Corner[K]->Gap,50.));
            }
            Out.Triangles.Append({V,V+1,V+2,V,V+2,V+3});
        }
    Out.Shape = FXxHash64::HashBuffer(Out.Vertices.GetData(),Out.Vertices.Num()*sizeof(FVector)).Hash;

    if (Low<Water+.05)
        for (int32 J=0; J<N; J+=4)
            for (int32 I=0; I<N; I+=4)
            {
                bool Any = false, Stream = false;
                for (int32 K=0; K<25; ++K)
                {
                    const auto& S = Grid[(J+K/5)*(N+1)+I+K%5];
                    Any |= S.Height<Water+.05;
                    Stream |= S.Bank<2 && S.Across!=0;
                }
                if (!Any) continue;
                const int32 V = Out.Wet.Num();
                const double Round = FMath::FloorToDouble(Grid[J*(N+1)+I].Along/16)*16;
                const int32 DI[] = {0,4,4,0}, DJ[] = {0,0,4,4};
                for (int32 K=0; K<4; ++K)
                {
                    const auto& S = Grid[(J+DJ[K])*(N+1)+I+DI[K]];
                    Out.Wet.Emplace((J+DJ[K])*100.,(I+DI[K])*100.,WaterZ);
                    // The bridge shadow in the river's shader sits at -7 along, so ours run far from it.
                    Out.Flow.Add(Stream ? FVector2D(S.Along-Round,S.Across) : FVector2D(J+DJ[K],I+DI[K]));
                    Out.WetBase.Add(Stream ? FVector2D(1008+Round,0) : FVector2D(Y0,X0));
                    Out.Stream.Add(Stream ? FVector2D(S.Across,0) : FVector2D(0,1));
                }
                Out.WetTriangles.Append({V,V+1,V+2,V,V+2,V+3});
            }

    TMap<int32,TArray<FTransform>> Sown;
    auto Sample=[&](double X, double Y) -> const FSample& {
        return Grid[FMath::Clamp(FMath::RoundToInt(Y-Y0),0,N)*(N+1)+FMath::Clamp(FMath::RoundToInt(X-X0),0,N)];
    };
    auto Level=[&](double X, double Y) {
        const double U = FMath::Clamp(X-X0,0.,N-.001), V = FMath::Clamp(Y-Y0,0.,N-.001);
        const int32 I = int32(U), J = int32(V);
        const double FU = U-I, FV = V-J;
        const double A = Grid[J*(N+1)+I].Height, B = Grid[J*(N+1)+I+1].Height, C = Grid[(J+1)*(N+1)+I+1].Height, D = Grid[(J+1)*(N+1)+I].Height;
        return FU>=FV ? A+(B-A)*FU+(C-B)*FV : A+(D-A)*FV+(C-D)*FU;
    };
    auto Taken=[&](double X, double Y, double Pad) {
        return Rooms && Rooms->ContainsByPredicate([&](const FClear& R) { return ::Within(X,Y,R.X,R.Y,R.W+Pad*2,R.D+Pad*2,R.Turn); });
    };
    auto Sow=[&](int32 Step, bool Large) {
        for (int32 J=0; J<N; J+=Step)
            for (int32 I=0; I<N; I+=Step)
            {
                const int32 WX = int32(X0)+I, WY = int32(Y0)+J, Salt = Large ? 11 : 12;
                const double X = WX+Step*(.12+.76*Chance(WX,WY,Salt)), Y = WY+Step*(.12+.76*Chance(WX,WY,Salt+10));
                const int32 Biome = Land.BiomeAt(X,Y);
                double Roll = Chance(WX,WY,Salt+20);
                for (const auto& G : World.Nature.Growth[Biome])
                {
                    const auto& P = World.Nature.Plants[G.Plant];
                    const bool Big = P.Kind==FNature::Tree || P.Kind==FNature::Rock;
                    if (Big!=Large || P.Kind==FNature::Node) continue;
                    const double Drift = Noise(X/21,Y/21,100+G.Plant)+.5*Noise(X/8,Y/8,140+G.Plant);
                    const double Each = G.Each*Step*Step*.01*(1+G.Clump*(FMath::Max(0.,.55+Drift*2.6)-1));
                    if ((Roll-=Each)>0) continue;
                    const auto& S = Sample(X,Y);
                    const bool Tree = P.Kind==FNature::Tree, Wading = Biome==Mangrove && Tree && S.Bank>4;
                    const double H = Level(X,Y);
                    if (S.Bank<1.4 || H<(Wading ? Water-1 : Water+(Tree ? 1.1 : .55))) break;
                    if (S.Gap<(Tree ? P.Trunk*.01+1.5 : P.Kind==FNature::Rock ? 1.4 : .35)) break;
                    const bool Town = S.Place>=0 && S.Rim<1 && Settled(Land.Places[S.Place].Kind);
                    if (S.Place>=0 && S.Rim<.98 && Chance(WX,WY,Salt+30)>(Town ? (Tree ? .22 : P.Kind==FNature::Rock ? .1 : .5) : Tree ? .5 : .9)) break;
                    if (Taken(X,Y,Tree ? 1.9 : .1)) break;
                    if (Farms && Farms->ContainsByPredicate([&](const FField& F) { return ::Within(X,Y,F.X,F.Y,F.W+2,F.D+2,F.Turn); })) break;
                    const double Tilt = FMath::Abs(Level(X+.9,Y)-H)+FMath::Abs(Level(X,Y+.9)-H);
                    if (Tilt>(Tree ? .95 : 1.3)) break;
                    const double Size = (Tree ? .82 : .75)+(Tree ? .42 : .5)*Chance(WX,WY,Salt+40);
                    const FVector At((Y-Y0)*100,(X-X0)*100,H*100-(Tree ? 8 : 1));
                    Sown.FindOrAdd(G.Plant).Emplace(FRotator(0,360*Chance(WX,WY,Salt+50),0),At,FVector(Size));
                    if (Big && P.Trunk>12)
                    {
                        const double Half = P.Trunk*.02*Size;
                        Out.Trunks.Emplace(FRotator::ZeroRotator,At+FVector(0,0,120),FVector(Half,Half,2.6));
                    }
                    break;
                }
            }
    };
    Sow(3,true);
    Sow(1,false);
    if (Farms)
        for (int32 J=0; J<N; ++J)
            for (int32 I=0; I<N; ++I)
            {
                const double X = X0+I+.5, Y = Y0+J+.5;
                if (J%4==0 || Sample(X,Y).Gap<1.6) continue;
                if (!Farms->ContainsByPredicate([&](const FField& F) { return ::Within(X,Y,F.X,F.Y,F.W-1,F.D-1,F.Turn); }) || Taken(X,Y,.4)) continue;
                Sown.FindOrAdd(World.Nature.Plants.Num()-1).Emplace(FRotator(0,360*Chance(int32(X),int32(Y),60),0),
                    FVector((Y-Y0)*100,(X-X0)*100,Level(X,Y)*100),FVector(1.15));
            }
    for (auto& Entry : Sown) Out.Plants.Emplace(Entry.Key,MoveTemp(Entry.Value));
}

UStaticMesh* FWideWorld::Mesh(const FString& Name, const TCHAR* Material)
{
    const FString Key = Name+Material;
    if (auto** Found = Meshes.Find(Key)) return *Found;
    UStaticMesh* Built = nullptr;
    if (IFileManager::Get().FileExists(*(FPaths::ProjectContentDir()/TEXT("Voxels")/Name+TEXT(".vxm"))))
        if (const auto Data = Voxel::LoadFaces(Name); !Data.IsEmpty()) Built = BuildMesh(Data,Paint(Material),false);
    Meshes.Add(Key,Built);
    return Built;
}

UInstancedStaticMeshComponent* FWideWorld::Batch(UStaticMesh* Form, const TArray<FTransform>& Poses, FVector At, bool Solid, double Far)
{
    auto* Part = NewObject<UInstancedStaticMeshComponent>(Actor);
    Part->SetupAttachment(Root);
    Part->SetRelativeLocation(At);
    Part->SetStaticMesh(Form);
    Part->SetCollisionProfileName(Solid ? TEXT("BlockAll") : TEXT("NoCollision"));
    if (Solid)
    {
        Part->SetVisibility(false);
        Part->SetCastShadow(false);
    }
    if (Far>0) Part->SetCullDistances(int32(Far*.87),int32(Far));
    Part->AddInstances(Poses,false,false,false);
    Part->RegisterComponent();
    return Part;
}

void FWideWorld::Request(FIntPoint Key)
{
    auto Fresh = MakeShared<FLandTile>();
    Fresh->Key = Key;
    Fresh->Work = UE::Tasks::Launch(TEXT("Land"),[this,Fresh] { Shape(*this,*Fresh); });
    Coming.Add(Key,Fresh);
}

void FWideWorld::Show(TSharedPtr<FLandTile> Data, bool Now)
{
    auto& Tile = Tiles.Add(Data->Key);
    Tile.Data = Data;
    const FVector At(Data->Key.Y*4800.,Data->Key.X*4800.,0);
    auto* Ground = NewObject<UWalkableVoxel>(Actor);
    Ground->SetupAttachment(Root);
    Ground->SetRelativeLocation(At);
    Ground->GeometryId = LexToString(Data->Shape);
    Ground->bUseComplexAsSimpleCollision = true;
    Ground->bUseAsyncCooking = !Now;
    Ground->SetCollisionProfileName(TEXT("BlockAll"));
    Ground->RegisterComponent();
    Ground->CreateMeshSection(0,Data->Vertices,Data->Triangles,Data->Normals,Data->Meters,Data->Surface,Data->Base,{},Data->Colors,{},true);
    Ground->SetMaterial(0,Paint(TEXT("M_Ground")));
    Tile.Ground = Ground;
    if (!Data->Wet.IsEmpty())
    {
        auto* Water = NewObject<UProceduralMeshComponent>(Actor);
        Water->SetupAttachment(Root);
        Water->SetRelativeLocation(At);
        Water->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Water->SetCastShadow(false);
        Water->RegisterComponent();
        TArray<FVector> Up;
        Up.Init(FVector::UpVector,Data->Wet.Num());
        Water->CreateMeshSection(0,Data->Wet,Data->WetTriangles,Up,Data->Flow,Data->Stream,Data->WetBase,{},TArray<FColor>(),{},false);
        Water->SetMaterial(0,Paint(TEXT("M_River")));
        Tile.Water = Water;
    }
    for (const auto& Entry : Data->Plants)
    {
        const auto& P = Nature.Plants[Entry.Key];
        const bool Small = P.Kind==FNature::Cover || P.Kind==FNature::Bush;
        if (auto* Form = Mesh(P.Name,P.Kind!=FNature::Rock && Voxel::Sways(P.Name) ? TEXT("M_Leaf") : TEXT("M_Voxel")))
            Tile.Plants.Add(Batch(Form,Entry.Value,At,false,Small ? 5800 : 0));
        if (P.bGlow)
            if (auto* Form = Mesh(P.Name+TEXT("Glow"),TEXT("M_VoxelGlow"))) Tile.Plants.Add(Batch(Form,Entry.Value,At,false,Small ? 5800 : 0));
    }
    if (!Data->Trunks.IsEmpty()) Tile.Plants.Add(Batch(Block,Data->Trunks,At,true,0));
    Scatter(Data->Key,Tile.Water!=nullptr);
    // The component holds its own copy now.
    Data->Vertices.Empty();
    Data->Normals.Empty();
    Data->Triangles.Empty();
    Data->Meters.Empty();
    Data->Surface.Empty();
    Data->Base.Empty();
    Data->Colors.Empty();
    Data->Plants.Empty();
    Data->Trunks.Empty();
}

void FWideWorld::Hide(FShown& Tile)
{
    if (Tile.Ground) Tile.Ground->DestroyComponent();
    if (Tile.Water) Tile.Water->DestroyComponent();
    for (auto* Part : Tile.Plants) Part->DestroyComponent();
    for (int32 I=Growing.Num()-1; I>=0; --I)
        if (Growing[I].Place==INDEX_NONE && Growing[I].Tile==Tile.Data->Key) Pluck(I);
}

void FWideWorld::Raise(int32 Id)
{
    auto& Set = Standing.Add(Id);
    const auto& P = Land.Places[Id];
    TMap<FString,TArray<FTransform>> Groups;
    TArray<FTransform> Boxes;
    for (const auto& B : Plans[Id].Pieces)
    {
        const FString Folder = B.Sites ? TEXT("Sites") : UTF8_TO_TCHAR(Burg::Realms[P.Realm]);
        const FString Name = Folder/UTF8_TO_TCHAR(B.Name.c_str());
        const bool Afloat = B.Name=="Dock" || B.Name=="RowBoat" || B.Name=="Ferry" || B.Name=="Ship" || B.Name=="Junk" || B.Name=="Jetty";
        // Piers and hulls keep to the water, everything else to the ground beneath it.
        const double Z = Afloat ? Terra::Water : B.Name=="Bridge" ? P.Z : Land.At(B.X,B.Y,false).Height;
        const FTransform Pose(FRotator(0,B.Yaw,0),FVector((B.Y-P.Y)*100,(B.X-P.X)*100,Z*100));
        Groups.FindOrAdd(Name).Add(Pose);
        const auto* Known = Info.Find(Name);
        if (Known)
        {
            for (const auto& Box : Known->Boxes) Boxes.Add(FTransform(FQuat::Identity,Box.At,Box.Half*.02)*Pose);
            for (const auto& Light : Known->Lights) Set.Lights.Emplace(ACyradilController::Square+FVector(P.Y,P.X,0)*100+Pose.TransformPosition(Light.Key),Light.Value);
        }
        else if (const auto& Part = Burg::Find(B.Sites ? Sites : Kits[P.Realm],B.Name); !Afloat && Part.High>1.2 && B.Name!="Gate" && B.Name!="PassGate")
            Boxes.Add(FTransform(FQuat::Identity,FVector(0,0,Part.High*50),FVector(Part.Deep,Part.Wide,Part.High))*Pose);
    }
    for (auto& Entry : Groups) Set.Waiting.Emplace(Entry.Key,MoveTemp(Entry.Value));
    if (!Boxes.IsEmpty()) Set.Parts.Add(Batch(Block,Boxes,FVector(P.Y,P.X,0)*100,true,0));
    Populate(Id);
    Stock(Id);
    Arm(Id);
}

bool FWideWorld::Build(int32 Id, FStanding& Set)
{
    if (Set.Waiting.IsEmpty()) return false;
    const auto Next = Set.Waiting.Pop();
    const auto& P = Land.Places[Id];
    const FVector At = FVector(P.Y,P.X,0)*100;
    const FString File = TEXT("World/")+Next.Key;
    if (auto* Form = Mesh(File,TEXT("M_Stand"))) Set.Parts.Add(Batch(Form,Next.Value,At,false,0));
    if (auto* Form = Mesh(File+TEXT("Glow"),TEXT("M_StandGlow"))) Set.Parts.Add(Batch(Form,Next.Value,At,false,0));
    return true;
}

void FWideWorld::Raze(FStanding& Set)
{
    for (auto* Part : Set.Parts) Part->DestroyComponent();
}

void FWideWorld::Tick(float Delta)
{
    if (!Owner.Hero) return;
    TickTrip(Delta);
    // Leaves and walls between the camera and the hero thin out.
    if (!Weather) Weather.Reset(LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/Art/WorldState.WorldState")));
    const FVector Seen = Owner.Hero->GetActorLocation();
    UKismetMaterialLibrary::SetVectorParameterValue(Owner.GetWorld(),Weather.Get(),TEXT("Hero"),FLinearColor(Seen.X,Seen.Y,Seen.Z,1));
    const bool Outside = Owner.RoomIndex==INDEX_NONE;
    if (Outside)
    {
        const auto Here = Meters(Owner.Hero->GetActorLocation());
        const FVector2D Focus(Here.X,Here.Y+22);
        auto Away=[&](FIntPoint Key) {
            const double DX = FMath::Max3(Key.X*Span-Focus.X,Focus.X-(Key.X+1)*Span,0.), DY = FMath::Max3(Key.Y*Span-Focus.Y,Focus.Y-(Key.Y+1)*Span,0.);
            return FMath::Sqrt(DX*DX+DY*DY);
        };
        for (auto It = Tiles.CreateIterator(); It; ++It)
            if (Away(It.Key())>Forget)
            {
                Hide(It.Value());
                It.RemoveCurrent();
                break;
            }
        TArray<TPair<double,FIntPoint>> Wanted;
        for (int32 I=FMath::FloorToInt((Focus.X-Sight)/Span); I<=FMath::FloorToInt((Focus.X+Sight)/Span); ++I)
            for (int32 J=FMath::FloorToInt((Focus.Y-Sight)/Span); J<=FMath::FloorToInt((Focus.Y+Sight)/Span); ++J)
            {
                const FIntPoint Key(I,J);
                if (Terra::InVale((I+.5)*Span,(J+.5)*Span) || Tiles.Contains(Key) || Coming.Contains(Key)) continue;
                if (const double Gap = Away(Key); Gap<Sight) Wanted.Emplace(Gap,Key);
            }
        Wanted.Sort([](const auto& A, const auto& B) { return A.Key<B.Key; });
        for (const auto& Next : Wanted)
        {
            if (Coming.Num()>=5) break;
            Request(Next.Value);
        }
        // Nearest first, one a frame.
        TSharedPtr<FLandTile> Ready;
        for (const auto& Entry : Coming)
            if (Entry.Value->Work.IsCompleted() && (!Ready || Away(Entry.Key)<Away(Ready->Key))) Ready = Entry.Value;
        if (Ready)
        {
            Coming.Remove(Ready->Key);
            if (Away(Ready->Key)<Forget) Show(Ready,Away(Ready->Key)<4);
        }
        for (int32 Id=0; Id<Plans.Num(); ++Id)
        {
            const auto& P = Land.Places[Id];
            if (P.Kind==Terra::Home) continue;
            const double Gap = std::hypot(P.X-Here.X,P.Y-Here.Y)-P.Radius;
            auto* Set = Standing.Find(Id);
            if (!Set && Gap<PlaceSight) Raise(Id);
            else if (Set && Gap>PlaceForget)
            {
                Raze(*Set);
                Empty(Id,false);
                Standing.Remove(Id);
                for (int32 I=People.Num()-1; I>=0; --I)
                    if (People[I].Place==Id && !People[I].bRoom)
                    {
                        if (Talker>I) --Talker;
                        Dismiss(People[I]);
                        People.RemoveAt(I);
                    }
            }
        }
        if (!Ready)
            for (auto& Entry : Standing)
                if (Build(Entry.Key,Entry.Value)) break;
        Swim(Delta);
    }
    TickPeople(Delta);
    TickWilds(Delta);
    TickDelve(Delta);
    Note(Delta);
    TickLamps(Delta);
}

void FWideWorld::Settle(FVector At)
{
    const auto Here = Meters(At);
    for (auto It = Tiles.CreateIterator(); It; ++It)
        if (FVector2D::Distance(Here,FVector2D((It.Key().X+.5)*Span,(It.Key().Y+.5)*Span))>Forget+40)
        {
            Hide(It.Value());
            It.RemoveCurrent();
        }
    TArray<FIntPoint> Near;
    for (int32 I=FMath::FloorToInt((Here.X-112)/Span); I<=FMath::FloorToInt((Here.X+112)/Span); ++I)
        for (int32 J=FMath::FloorToInt((Here.Y-90)/Span); J<=FMath::FloorToInt((Here.Y+134)/Span); ++J)
            if (const FIntPoint Key(I,J); !Terra::InVale((I+.5)*Span,(J+.5)*Span) && !Tiles.Contains(Key))
            {
                if (!Coming.Contains(Key)) Request(Key);
                Near.Add(Key);
            }
    for (const auto& Key : Near)
    {
        const auto Data = Coming.FindAndRemoveChecked(Key);
        Data->Work.Wait();
        Show(Data,true);
    }
    for (int32 Id=0; Id<Plans.Num(); ++Id)
    {
        const auto& P = Land.Places[Id];
        if (P.Kind==Terra::Home || std::hypot(P.X-Here.X,P.Y-Here.Y)-P.Radius>=130) continue;
        if (!Standing.Contains(Id)) Raise(Id);
        while (Build(Id,Standing[Id])) {}
    }
}

/** A few real lights wander to whichever lanterns stand nearest. */
void FWideWorld::TickLamps(float Delta)
{
    if ((LampClock-=Delta)>0) return;
    LampClock = .35f;
    constexpr int32 Count = 18;
    if (Lamps.IsEmpty())
        for (int32 I=0; I<Count; ++I)
        {
            auto* Light = NewObject<UPointLightComponent>(Actor);
            Light->SetupAttachment(Root);
            Light->SetAttenuationRadius(560);
            Light->SetIntensity(2300);
            Light->SetCastShadows(false);
            Light->SetVisibility(false);
            Light->RegisterComponent();
            Lamps.Add(Light);
        }
    const FVector Here = Owner.Hero->GetActorLocation();
    TArray<TPair<double,const TPair<FVector,FColor>*>> Near;
    if (Owner.RoomIndex==INDEX_NONE)
        for (const auto& Set : Standing)
            for (const auto& Light : Set.Value.Lights)
                if (const double Gap = FVector::Dist2D(Here,Light.Key); Gap<5200) Near.Emplace(Gap,&Light);
    const bool Below = Owner.RoomIndex==ACyradilController::DelveRoom;
    if (Below)
        for (const auto& Light : Down.Lights)
            if (const double Gap = FVector::Dist2D(Here+FVector(250,0,0),Light.Key); Gap<2600) Near.Emplace(Gap,&Light);
    Near.Sort([](const auto& A, const auto& B) { return A.Key<B.Key; });
    for (int32 I=0; I<Count; ++I)
    {
        Lamps[I]->SetVisibility(I<Near.Num());
        if (I>=Near.Num()) continue;
        Lamps[I]->SetAttenuationRadius(Below ? 800 : 560);
        Lamps[I]->SetIntensity(Below ? 3400 : 2300);
        Lamps[I]->SetWorldLocation(Near[I].Value->Key);
        Lamps[I]->SetLightColor(FLinearColor::FromSRGBColor(Near[I].Value->Value));
    }
}

/** Deep water carries the hero, slowly, and turns them back from the open sea. */
void FWideWorld::Swim(float Delta)
{
    auto* Hero = Owner.Hero.Get();
    const FVector At = Hero->GetActorLocation();
    if (InVale(At)) return;
    const auto M = Meters(At);
    const auto S = Land.At(M.X,M.Y);
    const double Half = Hero->GetSimpleCollisionHalfHeight(), Feet = At.Z-Half, Floor = S.Height*100;
    auto* Move = Hero->GetCharacterMovement();
    // Land that is still cooking must not drop anyone through it.
    if (Feet<Floor-160 && Floor>WaterZ-100)
    {
        Hero->SetActorLocation(FVector(At.X,At.Y,Floor+Half+4),false,nullptr,ETeleportType::TeleportPhysics);
        Move->StopMovementImmediately();
        return;
    }
    const bool Deep = Floor<WaterZ-105 && Feet<WaterZ-60;
    if (Deep!=bSwimming)
    {
        bSwimming = Deep;
        Move->SetMovementMode(Deep ? MOVE_Flying : MOVE_Falling);
        if (Deep) Move->BrakingDecelerationFlying = 700;
    }
    if (!Deep) return;
    Move->MaxFlySpeed = 165;
    FVector Drift = FVector::ZeroVector;
    const double Shelf = Land.Coarse(M.X,M.Y);
    if (Shelf<-5)
    {
        const FVector2D Up(Land.Coarse(M.X,M.Y+20)-Land.Coarse(M.X,M.Y-20),Land.Coarse(M.X+20,M.Y)-Land.Coarse(M.X-20,M.Y));
        Drift = FVector(Up.GetSafeNormal(),0)*260*Delta;
        if (Owner.NoticeTime<=0)
        {
            Owner.Notice = TEXT("The current turns you back to shore");
            Owner.NoticeTime = 2;
        }
    }
    FVector Next = At+Drift;
    Next.Z = FMath::FInterpTo(At.Z,WaterZ+ACyradilController::Square.Z-98+Half+6*FMath::Sin(Owner.GetWorld()->GetTimeSeconds()*2.1),Delta,6);
    Hero->SetActorLocation(Next,true);
}
