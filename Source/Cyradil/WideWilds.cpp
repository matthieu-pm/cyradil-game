#include "WideWorld.h"
#include "Cyradil.h"
#include "DungeonDress.h"
#include "Habitats.h"
#include "MineDress.h"
#include "Monster.h"
#include "Voxel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
const FVector Depths(60000,60000,0);
constexpr double Regrow = Contract::FState::DayLength*.8, Vein = Contract::FState::DayLength*2;
/** Rooms a dungeon can have, and the marks a place may use up before its delve's chests start. */
constexpr int32 DelveKeys = 512;
constexpr int32 Wanderers = 3, Span = Terra::Tile;

/** The look of the vaults each realm digs. */
Dungeon::ETheme ThemeOf(int32 Realm, std::uint32_t Roll)
{
    using enum Dungeon::ETheme;
    static constexpr Dungeon::ETheme Themes[Burg::RealmCount][2] = {
        {Forest,Tomb},{Mountain,Tomb},{Tomb,Mountain},{Mine,Tomb},{Forest,Mountain},{Desert,Tomb},{Forest,Tomb},{Desert,Forest},{Forest,Tomb},{Desert,Tomb},{Mountain,Mine}};
    return Themes[Realm][Roll&1];
}
}

/** Contracts keep count of what falls. */
void FWideWorld::Slain(int32 Place, bool Leader)
{
    if (Look().Slay(Place,Leader)) Say(FString(TEXT("Contract    ·    "))+Tally(Place),3);
    if (Leader && Owner.RoomIndex==ACyradilController::DelveRoom && Look().Reach(Place,Contract::Delve))
        Say(TEXT("The master of the depths is dead    ·    Claim at the board"),5);
}

FString FWideWorld::Tally(int32 Place) const
{
    for (const auto& J : Look().Held)
        if (J.To==Place && (J.Kind==Contract::Cull || J.Kind==Contract::Bounty))
            return J.Done() ? JobTitle(J)+TEXT("    ·    Claim at the board") : FString::Printf(TEXT("%s    ·    %d of %d"),*JobTitle(J),J.Have,J.Need);
    return Title(Place);
}

/** How strong whatever lives around a spot is. */
int32 FWideWorld::Danger(double E, double N, std::uint32_t Roll) const
{
    double Best = 1e9;
    const Terra::FPlace* Near = nullptr;
    for (const auto& P : Land.Places)
        if (const double Gap = std::hypot(P.X-E,P.Y-N)/(Terra::Settled(P.Kind) ? 1 : 1.3); Gap<Best) Best = Gap, Near = &P;
    if (!Near) return 1;
    // The country round a town is kinder than the town's own hard jobs.
    const int32 Top = Terra::Settled(Near->Kind) ? (Near->Low+Near->High)/2 : Near->High;
    return FMath::Max(1,Near->Low+int32(Roll%(FMath::Max(Top-Near->Low,0)+1)));
}

/** The nearest clear floor to a spot underground, for a body of this girth. */
FVector FWideWorld::Open(FVector Want, float Girth) const
{
    FCollisionQueryParams Query(NAME_None,true,Owner.Hero);
    for (float Body : {Girth,36.f})
        for (int32 I=0; I<49; ++I)
        {
            const float Turn = I*PI/4+(I/8)*.4f, Out = I ? 45*((I-1)/8+1) : 0;
            const FVector At = Want+FVector(FMath::Cos(Turn),FMath::Sin(Turn),0)*Out;
            FHitResult Hit;
            if (!Owner.GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(0,0,60),At-FVector(0,0,60),ECC_Pawn,Query) || Hit.bStartPenetrating) continue;
            if (Owner.GetWorld()->OverlapBlockingTestByChannel(Hit.ImpactPoint+FVector(0,0,Body+100),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(Body,Body+90),Query)) continue;
            return FVector(At.X,At.Y,Want.Z);
        }
    return Want;
}

FVector FWideWorld::Aside(FVector Want) const
{
    const auto Clears=[&](const FVector& At) { return FMath::PointDistToSegment(At,Door,Door+FVector(90,0,0))>=115; };
    if (Clears(Want)) return Want;
    FCollisionQueryParams Query(NAME_None,true,Owner.Hero);
    const FVector Chest(0,0,130);
    for (int32 I=0; I<160; ++I)
    {
        const FVector At = Want+FRotator(0,I%16*22.5f,0).Vector()*(20*(I/16+1));
        if (!Clears(At) || Owner.GetWorld()->LineTraceTestByChannel(Want+Chest,At+Chest,ECC_Pawn,Query)) continue;
        if (!Owner.GetWorld()->OverlapBlockingTestByChannel(At+FVector(0,0,105),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(50,95),Query)) return At;
    }
    return Want;
}

void FWideWorld::Lair(int32 Species, int32 Level, FVector At, int32 Place, bool Leader, bool Below)
{
    if (Species<0) return;
    auto& Den = Owner.Dens.AddDefaulted_GetRef();
    Den.Species = Species;
    Den.Level = FMath::Clamp(Level,1,100);
    Den.At = At;
    Den.Place = Place;
    Den.bLeader = Leader;
    Den.bDelve = Below;
}

/** Puts a place's beasts and things to gather where its plan asks for them. */
void FWideWorld::Stock(int32 Id)
{
    const auto& P = Land.Places[Id];
    const auto& Marks = Plans[Id].Marks;
    const auto* Home = Beast::HomeOf(Id);
    int32 Dens = 0;
    for (int32 M=0; M<int32(Marks.size()); ++M)
    {
        const auto& Mark = Marks[M];
        const std::uint32_t Roll = Terra::Hash(Id,M,71);
        const int32 Level = P.Low+int32(Roll%unsigned(FMath::Max(1,(P.High-P.Low)*2/3+1)));
        auto At=[&] { return Spot(Mark.X,Mark.Y,Land.At(Mark.X,Mark.Y,false).Height); };
        if (Mark.Kind=="node" || Mark.Kind=="ore")
            Grow(ChestKey(Id,M),Contract::Growth(P.Biome,Level,Roll>>5,Mark.Kind=="ore"),Mark.X,Mark.Y,Level,Id);
        else if (!Home) continue;
        else if (Mark.Kind=="den") Lair(Beast::Dweller(*Home,Dens++),Level,At(),Id,false,false);
        else if (Mark.Kind=="elite" || Mark.Kind=="boss") Lair(Home->Elite,P.High,At(),Id,true,false);
    }
}

/** Forgets everything a place put into the world. */
void FWideWorld::Empty(int32 Place, bool Below)
{
    for (int32 I=Owner.Dens.Num()-1; I>=0; --I)
    {
        auto& Den = Owner.Dens[I];
        if (Den.Place!=Place || Den.bDelve!=Below) continue;
        if (auto* Beast = Den.Beast.Get())
        {
            if (Owner.Foe==Beast) Owner.Foe = nullptr;
            Owner.Pack.Remove(Beast);
            Beast->Destroy();
        }
        Owner.Dens.RemoveAt(I);
    }
    for (int32 I=Growing.Num()-1; I>=0; --I)
        if (Growing[I].Place==Place && Growing[I].bBelow==Below) Pluck(I);
}

void FWideWorld::Pluck(int32 Id)
{
    for (auto* Part : {Growing[Id].Body,Growing[Id].Shine})
        if (Part) Part->DestroyComponent();
    Sparkle(Growing[Id],false);
    Growing.RemoveAt(Id);
}

/** Sets out something to gather. Place is INDEX_NONE for what grows in open country. */
void FWideWorld::Grow(int32 Key, int32 Kind, double E, double N, int32 Level, int32 Place, FIntPoint Tile)
{
    const FString Name = TEXT("World/Nature/")+Resource(Kind);
    auto* Form = Mesh(Name,TEXT("M_Voxel"));
    const double H = Kind==Fish ? Terra::Water-.12 : Land.At(E,N,false).Height;
    if (!Form || (Kind!=Fish && H<Terra::Water+.1)) return;
    FGrowing Node{Key,Kind,Level,Place,Tile,Spot(E,N,H)};
    const FTransform Pose(FRotator(0,(Key*47)%360,0),FVector::ZeroVector);
    Node.Body = Batch(Form,{Pose},Node.At-ACyradilController::Square,false,0);
    if (auto* Shine = Mesh(Name+TEXT("Glow"),TEXT("M_VoxelGlow"))) Node.Shine = Batch(Shine,{Pose},Node.At-ACyradilController::Square,false,0);
    Sparkle(Node,ACyradilController::RollGlint());
    Growing.Add(Node);
}

/** A few things worth stopping for in every stretch of open country. */
void FWideWorld::Scatter(FIntPoint Tile, bool Wet)
{
    // Fish gather where somebody on the bank can reach them.
    if (Wet && Terra::Hash(Tile.X,Tile.Y,231)%100<46)
        for (int32 Try=0; Try<30; ++Try)
        {
            const std::uint32_t Roll = Terra::Hash(Tile.X*31+Try,Tile.Y,233);
            const double E = (Tile.X+(Roll%512)/512.)*Span, N = (Tile.Y+((Roll>>9)%512)/512.)*Span;
            if (Terra::InVale(E,N)) continue;
            const double Deep = Terra::Water-Land.At(E,N,false).Height;
            if (Deep<.25 || Deep>2.4) continue;
            bool Bank = false;
            for (int32 Side=0; Side<8 && !Bank; ++Side)
                Bank = Land.At(E+1.7*FMath::Cos(Side*PI/4),N+1.7*FMath::Sin(Side*PI/4),false).Height>Terra::Water+.12;
            if (!Bank) continue;
            Grow(-1-int32(Terra::Hash(Tile.X,Tile.Y,235)&0x3fffffff),Fish,E,N,Danger(E,N,Roll>>20),INDEX_NONE,Tile);
            break;
        }
    for (int32 I=0; I<2; ++I)
    {
        const std::uint32_t Roll = Terra::Hash(Tile.X,Tile.Y,201+I);
        if (Roll%100>=(I ? 16 : 42)) continue;
        const double E = (Tile.X+.1+.8*((Roll>>8)%256)/256)*Span, N = (Tile.Y+.1+.8*((Roll>>16)%256)/256)*Span;
        if (Terra::InVale(E,N)) continue;
        const auto S = Land.At(E,N);
        if (S.Gap<2.5 || S.Height<Terra::Water+.5 || (S.Place>=0 && S.Rim<1)) continue;
        const int32 Level = Danger(E,N,Roll>>24);
        Grow(-1-int32(Terra::Hash(Tile.X,Tile.Y,211+I)&0x3fffffff),Contract::Growth(Land.BiomeAt(E,N),Level,Roll>>4),E,N,Level,INDEX_NONE,Tile);
    }
}

void FWideWorld::TickWilds(float Delta)
{
    if ((WildClock-=Delta)>0) return;
    WildClock = .5f;
    for (auto& Node : Growing)
    {
        const bool Gone = Look().Empty(Node.Key,Node.bBelow ? Vein : Regrow);
        if (Node.Body && Node.Body->IsVisible()!=Gone) continue;
        for (auto* Part : {Node.Body,Node.Shine})
            if (Part) Part->SetVisibility(!Gone);
        Sparkle(Node,!Gone && ACyradilController::RollGlint());
    }
    if (Owner.RoomIndex!=INDEX_NONE || Owner.Dying>0) return;
    TickTroops();
    const FVector Here = Owner.Hero->GetActorLocation();
    int32 Roaming = 0;
    for (int32 I=Owner.Dens.Num()-1; I>=0; --I)
    {
        const auto& Den = Owner.Dens[I];
        if (Den.Place!=Roamer || Den.bDelve) continue;
        const bool Spent = !Den.Beast.IsValid() && (Den.Empty>0 || FVector::Dist2D(Here,Den.At)>9500);
        if (Spent) Owner.Dens.RemoveAt(I);
        else ++Roaming;
    }
    if (Roaming>=Wanderers || InVale(Here) || FMath::FRand()>.12f) return;
    const double Turn = FMath::FRandRange(0.f,2*PI);
    const FVector At = Here+FVector(FMath::Cos(Turn),FMath::Sin(Turn),0)*FMath::FRandRange(4200.f,6500.f);
    const auto M = Meters(At);
    if (Terra::InVale(M.X,M.Y)) return;
    const auto S = Land.At(M.X,M.Y);
    // Roads and the edges of places are left in peace.
    if (S.Gap<11 || S.Height<Terra::Water+.3 || (S.Place>=0 && S.Rim<1.25)) return;
    const std::uint32_t Roll = FMath::Rand32();
    const int32 Kind = Beast::Roamers[Land.BiomeAt(M.X,M.Y)][Roll%3], Level = Danger(M.X,M.Y,Roll>>8);
    for (int32 I=0; I<1+int32((Roll>>4)%3); ++I) Lair(Kind,Level,Spot(M.X+2.4*I,M.Y+1.7*(I%2),S.Height),Roamer,false,false);
}

// Mines, dungeons and vaults: built far from everything when the heir goes down, and taken away again after.

void FWideWorld::Descend(int32 Place, int32 Tag)
{
    const auto& P = Land.Places[Place];
    Surface();
    Down.Place = Place;
    Down.Outside = Owner.Hero->GetActorLocation();
    const FVector Base = Depths-ACyradilController::Square;
    const std::uint32_t Seed = Terra::Hash(Place,5,401);
    TMap<FString,TArray<FTransform>> Many;
    TArray<FTransform> Solids;
    auto Lamp=[&](FVector At, FColor Color) { Down.Lights.Emplace(Depths+At,Color); };
    auto Piece=[&](const FString& Name, FVector At, float Yaw, float Scale, bool Glow) {
        Many.FindOrAdd((Glow ? TEXT("*") : TEXT(""))+Name).Emplace(FRotator(0,Yaw,0),At,FVector(Scale));
    };
    auto Wall=[&](FVector Bottom, double Deep, double Wide, double High, int Quarter = 0) {
        Solids.Emplace(FQuat::Identity,Bottom+FVector(0,0,High/2),(Quarter%2 ? FVector(Wide,Deep,High) : FVector(Deep,Wide,High))*.01);
    };
    struct FHole { FVector At; int32 Steps; bool bLeaf, bChest; };
    TArray<FHole> Holes;
    /** Steps from the way in, by breadth. */
    auto Measure=[](int32 Count, int32 Start, auto&& Open, auto&& Beside) {
        TArray<int32> Steps;
        Steps.Init(-1,Count);
        TArray<int32> Queue{Start};
        Steps[Start] = 0;
        for (int32 I=0; I<Queue.Num(); ++I)
            for (int32 D=0; D<4; ++D)
                if (Open(Queue[I],D))
                    if (const int32 Next = Beside(Queue[I],D); Next>=0 && Steps[Next]<0)
                    {
                        Steps[Next] = Steps[Queue[I]]+1;
                        Queue.Add(Next);
                    }
        return Steps;
    };
    if (Tag==1)
    {
        const auto Plan = Mine::Generate(Seed);
        int32 Count = 0;
        Mine::Dress(Plan,
            [&](const FString& Name, FVector At, int Quarter = 0) { Piece(TEXT("Mines/")+Name,At,90*Quarter,1,false); return 0; },
            Wall,[&](FVector At, FColor Color, float) { Lamp(At,Color); },
            [&](FVector At, int = 0) {
                Piece(TEXT("Mines/Lantern"),At,0,1,false);
                Piece(TEXT("Mines/Flame"),At,0,1,true);
                Lamp(At+FVector(0,0,26),FColor(255,152,64));
            },
            [&](int, FVector Spot, FVector Facing, int Quarter) {
                const std::uint32_t Roll = Terra::Hash(Place,Count,409);
                const int32 Level = P.Low+int32(Roll%unsigned(P.High-P.Low+1)), Kind = Contract::Growth(P.Biome,Level,Roll>>8,true);
                Wall(Spot+Facing*205,172,60,150,Quarter);
                FGrowing Node{ChestKey(Place,DelveKeys+64+Count++),Kind,Level,Place,FIntPoint::ZeroValue,Depths+Spot+Facing*120};
                Node.bBelow = true;
                const FString Name = TEXT("World/Nature/")+Resource(Kind);
                const TArray<FTransform> Pose{FTransform(FRotator(0,90*Quarter,0),FVector::ZeroVector,FVector(1.15))};
                if (auto* Form = Mesh(Name,TEXT("M_Voxel"))) Node.Body = Batch(Form,Pose,Base+Spot+Facing*185,false,0);
                if (auto* Form = Mesh(Name+TEXT("Glow"),TEXT("M_VoxelGlow"))) Node.Shine = Batch(Form,Pose,Base+Spot+Facing*185,false,0);
                Sparkle(Node,ACyradilController::RollGlint());
                Growing.Add(Node);
            });
        const auto Steps = Measure(Mine::Count,Mine::Start,[&](int32 C, int32 D) { return Plan[C].Open(D); },[](int32 C, int32 D) { return Mine::Neighbor(C,D); });
        for (int32 C=0; C<Mine::Count; ++C)
            if (Plan[C].Mask && Steps[C]>0) Holes.Add({Mine::Middle(C),Steps[C],!(Plan[C].Mask&(Plan[C].Mask-1)),false});
        Down.Entry = Depths+Mine::Middle(Mine::Start);
    }
    else
    {
        const auto Theme = ThemeOf(P.Realm,Seed>>3);
        const auto Plan = Dungeon::Generate(Theme,Seed);
        const auto& Style = Dungeon::Styles[int32(Theme)];
        Dungeon::Dress(Plan,Theme,FString(TEXT("Themes/"))+Style.Name,Style.Lamp,Style.Fill,
            [&](const FString& Name, FVector At, float Yaw = 0, float Scale = 1, FName Action = NAME_None) {
                if (Action==TEXT("Lever") || Action==TEXT("Lid")) return;
                if (Action==TEXT("Trap"))
                {
                    if (auto* Form = Mesh(TEXT("Dungeon/")+Name,TEXT("M_Voxel"))) Down.Spikes.Add(Batch(Form,{FTransform::Identity},Base+At,false,0));
                    return;
                }
                if (Name==TEXT("Chest90")) return;
                Piece(TEXT("Dungeon/")+Name,At,Yaw,Scale,Action==TEXT("Glow"));
            },
            Wall,[&](FVector At, float, float, const TCHAR* Hex) { Lamp(At,FColor::FromHex(Hex)); });
        const auto Steps = Measure(Dungeon::Count,Dungeon::Start,[&](int32 C, int32 D) { return Plan[C].Open(D); },[](int32 C, int32 D) { return Dungeon::Neighbor(C,D); });
        for (int32 C=0; C<Dungeon::Count; ++C)
            if (Plan[C].Mask && Steps[C]>0) Holes.Add({Dungeon::RoomCenter(C,Plan[C].Height)+(Plan[C].Pit ? FVector(-300,0,0) : FVector::ZeroVector),Steps[C],!(Plan[C].Mask&(Plan[C].Mask-1)),Plan[C].Treasure});
        Down.Entry = Depths+Dungeon::RoomCenter(Dungeon::Start,Plan[Dungeon::Start].Height);
    }
    // The master waits in the deepest dead end.
    int32 Deepest = 0;
    for (int32 I=1; I<Holes.Num(); ++I)
        if (Holes[I].Steps*2+Holes[I].bLeaf>Holes[Deepest].Steps*2+Holes[Deepest].bLeaf) Deepest = I;
    const int32 Far = FMath::Max(1,Holes[Deepest].Steps);
    const auto* Home = Beast::HomeOf(Place);
    int32 Dens = 0, Caskets = 0;
    for (int32 I=0; I<Holes.Num(); ++I)
    {
        const auto& Hole = Holes[I];
        const FVector At = Depths+Hole.At;
        Down.Rooms.Add(At);
        const std::uint32_t Roll = Terra::Hash(Place,I,419);
        const int32 Level = P.Low+(P.High-P.Low)*Hole.Steps/Far;
        const bool Last = I==Deepest;
        if (Last || Hole.bChest || (Tag==1 && Hole.bLeaf && Roll%3==0))
        {
            FCasket Box{ChestKey(Place,DelveKeys+Caskets++),Last ? 2 : 1,At+(Tag==1 ? FVector(0,0,0) : FVector(0,220,0))};
            const FVector Local = Box.At-Depths;
            Solids.Emplace(FQuat::Identity,Local+FVector(0,0,36),FVector(.72,.9,.72));
            if (auto* Form = Mesh(TEXT("Dungeon/Chest90"),TEXT("M_Voxel"))) Down.Parts.Add(Batch(Form,{FTransform(Local)},Base,false,0));
            if (auto* Form = Mesh(TEXT("Dungeon/Lid90"),TEXT("M_Voxel"))) Box.Lid = Batch(Form,{FTransform::Identity},Base+Local+FVector(36,0,72*.59),false,0);
            if (Look().Empty(Box.Key,ChestRegrow) && Box.Lid) Box.Lid->SetRelativeRotation(FRotator(-103,0,0));
            Down.Chests.Add(Box);
        }
        if (!Home) continue;
        const FVector Floor = At+FVector(0,0,8);
        if (Last) Lair(Home->Elite,P.High,Floor+FVector(-90,-60,0),Place,true,true);
        const int32 Kin = Tag==1 ? (Roll>>6)%5<3 : 1+(Roll>>6)%3;
        for (int32 K=0; K<Kin; ++K)
            Lair(Beast::Dweller(*Home,Dens++),Level,Floor+(Tag==1 ? FVector(60,-90+180*K,0) : FVector(170-130*K,K%2 ? 190 : -190,0)),Place,false,true);
    }
    for (auto& Entry : Many)
    {
        const bool Glow = Entry.Key.StartsWith(TEXT("*"));
        auto* Form = Mesh(Glow ? Entry.Key.Mid(1) : Entry.Key,Glow ? TEXT("M_VoxelGlow") : TEXT("M_Voxel"));
        if (!Form)
        {
            UE_LOG(LogTemp,Error,TEXT("No piece %s for the depths"),*Entry.Key);
            continue;
        }
        // Walls that can hide the heir stand alone, so each can step out of the way.
        if (!Glow && Form->GetBounds().BoxExtent.Z>80)
            for (const auto& Pose : Entry.Value) Down.Tall.Add(Batch(Form,{Pose},Base,false,0));
        else Down.Parts.Add(Batch(Form,Entry.Value,Base,false,0));
    }
    Down.Parts.Add(Batch(Block,Solids,Base,true,0));
    for (auto& Den : Owner.Dens) if (Den.bDelve) Den.At = Open(Den.At,Den.bLeader ? 70 : 48);
    // A lid of rock keeps the daylight out without ever being seen.
    auto* Rock = Batch(Block,{FTransform(FQuat::Identity,FVector(3000,0,2600),FVector(160,160,1))},Base,false,0);
    Rock->SetVisibility(false);
    Rock->SetCastShadow(true);
    Rock->bCastHiddenShadow = true;
    Rock->MarkRenderStateDirty();
    Down.Parts.Add(Rock);
    if (auto* Form = Mesh(TEXT("Dungeon/Portal"),TEXT("M_Voxel"))) Down.Parts.Add(Batch(Form,{FTransform(FRotator(0,180,0),Down.Entry-Depths+FVector(Tag==1 ? -205 : -360,0,0))},Base,false,0));
    Down.Safe = Down.Entry;
    Owner.ClearCombat();
    Owner.RoomIndex = ACyradilController::DelveRoom;
    Owner.Hero->bOutside = false;
    LampClock = 0;
    Arrive(Open(Down.Entry+FVector(-60,0,0),40)+FVector(0,0,103),0);
    Say(FString::Printf(TEXT("%s    ·    Level %d-%d"),*Title(Place),P.Low,P.High));
}

void FWideWorld::Surface()
{
    if (Down.Place==INDEX_NONE) return;
    Empty(Down.Place,true);
    for (auto* List : {&Down.Parts,&Down.Tall,&Down.Spikes})
        for (auto* Part : *List) Part->DestroyComponent();
    for (const auto& Box : Down.Chests)
        if (Box.Lid) Box.Lid->DestroyComponent();
    Down = {};
}

void FWideWorld::ClimbOut()
{
    const FVector Back = Down.Outside;
    Surface();
    Owner.ClearCombat();
    Owner.RoomIndex = INDEX_NONE;
    Owner.Hero->bOutside = true;
    Arrive(Back,180);
}

void FWideWorld::TickDelve(float Delta)
{
    if (Owner.RoomIndex!=ACyradilController::DelveRoom || Down.Place==INDEX_NONE) return;
    auto* Hero = Owner.Hero.Get();
    const FVector Here = Hero->GetActorLocation(), Eye = Here+FVector(-1100,0,1265);
    for (auto* Part : Down.Tall)
        Part->SetVisibility(!FMath::LineBoxIntersection(Part->Bounds.GetBox().ExpandBy(27),Here,Eye,Eye-Here));
    Down.Clock += Delta;
    Down.Hurt = FMath::Max(0.f,Down.Hurt-Delta);
    if (Owner.Dying>0) return;
    const int32 Whole = Owner.Look->Effective().MaxHealth();
    auto Wound=[&](int32 Share) {
        Owner.Health = FMath::Max(0,Owner.Health-FMath::Max(1,Whole*Share/100));
        if (Owner.Health) Hero->Flinch();
        else Owner.Collapse();
    };
    for (int32 I=0; I<Down.Spikes.Num(); ++I)
    {
        auto* Part = Down.Spikes[I];
        const bool Up = FMath::Sin(Down.Clock*1.9f+I*1.3f)>.25f;
        const float High = FMath::FInterpConstantTo(Part->GetRelativeScale3D().Z,Up ? 1.f : .01f,Delta,7);
        Part->SetRelativeScale3D(FVector(1,1,High));
        if (High>.6f && Down.Hurt<=0 && FVector::Dist2D(Here,Part->GetComponentLocation())<72 && Here.Z-Part->GetComponentLocation().Z<160)
        {
            Down.Hurt = 1.2f;
            Hero->LaunchCharacter((Here-Part->GetComponentLocation()).GetSafeNormal2D()*345,true,false);
            Wound(9);
        }
    }
    if (Hero->GetCharacterMovement()->IsMovingOnGround())
        for (const auto& Room : Down.Rooms)
            if (FVector::Dist2D(Room,Here)<300) Down.Safe = Room;
    if (Here.Z<Depths.Z-900)
    {
        Arrive(Down.Safe+FVector(-150,-150,110),0);
        Say(TEXT("You claw your way back up"));
        Wound(18);
    }
}

/** Carries a beaten heir to the nearest town they know. */
bool FWideWorld::Rescue()
{
    const bool Below = Owner.RoomIndex==ACyradilController::DelveRoom;
    const auto M = Meters(Below ? Down.Outside : Owner.RoomIndex==ACyradilController::WideRoom ? Visit.Outside : Owner.Hero->GetActorLocation());
    int32 Best = INDEX_NONE;
    double Closest = 1e9;
    for (int32 I=0; I<int32(Land.Places.size()); ++I)
    {
        const auto& P = Land.Places[I];
        if (!Terra::Settled(P.Kind) || P.Kind==Terra::Home || !Look().Knows(I)) continue;
        if (const double Gap = std::hypot(P.X-M.X,P.Y-M.Y); Gap<Closest) Closest = Gap, Best = I;
    }
    // Briarwell takes in anyone who falls nearer to it.
    StepOutside(false);
    Surface();
    Owner.RoomIndex = INDEX_NONE;
    if (Best==INDEX_NONE || std::hypot(M.X,M.Y)<Closest)
    {
        Owner.RoomIndex = 0;
        Owner.Hero->bOutside = false;
        PassTime(Contract::FState::DayLength/4);
        return false;
    }
    PassTime(Contract::FState::DayLength/4);
    Owner.Hero->bOutside = true;
    Visiting(Best);
    Say(TEXT("Travellers carried you to ")+Title(Best)+TEXT("    ·    XP kept"),5);
    return true;
}

/** Stands the heir in the middle of a place, with everything around it ready. */
void FWideWorld::Visiting(int32 Place)
{
    const auto& P = Land.Places[Place];
    const double E = P.X, N = P.Y-FMath::Max(4.,Plans[Place].Plaza*.5);
    const FVector At = Spot(E,N,Land.At(E,N).Height);
    Settle(At);
    Arrive(At+FVector(0,0,103),0);
}

Contract::FState& FWideWorld::Look() const { return Owner.Look->Wide.State; }

/** Fills a bag with what a chest of this grade holds. */
void FWideWorld::Spill(FVector At, int32 Level, int32 Grade)
{
    Loot::FRandom Random(FMath::Rand32());
    const int32 Luck = Owner.Look->Effective().Value[Training::Luck];
    auto& Bag = Owner.Bags[Owner.PlaceBag(At+(Owner.Hero->GetActorLocation()-At).GetSafeNormal2D()*95)];
    Bag.Gold = 15+Level*(5+5*Grade);
    for (int32 I=0; I<=Grade; ++I)
        Bag.Items.Add(FHeirItem::From(Loot::RollGear(Random,FMath::Max<int32>(Grade ? Loot::Rare : Loot::Uncommon,Loot::RollRarity(Random,true,Luck,Level)),Level)));
    Bag.Items.Add(FHeirItem::From(Loot::FItem::Stack(Loot::Potion,Level>45 ? Loot::Superior : Level>15 ? Loot::Greater : Loot::Minor,2+Grade)));
    Owner.LightBag(Bag);
    Say(TEXT("The lid gives way"));
    Owner.Save();
}

void FWideWorld::OpenCasket(int32 Id)
{
    auto& Box = Down.Chests[Id];
    const auto& P = Land.Places[Down.Place];
    Look().Drain(Box.Key);
    if (Box.Lid) Box.Lid->SetRelativeRotation(FRotator(-103,0,0));
    Spill(Box.At,Box.Grade==2 ? P.High : (P.Low+P.High)/2,Box.Grade);
}

