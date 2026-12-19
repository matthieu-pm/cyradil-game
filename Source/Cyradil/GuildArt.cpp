#include "GuildArt.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
#include "Slate/DeferredCleanupSlateBrush.h"

namespace GuildArt
{
namespace
{
FImage Image(UTexture2D* Texture)
{
    if (!Texture) return {};
    Texture->Filter = TF_Nearest;
    Texture->UpdateResource();
    return FDeferredCleanupSlateBrush::CreateBrush(Texture);
}

struct FPart
{
    const TArray<uint8>* Data;
    FVector3f Offset;
    FColor Dye;
    int32 Mirror;
    bool Weapon, Glow;
};

// Rasterize only when the outfit or viewing angle changes. Flat voxel faces need no scene capture.
struct FModel
{
    TArray<FPart> Parts;
    void Add(FString Name, FVector3f Offset = {}, int32 Mirror = 1, FColor Dye = FColor::White, bool Weapon = false)
    {
        static TMap<FString,TUniquePtr<TArray<uint8>>> Meshes;
        auto& Mesh = Meshes.FindOrAdd(Name);
        if (!Mesh) Mesh = MakeUnique<TArray<uint8>>(Voxel::LoadFaces(Name));
        Parts.Add({Mesh.Get(),Offset,Dye,Mirror,Weapon,Name.EndsWith(TEXT("Glow"))});
    }

    template<typename F>
    void EachFace(F Visit) const
    {
        for (const FPart& Part : Parts)
        {
            for (int32 Byte=4; Byte<Part.Data->Num(); Byte+=sizeof(Voxel::FMeshFaceRecord))
            {
                Voxel::FMeshFaceRecord Face;
                FMemory::Memcpy(&Face,Part.Data->GetData()+Byte,sizeof(Face));
                FVector3f Points[3];
                for (int32 I=0; I<3; ++I)
                {
                    const auto* V = Face.Coordinates+3*I;
                    Points[I] = FVector3f(V[0],V[1]*Part.Mirror,V[2])+Part.Offset;
                }
                Visit(Part,Points,Face.Color);
            }
        }
    }

    template<typename F>
    FImage Paint(int32 Width, int32 Height, F Project) const
    {
        TArray<FColor> Pixels;
        Pixels.SetNumZeroed(Width*Height);
        TArray<float> Depth;
        Depth.Init(MAX_flt,Width*Height);
        EachFace([&](const FPart& Part,FVector3f* V,const uint8* RGB) {
            const FVector3f A = Project(Part,V[0]);
            const FVector3f B = Project(Part,V[1]);
            const FVector3f C = Project(Part,V[2]);
            const FVector3f D = B-A, E = C-A, N = D^E;
            if (FMath::Abs(N.Z)<.00001f) return;
            const int32 L = FMath::Max(0,FMath::CeilToInt(FMath::Min3(A.X,B.X,C.X)));
            const int32 R = FMath::Min(Width-1,FMath::FloorToInt(FMath::Max3(A.X,B.X,C.X)));
            const int32 T = FMath::Max(0,FMath::CeilToInt(FMath::Min3(A.Y,B.Y,C.Y)));
            const int32 Bottom = FMath::Min(Height-1,FMath::FloorToInt(FMath::Max3(A.Y,B.Y,C.Y)));
            if (R<L || Bottom<T) return;
            const float Sun = (N.GetSafeNormal() | FVector3f(.48f,.65f,.58f))*FMath::Sign(N.Z);
            const float Light = Part.Glow ? 1.65f : .68f+.62f*FMath::Max(0.f,Sun);
            auto Channel = [=](int32 I,uint8 Dye) { return uint8(FMath::Min(255.f,Dye*FMath::Pow(RGB[I]/255.f,.45f)*Light)); };
            const FColor Color(Channel(0,Part.Dye.R),Channel(1,Part.Dye.G),Channel(2,Part.Dye.B));
            for (int32 Y=T; Y<=Bottom; ++Y)
                for (int32 X=L; X<=R; ++X)
                {
                    const float U = ((X-A.X)*E.Y-(Y-A.Y)*E.X)/N.Z;
                    const float W = ((Y-A.Y)*D.X-(X-A.X)*D.Y)/N.Z;
                    if (U<-.00001f || W<-.00001f || U+W>1.00001f) continue;
                    const float Z = A.Z+U*D.Z+W*E.Z;
                    const int32 Index = Y*Width+X;
                    if (Z>=Depth[Index]) continue;
                    Depth[Index] = Z;
                    Pixels[Index] = Color;
                }
        });
        return Image(UTexture2D::CreateTransient(Width,Height,PF_B8G8R8A8,NAME_None,
            TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(Pixels.GetData()),Pixels.Num()*4)));
    }
};

FVector3f ProjectPoint(FVector3f P,float Cos,float Sin,float Tilt)
{
    const float D = Cos*P.X+Sin*P.Y;
    const float Up = FMath::Sqrt(1-Tilt*Tilt);
    return {Cos*P.Y-Sin*P.X,-Up*P.Z-Tilt*D,Up*D-Tilt*P.Z};
}
}

FImage Icon(const FString& Name)
{
    static TMap<FString,TWeakPtr<FDeferredCleanupSlateBrush>> Cache;
    auto& Entry = Cache.FindOrAdd(Name);
    if (auto Cached = Entry.Pin()) return Cached;
    auto Art = Image(FImageUtils::ImportFileAsTexture2D(FPaths::ProjectContentDir()/TEXT("Guildkeeper")/(Name+TEXT(".png"))));
    Entry = Art;
    return Art;
}

FImage Weapon(int32 Held)
{
    static const TCHAR* Types[] = {TEXT("staff"),TEXT("longsword"),TEXT("scepter"),TEXT("dirk"),TEXT("bow")};
    return Icon(Training::IsLegendary(Held) ? TEXT("sword")+FString::FromInt(Held) : FString(Types[Training::Form(Held)]));
}

FImage Character(const UHeirSave& Look,EView View,float Degrees,int32 Race,int32 Hair)
{
    const bool Full = View == EView::Full;
    const bool Portrait = View == EView::Portrait;
    const int32 Head = View == EView::Swatch ? Training::NoHead : Look.Hood;
    if (Race < 0) Race = Look.Race;
    if (Hair < 0) Hair = Look.Hair;
    const auto Flesh = UHeirSave::SkinColor(Race,Look.Tone);
    const auto Dye = UHeirSave::HairColor(Look.Color);
    const auto Coat = FString::FromInt(Look.Coat);
    const auto Body = FString::FromInt(Look.Body);
    FModel Model;
    Model.Add(TEXT("Face"),{},1,Flesh);
    Model.Add(TEXT("Eyes"));
    Model.Add(TEXT("Hair")+FString::FromInt(Hair)+(Head!=Training::NoHead && Hair>=4 ? TEXT("Tucked") : TEXT("")),{},1,Dye);
    if (Race==1 || Race==4) Model.Add(TEXT("Ears"),{},1,Flesh);
    if (Race==2 && !Look.Body) Model.Add(TEXT("Beard"),{},1,Dye);
    if (Race==3) Model.Add(TEXT("Horns"));
    if (Head!=Training::NoHead) Model.Add(TEXT("Hood")+FString::FromInt(Head));
    if (Look.Cloak!=Training::NoCape)
    {
        Model.Add(TEXT("Cape")+FString::FromInt(Look.Cloak));
        if (Full) Model.Add(TEXT("Train")+FString::FromInt(Look.Cloak),{14,0,113});
    }
    Model.Add(TEXT("Tunic")+Coat+Body);
    if (Look.Coat<3) Model.Add(TEXT("Belt")+Body);
    for (int32 S : {-1,1})
    {
        Model.Add(TEXT("Sleeve")+Coat,FVector3f(0,S*(18-Look.Body),140),S);
        if (!Full) continue;
        Model.Add(TEXT("Panel")+Coat+(S<0 ? TEXT("0") : TEXT("1")),{-10,0,104});
        Model.Add(TEXT("Thigh"),FVector3f(0,S*11,101),S);
        Model.Add(TEXT("Boot")+FString::FromInt(Look.Boots),FVector3f(0,S*11,53),S);
        Model.Add(TEXT("Foot")+FString::FromInt(Look.Boots),FVector3f(0,S*11,11),S);
        Model.Add(TEXT("Glove")+FString::FromInt(Look.Gloves),FVector3f(-2,S*(23-Look.Body),111),S);
    }
    float Crown = 190;
    if (!Full) Model.EachFace([&](const FPart&,FVector3f* V,const uint8*) {
        Crown = FMath::Max(Crown,FMath::Max3(V[0].Z,V[1].Z,V[2].Z));
    });
    if (Full || Portrait)
    {
        const auto Name = TEXT("Weapon")+FString::FromInt(Look.Held);
        Model.Add(Name,{},1,FColor::White,true);
        if (Training::IsLegendary(Look.Held)) Model.Add(Name+TEXT("Glow"),{},1,FColor::White,true);
    }
    const int32 W = Full ? 216 : View==EView::Face ? 104 : 52;
    const int32 H = Full ? 286 : View==EView::Face ? 114 : 57;
    const float Scale = H/(Full ? 238.f : Crown-113);
    const float Angle = FMath::DegreesToRadians(Degrees);
    const float Cos = FMath::Cos(Angle), Sin = FMath::Sin(Angle);
    const int32 Kind = Training::Form(Look.Held);
    return Model.Paint(W,H,[&](const FPart& Part,FVector3f V) {
        if (Part.Weapon)
        {
            const bool Bow = Kind==Training::Bow;
            if (Bow) Swap(V.X,V.Y);
            V.X += Portrait ? 8 : Bow ? -18 : -9;
            V.Y += (Portrait ? (Bow ? 31 : 19) : 25)+V.Z*(Bow ? .24f : Portrait ? .15f : .08f);
            V.Z += Full ? 90 : Training::FResources::Magical(Look.Held) ? 61 : Bow ? 123 : Kind==Training::Dirk ? 129 : 92;
        }
        else if (Race==2) { V.X *= 1.09f; V.Y *= 1.14f; }
        if (!Full) V.Z -= (Crown+123)/2;
        return ProjectPoint(V,Cos,Sin,Full ? .08f : .045f)*Scale+FVector3f(W*.5f,H*(Full ? .96f : .5f),0);
    });
}

FImage Item(const FHeirItem& It,int32 Body)
{
    static const TCHAR* Materials[] = {TEXT("tooth"),TEXT("band"),TEXT("pelt"),TEXT("pelt")};
    if (It.Kind==Loot::Potion) return Icon(TEXT("potion"));
    if (It.Kind==Loot::Material) return Icon(Materials[It.Type]);
    if (It.Type==Loot::Weapon) return Weapon(It.Base);
    FModel Model;
    const FString Id = FString::FromInt(It.Base);
    float Angle = .48f;
    switch (It.Type)
    {
    case Loot::Head: Model.Add(TEXT("Hood")+Id); break;
    case Loot::Cloak:
        Angle = 2.6f;
        Model.Add(TEXT("Cape")+Id);
        Model.Add(TEXT("Train")+Id,{14,0,113});
        break;
    case Loot::Torso:
        Angle = .32f;
        Model.Add(TEXT("Tunic")+Id+FString::FromInt(Body));
        for (int32 S : {-1,1}) Model.Add(TEXT("Sleeve")+Id,FVector3f(0,S*(18-Body),140),S);
        break;
    case Loot::Hands: Angle = 1.04f; Model.Add(TEXT("Glove")+Id); break;
    case Loot::Feet: Angle = 1.06f; Model.Add(TEXT("Boot")+Id); Model.Add(TEXT("Foot")+Id,{0,0,-42}); break;
    }
    const float Cos = FMath::Cos(Angle), Sin = FMath::Sin(Angle);
    FBox3f Bounds(ForceInit);
    Model.EachFace([&](const FPart&,FVector3f* V,const uint8*) {
        for (int32 I=0; I<3; ++I) Bounds += ProjectPoint(V[I],Cos,Sin,.34f);
    });
    const auto Size = Bounds.GetSize();
    const float Scale = 46.f/FMath::Max3(Size.X,Size.Y,1.f);
    return Model.Paint(48,48,[&](const FPart&,FVector3f V) {
        return (ProjectPoint(V,Cos,Sin,.34f)-Bounds.GetCenter())*Scale+FVector3f(23.5f,23.5f,0);
    });
}
}
