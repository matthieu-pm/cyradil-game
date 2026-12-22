#include "Voxel.h"

void Voxel::FLand::Read()
{
    Gaps.Init(Far,Rows*Columns);
    Kinds.Init(Wild,Rows*Columns);
    const FString Folder = FPaths::ProjectContentDir()/TEXT("Voxels/Village");
    TArray<FString> Lines, Words, At;
    FFileHelper::LoadFileToStringArray(Lines,*(Folder/TEXT("roads.txt")));
    for (const auto& Line : Lines)
    {
        if (Line.ParseIntoArrayWS(Words)<5) continue;
        const uint8 Kind = Words[0]==TEXT("trail") ? Trail : Words[0]==TEXT("paved") || Words[0]==TEXT("bridge") ? Paved : DirtRoad;
        const float Half = FCString::Atof(*Words[2])*.01f;
        TArray<FVector2D> Points;
        for (int32 I=3; I<Words.Num(); ++I)
            if (Words[I].ParseIntoArray(At,TEXT(","))==3) Points.Emplace(FCString::Atod(*At[0])*.01,FCString::Atod(*At[1])*.01);
        for (int32 I=1; I<Points.Num(); ++I) Pave(Points[I-1],Points[I],Half,Kind);
    }
    // The market square around the well.
    Pave(FVector2D::ZeroVector,FVector2D(.01,0),8.4f,Paved);
    FFileHelper::LoadFileToStringArray(Lines,*(Folder/TEXT("fields.txt")));
    for (const auto& Line : Lines)
        if (Line.ParseIntoArrayWS(Words)==4)
        {
            const FVector2D Middle(FCString::Atod(*Words[0]),FCString::Atod(*Words[1])), Half(FCString::Atod(*Words[2]),FCString::Atod(*Words[3]));
            Fields.Emplace(Middle-Half,Middle+Half);
        }
}

void Voxel::FLand::Pave(FVector2D From, FVector2D To, float Half, uint8 Kind)
{
    const FVector2D Way = To-From;
    const double Length = FMath::Max(1e-6,Way.SizeSquared()), Reach = Half+5;
    for (int32 N=FMath::FloorToInt(FMath::Min(From.X,To.X)-Reach); N<=FMath::Max(From.X,To.X)+Reach; ++N)
        for (int32 E=FMath::FloorToInt(FMath::Min(From.Y,To.Y)-Reach); E<=FMath::Max(From.Y,To.Y)+Reach; ++E)
        {
            if (!Inside(N,E)) continue;
            const FVector2D Here(N,E);
            const double Along = FMath::Clamp(((Here-From)|Way)/Length,0.,1.);
            const float Gap = FVector2D::Distance(Here,From+Way*Along)-Half;
            const int32 I = Slot(N,E);
            if (Gap>=Gaps[I]) continue;
            Gaps[I] = Gap;
            Kinds[I] = Kind;
        }
}

void Voxel::FLand::Dress(const TArray<FVector>& Vertices, TArray<FLinearColor>& Colors, TArray<FVector2D>& Meters, TArray<FVector2D>& Kind,
    TArray<FVector2D>& Base) const
{
    auto Cell = [&](int32 V) {
        const FVector Middle = (Vertices[V]+Vertices[V+1]+Vertices[V+2])/300;
        return FIntPoint(FMath::FloorToInt(Middle.X),FMath::FloorToInt(Middle.Y));
    };
    // The road squares were painted in one of four soils.
    auto Soil = [](const FLinearColor& C) { return C.R>.33f && C.R<.52f && C.G>.18f && C.G<.31f && C.B<.11f; };
    TMap<FIntPoint,FLinearColor> Beside;
    for (int32 V=0; V<Vertices.Num(); V+=3)
        if (!Soil(Colors[V])) Beside.Add(Cell(V),Colors[V]);
    const FLinearColor Tilled = FLinearColor(.235f,.125f,.055f);
    Meters.Reserve(Vertices.Num());
    Kind.Reserve(Vertices.Num());
    Base.Reserve(Vertices.Num());
    for (int32 V=0; V<Vertices.Num(); V+=3)
    {
        const FIntPoint Here = Cell(V);
        float Gap[3], Nearest = Far;
        uint8 Surface = Wild;
        bool Dry = true;
        for (int32 I=0; I<3; ++I)
        {
            const FVector& P = Vertices[V+I];
            const int32 N = FMath::RoundToInt(P.X/100), E = FMath::RoundToInt(P.Y/100);
            Gap[I] = Edge(N,E);
            Dry &= P.Z>-40;
            if (Gap[I]<Nearest)
            {
                Nearest = Gap[I];
                Surface = this->Surface(N,E);
            }
        }
        if (!Dry || Nearest>3) Surface = Wild;
        if (Dry && Nearest<4 && Soil(Colors[V]))
        {
            const FLinearColor* Ground = nullptr;
            for (int32 Ring=1; Ring<7 && !Ground; ++Ring)
                for (int32 I=0; I<8 && !Ground; ++I)
                {
                    constexpr int32 Side[][2] = {{0,1},{1,0},{0,-1},{-1,0},{1,1},{-1,1},{1,-1},{-1,-1}};
                    const int32* Turn = Side[(I+Here.X*3+Here.Y*5)&7];
                    Ground = Beside.Find(Here+FIntPoint(Turn[0],Turn[1])*Ring);
                }
            if (Ground) Colors[V] = Colors[V+1] = Colors[V+2] = *Ground;
        }
        if (Surface==Wild || Nearest>.9f)
            for (const auto& Field : Fields)
                if (Field.IsInside(FVector2D(Here.X+.5,Here.Y+.5)))
                {
                    Surface = Farmland;
                    const float Shade = .92f+.16f*((Here.X*7+Here.Y*13)&3)/3;
                    for (int32 I=0; I<3; ++I) Colors[V+I] = Tilled*Shade;
                }
        // Meshes keep texture coordinates at half precision, so whole steps of 16 metres travel apart.
        const FVector2D Tile(FMath::RoundToDouble(Here.Y/16.)*16,FMath::RoundToDouble(Here.X/16.)*16);
        for (int32 I=0; I<3; ++I)
        {
            const FVector& P = Vertices[V+I];
            Meters.Emplace(P.Y*.01-Tile.X,P.X*.01-Tile.Y);
            Base.Add(Tile);
            Kind.Emplace(Surface,Gap[I]);
        }
    }
}
