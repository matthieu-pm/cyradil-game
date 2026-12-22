#include "GuildArt.h"
#include "Cyradil.h"
#include "Voxel.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInterface.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "UnrealClient.h"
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
    int32 Mirror;
};

// Rasterize only when the outfit or viewing angle changes. Flat voxel faces need no scene capture.
struct FModel
{
    TArray<FPart> Parts;
    void Add(FString Name, FVector3f Offset = {}, int32 Mirror = 1)
    {
        static TMap<FString,TUniquePtr<TArray<uint8>>> Meshes;
        auto& Mesh = Meshes.FindOrAdd(Name);
        if (!Mesh) Mesh = MakeUnique<TArray<uint8>>(Voxel::LoadFaces(Name));
        Parts.Add({Mesh.Get(),Offset,Mirror});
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
            const float Light = .68f+.62f*FMath::Max(0.f,Sun);
            auto Channel = [=](int32 I) { return uint8(FMath::Min(255.f,255.f*FMath::Pow(RGB[I]/255.f,.45f)*Light)); };
            const FColor Color(Channel(0),Channel(1),Channel(2));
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

FImage Portrait(const FModel& Model,float Angle,float Roll=0)
{
    const float Cos = FMath::Cos(Angle), Sin = FMath::Sin(Angle), C = FMath::Cos(Roll), S = FMath::Sin(Roll);
    auto ProjectPoint = [C,S](FVector3f P,float X,float Y,float Tilt) {
        const auto At = GuildArt::ProjectPoint(P,X,Y,Tilt);
        return FVector3f(C*At.X-S*At.Y,S*At.X+C*At.Y,At.Z);
    };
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

FImage Character(AHeir& Hero, EView View, float Degrees, bool WaitForTextures)
{
    const bool Full = View == EView::Full;
    const int32 W = Full ? 344 : View==EView::Face ? 160 : 52;
    const int32 H = Full ? 456 : View==EView::Face ? 175 : 57;
    auto* Skin = Hero.FindComponentByClass<UPoseableMeshComponent>();
    if (!Skin) return {};
    if (auto* Material = Skin->GetMaterial(0))
    {
        if (Material->IsCompiling()) return {};
        if (WaitForTextures)
        {
            TArray<UTexture*> Textures;
            Material->GetUsedTextures(Textures);
            for (auto* Texture : Textures)
                if (Texture && !Texture->IsFullyStreamedIn()) return {};
        }
    }
    auto* Target = NewObject<UTextureRenderTarget2D>();
    Target->ClearColor = FLinearColor(0,0,0,1);
    Target->InitCustomFormat(W,H,PF_FloatRGBA,true);
    Target->UpdateResourceImmediate(true);
    auto* Capture = NewObject<USceneCaptureComponent2D>(&Hero);
    Capture->TextureTarget = Target;
    Capture->bCaptureEveryFrame = false;
    Capture->bCaptureOnMovement = false;
    Capture->CaptureSource = SCS_SceneColorHDR;
    Capture->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList;
    Capture->ShowOnlyActorComponents(&Hero);
    Capture->ShowFlags.SetAtmosphere(false);
    Capture->ShowFlags.SetFog(false);
    Capture->ShowFlags.SetLighting(false);
    Capture->ShowFlags.SetAntiAliasing(false);
    Capture->ProjectionType = ECameraProjectionMode::Orthographic;
    Capture->OrthoWidth = Full ? 178.f : 89.f;
    const auto Head = Skin->GetSocketTransform(TEXT("Head"));
    const FRotator Rotation(-5,(Full ? Skin->GetComponentRotation().Yaw : Head.Rotator().Yaw)-Degrees,0);
    const FVector Focus = Full ? Skin->GetComponentLocation()+FVector(0,0,109) :
        Head.TransformPosition(FVector(0,0,22));
    Capture->SetWorldLocationAndRotation(Focus-Rotation.Vector()*450,Rotation);
    Capture->RegisterComponent();
    Capture->CaptureScene();
    TArray<FColor> Pixels;
    const bool Read = Target->GameThread_GetRenderTargetResource()->ReadPixels(Pixels);
    Capture->DestroyComponent();
    if (!Read || Pixels.Num()!=W*H) return {};
    // Scene color stores transmittance in alpha. Slate expects opacity.
    int32 Opaque = 0;
    for (auto& Pixel : Pixels)
    {
        Pixel.A = 255-Pixel.A;
        if (Pixel.A>128) ++Opaque;
    }
    if (Opaque < W*H/20) return {};
    return Image(UTexture2D::CreateTransient(W,H,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(Pixels.GetData()),Pixels.Num()*4)));
}

FImage Prop(const FString& Name,float Roll)
{
    static TMap<FString,FImage> Painted;
    if (const auto* Found = Painted.Find(Name)) return *Found;
    FModel Model;
    Model.Add(TEXT("Props/")+Name);
    return Painted.Add(Name,Portrait(Model,.6f,Roll));
}

FImage Good(int32 Kind)
{
    static const TCHAR* Names[Briar::Market] = {};
    if (!Names[Briar::Mine])
    {
        Names[Briar::Farm] = TEXT("Grain");
        Names[Briar::Mine] = TEXT("Ore");
        Names[Briar::Lumber] = TEXT("Wood");
        Names[Briar::Tailor] = TEXT("Homespun");
        Names[Briar::Hunter] = TEXT("Hides");
    }
    return Kind>0 && Kind<Briar::Market && Names[Kind] ? Prop(Names[Kind]) : FImage();
}

FImage Item(const FHeirItem& It,int32 Body)
{
    static const TCHAR* Materials[] = {TEXT("tooth"),TEXT("band"),TEXT("pelt"),TEXT("pelt"),TEXT("Clay"),TEXT("Herbs"),TEXT("Wax"),
        TEXT("Honey"),TEXT("Berries"),TEXT("BoarTusk"),TEXT("Briarwood"),TEXT("CrabShell"),TEXT("GlazedHandle"),TEXT("FiredClay"),
        TEXT("GolemHeart"),TEXT("CinderHeart"),TEXT("WhitePelt"),TEXT("KeeperBrand"),
#define GOOD(Id,Name,Art,Weight,Value) TEXT(Art),
#include "Goods/Materials.inl"
#undef GOOD
    };
    static_assert(UE_ARRAY_COUNT(Materials)==Loot::MaterialCount);
    static const TCHAR* Potions[] = {TEXT(""),TEXT("PotionGreater"),TEXT("PotionSuperior"),TEXT("PotionStamina"),TEXT("PotionMana"),
        TEXT("PotionMight"),TEXT("PotionStoneskin"),TEXT("PotionSwiftness"),TEXT("PotionAntidote"),TEXT("PotionFortune")};
    static_assert(UE_ARRAY_COUNT(Potions)==Loot::PotionCount);
    static const TCHAR* Tools[] = {TEXT("Pick"),TEXT("Axe"),TEXT("Sickle"),TEXT("Rod"),TEXT("Knife")};
    if (It.Kind==Loot::Potion) return It.Type ? Prop(Potions[It.Type]) : Icon(TEXT("potion"));
    if (It.Kind==Loot::Material) return It.Type<=Loot::AlphaPelt ? Icon(Materials[It.Type]) : Prop(Materials[It.Type]);
    if (It.Kind==Loot::Tool) return Prop(Tools[It.Type]+FString::FromInt(It.Base),.72f);
    if (It.Kind!=Loot::Gear) return Prop(UTF8_TO_TCHAR(It.Rule().Good().Art));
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
    return Portrait(Model,Angle);
}
}
