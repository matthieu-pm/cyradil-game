#include "Cyradil.h"
#include "Voxel.h"
#include "Components/BoxComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
USceneComponent* Group(USceneComponent* Parent,FVector At)
{
    auto* Root=NewObject<USceneComponent>(Parent->GetOwner());
    Root->SetupAttachment(Parent);
    Root->SetRelativeLocation(At);
    Root->RegisterComponent();
    return Root;
}

void ClearGroup(USceneComponent* Root)
{
    if (!Root) return;
    TArray<USceneComponent*> Parts;
    Root->GetChildrenComponents(true,Parts);
    for (auto* Part : Parts) Part->DestroyComponent();
    Root->DestroyComponent();
}

void Solid(USceneComponent* Root,FVector At,FVector Radius)
{
    auto* Wall=NewObject<UBoxComponent>(Root->GetOwner());
    Wall->SetupAttachment(Root);
    Wall->SetRelativeLocation(At);
    Wall->SetBoxExtent(Radius);
    Wall->SetCollisionProfileName(TEXT("BlockAll"));
    Wall->RegisterComponent();
}

void Piece(USceneComponent* Root,const FString& Name,FVector At=FVector::ZeroVector)
{
    Voxel::Add(Root,TEXT("Village/")+Name,At);
}

constexpr int OriginalSites[]={Briar::Guild,Briar::West,Briar::Vales,Briar::OldForge,Briar::Seeds,Briar::TownHall};
}

FString ACyradilController::WorkerName(int32 Id) const
{
    const int FamilyId=Id<Briar::Members ? Id/12 : (Id-Briar::Members)/6;
    constexpr const char* Locals[]={"Milo","Lyla","Enid","Otto","Elsie","Ari","Cora","Sven","Clove","Rue","Remy","Robin"};
    const char* First=Id<Briar::Members ? Briar::First[Id%12] : Locals[(Id+FamilyId*3)%12];
    return FString(UTF8_TO_TCHAR(First))+TEXT(" ")+UTF8_TO_TCHAR(Briar::Last[FamilyId]);
}

FString ACyradilController::SiteName(int32 Id) const
{
    const auto& S=Look->Village.State.Site[Id];
    if (Id>=Briar::Parcels && Id<=Briar::West)
        return FString::Printf(TEXT("%s cottage"),UTF8_TO_TCHAR(Briar::Last[Id-Briar::Parcels]));
    if (S.Kind==Briar::House)
        return FString(UTF8_TO_TCHAR(Briar::Styles[S.Style]))+TEXT(" house");
    return UTF8_TO_TCHAR(Briar::Names[S.Kind]);
}

void ACyradilController::UpdateSite(int32 Id)
{
    if (!VillageRoot) return;
    ClearGroup(Facades.FindRef(Id));
    Facades.Remove(Id);
    const auto& S=Look->Village.State.Site[Id];
    if (!S.Kind) return;
    auto* Root=Group(VillageRoot,Front(Id));
    Facades.Add(Id,Root);
    if (S.Work) Piece(Root,TEXT("Scaffold"));
    if (Id==Briar::Guild)
    {
        if (!S.Level) return;
        if (S.Level>=2) Piece(Root,TEXT("HallLanterns"));
        if (S.Level<3)
        {
            Piece(Root,TEXT("GuildRenewed"),-Front(Id));
            return;
        }
        Piece(Root,TEXT("HallEntry"));
        double Eaves=420;
        for (int Floor=0; Floor<S.Level/3; ++Floor)
        {
            Piece(Root,TEXT("HallStorey"),{0,0,Eaves});
            Eaves+=316;
        }
        Piece(Root,TEXT("HallRoof"),{0,0,Eaves});
        if (S.Level>=4) Piece(Root,TEXT("HallBalcony"));
        if (S.Level>=5)
        {
            Piece(Root,TEXT("HallWings"));
            const double Height=S.Level>=7 ? 736 : 420;
            if (S.Level>=7) Piece(Root,TEXT("HallGalleries"),{0,0,420});
            Piece(Root,TEXT("HallWingRoof"),{0,0,Height});
            for (int Side : {-1,1})
            {
                const FVector Center(658,Side*1230.,Height/2), Radius(380,330,Height/2);
                const auto Footprint=FBox::BuildAABB(Center,Radius).ExpandBy(40);
                if (RoomIndex==INDEX_NONE && Hero && Footprint.IsInsideXY(Hero->GetActorLocation()-Square-Front(Id)))
                    Hero->SetActorLocation(Square+Front(Id)+FVector(-165,0,103));
                Solid(Root,Center,Radius);
            }
        }
        if (S.Level>=8) Piece(Root,TEXT("HallBanners"));
        if (S.Level>=10) Piece(Root,TEXT("HallPediment"),{0,0,Eaves});
        return;
    }
    if (Id>Briar::West)
    {
        if (S.Level>=2) Piece(Root,TEXT("Restored"));
        if (S.Level>=3) Piece(Root,TEXT("GuildStandard"),FVector(30,654,150));
        return;
    }
    if (Id==Briar::West && !S.Level) return;
    if (Id<Briar::West) Solid(Root,{330,0,180},{330.,S.Level==3 ? 444. : S.Level==2 ? 410. : 380.,180.});
    const int Style=S.Kind==Briar::House ? S.Style : (S.Kind*3)%8;
    Piece(Root,FString::Printf(TEXT("Gable%d_%d"),Style,S.Level));
    if (S.Kind!=Briar::House && S.Level)
    {
        Piece(Root,FString::Printf(TEXT("Shop%d"),S.Kind));
        Piece(Root,FString::Printf(TEXT("Bench%d"),S.Kind),{-186,-246,0});
    }
}

void ACyradilController::UpdateHall()
{
    ClearGroup(HallDetails);
    HallDetails=Group(Stage,FVector::ZeroVector);
    for (int I=0; I<6; ++I)
    {
        const int Id=OriginalSites[I];
        if (Look->Village.State.Site[Id].Level>(I<2 ? 0 : 1))
            Piece(HallDetails,TEXT("WingDoor"),Inside(I)+FVector(I==0 ? -1430 : -957,0,0));
    }
    for (int I=0; I<Look->Village.State.Rank(); ++I)
    {
        auto* Banner=Voxel::Add(HallDetails,TEXT("Village/Restored"),FVector(660,-890+I*189,196));
        Banner->SetRelativeScale3D(FVector(.46,.22,.46));
    }
}

void ACyradilController::Furnish(int32 Id)
{
    ClearGroup(Suite);
    Suite=Group(Stage,Inside(6));
    SuiteSite=Id;
    const auto& S=Look->Village.State.Site[Id];
    const int L=Id==Briar::Guild ? 1+(S.Level-1)/4 : FMath::Max(S.Level,1);
    const int W=490+105*L, D=670+155*L;
    Piece(Suite,FString::Printf(TEXT("Room%d"),L));
    Solid(Suite,{-D*.5,0,-15},{D*.5,double(W),15});
    for (int Side : {-1,1})
    {
        Solid(Suite,{-D*.5,double(Side*W),120},{D*.5,22,120});
        Solid(Suite,{double(Side>0 ? 0 : -D),0,120},{23,double(W),120});
        if (L>1) Solid(Suite,{-680.,Side*(W-161.),90},{20,161,90});
    }
    const int N=S.Kind==Briar::House ? S.Beds() : Id==Briar::Guild ? FMath::DivideAndRoundUp(S.Level,2) : L;
    for (int I=0; I<N; ++I)
    {
        const double X=I/2==2 ? -853 : -182-292*(I/2);
        const double Y=(W-160.)*(I%2 ? 1 : -1);
        const int Kind=Id==Briar::Guild ? Briar::Library-I :
            Id==Briar::TownHall ? Briar::Market : Id==Briar::OldForge ? Briar::Smithy :
            Id==Briar::Seeds || Id==Briar::Vales ? Briar::Farm : S.Kind;
        Piece(Suite,S.Kind==Briar::House ? FString::Printf(TEXT("Bed%d"),S.Style) :
            FString::Printf(TEXT("Bench%d"),Kind),{X,Y,0});
        Solid(Suite,{X,Y,51},{56,105,51});
    }
    if (!N) Piece(Suite,TEXT("Scaffold"),{-790,0,0});
    if (Id==Briar::Guild)
    {
        for (int I=0; I<S.Level; ++I)
        {
            auto* Standard=Voxel::Add(Suite,TEXT("Village/GuildStandard"),
                FVector(-70,-405+I*90+654*.28,135));
            Standard->SetRelativeScale3D(FVector(.28));
        }
    }
}

bool ACyradilController::AtTable() const
{
    return RoomIndex==0 && FVector::Dist2D(Hero->GetActorLocation(),FVector(316,-732,0))<225;
}

bool ACyradilController::InAnnex() const
{
    return RoomIndex>=6+Briar::West;
}

int32 ACyradilController::AnnexSite() const
{
    if (RoomIndex<0 || RoomIndex>=6) return -1;
    const int Id=OriginalSites[RoomIndex];
    const auto& S=Look->Village.State.Site[Id];
    if (S.Level<=(Id==Briar::Guild || Id==Briar::West ? 0 : 1)) return -1;
    const FVector Offset=Hero->GetActorLocation()-Inside(RoomIndex);
    return Offset.X<(RoomIndex==0 ? -1200 : -740) && FMath::Abs(Offset.Y)<185 ? Id : -1;
}

void ACyradilController::VisitAnnex(int32 Id)
{
    if (Id>=0)
    {
        Travel(6+Id);
        return;
    }
    int Parent=0;
    while (Parent<6 && OriginalSites[Parent]!=SuiteSite) ++Parent;
    check(Parent<6);
    Travel(Parent);
    Hero->SetActorLocation(Inside(Parent)+FVector(Parent==0 ? -1100 : -650,0,103));
}

void ACyradilController::UseService()
{
    auto& G=Look->Village.State;
    const auto& S=G.Site[SuiteSite];
    NoticeTime=3;
    Notice=FString::Printf(TEXT("%s  ·  Level %d"),*SiteName(SuiteSite),S.Level);
    if (!S.Level) Notice=TEXT("Repair this home at the hall planning table");
    else if (S.Kind==Briar::House)
    {
        Health=Look->Effective().MaxHealth();
        Notice=FString::Printf(TEXT("Rested  ·  %d beds  ·  Health restored"),S.Beds());
    }
    else if (S.Kind==Briar::Library) Notice=FString::Printf(TEXT("Adventurers earn %d gold per patrol"),G.Training());
    else if (S.Kind>=Briar::Farm && S.Kind<=Briar::Market)
    {
        const int N=G.Staff(S.Kind);
        if (!N) Notice=TEXT("Assign a worker at the planning table");
        else if (S.Kind==Briar::Apothecary && G.Stock[S.Kind])
        {
            --G.Stock[S.Kind];
            Look->Add(FHeirItem::From(Loot::FItem::Stack(Loot::Potion,S.Level>=3 ? Loot::Greater : Loot::Minor,1)));
            Notice=TEXT("Bottled a healing potion");
            Save();
        }
        else if ((S.Kind==Briar::Tavern || S.Kind==Briar::Bakery) && G.Stock[S.Kind])
        {
            --G.Stock[S.Kind];
            Health=Look->Effective().MaxHealth();
            Notice=TEXT("Shared a meal  ·  Health restored");
            Save();
        }
        else if (S.Kind==Briar::Market) Notice=FString::Printf(TEXT("Selling goods earns %d gold each"),G.Price());
        else if (S.Kind==Briar::Builder) Notice=FString::Printf(TEXT("Construction speed  ×%d"),G.Speed());
        else Notice=FString::Printf(TEXT("%d workers  ·  %s in store  %d"),N,UTF8_TO_TCHAR(Briar::Goods[S.Kind]),G.Stock[S.Kind]);
    }
}

void ACyradilController::TickSettlement(float Delta)
{
    auto& G=Look->Village.State;
    if (!G.Funded) return;
    VillageClock+=Delta;
    while (VillageClock>=1)
    {
        VillageClock-=1;
        const int Rate=G.Speed();
        TArray<int> Done;
        for (int I=0; I<Briar::Sites; ++I)
            if (G.Site[I].Work && G.Site[I].Work<=Rate) Done.Add(I);
        if (G.Tick(Look->Gold))
        {
            for (int Id : Done)
            {
                UpdateSite(Id);
                if (Id>=Briar::West) UpdateHall();
                if (RoomIndex>=6 && SuiteSite==Id)
                {
                    Furnish(Id);
                    Hero->SetActorLocation(Inside(6)+FVector(-275,0,103));
                }
                else if (RoomIndex==INDEX_NONE && Id<Briar::West && CurrentPlot()==Id)
                {
                    const auto Gap=Hero->GetActorLocation()-Square-Front(Id);
                    if (Gap.X>-52 && Gap.X<714 && FMath::Abs(Gap.Y)<500)
                        Hero->SetActorLocation(Square+Front(Id)+FVector(-165,0,103));
                }
                Notice=SiteName(Id)+TEXT(" complete");
                NoticeTime=3;
            }
            Save();
            if (bPlanning) Ledger();
        }
    }
}

void ACyradilController::WalkVillage(float Delta)
{
    const auto& G=Look->Village.State;
    const auto Here=Hero->GetActorLocation()-Square;
    const double Clock=G.Time+VillageClock;
    TArray<int> Present;
    auto Walk=[&](int Id,int Home,int Job)
    {
        const double T=FMath::Fmod(Clock+(Id*17%43)*.94,Briar::Day);
        if (T>108) return;
        int Place=Job ? G.Find(Job) : -1;
        const bool Local=Id>=Briar::Members;
        if (Place<0) Place=Local ? (Home+1)%Briar::West : Id%7;
        auto Lane=[&](int Site) {
            if (Site==Briar::West) return FVector(700,-1840,102);
            return Front(Site)+FVector(-470,0,102);
        };
        auto Road=[](double East) {
            const double X=(East/100+24);
            return 100*FMath::RoundToDouble((2*FMath::Sin(X/11)+FMath::Sin(X/7))*FMath::Clamp((FMath::Abs(East/100-12)-35)/12,0.,1.));
        };
        FVector A=Lane(Home), B=Lane(Place);

        TArray<FVector,TInlineAllocator<40>> Path;
        Path.Add(Front(Home)+FVector(-160,0,102));
        auto Street=[&](FVector Start,FVector End) {
            const int N=FMath::Max(1,FMath::CeilToInt(FMath::Abs(End.Y-Start.Y)/500));
            for (int I=0; I<=N; ++I)
            {
                const double Y=FMath::Lerp(Start.Y,End.Y,double(I)/N);
                Path.Add(FVector(Start.X+Road(Y)-Road(Start.Y),Y,102));
            }
        };
        auto ToBridge=[&](FVector Start)
        {
            const double Spine=Start.Y<3800 ? -9200 : 9200;
            if (FMath::Abs(Start.X-700-Road(Start.Y))>100)
            {
                Street(Start,{0,Spine,0});
                Start={700+Road(Spine),Spine,102};
            }
            Street(Start,{0,3800,0});
        };
        const bool CrossesRiver=(A.Y<3800)!=(B.Y<3800);
        if (!CrossesRiver && FMath::Abs(A.X-B.X)<650) Street(A,B);
        else
        {
            const double Spine=A.Y<3800 ? -9200 : 9200;
            if (CrossesRiver) ToBridge(A);
            else Street(A,{0,Spine,0});
            const int Reverse=Path.Num();
            if (CrossesRiver) ToBridge(B);
            else Street(B,{0,Spine,0});
            for (int I=0; I<(Path.Num()-Reverse)/2; ++I) Path.Swap(Reverse+I,Path.Num()-1-I);
        }
        Path.Add(Front(Place)+FVector(-173.,(Id%3-1)*105.,102));
        double Length=0;
        for (int I=1; I<Path.Num(); ++I) Length+=FVector::Dist2D(Path[I-1],Path[I]);
        const double Speed=FMath::Max(155.,Length/43.);
        double Distance=FMath::Min(T,108-T)*Speed;
        FVector Pos=Path.Last(), Velocity=FVector::ZeroVector;
        for (int I=1; I<Path.Num(); ++I)
        {
            const FVector Segment=Path[I]-Path[I-1];
            if (Distance<Segment.Size())
            {
                Pos=Path[I-1]+Segment.GetSafeNormal()*Distance;
                Velocity=Segment.GetSafeNormal()*(T>54 ? -Speed : Speed);
                break;
            }
            Distance-=Segment.Size();
        }
        if (!Velocity.IsNearlyZero()) Pos+=FVector(-Velocity.Y,Velocity.X,0).GetSafeNormal()*(25+Id%3*17);
        if (FMath::Abs(Pos.Y-3800)<800) Pos.Z+=98*(1-FMath::Square((Pos.Y-3800)/800));
        if (FVector::Dist2D(Here,Pos)>2800) return;
        Present.Add(Id);
        int Index=WalkerIds.Find(Id);
        if (Index<0)
        {
            FActorSpawnParameters Params;
            Params.SpawnCollisionHandlingOverride=ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
            auto* Person=GetWorld()->SpawnActor<AHeir>(Square+Pos,FRotator::ZeroRotator,Params);
            Person->SetActorEnableCollision(false);
            Person->GetCharacterMovement()->DisableMovement();
            Person->bCreating=false;
            Person->Chore=Job==Briar::Smithy ? 2 : Job==Briar::Farm ? 1 : 3;
            auto* Clothes=NewObject<UHeirSave>(Person);
            Clothes->Appearance=3+(Id/2)%2;
            Clothes->Coat=Id%Training::TorsoCount;
            Clothes->Body=Id%2;
            Clothes->Cloak=Training::NoCape;
            Clothes->Hood=Training::NoHead;
            Person->Dress(*Clothes);
            Index=Walkers.Add(Person);
            WalkerIds.Add(Id);
        }
        auto* Person=Walkers[Index].Get();
        Person->SetActorLocationAndRotation(Square+Pos,Velocity.Rotation());
        Person->GetCharacterMovement()->Velocity=Velocity;
        Person->Work=Velocity.IsNearlyZero() ? FName(Job==Briar::Farm ? TEXT("Harvest") : Job==Briar::Smithy ? TEXT("Hammer") : TEXT("Kneel")) : NAME_None;
        Person->Animate(Delta,2);
    };
    for (int I=0; I<G.Size; ++I) Walk(I,G.People[I].Home,G.People[I].Job);
    for (int H=Briar::Parcels; H<=Briar::West; ++H)
        for (int J=0; J<G.Site[H].Beds(); ++J) Walk(Briar::Members+(H-Briar::Parcels)*6+J,H,0);
    for (int I=Walkers.Num()-1; I>=0; --I)
        if (!Present.Contains(WalkerIds[I]))
        {
            Walkers[I]->Destroy();
            Walkers.RemoveAtSwap(I);
            WalkerIds.RemoveAtSwap(I);
        }
}
