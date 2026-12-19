#include "SpellFx.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Algo/StableSort.h"

namespace SpellFx
{
namespace
{
float Hash(float A, float B, float C = 0)
{
    return FMath::Frac(FMath::Sin(A*12.9898f+B*78.233f+C*37.719f)*43758.5453f);
}
FLinearColor Mix(const FLinearColor& A, const FLinearColor& B, float T) { return A+(B-A)*T; }
}

FTones FTones::Earth()
{
    return {FLinearColor::FromSRGBColor(FColor(189,148,105)),FLinearColor::FromSRGBColor(FColor(120,87,61)),
            FLinearColor::FromSRGBColor(FColor(61,43,31))};
}

FTones FTones::From(FLinearColor Color)
{
    const FLinearColor Hsv = Color.LinearRGBToHSV();
    FLinearColor Deep = Hsv;
    Deep.G = FMath::Min(1.f,Hsv.G*1.1f+.2f);
    Deep.B = Hsv.B*.38f;
    return {Mix(Color,FLinearColor::White,.5f),Color,Deep.HSVToLinearRGB()};
}

FRandom::FRandom(uint32 Seed) : State(Seed*747796405u+2891336453u) { Next(); }

float FRandom::Next()
{
    State = State*747796405u+2891336453u;
    uint32 Word = ((State>>((State>>28u)+4u))^State)*277803737u;
    Word = (Word>>22u)^Word;
    return float(Word&0xffffff)/float(0x1000000);
}

FVector FRandom::Cone(const FVector& Direction, float Spread)
{
    const float CosMax = FMath::Cos(FMath::DegreesToRadians(FMath::Min(Spread,180.f)));
    const float CosA = FMath::Lerp(1.f,CosMax,Next());
    const float SinA = FMath::Sqrt(FMath::Max(0.f,1-CosA*CosA));
    const float Turn = Next()*UE_TWO_PI;
    FVector U, V;
    const FVector W = Direction.GetSafeNormal();
    W.FindBestAxisVectors(U,V);
    return W*CosA+(U*FMath::Cos(Turn)+V*FMath::Sin(Turn))*SinA;
}

FVector FRandom::Annulus(float Inner, float Outer)
{
    const float Turn = Next()*UE_TWO_PI;
    const float Radius = FMath::Sqrt(FMath::Lerp(Inner*Inner,Outer*Outer,Next()));
    return FVector(FMath::Cos(Turn),FMath::Sin(Turn),0)*Radius;
}

FVector Ballistic(const FVector& From, const FVector& Velocity, const FVector& Gravity, float Damping, float T)
{
    // Godot's damping slows a particle by a fixed amount each second until it stops.
    const float Speed = Velocity.Size();
    FVector Drift = Velocity*T;
    if (Damping>0 && Speed>0)
    {
        const float Stop = Speed/Damping;
        const float Run = FMath::Min(T,Stop);
        Drift = Velocity/Speed*(Speed*Run-.5f*Damping*Run*Run);
    }
    return From+Drift+.5f*Gravity*T*T;
}

void FFxCanvas::FLayer::Vertex(const FVector& P, const FVector& N, FVector2D UV, FVector2D S, FVector2D Ph, FVector2D E,
                             const FLinearColor& C)
{
    Points.Add(P);
    Normals.Add(N);
    Shape.Add(UV);
    Style.Add(S);
    Phase.Add(Ph);
    Extra.Add(E);
    Colors.Add(C);
}

void FFxCanvas::FLayer::Reset()
{
    Points.Reset();
    Normals.Reset();
    Shape.Reset();
    Style.Reset();
    Phase.Reset();
    Extra.Reset();
    Colors.Reset();
    Indices.Reset();
}

void FFxCanvas::View(const FVector& Camera, const FRotator& Rotation)
{
    const FRotationMatrix Axes(Rotation);
    Eye = Camera;
    Forward = Axes.GetUnitAxis(EAxis::X);
    Right = Axes.GetUnitAxis(EAxis::Y);
    Up = Axes.GetUnitAxis(EAxis::Z);
    for (FLayer& Layer : Layers) Layer.Reset();
    Pieces.Reset();
}

void FFxCanvas::Begin()
{
    Open = Layers[0].Indices.Num();
}

void FFxCanvas::End(const FVector& Center, bool bGround)
{
    const int32 Count = Layers[0].Indices.Num()-Open;
    if (Count>0) Pieces.Add({Open,Count,bGround ? 1e12 : FVector::DotProduct(Center-Eye,Forward)});
    Open = INDEX_NONE;
}

void FFxCanvas::Quad(FLayer& Layer, const FLook& Look, const FVector Corners[4], uint8 Style, float Opacity)
{
    static const FVector2D UV[] = {{-1,-1},{1,-1},{1,1},{-1,1}};
    const int32 First = Layer.Points.Num();
    const FVector Normal = FVector::CrossProduct(Corners[1]-Corners[0],Corners[3]-Corners[0]).GetSafeNormal();
    for (int32 I=0; I<4; ++I)
        Layer.Vertex(Corners[I],Normal,UV[I],{double(Style),Look.Seed},{Look.Age,Opacity},Look.Extra,Look.Color);
    Layer.Indices.Append({First,First+1,First+2,First,First+2,First+3});
}

void FFxCanvas::Sprite(const FLook& Look, const FVector& At, float Size, float Roll, float Aspect)
{
    if (Size<=.01f || Look.Opacity<=0) return;
    const float C = FMath::Cos(Roll), S = FMath::Sin(Roll);
    const FVector X = (Right*C+Up*S)*Size, Y = (Up*C-Right*S)*Size*Aspect;
    const FVector Corners[] = {At-X-Y,At+X-Y,At+X+Y,At-X+Y};
    Begin();
    Quad(Layers[0],Look,Corners,Look.Style,Look.Opacity);
    End(At);
}

void FFxCanvas::Along(const FLook& Look, const FVector& Center, const FVector& Direction, float HalfWidth, float HalfLength)
{
    if (HalfWidth<=.01f || Look.Opacity<=0) return;
    FVector Y = Direction-Forward*FVector::DotProduct(Direction,Forward);
    Y = Y.SizeSquared()>1e-6 ? Y.GetSafeNormal() : Up;
    const FVector X = FVector::CrossProduct(Y,Forward).GetSafeNormal()*HalfWidth;
    Y *= HalfLength;
    const FVector Corners[] = {Center-X-Y,Center+X-Y,Center+X+Y,Center-X+Y};
    Begin();
    Quad(Layers[0],Look,Corners,Look.Style,Look.Opacity);
    End(Center);
}

void FFxCanvas::Flat(const FLook& Look, const FVector& Center, float Size, float Yaw)
{
    if (Size<=.01f || Look.Opacity<=0) return;
    const FVector X(FMath::Cos(Yaw)*Size,FMath::Sin(Yaw)*Size,0), Y(-X.Y,X.X,0);
    const FVector Corners[] = {Center-X-Y,Center+X-Y,Center+X+Y,Center-X+Y};
    Begin();
    Quad(Layers[0],Look,Corners,Look.Style+32,Look.Opacity);
    End(Center,true);
}

void FFxCanvas::Plane(const FLook& Look, const FVector& Center, const FVector& U, const FVector& V)
{
    if (Look.Opacity<=0) return;
    const FVector Corners[] = {Center-U-V,Center+U-V,Center+U+V,Center-U+V};
    Begin();
    Quad(Layers[0],Look,Corners,Look.Style,Look.Opacity);
    End(Center);
}

void FFxCanvas::Ring(const FLook& Look, const FVector& Foot, float Radius, float Top, float Height, int32 Segments,
                   float Shift, float Span, float Twist, float VTop, float Start, float Arc, const FVector& Sway)
{
    if (Look.Opacity<=0 || Height<=.01f || FMath::Max(Radius,Top)<=.01f) return;
    constexpr int32 Rows = 4;
    FLayer& Layer = Layers[0];
    const float Dim = Look.Style==Funnel ? .45f : 1.f;
    for (int32 Side : {0,1})
    {
        Begin();
        FVector Sum = FVector::ZeroVector;
        int32 Used = 0;
        for (int32 I=0; I<Segments; ++I)
        {
            const float A0 = FMath::DegreesToRadians(Start+Arc*360.f*I/Segments);
            const float A1 = FMath::DegreesToRadians(Start+Arc*360.f*(I+1)/Segments);
            const FVector Out = FVector(FMath::Cos((A0+A1)*.5f),FMath::Sin((A0+A1)*.5f),0);
            const bool Near = FVector::DotProduct(Out,Forward)<0;
            if (Near!=bool(Side)) continue;
            for (int32 Row=0; Row<Rows; ++Row)
            {
                FVector Corner[4];
                FVector2D UV[4];
                int32 Index = 0;
                for (const auto& [Step,Lift] : {TPair<int32,int32>{0,0},{1,0},{1,1},{0,1}})
                {
                    const float V = float(Row+Lift)/Rows;
                    const float Angle = Step ? A1 : A0;
                    const float R = FMath::Lerp(Radius,Top,V);
                    Corner[Index] = Foot+FVector(FMath::Cos(Angle)*R,FMath::Sin(Angle)*R,V*Height)+Sway*V*V;
                    UV[Index] = {Shift+Span*float(I+Step)/Segments-Twist*V,V*VTop};
                    ++Index;
                }
                const int32 First = Layer.Points.Num();
                const float Opacity = Near ? Look.Opacity : -Look.Opacity*Dim;
                for (int32 J=0; J<4; ++J)
                {
                    Layer.Vertex(Corner[J],Out,UV[J],{double(Look.Style),Look.Seed},{Look.Age,Opacity},Look.Extra,Look.Color);
                    Sum += Corner[J];
                }
                Used += 4;
                Layer.Indices.Append({First,First+1,First+2,First,First+2,First+3});
            }
        }
        End(Used ? Sum/Used : Foot);
    }
}

void FFxCanvas::Path(const FLook& Look, TArrayView<const FVector> Points, TFunctionRef<float(float)> Width, bool bLight, bool bFlat)
{
    const int32 N = Points.Num();
    if (N<2 || Look.Opacity<=0) return;
    FLayer& Layer = Layers[bLight ? 1 : 0];
    if (!bLight) Begin();
    const int32 First = Layer.Points.Num();
    FVector Sum = FVector::ZeroVector;
    for (int32 I=0; I<N; ++I)
    {
        const FVector Tangent = (Points[FMath::Min(I+1,N-1)]-Points[FMath::Max(I-1,0)]).GetSafeNormal();
        FVector Side = FVector::CrossProduct(Tangent,bFlat ? FVector::UpVector : Forward).GetSafeNormal();
        if (Side.IsNearlyZero()) Side = Right;
        const float S = float(I)/(N-1);
        const float W = FMath::Max(0.f,Width(S));
        for (int32 Sign : {-1,1})
            Layer.Vertex(Points[I]+Side*(W*Sign),FVector::UpVector,{S,double(Sign)},{double(Look.Style),Look.Seed},
                         {Look.Age,Look.Opacity},Look.Extra,Look.Color);
        Sum += Points[I];
        if (I)
        {
            const int32 A = First+(I-1)*2;
            Layer.Indices.Append({A,A+1,A+3,A,A+3,A+2});
        }
    }
    if (!bLight) End(Sum/N);
}

void FFxCanvas::Arc(const FLook& Look, const FVector& Center, const FVector& U, const FVector& V, float Radius,
                  float Start, float Sweep, float Width, bool bFlat, float Drift)
{
    if (Radius<=0 || Width<=.05f || FMath::Abs(Sweep)<.5f) return;
    const int32 Steps = FMath::Clamp(FMath::CeilToInt(FMath::Abs(Sweep)/8.f),4,72);
    TArray<FVector, TInlineAllocator<80>> Points;
    for (int32 I=0; I<=Steps; ++I)
    {
        const float S = float(I)/Steps; // 0 at the head
        const float Angle = FMath::DegreesToRadians(Start+Sweep*(1-S));
        Points.Add(Center+(U*FMath::Cos(Angle)+V*FMath::Sin(Angle))*(Radius-Drift*S));
    }
    Path(Look,Points,[Width](float S) {
        return Width*(S<.1f ? FMath::Sqrt(S/.1f) : FMath::Pow(FMath::Max(0.f,1-(S-.1f)/.9f),1.3f))+.0f;
    },false,bFlat);
}

void FFxCanvas::Streak(const FLook& Look, const FVector& Tail, const FVector& Head, float Width, float Bend)
{
    const FVector Axis = Head-Tail;
    if (Axis.SizeSquared()<1 || Width<=.05f) return;
    const FVector Side = FVector::CrossProduct(Axis.GetSafeNormal(),Forward).GetSafeNormal();
    TArray<FVector, TInlineAllocator<12>> Points;
    for (int32 I=0; I<=10; ++I)
    {
        const float S = I/10.f;
        Points.Add(Head-Axis*S+Side*(Bend*S*S));
    }
    Path(Look,Points,[Width](float S) {
        return Width*(S<.08f ? FMath::Sqrt(S/.08f) : FMath::Pow(FMath::Max(0.f,1-(S-.08f)/.92f),.9f));
    });
}

void FFxCanvas::Glow(const FLook& Look, const FVector& At, float Size)
{
    if (Size<=.01f || Look.Opacity<=0) return;
    const FVector X = Right*Size, Y = Up*Size;
    const FVector Corners[] = {At-X-Y,At+X-Y,At+X+Y,At-X+Y};
    Quad(Layers[1],Look,Corners,Look.Style,Look.Opacity);
}

void FFxCanvas::Facet(const FVector& A, const FVector& B, const FVector& C, const FVector& Center, const FTones& Tones,
                    FVector2D UA, FVector2D UB, FVector2D UC, float Kind, float Seed, float Burn, float Heat,
                    const FLinearColor& Glow, float Shade)
{
    FVector N = FVector::CrossProduct(B-A,C-A).GetSafeNormal();
    if (N.IsZero()) return;
    if (FVector::DotProduct(N,(A+B+C)/3-Center)<0) N = -N;
    const FVector Light = (FVector::UpVector-Right*.35f-Forward*.25f).GetSafeNormal();
    const float D = FVector::DotProduct(N,Light)+(Hash(Seed,8)-.5f)*.2f;
    FLinearColor Color = D>.42f ? Tones.Light : D>-.3f ? Tones.Mid : Tones.Dark;
    Color = Color*(FMath::Lerp(.88f,1.06f,Hash(Seed,9))*Shade);
    Color.A = 1;
    const FLinearColor Hsv = Glow.LinearRGBToHSV();
    const FVector2D Extra(Hsv.R/360.f,Hsv.G);
    FLayer& Layer = Layers[2];
    const int32 First = Layer.Points.Num();
    for (const auto& [P,UV] : {TPair<FVector,FVector2D>{A,UA},{B,UB},{C,UC}})
        Layer.Vertex(P,N,UV,{Kind,FMath::Frac(Seed*.618f)},{Burn,Heat},Extra,Color);
    Layer.Indices.Append({First,First+1,First+2});
}

void FFxCanvas::Rock(const FTones& Tones, const FVector& At, float Radius, const FVector& Stretch, uint32 Seed,
                   const FQuat& Spin, float Burn, float Heat, FLinearColor Glow)
{
    if (Radius<=.5f) return;
    constexpr int32 Around = 6, Bands = 4;
    const float S = float(Seed%997);
    const FVector Shape = Stretch*FVector(FMath::Lerp(.75f,1.2f,Hash(S,1)),FMath::Lerp(.75f,1.2f,Hash(S,2)),FMath::Lerp(.7f,1.1f,Hash(S,3)));
    FVector Grid[Bands+1][Around+1];
    FVector2D UV[Bands+1][Around+1];
    for (int32 B=0; B<=Bands; ++B)
    for (int32 I=0; I<=Around; ++I)
    {
        const float Lat = PI*(float(B)/Bands-.5f), Lon = UE_TWO_PI*(I%Around)/Around+(B%2)*.5f;
        const FVector Dir(FMath::Cos(Lat)*FMath::Cos(Lon),FMath::Cos(Lat)*FMath::Sin(Lon),FMath::Sin(Lat));
        const FVector Key = (Dir*5+FVector(.5)).GridSnap(1.0);
        const float Bump = (B==0 || B==Bands) ? Hash(S,float(B),5) : Hash(Key.X+S,Key.Y,Key.Z);
        Grid[B][I] = At+Spin.RotateVector(Dir*Shape*(Radius*(.73f+.45f*Bump)));
        UV[B][I] = {float(I)/Around,float(B)/Bands};
    }
    for (int32 B=0; B<Bands; ++B)
    for (int32 I=0; I<Around; ++I)
    {
        const float FaceSeed = S+B*7+I*13;
        if (B>0) Facet(Grid[B][I],Grid[B][I+1],Grid[B+1][I+1],At,Tones,UV[B][I],UV[B][I+1],UV[B+1][I+1],0,FaceSeed,Burn,Heat,Glow);
        if (B<Bands-1) Facet(Grid[B][I],Grid[B+1][I+1],Grid[B+1][I],At,Tones,UV[B][I],UV[B+1][I+1],UV[B+1][I],0,FaceSeed+3,Burn,Heat,Glow);
    }
}

void FFxCanvas::Spike(const FTones& Tones, const FVector& Foot, const FVector& Direction, float Height, float Radius,
                    uint32 Seed, float Rise, float Burn, float Heat, FLinearColor Glow, float Jag, float Bend, float Taper, float Strata)
{
    if (Rise<=0 || Height<=1 || Radius<=.5f) return;
    constexpr int32 Sides = 6, Rows = 8;
    const float S = float(Seed%37);
    const FVector W = Direction.GetSafeNormal();
    FVector U, V;
    W.FindBestAxisVectors(U,V);
    const float Grown = 1-FMath::Pow(1-FMath::Clamp(Rise,0.f,1.f),3.f);
    const float Wide = FMath::Lerp(.6f,1.f,Grown);
    FVector Grid[Rows+1][Sides+1];
    for (int32 Row=0; Row<=Rows; ++Row)
    {
        const float Along = float(Row)/Rows;
        const FVector2D Lean = FVector2D(Hash(Row,7,S)-.5f,Hash(Row,9,S)-.5f)*(Bend*2*Along*Radius*1.6f);
        for (int32 I=0; I<=Sides; ++I)
        {
            const float Angle = UE_TWO_PI*(I%Sides)/Sides;
            const float Knock = 1+(Hash(Row,I%Sides,S)-.5f)*2*Jag*(Row<Rows);
            const float Width = Radius*FMath::Lerp(1.f,0.f,FMath::Pow(Along,Taper))*Knock*Wide;
            Grid[Row][I] = Foot+U*(FMath::Cos(Angle)*Width+Lean.X)+V*(FMath::Sin(Angle)*Width+Lean.Y)
                         +W*(Along*Height*Grown-Burn*.25f*Height);
        }
    }
    const FVector Center = Foot+W*(Height*Grown*.4f);
    for (int32 Row=0; Row<Rows; ++Row)
    {
        const float Mid = (Row+.5f)/Rows;
        const float Band = Strata>0 && FMath::Frac(Mid*Strata+Hash(FMath::FloorToFloat(Mid*Strata),S,3)*.3f)>.72f ? .62f : 1.f;
        const float Hot = Rise<.06f ? 1.f : 0.f;
        for (int32 I=0; I<Sides; ++I)
        {
            const FVector2D A(float(I)/Sides,float(Row)/Rows), B(float(I+1)/Sides,float(Row)/Rows),
                            C(float(I+1)/Sides,float(Row+1)/Rows), D(float(I)/Sides,float(Row+1)/Rows);
            const float FaceSeed = S+Row*5+I;
            Facet(Grid[Row][I],Grid[Row][I+1],Grid[Row+1][I+1],Center,Tones,A,B,C,1,FaceSeed,Burn,FMath::Max(Heat,Hot),Glow,Band);
            if (Row<Rows-1)
                Facet(Grid[Row][I],Grid[Row+1][I+1],Grid[Row+1][I],Center,Tones,A,C,D,1,FaceSeed+.5f,Burn,FMath::Max(Heat,Hot),Glow,Band);
        }
    }
}

void FFxCanvas::Crystal(const FTones& Tones, const FVector& A, const FVector& B, float Radius, int32 Sides, float Waist,
                      float Heat, FLinearColor Glow, float Burn, uint32 Seed)
{
    const FVector Axis = B-A;
    if (Radius<=.3f || Axis.SizeSquared()<1) return;
    FVector U, V;
    Axis.GetSafeNormal().FindBestAxisVectors(U,V);
    const float Low = FMath::Clamp(Waist,.05f,.9f), High = FMath::Min(Low+.3f,.92f);
    const FVector Center = A+Axis*((Low+High)*.5f);
    const float S = float(Seed%101);
    for (int32 I=0; I<Sides; ++I)
    {
        const float A0 = UE_TWO_PI*I/Sides, A1 = UE_TWO_PI*(I+1)/Sides;
        const FVector R0 = (U*FMath::Cos(A0)+V*FMath::Sin(A0))*Radius, R1 = (U*FMath::Cos(A1)+V*FMath::Sin(A1))*Radius;
        const FVector L0 = A+Axis*Low+R0, L1 = A+Axis*Low+R1, H0 = A+Axis*High+R0, H1 = A+Axis*High+R1;
        const float U0 = float(I)/Sides, U1 = float(I+1)/Sides;
        Facet(A,L0,L1,Center,Tones,{U0,0},{U0,Low},{U1,Low},1,S+I,Burn,Heat,Glow);
        Facet(L0,H0,H1,Center,Tones,{U0,Low},{U0,High},{U1,High},1,S+I+.3f,Burn,Heat,Glow);
        Facet(L0,H1,L1,Center,Tones,{U0,Low},{U1,High},{U1,Low},1,S+I+.3f,Burn,Heat,Glow);
        Facet(H0,B,H1,Center,Tones,{U0,High},{U0,1},{U1,High},1,S+I+.6f,Burn,Heat,Glow);
    }
}

void FFxCanvas::Box(const FTones& Tones, const FVector& Center, const FVector& HalfSize, const FQuat& Rotation,
                  float Heat, FLinearColor Glow)
{
    if (HalfSize.GetMin()<=.2f) return;
    auto Corner = [&](int32 X, int32 Y, int32 Z) {
        return Center+Rotation.RotateVector(FVector(X ? HalfSize.X : -HalfSize.X,Y ? HalfSize.Y : -HalfSize.Y,Z ? HalfSize.Z : -HalfSize.Z));
    };
    static const int32 Faces[6][4][3] = {
        {{0,0,0},{1,0,0},{1,1,0},{0,1,0}},{{0,0,1},{1,0,1},{1,1,1},{0,1,1}},{{0,0,0},{1,0,0},{1,0,1},{0,0,1}},
        {{0,1,0},{1,1,0},{1,1,1},{0,1,1}},{{0,0,0},{0,1,0},{0,1,1},{0,0,1}},{{1,0,0},{1,1,0},{1,1,1},{1,0,1}}};
    for (int32 F=0; F<6; ++F)
    {
        FVector P[4];
        for (int32 I=0; I<4; ++I) P[I] = Corner(Faces[F][I][0],Faces[F][I][1],Faces[F][I][2]);
        Facet(P[0],P[1],P[2],Center,Tones,{0,0},{1,0},{1,1},0,F*3.1f,0,Heat,Glow);
        Facet(P[0],P[2],P[3],Center,Tones,{0,0},{1,1},{0,1},0,F*3.1f,0,Heat,Glow);
    }
}

bool FFxCanvas::IsEmpty() const
{
    return Layers[0].Points.IsEmpty() && Layers[1].Points.IsEmpty() && Layers[2].Points.IsEmpty();
}

void FFxCanvas::Submit(UProceduralMeshComponent* Mesh)
{
    // Translucent shapes in one section draw in index order, so the far ones go first.
    FLayer& Cartoon = Layers[0];
    Algo::StableSort(Pieces,[](const FPiece& A, const FPiece& B) { return A.Key>B.Key; });
    TArray<int32> Sorted;
    Sorted.Reserve(Cartoon.Indices.Num());
    for (const FPiece& Piece : Pieces)
        Sorted.Append(Cartoon.Indices.GetData()+Piece.First,Piece.Count);
    Cartoon.Indices = MoveTemp(Sorted);
    for (int32 Index=0; Index<3; ++Index)
    {
        FLayer& Layer = Layers[Index];
        if (Layer.Indices.IsEmpty())
        {
            Mesh->ClearMeshSection(Index);
            continue;
        }
        Mesh->CreateMeshSection_LinearColor(Index,Layer.Points,Layer.Indices,Layer.Normals,Layer.Shape,Layer.Style,
                                            Layer.Phase,Layer.Extra,Layer.Colors,{},false,false);
    }
    Mesh->SetVisibility(!IsEmpty());
}

void FFxCanvas::Warm(UProceduralMeshComponent* Mesh, const FVector& At)
{
    FFxCanvas Canvas;
    const FVector2D Styles[] = {{float(Splash),0},{float(Halo),0},{1,0}};
    const FVector2D Phases[] = {{0,0},{0,0},{1,0}};
    for (int32 Index=0; Index<3; ++Index)
        for (const FVector& Corner : {FVector(0,0,0),FVector(20,0,0),FVector(0,20,0)})
        {
            Canvas.Layers[Index].Indices.Add(Canvas.Layers[Index].Points.Num());
            Canvas.Layers[Index].Vertex(At+Corner,FVector::UpVector,FVector2D::ZeroVector,Styles[Index],Phases[Index],
                                      FVector2D::ZeroVector,FLinearColor::Black);
        }
    Canvas.Pieces.Add({0,3,0});
    Canvas.Submit(Mesh);
}

UProceduralMeshComponent* FFxCanvas::CreateMesh(UObject* Outer, USceneComponent* Parent, const FVector& WarmAt)
{
    auto* Mesh = NewObject<UProceduralMeshComponent>(Outer);
    if (Parent) Mesh->SetupAttachment(Parent);
    Mesh->SetUsingAbsoluteLocation(true);
    Mesh->SetUsingAbsoluteRotation(true);
    Mesh->SetUsingAbsoluteScale(true);
    Mesh->SetWorldTransform(FTransform::Identity);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCastShadow(false);
    Mesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Spell.M_Spell")));
    Mesh->SetMaterial(1,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_SpellLight.M_SpellLight")));
    Mesh->SetMaterial(2,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_SpellSolid.M_SpellSolid")));
    Mesh->RegisterComponent();
    Warm(Mesh,WarmAt+FVector(0,0,100));
    return Mesh;
}
}
