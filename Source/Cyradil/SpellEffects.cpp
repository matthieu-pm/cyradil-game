#include "Cyradil.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

namespace
{
struct FSpellLayer
{
    TArray<FVector> Points, Normals;
    TArray<int32> Indices;
    TArray<FLinearColor> Colors;
    TArray<FVector2D> ShapeUV, Style;

    void Face(FVector A,FVector B,FVector E,FLinearColor Color,FVector2D Params,
              FVector2D Ua,FVector2D Ub,FVector2D Ue)
    {
        const FVector N = FVector::CrossProduct(E-A,B-A).GetSafeNormal();
        if (N.IsZero()) return;
        const int32 I = Points.Num();
        Points.Append({A,B,E});
        Normals.Append({N,N,N});
        Color *= .78f+.20f*FMath::Abs(N.Z+.4*N.Y);
        Color.A = 1;
        Colors.Append({Color,Color,Color});
        ShapeUV.Append({Ua,Ub,Ue});
        Style.Append({Params,Params,Params});
        Indices.Append({I,I+1,I+2});
    }
    void Quad(FVector A,FVector B,FVector E,FVector F,FLinearColor Color,FVector2D Params,
              FVector2D Min={0,0},FVector2D Max={1,1})
    {
        Face(A,B,E,Color,Params,Min,{Max.X,Min.Y},Max);
        Face(A,E,F,Color,Params,Min,Max,{Min.X,Max.Y});
    }
    void Submit(UProceduralMeshComponent* Mesh,int32 Index,FVector2D Time)
    {
        if (Points.IsEmpty())
        {
            Mesh->ClearMeshSection(Index);
            return;
        }
        TArray<FVector2D> Phase;
        Phase.Init(Time,Points.Num());
        Mesh->CreateMeshSection_LinearColor(Index,Points,Indices,Normals,ShapeUV,Style,Phase,{},Colors,{},false,false);
    }
};

struct FSpellVisual
{
    int32 Id, Rank;
    const Spells::FRank& R;
    bool Charging;
    float Q, T, K, Fade;
    FVector O, H, Tip, D, Y, Z;
    FLinearColor C, Light, Dark;

    FVector View, Right, ScreenUp;
    FSpellLayer Surface, Glow;
    int32 Serial = 0;
    int32 Sparks = 0;

    static FLinearColor RGB(uint32 Hex)
    {
        return FLinearColor::FromSRGBColor(FColor(Hex>>16,Hex>>8,Hex));
    }
    FVector Rad(float Degrees) const
    {
        const float A = FMath::DegreesToRadians(Degrees);
        return D*FMath::Cos(A)+Y*FMath::Sin(A);
    }
    float Seed() { return FMath::Frac(++Serial*.618034f+Id*.138f); }

    void Halo(FVector P,FVector U,FVector V,FLinearColor Color,float Strength,bool Spark=false)
    {
        Glow.Quad(P-U-V,P+U-V,P+U+V,P-U+V,Color,{Spark ? 1. : 0.,Strength},{-1,-1},{1,1});
    }
    void Mote(FVector P,float S,FLinearColor Color)
    {
        if (Sparks>=12+Rank*5) return;
        ++Sparks;
        const float Age = Charging ? Q-1 : T;
        const float Life = FMath::Frac(2.f+S+Age*1.35f);
        const float Size = (9+14*S)*FMath::Sin(PI*Life)*K;
        const FVector Drift = Rad(S*1080)*(36+20*S)+Z*(55+60*S);
        const FVector At = P+Drift*Life;
        Halo(At,Right*Size,ScreenUp*Size,Color,1,true);
        const FVector W = FVector::CrossProduct(Drift,View).GetSafeNormal()*Size*.18f;
        const FVector Tail = At-Drift*(Life*.67f);
        Glow.Quad(Tail-W,At-W,At+W,Tail+W,Color,{2,.95},{-1,-1},{1,1});
    }
    void Prism(FVector A,FVector B,float Radius,FLinearColor Color,float Waist)
    {
        if (Radius<=.05f || A.Equals(B,.01)) return;
        FVector U,V;
        (B-A).GetSafeNormal().FindBestAxisVectors(U,V);
        U *= Radius;
        V *= Radius;
        const FVector Rim[] = {U,V,-U,-V};
        const FVector Mid = FMath::Lerp(A,B,Waist);
        const float S = Seed();
        const FVector2D Params(0,S);
        const float Width = 12+Radius*2.7f;
        const FVector Axis = (B-A).GetSafeNormal();
        const FVector Side = FVector::CrossProduct(Axis,View).GetSafeNormal();
        Halo((A+B)*.5,(B-A)*.68+Axis*Width*.5f,Side*Width,Color,.32f);
        if (Radius>=5 && S<.67f) Mote(FMath::Lerp(A,B,S),S,Color);
        for (int32 I=0; I<4; ++I)
        {
            const FVector P = Rim[I], L = Rim[(I+1)%4];
            if (Waist<0)
            {
                Surface.Quad(A+P,B+P,B+L,A+L,Color,Params);
                Surface.Face(A,A+L,A+P,Color,Params,{.5,.5},{0,0},{0,1});
                Surface.Face(B,B+P,B+L,Color,Params,{.5,.5},{1,0},{1,1});
            }
            else
            {
                Surface.Face(A,Mid+P,Mid+L,Color*.76f,Params,{0,.5},{Waist,0},{Waist,1});
                Surface.Face(B,Mid+L,Mid+P,Color,Params,{1,.5},{Waist,1},{Waist,0});
            }
        }
    }
    void Rod(FVector A,FVector B,float Radius,FLinearColor Color) { Prism(A,B,Radius,Color,-1); }
    void Gem(FVector P,float Radius,FLinearColor Color) { Prism(P-Z*Radius,P+Z*Radius,Radius,Color,.5f); }
    void Spike(FVector A,FVector B,float Radius,FLinearColor Color) { Prism(A,B,Radius,Color,.13f); }
    void Blade(FVector A,FVector B,float Radius,FLinearColor Color) { Prism(A,B,Radius,Color,.53f); }
    void Block(FVector P,FVector HalfSize,FLinearColor Color,float Yaw=0)
    {
        if (HalfSize.GetMin()<=.05) return;
        const FVector U = Rad(Yaw)*HalfSize.X, V = Rad(Yaw+90)*HalfSize.Y, W = Z*HalfSize.Z;
        const FVector Rim[] = {U+V,V-U,-U-V,U-V};
        const float S = Seed();
        const FVector2D Params(2,S);
        const float Size = 9+HalfSize.Size()*1.85f;
        Halo(P,Right*Size,ScreenUp*Size,Color,.39f);
        if (S<.4f) Mote(P,S,Color);
        for (int32 I=0; I<4; ++I)
        {
            const FVector A = P+Rim[I], B = P+Rim[(I+1)%4];
            Surface.Quad(A-W,A+W,B+W,B-W,Color,Params);
        }
        for (int32 Sign : {-1,1})
        {
            const FVector A = P+W*Sign;
            Surface.Quad(A+U+V,A-U+V,A-U-V,A+U-V,Color,Params);
        }
    }
    void Curve(FVector P,FVector U,FVector V,float Radius,float Start,float Sweep,float Width,FLinearColor Color,bool Taper)
    {
        if (Width<=.05f || Radius<=0 || FMath::Abs(Sweep)<.1f) return;
        const int32 Steps = FMath::Clamp(FMath::CeilToInt(FMath::Abs(Sweep)/10.f),5,64);
        const float S = Seed();
        FVector A = P, B = P, Inner = P, Outer = P;
        for (int32 I=0; I<=Steps; ++I)
        {
            const float Fraction = float(I)/Steps;
            const float Angle = FMath::DegreesToRadians(Start+Fraction*Sweep);
            const FVector Axis = U*FMath::Cos(Angle)+V*FMath::Sin(Angle);
            const float Size = Width*(Taper ? FMath::Sin(PI*Fraction) : 1.f);
            const FVector NextA = P+Axis*(Radius-Size*.5f);
            const FVector NextB = P+Axis*(Radius+Size*.5f);
            const float Soft = FMath::Min(Radius,Size*1.85f+9*Size/Width);
            const FVector In = P+Axis*(Radius-Soft), Out = P+Axis*(Radius+Soft);
            if (I)
            {
                Surface.Quad(A,NextA,NextB,B,Color,{1,S},{float(I-1)/Steps,0},{Fraction,1});
                Glow.Quad(Inner,In,Out,Outer,Color,{0,.58},{0,-1},{0,1});
            }
            if (I%4==2) Mote(NextB,FMath::Frac(S+I*.379f),Color);
            Inner = In;
            Outer = Out;
            A = NextA;
            B = NextB;
        }
    }
    void Arc(FVector P,FVector U,FVector V,float Radius,float Start,float Sweep,float Width,FLinearColor Color)
    {
        Curve(P,U,V,Radius,Start,Sweep,Width,Color,false);
    }
    void Ring(FVector P,float Radius,float Width,FLinearColor Color) { Arc(P,D,Y,Radius,0,360,Width,Color); }
    void Slash(FVector P,FVector U,FVector V,float Radius,float Start,float Sweep,float Width,FLinearColor Color)
    {
        Curve(P,U,V,Radius,Start,Sweep,Width,Color,true);
    }
    void Arrow(FVector Head,FVector Direction,float Length,float Radius,FLinearColor Color)
    {
        const FVector Axis = Direction.GetSafeNormal();
        const FVector Tail = Head-Axis*Length;
        FVector U,V;
        Axis.FindBestAxisVectors(U,V);
        const FVector W = FVector::CrossProduct(Axis,View).GetSafeNormal()*(Radius*2.3f+6);
        const FVector Wake = Tail-Axis*Length*.85f;
        Glow.Quad(Wake-W,Head-W,Head+W,Wake+W,Color,{2,1},{-1,-1},{1,1});
        Rod(Tail,Head-Axis*(Length*.12f),Radius*.46f,Color);
        Spike(Head-Axis*(Length*.29f),Head,Radius*1.65f,Color);
        for (int32 Sign : {-1,1})
            Blade(Tail+U*(Radius*1.65f*Sign),Tail+Axis*(Length*.24f),Radius*.7f,Color);
    }
    void Star(FVector P,FVector U,FVector V,float Radius,int32 Count,FLinearColor Color)
    {
        const float S = Seed();
        Halo(P,Right*Radius,ScreenUp*Radius,Color,.9f,true);
        FVector Last = P+U*Radius;
        for (int32 I=1; I<=Count*2; ++I)
        {
            const float Angle = PI*I/Count;
            const FVector Next = P+(U*FMath::Cos(Angle)+V*FMath::Sin(Angle))*Radius*(I%2 ? .4f : 1.f);
            Surface.Face(P,Last,Next,Color,{3,S},{0,.5},{1,0},{1,1});
            Last = Next;
        }
    }
    void Burst(FVector P,int32 Count,float Radius,float Size,FLinearColor Color)
    {
        for (int32 I=0; I<Count; ++I)
        {
            const FVector V = Rad(137.51f*I);
            const float Travel = T*(2-T);
            const FVector At = P+V*Radius*Travel*(.65f+.1f*(I%4))+Z*(Radius*T*(2.5f-3*T)-I%3*9);
            Block(At,FVector(Size*Fade*(.6f+.2f*(I%4))),Color,I*37+T*160);
        }
    }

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
    if (!SpellMesh)
    {
        SpellMesh = NewObject<UProceduralMeshComponent>(Stage->GetOwner());
        SpellMesh->SetupAttachment(Stage);
        SpellMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        SpellMesh->SetCastShadow(false);
        SpellMesh->SetMaterial(0,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Spell.M_Spell")));
        SpellMesh->SetMaterial(1,LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_SpellLight.M_SpellLight")));
        SpellMesh->RegisterComponent();
    }
    if (Target.Recovery<=.015f)
    {
        SpellMesh->SetVisibility(false);
        return;
    }
    const auto& R = Spells::Book[Look->Job][Casting].Ranks[CastRank];
    const FVector Origin = Hero->GetActorLocation();
    const FVector Hit = R.Shape==Spells::Self ? Origin : SpellPoint+FVector(0,0,WolfTarget ? 0 : 80);
    FVector Direction = (Hit-Origin).GetSafeNormal2D();
    if (Direction.IsNearlyZero()) Direction = Hero->GetActorForwardVector();
    const auto Color = FSpellVisual::RGB(CastSkill.Color);
    const float T = FMath::Clamp(1.f-Target.Recovery/.52f,0.f,1.f);
    FVector Camera;
    FRotator Rotation;
    GetPlayerViewPoint(Camera,Rotation);
    const FRotationMatrix Axes(Rotation);
    FSpellVisual Visual{
        Casting,CastRank,R,Target.Impact>0,FMath::Clamp(1.f-Target.Impact/CastSkill.Delay,0.f,1.f),T,
        1.f+.16f*CastRank,1.f-FMath::SmoothStep(.55f,1.f,T),
        Origin,Hit,Hero->WeaponPoint(),Direction,FVector::CrossProduct(FVector::UpVector,Direction),FVector::UpVector,
        Color,FLinearColor::LerpUsingHSV(Color,FLinearColor::White,.62f),Color*.36f,
        Axes.GetUnitAxis(EAxis::X),Axes.GetUnitAxis(EAxis::Y),Axes.GetUnitAxis(EAxis::Z),{},{}
    };
    switch (Look->Job)
    {
    case Training::Mage: Visual.Mage(); break;
    case Training::Warrior: Visual.Warrior(); break;
    case Training::Priest: Visual.Priest(); break;
    case Training::Assassin: Visual.Assassin(); break;
    case Training::Archer: Visual.Archer(); break;
    }
    const FVector2D Time(Visual.Charging ? Visual.Q-1 : T,Visual.Fade*(.55f+.45f*Visual.Q));
    SpellMesh->SetVisibility(!Visual.Surface.Points.IsEmpty());
    Visual.Surface.Submit(SpellMesh,0,Time);
    Visual.Glow.Submit(SpellMesh,1,Time);
}
