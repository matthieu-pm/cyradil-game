#include "WideWorld.h"
#include "Cyradil.h"
#include "GuildLayout.h"
#include "Monster.h"
#include "Stores.h"
#include "Voxel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "ProceduralMeshComponent.h"

namespace
{
/** Where rooms of the wide world are put up while someone is in them. */
const FVector Parlour(60000,-60000,0);
constexpr double Meet = 4300, Part = 5600, Reach = 215;
constexpr int32 Crowd = 22;

const TCHAR* const Names[Burg::RealmCount][12] = {
    {TEXT("Aldith"),TEXT("Bram"),TEXT("Cecily"),TEXT("Dunstan"),TEXT("Edda"),TEXT("Godwin"),TEXT("Hob"),TEXT("Isolde"),TEXT("Merrick"),TEXT("Nell"),TEXT("Osbert"),TEXT("Wilmot")},
    {TEXT("Asa"),TEXT("Brynja"),TEXT("Dagny"),TEXT("Einar"),TEXT("Frosti"),TEXT("Gudrun"),TEXT("Halla"),TEXT("Ivar"),TEXT("Ketil"),TEXT("Runa"),TEXT("Skadi"),TEXT("Yrsa")},
    {TEXT("Anahit"),TEXT("Behruz"),TEXT("Dilara"),TEXT("Farid"),TEXT("Gulnar"),TEXT("Iskan"),TEXT("Jamila"),TEXT("Kamran"),TEXT("Nadir"),TEXT("Rustam"),TEXT("Shirin"),TEXT("Zarina")},
    {TEXT("Andro"),TEXT("Bianka"),TEXT("Dragan"),TEXT("Frane"),TEXT("Jela"),TEXT("Luka"),TEXT("Marin"),TEXT("Nika"),TEXT("Pero"),TEXT("Stana"),TEXT("Tonka"),TEXT("Vlaho")},
    {TEXT("Aoi"),TEXT("Benkei"),TEXT("Chiyo"),TEXT("Fumiko"),TEXT("Genji"),TEXT("Hisao"),TEXT("Kaoru"),TEXT("Masako"),TEXT("Naoki"),TEXT("Shizue"),TEXT("Tadao"),TEXT("Yuki")},
    {TEXT("Ardashir"),TEXT("Bahar"),TEXT("Cyra"),TEXT("Darya"),TEXT("Firuz"),TEXT("Golnaz"),TEXT("Hormoz"),TEXT("Laleh"),TEXT("Mehr"),TEXT("Pari"),TEXT("Shahin"),TEXT("Yasmin")},
    {TEXT("Akemi"),TEXT("Daichi"),TEXT("Emi"),TEXT("Goro"),TEXT("Hana"),TEXT("Isamu"),TEXT("Kiku"),TEXT("Mitsu"),TEXT("Ren"),TEXT("Saburo"),TEXT("Tomoe"),TEXT("Umeko")},
    {TEXT("Abena"),TEXT("Bakary"),TEXT("Djeneba"),TEXT("Fanta"),TEXT("Issa"),TEXT("Kofi"),TEXT("Mariam"),TEXT("Oumar"),TEXT("Rokia"),TEXT("Sekou"),TEXT("Tene"),TEXT("Yaya")},
    {TEXT("Andi"),TEXT("Bulan"),TEXT("Dewi"),TEXT("Guntur"),TEXT("Intan"),TEXT("Kirana"),TEXT("Lasse"),TEXT("Mahesa"),TEXT("Puti"),TEXT("Rante"),TEXT("Sari"),TEXT("Wira")},
    {TEXT("Alkis"),TEXT("Danae"),TEXT("Elpida"),TEXT("Fotis"),TEXT("Ianthe"),TEXT("Kosmas"),TEXT("Lena"),TEXT("Myrto"),TEXT("Nikos"),TEXT("Petra"),TEXT("Stavros"),TEXT("Zoe")},
    {TEXT("Arni"),TEXT("Barbara"),TEXT("Dogg"),TEXT("Eydun"),TEXT("Hanna"),TEXT("Jogvan"),TEXT("Katrin"),TEXT("Magni"),TEXT("Oluva"),TEXT("Rasmus"),TEXT("Sunniva"),TEXT("Torm")}
};
/** What people of a realm grumble and boast about. */
const TCHAR* const Talk[Burg::RealmCount][5] = {
    {TEXT("Bread's a penny dearer than last week, and thinner."),TEXT("The Hearth Wardens still toast your grandfather at midwinter."),TEXT("Never trust a grain scale you can't see the back of."),
        TEXT("Rain by supper. My knee's never wrong."),TEXT("If the river's quiet, somebody upstream is up to something.")},
    {TEXT("Shut the door. We heat this place with our own breath."),TEXT("The White Survey measures the snow. The snow measures them back."),TEXT("A debt written on ice comes due in spring."),
        TEXT("Never whistle at the lights. They answer."),TEXT("Good boots first, good friends second.")},
    {TEXT("The Copper Riders pay well for horses and badly for hay."),TEXT("Wind from the east again. The kites will be hungry."),TEXT("Drink your tea before you talk price."),
        TEXT("A March gate is never locked. It's watched."),TEXT("My uncle lost a camel in this very square. In a dice game.")},
    {TEXT("Toll's only fair when somebody else pays it."),TEXT("The Sound Pilots can smell a sandbar in the dark."),TEXT("Every ship that sinks here had a captain who knew better."),
        TEXT("Olives this year like you wouldn't believe."),TEXT("We're free holders. That means we argue for a living.")},
    {TEXT("Speak softly near the presses. The ink listens."),TEXT("The Ink Divers bring up letters nobody has sent yet."),TEXT("Snow before the festival is good luck. Mostly."),
        TEXT("A poem is worth a bowl of rice here. A bad one, half."),TEXT("The bells ring by themselves. We've stopped asking.")},
    {TEXT("Shade is free. Water isn't."),TEXT("The Well Lancers guard three hundred wells and trust two."),TEXT("My house is older than your kingdom, friend."),
        TEXT("Walk the brick streets at noon and you'll cook like bread."),TEXT("When the wind towers sing, sleep on the roof.")},
    {TEXT("Mind the canal. The carp bite."),TEXT("The Reed Fleet has a boat for every bridge and a bridge for every boat."),TEXT("Lanterns out by the third bell, unless it's market night."),
        TEXT("My grandmother swam this strait. Twice, to spite her sister."),TEXT("You'll want a paper umbrella. Trust me on that.")},
    {TEXT("The Ochre Hands painted my door. Now it's lucky and I can't sell it."),TEXT("A full granary makes a polite neighbour."),TEXT("When the drums stop, look at the river."),
        TEXT("We bury our gold and forget where. Everybody does."),TEXT("Sit. Nobody discusses anything standing up.")},
    {TEXT("The Glass Choir practises at dawn. You'll get used to it."),TEXT("Don't step over the roots. Go round. It's manners."),TEXT("Our roofs are ships. Ask anyone where they're sailing."),
        TEXT("A glass deer looked at me once. I've told no lies since."),TEXT("If the wood hums, hum back.")},
    {TEXT("Salt in the bread, salt in the wind, salt in my hair."),TEXT("The Salt Sisters will buy anything that floats."),TEXT("That mountain smokes because it's thinking."),
        TEXT("White walls every spring. The goats eat the paint."),TEXT("An admiral is a fisher with a bigger hat.")},
    {TEXT("Warm floor, cold beer. What else is there?"),TEXT("The Ash Runners carry coals through snow in their bare hands. So they say."),TEXT("Sheep first. Then children. Then visitors."),
        TEXT("The pipes knock at night. It's only the pipes."),TEXT("My hammer's for sale. My stool isn't.")}
};
const FName Chores[] = {TEXT("Talk"),NAME_None,TEXT("Talk"),NAME_None,TEXT("Listen"),TEXT("Kneel"),TEXT("Talk")};
const TCHAR* const Tools[] = {TEXT("Basket"),TEXT("Ledger"),TEXT("Mug"),TEXT("Sack"),TEXT("Crate")};

TArray<FString> Sentences(const FString& Text)
{
    TArray<FString> List;
    FString Next;
    for (int32 I=0; I<Text.Len(); ++I)
    {
        Next.AppendChar(Text[I]);
        if ((Text[I]==TEXT('.') || Text[I]==TEXT('?') || Text[I]==TEXT('!')) && (I+1==Text.Len() || Text[I+1]==TEXT(' ')))
        {
            List.Add(Next.TrimStartAndEnd());
            Next.Reset();
        }
    }
    if (!Next.TrimStartAndEnd().IsEmpty()) List.Add(Next.TrimStartAndEnd());
    return List;
}

FString Bearing(double DX, double DY)
{
    const TCHAR* const Points[] = {TEXT("east"),TEXT("north-east"),TEXT("north"),TEXT("north-west"),TEXT("west"),TEXT("south-west"),TEXT("south"),TEXT("south-east")};
    return Points[(FMath::RoundToInt(FMath::Atan2(DY,DX)/(PI/4))+8)%8];
}
}

const TCHAR* FWideWorld::RealmName(int32 Realm)
{
    static const TCHAR* const List[] = {TEXT("Vale Moot"),TEXT("Rime Crown"),TEXT("Osric March"),TEXT("Toll Freeholds"),TEXT("Enshu Courts"),TEXT("Ur Empire"),
        TEXT("Kai Confederacy"),TEXT("Amat Houses"),TEXT("Nai Commons"),TEXT("Sula Admiralty"),TEXT("Keld Cantons"),TEXT("Your guild")};
    return List[Realm];
}

const TCHAR* FWideWorld::GuildName(int32 Realm)
{
    static const TCHAR* const List[] = {TEXT("Hearth Wardens"),TEXT("White Survey"),TEXT("Copper Riders"),TEXT("Sound Pilots"),TEXT("Ink Divers"),TEXT("Well Lancers"),
        TEXT("Reed Fleet"),TEXT("Ochre Hands"),TEXT("Glass Choir"),TEXT("Salt Sisters"),TEXT("Ash Runners"),TEXT("Your guild")};
    return List[Realm];
}

FString FWideWorld::Title(int32 Place) const
{
    return Land.Places.size()>size_t(FMath::Max(Place,0)) && Place>=0 ? FString(UTF8_TO_TCHAR(Land.Places[Place].Name.c_str())) : FString(TEXT("Briarwell"));
}

void FWideWorld::Begin()
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("World/notes.txt")));
    for (const auto& Row : Rows)
    {
        FString Name, Note;
        Row.Split(TEXT("|"),&Name,&Note);
        Notes.Add(Sentences(Note));
    }
    check(Notes.Num()==int32(Land.Places.size()));
    // Realms share a border wherever their holdings really stand close together.
    double East[Realms::Places], North[Realms::Places];
    for (int32 I=0; I<Realms::Places; ++I) East[I] = Land.Places[I].X, North[I] = Land.Places[I].Y;
    Realms::Atlas().Survey(East,North,1250);
    // Briarwell stands on its own ground, but signposts and the map must know it.
    Terra::FPlace Hearth;
    Hearth.Name = "Briarwell";
    Hearth.Kind = Terra::Home;
    Hearth.High = 9;
    Land.Places.push_back(Hearth);
    Plans.AddDefaulted();
    Notes.Add({TEXT("Home. Your hall stands on the island in the river.")});
    TMap<FString,TPair<float,FString>> Known;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Folk/people.txt")));
    for (const auto& Row : Rows)
    {
        TArray<FString> W;
        if (Row.ParseIntoArrayWS(W)>=3 && W[0]==TEXT("person")) Sizes.Add(W[1],FCString::Atof(*W[2]));
    }
}

/** Fills a place with the people its plan asks for. Bodies come later, near the heir. */
void FWideWorld::Populate(int32 Id)
{
    const auto& P = Land.Places[Id];
    const auto& Plan = Plans[Id];
    const FString Realm = UTF8_TO_TCHAR(Burg::Realms[P.Realm]);
    for (int32 M=0; M<int32(Plan.Marks.size()); ++M)
    {
        const auto& Mark = Plan.Marks[M];
        const std::uint32_t Roll = Terra::Hash(Id,M,31);
        FPerson Who;
        Who.Place = Id;
        Who.Mark = M;
        Who.Yaw = float(Mark.Yaw);
        if (Mark.Kind=="folk") Who.Folk = Realm+FString::Printf(TEXT("Folk%d"),Roll%8), Who.Role = FPerson::Folk0;
        else if (Mark.Kind=="stall") Who.Folk = Realm+FString::Printf(TEXT("Folk%d"),Roll%7), Who.Role = FPerson::Trader;
        else if (Mark.Kind=="giver") Who.Folk = Realm+FString::Printf(TEXT("Folk%d"),Roll%7), Who.Role = FPerson::Giver;
        else if (Mark.Kind=="master") Who.Folk = Realm+TEXT("Master"), Who.Role = FPerson::Master;
        else if (Mark.Kind=="member") Who.Folk = Realm+FString::Printf(TEXT("Folk%d"),Roll%7), Who.Role = FPerson::Member;
        else continue;
        Who.Name = Names[P.Realm][(Roll>>4)%12];
        double E = Mark.X, N = Mark.Y;
        if (Mark.Kind=="stall") N += .9;
        Who.At = Spot(E,N,Land.At(E,N,false).Height);
        Who.Work = Chores[(Roll>>8)%UE_ARRAY_COUNT(Chores)];
        Who.Clock = 1+(Roll>>12)%7;
        // Anyone found on a street belongs to it.
        if (Who.Role==FPerson::Folk0)
            for (int32 W=0; W<int32(Plan.Ways.size()) && Who.Way<0; ++W)
            {
                const auto& Way = Plan.Ways[W];
                if (Way.Kind>Terra::Alley) continue;
                double Along = 0;
                for (size_t K=1; K<Way.Line.size(); ++K)
                {
                    const auto &A = Way.Line[K-1], &B = Way.Line[K];
                    const double L = std::hypot(B.X-A.X,B.Y-A.Y), T = FMath::Clamp(((E-A.X)*(B.X-A.X)+(N-A.Y)*(B.Y-A.Y))/FMath::Max(L*L,.01),0.,1.);
                    if (std::hypot(A.X+(B.X-A.X)*T-E,A.Y+(B.Y-A.Y)*T-N)<.6)
                    {
                        Who.Way = W;
                        Who.Along = Along+L*T;
                        break;
                    }
                    Along += L;
                }
            }
        Who.Side = Roll&1 ? .7f : -.7f;
        Who.Pace = 85+(Roll>>16)%45;
        People.Add(MoveTemp(Who));
    }
}

AHeir* FWideWorld::Embody(const FPerson& Who)
{
    auto& Spare = Bodies.FindOrAdd(Who.Folk);
    AHeir* Body = nullptr;
    while (!Spare.IsEmpty() && !Body) Body = Spare.Pop().Get();
    const float Size = Sizes.Contains(Who.Folk) ? Sizes[Who.Folk] : 1;
    if (!Body)
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        Body = Owner.GetWorld()->SpawnActor<AHeir>(Who.At+FVector(0,0,102),FRotator::ZeroRotator,Params);
        if (!Body) return nullptr;
        Body->bCreating = false;
        Body->bTalksBack = true;
        auto* Clothes = NewObject<UHeirSave>(Body);
        Clothes->Folk = Who.Folk;
        Clothes->bUnarmed = true;
        const std::uint32_t Hold = Terra::Hash(Who.Place,Who.Mark,53);
        const bool Busy = Who.Role==FPerson::Folk0 && Hold%5<2;
        Body->Dress(*Clothes,Busy ? FString(TEXT("Vellmoor/Tool"))+Tools[(Hold>>4)%UE_ARRAY_COUNT(Tools)] : FString());
        Body->SetActorScale3D(FVector(Size));
        // They glide along the streets by hand, which is far cheaper than walking physics.
        Body->GetCharacterMovement()->SetComponentTickEnabled(false);
        Body->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        Body->GetCharacterMovement()->bOrientRotationToMovement = false;
    }
    Body->SetActorHiddenInGame(false);
    Body->SetActorEnableCollision(true);
    Body->SetActorTickEnabled(true);
    Body->SetActorLocationAndRotation(Who.At+FVector(0,0,100*Size+2),FRotator(0,Who.Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    return Body;
}

void FWideWorld::Dismiss(FPerson& Who)
{
    if (auto* Body = Who.Body.Get())
    {
        Body->SetActorHiddenInGame(true);
        Body->SetActorEnableCollision(false);
        Body->SetActorTickEnabled(false);
        Body->bTalking = false;
        Bodies.FindOrAdd(Who.Folk).Add(Body);
    }
    Who.Body = nullptr;
    if (auto* Soldier = Who.Trooper.Get()) Soldier->Destroy();
    Who.Trooper = nullptr;
}

void FWideWorld::TickPeople(float Delta)
{
    const FVector Here = Owner.Hero->GetActorLocation();
    const bool Outside = Owner.RoomIndex==INDEX_NONE;
    int32 Shown = 0;
    FPerson* Next = nullptr;
    double Closest = Meet;
    for (int32 I=0; I<People.Num(); ++I)
    {
        auto& Who = People[I];
        const double Gap = FVector::Dist2D(Here,Who.At);
        const bool Mine = Outside ? !Who.bRoom : Who.bRoom;
        if (auto* Soldier = Who.Trooper.Get())
        {
            if (!Mine || Gap>Part) Dismiss(Who);
            else
            {
                ++Shown;
                Soldier->SetActorRotation(FMath::RInterpTo(Soldier->GetActorRotation(),Gap<260 ? (Here-Who.At).GetSafeNormal2D().Rotation() : FRotator(0,Who.Yaw,0),Delta,6));
                Soldier->Idle(Delta);
            }
            continue;
        }
        auto* Body = Who.Body.Get();
        if (!Body)
        {
            if (Mine && Gap<Closest) Closest = Gap, Next = &Who;
            continue;
        }
        if (!Mine || Gap>Part)
        {
            Dismiss(Who);
            continue;
        }
        ++Shown;
        const bool Listening = Talker==I;
        const bool Near = Gap<230;
        FVector Step = FVector::ZeroVector;
        FRotator Facing(0,Who.Yaw,0);
        Body->Work = NAME_None;
        Body->bTalking = Listening;
        if (Near) Facing = (Here-Who.At).GetSafeNormal2D().Rotation();
        else if (Who.Clock>0)
        {
            Who.Clock -= Delta;
            if (Who.Role!=FPerson::Member || !Who.bRoom) Body->Work = Who.Work;
            if (Who.Way>=0) Facing.Yaw = Body->GetActorRotation().Yaw;
        }
        else if (Who.Way>=0)
        {
            const auto& Line = Plans[Who.Place].Ways[Who.Way].Line;
            const double Along = Who.Along+Who.Turn*Who.Pace*.01*Delta;
            double Left = Along;
            FVector2D At, Heading;
            bool Found = false;
            for (size_t K=1; K<Line.size() && Left>=0; ++K)
            {
                const double L = std::hypot(Line[K].X-Line[K-1].X,Line[K].Y-Line[K-1].Y);
                if (Left<=L && L>0)
                {
                    Heading = FVector2D(Line[K].X-Line[K-1].X,Line[K].Y-Line[K-1].Y)/L;
                    At = FVector2D(Line[K-1].X,Line[K-1].Y)+Heading*Left+FVector2D(Heading.Y,-Heading.X)*Who.Side*Who.Turn;
                    Found = true;
                    break;
                }
                Left -= L;
            }
            const double Ground = Found ? Land.At(At.X,At.Y,false).Height : -9;
            if (!Found || Ground<Terra::Water+.4)
            {
                Who.Turn = -Who.Turn;
                Who.Clock = 1.5f;
            }
            else
            {
                Who.Along = Along;
                const FVector Goal = Spot(At.X,At.Y,Ground);
                // They change sides at the end of a street rather than jump across it.
                const FVector Move = (Goal-Who.At).GetClampedToMaxSize(Who.Pace*1.6*Delta);
                Step = Move;
                Who.At += Move;
                Facing = FVector(Heading.Y,Heading.X,0).Rotation();
                if (Who.Turn<0) Facing.Yaw += 180;
                if (FMath::FRand()<Delta*.045) Who.Clock = FMath::FRandRange(3.f,9.f);
            }
        }
        else Who.Clock = FMath::FRandRange(5.f,12.f);
        const float Size = Body->GetActorScale3D().Z;
        Body->GetCharacterMovement()->Velocity = Delta>0 ? FVector(Step.X,Step.Y,0)/Delta : FVector::ZeroVector;
        Body->SetActorLocationAndRotation(Who.At+FVector(0,0,100*Size+2),FMath::RInterpTo(Body->GetActorRotation(),Facing,Delta,8));
        Body->Animate(Delta,2);
    }
    if (!Next || Shown>=Crowd) return;
    if (Next->Way==INDEX_NONE) Next->At = Next->bRoom ? Aside(Next->At) : Open(Next->At,34);
    if (Next->Role!=FPerson::Guard) Next->Body = Embody(*Next);
    else
    {
        FActorSpawnParameters Params;
        Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
        const float Half = Beast::Species[Next->Species].Half;
        auto* Soldier = Owner.GetWorld()->SpawnActor<AMonster>(Next->At+FVector(0,0,Half+3),FRotator(0,Next->Yaw,0),Params);
        if (Soldier && Soldier->Init(Next->Species,1)) Next->Trooper = Soldier;
        else if (Soldier) Soldier->Destroy();
        // They stand on the spot, so the ground may still be cooking beneath them.
        if (auto* Ready = Next->Trooper.Get()) Ready->GetCharacterMovement()->DisableMovement();
    }
}

/** What E would do here, nearest first. */
FWideWorld::FAct FWideWorld::Find() const
{
    FAct Best;
    if (!Owner.Hero || Owner.Town) return Best;
    const FVector Here = Owner.Hero->GetActorLocation()-FVector(0,0,100);
    double Closest = Reach;
    auto Try=[&](FAct::EKind Kind, int32 Place, int32 Id, FVector At, double Bonus = 0) {
        const double Gap = FVector::Dist2D(Here,At)-Bonus;
        if (Gap>=Closest || FMath::Abs(Here.Z-At.Z)>220) return;
        Closest = Gap;
        Best = {Kind,Place,Id,At};
    };
    const bool Room = Owner.RoomIndex==ACyradilController::WideRoom;
    if (Owner.RoomIndex==ACyradilController::DelveRoom)
    {
        Try(FAct::Climb,Down.Place,0,Down.Entry+FVector(-150,0,0),60);
        for (int32 I=0; I<Down.Chests.Num(); ++I)
            if (!Look().Empty(Down.Chests[I].Key,ChestRegrow)) Try(FAct::Casket,Down.Place,I,Down.Chests[I].At,20);
        for (int32 I=0; I<Growing.Num(); ++I)
            if (Growing[I].bBelow && Growing[I].Body && Growing[I].Body->IsVisible()) Try(FAct::Gather,Down.Place,I,Growing[I].At);
        return Best;
    }
    if (!Room && Owner.RoomIndex!=INDEX_NONE) return Best;
    if (Room)
    {
        Try(FAct::Leave,Visit.Place,0,Door,30);
        for (const auto& S : Visit.Spots)
        {
            if (S.Kind==TEXT("bed")) Try(FAct::Bed,Visit.Place,0,S.At);
            else if (S.Kind==TEXT("board") && Visit.Kind!=FVisit::House) Try(FAct::Board,Visit.Place,0,S.At);
            else if (S.Kind==TEXT("bench") && Visit.Kind==FVisit::Shop) Try(FAct::Bench,Visit.Place,0,S.At);
        }
    }
    else
    {
        if (InVale(Owner.Hero->GetActorLocation())) return Best;
        for (const auto& Set : Standing)
        {
            const auto& P = Land.Places[Set.Key];
            const auto M = Meters(Here);
            if (std::hypot(P.X-M.X,P.Y-M.Y)>P.Radius*2+80) continue;
            const auto& Marks = Plans[Set.Key].Marks;
            for (int32 I=0; I<int32(Marks.size()); ++I)
            {
                const auto& Mark = Marks[I];
                if (FMath::Abs(Mark.X-M.X)>3.5 || FMath::Abs(Mark.Y-M.Y)>3.5) continue;
                const FVector At = Spot(Mark.X,Mark.Y,Here.Z*.01);
                const auto Is=[&](const char* Kind) { return Mark.Kind==Kind; };
                if (Is("door") || Is("shop") || Is("inn") || Is("hall") || Is("court")) Try(FAct::Door,Set.Key,I,At,25);
                else if (Is("board")) Try(FAct::Board,Set.Key,I,At,30);
                else if (Is("altar")) Try(FAct::Altar,Set.Key,I,At,60);
                else if (Is("lore")) Try(FAct::Lore,Set.Key,I,At,40);
                else if (Is("chest") && !Look().Empty(ChestKey(Set.Key,I),ChestRegrow)) Try(FAct::Chest,Set.Key,I,At,10);
                else if (Is("enter")) Try(FAct::Enter,Set.Key,I,At,70);
                else if (Is("dock")) Try(FAct::Dock,Set.Key,I,At,80);
                else if (Is("under")) Try(FAct::Tunnel,Set.Key,I,At,70);
            }
        }
    }
    if (!Room)
        for (int32 I=0; I<Growing.Num(); ++I)
            if (!Growing[I].bBelow && Growing[I].Body->IsVisible()) Try(FAct::Gather,Growing[I].Place,I,Growing[I].At);
    for (int32 I=0; I<People.Num(); ++I)
        if (People[I].Here() && People[I].bRoom==Room) Try(FAct::Person,People[I].Place,I,People[I].At);
    return Best;
}

FString FWideWorld::Prompt() const
{
    const auto Act = Find();
    const auto* Mark = Act.Kind<FAct::Person && Act.Place>=0 && Act.Id<int32(Plans[Act.Place].Marks.size()) ? &Plans[Act.Place].Marks[Act.Id] : nullptr;
    switch (Act.Kind)
    {
    case FAct::Climb: return TEXT("E   Climb back out");
    case FAct::Casket: return TEXT("E   Open chest");
    case FAct::Gather: return Owner.GatherPrompt(Resource(Growing[Act.Id].Kind),Growing[Act.Id].bGlint);
    case FAct::Leave: return TEXT("E   Go outside to ")+Title(Act.Place);
    case FAct::Bed: return Visit.Kind==FVisit::Inn ? FString::Printf(TEXT("E   Take a room    ·    %d gold"),RoomPrice(Act.Place)) : FString();
    case FAct::Board: return TEXT("E   Read the contract board");
    case FAct::Bench: return FString::Printf(TEXT("E   Use the %s"),*FString(UTF8_TO_TCHAR(Trades::Stations[Stores::Bench(Visit.Tag%Stores::StoreCount)])).ToLower());
    case FAct::Door:
        if (Mark->Kind=="shop") return TEXT("E   Enter ")+ShopTitle(Act.Place,Mark->Tag);
        if (Mark->Kind=="inn") return TEXT("E   Enter the inn");
        if (Mark->Kind=="hall") return FString(TEXT("E   Enter the hall of the "))+GuildName(Land.Places[Act.Place].Realm);
        if (Mark->Kind=="court") return FString(TEXT("E   Enter the seat of the "))+RealmName(Land.Places[Act.Place].Realm);
        return TEXT("E   Knock and go in");
    case FAct::Altar: return TEXT("E   Pray at the shrine");
    case FAct::Lore: return TEXT("E   Look closer");
    case FAct::Chest: return TEXT("E   Open chest");
    case FAct::Enter: return FString::Printf(TEXT("E   Go down into %s    ·    Level %d-%d"),*Title(Act.Place),Land.Places[Act.Place].Low,Land.Places[Act.Place].High);
    case FAct::Dock: return TEXT("E   Ask about passage");
    case FAct::Tunnel: return TEXT("E   Take the ")+TunnelTo(Act.Place,Mark->Tag);
    case FAct::Person: return TEXT("E   Talk to ")+People[Act.Id].Name;
    default: return {};
    }
}

FString FWideWorld::ShopTitle(int32 Place, int32 Tag) const
{
    static const TCHAR* const Trades[] = {TEXT("the armourer"),TEXT("the apothecary"),TEXT("the trading post"),TEXT("the tailor"),TEXT("the importer"),TEXT("the smithy"),TEXT("the joiner"),TEXT("the jeweller")};
    return Trades[Tag%UE_ARRAY_COUNT(Trades)];
}

void FWideWorld::Say(const FString& Text, float Seconds)
{
    Owner.Notice = Text;
    Owner.NoticeTime = Seconds;
}

bool FWideWorld::Use()
{
    if (Talker!=INDEX_NONE)
    {
        if (++Owner.Line>=People[Talker].Lines.Num()) Leave();
        else
        {
            Owner.Hero->Nod();
            Owner.SetOverlay(Owner.Hud());
        }
        return true;
    }
    const auto Act = Find();
    const auto* Mark = Act.Kind<FAct::Person && Act.Place>=0 && Act.Id<int32(Plans[Act.Place].Marks.size()) ? &Plans[Act.Place].Marks[Act.Id] : nullptr;
    switch (Act.Kind)
    {
    case FAct::Climb: ClimbOut(); return true;
    case FAct::Casket: OpenCasket(Act.Id); return true;
    case FAct::Gather: Harvest(Act.Id); return true;
    case FAct::Door: Enter(Act.Place,Act.Id); return true;
    case FAct::Leave: StepOut(); return true;
    case FAct::Person: Greet(Act.Id); return true;
    case FAct::Board: OpenBoard(Act.Place); return true;
    case FAct::Bed:
        if (Visit.Kind==FVisit::Inn) Rest(Act.Place);
        return true;
    case FAct::Altar:
        Owner.Health = Owner.Look->Effective().MaxHealth();
        Owner.Boons.Amount[Spells::Empower] = FMath::Max(Owner.Boons.Amount[Spells::Empower],15);
        Owner.Boons.Remaining[Spells::Empower] = 300;
        Say(TEXT("Health restored    ·    15% more damage for five minutes"));
        return true;
    case FAct::Lore:
        Say(Notes[Act.Place][Lore++%Notes[Act.Place].Num()],7);
        return true;
    case FAct::Chest: OpenChest(Act.Place,Act.Id); return true;
    case FAct::Enter: Descend(Act.Place,Mark->Tag); return true;
    case FAct::Dock: OpenPassage(Act.Place); return true;
    case FAct::Tunnel:
        if (const FString No = Stuck(); No.IsEmpty()) Crawl(Act.Place,Mark->Tag);
        else Say(No);
        return true;
    case FAct::Bench: OpenBench(); return true;
    default: return false;
    }
}

/** Whether the wide world, not Briarwell, answers for where the heir stands. */
bool FWideWorld::Abroad() const
{
    return Owner.Hero && !Owner.Town && (Owner.RoomIndex==ACyradilController::WideRoom || Owner.RoomIndex==ACyradilController::DelveRoom ||
        (Owner.RoomIndex==INDEX_NONE && !InVale(Owner.Hero->GetActorLocation())));
}

FString FWideWorld::PlaceName() const
{
    if (Owner.RoomIndex==ACyradilController::WideRoom)
        return (Visit.Kind==FVisit::Shop ? ShopTitle(Visit.Place,Visit.Tag) : Visit.Kind==FVisit::Inn ? FString(TEXT("The inn")) :
            Visit.Kind==FVisit::Hall ? FString(GuildName(Land.Places[Visit.Place].Realm)) : Visit.Kind==FVisit::Court ? FString(TEXT("The seat of rule")) : FString(TEXT("A home")))+TEXT(", ")+Title(Visit.Place);
    if (Owner.RoomIndex==ACyradilController::DelveRoom) return Title(Down.Place);
    if (Around!=INDEX_NONE) return Title(Around);
    const auto M = Meters(Owner.Hero->GetActorLocation());
    static const TCHAR* const Lands[Terra::BiomeCount] = {TEXT("Open meadow"),TEXT("Orchard country"),TEXT("The dalewood"),TEXT("The steppe"),TEXT("The taiga"),TEXT("The snowfields"),TEXT("The ice"),
        TEXT("Vineyard hills"),TEXT("Cedar forest"),TEXT("Maple woods"),TEXT("The desert"),TEXT("The oasis"),TEXT("The mangroves"),TEXT("The savanna"),TEXT("The glasswood"),TEXT("The moss"),TEXT("Ash country"),TEXT("The heath"),TEXT("The reef")};
    return Land.Coarse(M.X,M.Y)<-3 ? FString(TEXT("The open sea")) : FString(Lands[Land.BiomeAt(M.X,M.Y)]);
}

void FWideWorld::Greet(int32 Id)
{
    auto& Who = People[Id];
    const auto& P = Land.Places[Who.Place];
    Who.Lines.Reset();
    const std::uint32_t Roll = Terra::Hash(Who.Place*64+Who.Mark,int32(Look().Clock/90),7);
    auto Road=[&](std::uint32_t Pick) {
        // Someone always knows what lies down the road.
        TArray<TPair<double,int32>> Near;
        for (int32 I=0; I<int32(Land.Places.size()); ++I)
            if (I!=Who.Place) Near.Emplace(Contract::Gap(P,Land.Places[I]),I);
        Near.Sort([](const auto& A, const auto& B) { return A.Key<B.Key; });
        const int32 To = Near[Pick%4].Value;
        const auto& There = Land.Places[To];
        const double Far = Near[Pick%4].Key;
        return FString::Printf(TEXT("%s lies %s of here, %s on foot. %s"),*Title(To),*Bearing(There.X-P.X,There.Y-P.Y),
            Far<700 ? TEXT("an easy walk") : Far<1800 ? TEXT("a good stretch") : TEXT("a long haul"),
            There.Low>Owner.Look->Level+4 ? TEXT("I wouldn't go yet, if I were you.") : Contract::Hostile(There.Kind) ? TEXT("Take a blade.") : TEXT("They'll feed you."));
    };
    switch (Who.Role)
    {
    case FPerson::Giver:
        Who.Lines = Notes[Who.Place];
        Who.Lines.Add(TEXT("There's paid work in it. Have a look at my list."));
        break;
    case FPerson::Host:
        Who.Lines = {FString::Printf(TEXT("Welcome to %s. Beds are upstairs, soup's on, and the board by the wall has work."),*Title(Who.Place)),Road(Roll)};
        break;
    case FPerson::Master:
    {
        const int32 Holder = Who.Place<Realms::Places ? Owner.RealmOwner(Who.Place) : P.Realm;
        Who.Lines = {Holder==Realms::You ? FString(TEXT("The city is yours, chief, and so is this hall. We kept the ledgers straight.")) :
            Owner.AtWarWith(Holder) ? FString::Printf(TEXT("We are the %s, and our realm is at war with you. Speak fast."),GuildName(P.Realm)) :
            FString::Printf(TEXT("You stand among the %s. Say what your guild wants of us."),GuildName(P.Realm))};
        break;
    }
    case FPerson::Ruler:
    {
        const int32 Holder = Who.Place<Realms::Places ? Owner.RealmOwner(Who.Place) : P.Realm;
        if (Holder==Realms::You) Who.Lines = {FString::Printf(TEXT("%s answers to you now. I only keep your chair warm."),*Title(Who.Place))};
        else if (Holder<0) Who.Lines = {TEXT("Nobody rules here since the fighting. I sign what has to be signed.")};
        else if (Holder!=P.Realm) Who.Lines = {FString::Printf(TEXT("The %s took this seat. I speak for them, whatever I think of it."),RealmName(Holder))};
        else Who.Lines = {TEXT("The ")+FString(RealmName(Holder))+(Owner.AtWarWith(Holder) ? TEXT(" is at war with you. Unless you came to end it, leave.") : TEXT(" will hear you."))};
        break;
    }
    case FPerson::Guard:
    {
        const int32 Ruler = Owner.RealmOwner(Who.Place);
        Who.Lines = {Ruler==Realms::You ? FString(TEXT("All quiet, chief. We hold this place in your guild's name.")) :
            FString::Printf(TEXT("%s keeps the peace here. %s"),*(TEXT("The ")+FString(RealmName(FMath::Max(Ruler,0)))),
                Owner.Standing(Ruler)>25 ? TEXT("Your guild is well spoken of.") : Owner.Standing(Ruler)<-25 ? TEXT("We know your guild's name, and not fondly. Keep walking.") : TEXT("Mind your blade inside the walls."))};
        break;
    }
    case FPerson::Member:
        Who.Lines = {FString::Printf(TEXT("I ride with the %s. Best company on this side of the world."),GuildName(P.Realm)),Road(Roll)};
        break;
    default:
    {
        Who.Lines.Add(Talk[P.Realm][Roll%5]);
        if ((Roll>>5)%3) Who.Lines.Add(Notes[Who.Place][(Roll>>7)%Notes[Who.Place].Num()]);
        if ((Roll>>5)%3!=1) Who.Lines.Add(Road(Roll>>9));
    }
    }
    Talker = Id;
    Owner.Speaker = ACyradilController::WideSpeaker;
    Owner.Line = 0;
    Owner.Hero->bTalking = true;
    Owner.Hero->GetCharacterMovement()->StopMovementImmediately();
    Owner.Hero->SetActorRotation((Who.At-Owner.Hero->GetActorLocation()).GetSafeNormal2D().Rotation());
    Owner.SetOverlay(Owner.Hud());
}

void FWideWorld::Leave(bool Business)
{
    if (Talker==INDEX_NONE) return;
    const auto Who = People[Talker];
    Talker = INDEX_NONE;
    Owner.LeaveConversation();
    if (!Business) return;
    if (Who.Role==FPerson::Giver) OpenBoard(Who.Place);
    else if (Who.Role==FPerson::Keeper) OpenShop();
    else if (Who.Role==FPerson::Master) OpenChapter(Who.Place);
    else if (Who.Role==FPerson::Ruler) OpenCourt(Who.Place);
}

FString FWideWorld::SpeakerName() const { return Talker!=INDEX_NONE ? People[Talker].Name : FString(); }
FString FWideWorld::Dialogue() const { return Talker!=INDEX_NONE && People[Talker].Lines.IsValidIndex(Owner.Line) ? People[Talker].Lines[Owner.Line] : FString(); }
FString FWideWorld::Reply() const
{
    if (Talker==INDEX_NONE) return {};
    const auto& Who = People[Talker];
    if (Owner.Line+1<Who.Lines.Num()) return TEXT("E   Continue      Esc   Leave");
    return Who.Role==FPerson::Giver ? TEXT("E   See the work      Esc   Leave") : Who.Role==FPerson::Keeper ? TEXT("E   Trade      Esc   Leave") :
        Who.Role==FPerson::Master || Who.Role==FPerson::Ruler ? TEXT("E   Talk business      Esc   Leave") : TEXT("E   Say goodbye");
}

int32 FWideWorld::RoomPrice(int32 Place) const { return 5+Land.Places[Place].Low; }

void FWideWorld::Rest(int32 Place)
{
    const int32 Price = RoomPrice(Place);
    if (Owner.Look->Gold<Price) return Say(FString::Printf(TEXT("A room costs %d gold. You have %d."),Price,Owner.Look->Gold));
    Owner.Look->Gold -= Price;
    Owner.Health = Owner.Look->Effective().MaxHealth();
    PassTime(Contract::FState::DayLength/3);
    Say(TEXT("You sleep well    ·    Health restored"));
    Owner.Save();
}

/** Puts up the room behind a door and walks in. */
void FWideWorld::Enter(int32 Place, int32 MarkId)
{
    const auto& Mark = Plans[Place].Marks[MarkId];
    const auto& P = Land.Places[Place];
    const FString Realm = UTF8_TO_TCHAR(Burg::Realms[P.Realm]);
    StepOutside(false);
    Visit = {};
    Visit.Place = Place;
    Visit.Mark = MarkId;
    Visit.Tag = Mark.Tag;
    Visit.Kind = Mark.Kind=="shop" ? FVisit::Shop : Mark.Kind=="inn" ? FVisit::Inn : Mark.Kind=="hall" ? FVisit::Hall : Mark.Kind=="court" ? FVisit::Court : FVisit::House;
    static const TCHAR* const Rooms[] = {TEXT("RoomHouse"),TEXT("RoomShop"),TEXT("RoomInn"),TEXT("RoomHall"),TEXT("RoomCourt")};
    const FString Room = Rooms[Visit.Kind], Key = Realm/Room;
    Visit.Outside = Owner.Hero->GetActorLocation();
    const FVector Base = Parlour-ACyradilController::Square;
    TArray<FTransform> Boxes;
    const auto& Size = Burg::Find(Kits[P.Realm],TCHAR_TO_UTF8(*Room));
    // A floor, and walls against walking off the open side.
    Boxes.Emplace(FQuat::Identity,FVector(0,0,-25),FVector(Size.Deep+2,Size.Wide+2,.5));
    for (int32 Side : {-1,1})
    {
        Boxes.Emplace(FQuat::Identity,FVector(Side*(Size.Deep*50+20),0,150),FVector(.4,Size.Wide+2,3));
        Boxes.Emplace(FQuat::Identity,FVector(0,Side*(Size.Wide*50+20),150),FVector(Size.Deep+2,.4,3));
    }
    const auto* Known = Info.Find(Key);
    if (Known)
        for (const auto& Box : Known->Boxes) Boxes.Emplace(FQuat::Identity,Box.At,Box.Half*.02);
    Visit.Parts.Add(Batch(Block,Boxes,Base,true,0));
    const FTransform Centre;
    if (auto* Form = Mesh(TEXT("World")/Key,TEXT("M_Voxel"))) Visit.Parts.Add(Batch(Form,{Centre},Base,false,0));
    if (auto* Form = Mesh(TEXT("World")/Key+TEXT("Glow"),TEXT("M_VoxelGlow"))) Visit.Parts.Add(Batch(Form,{Centre},Base,false,0));
    Door = Parlour+FVector(-Size.Deep*50+60,0,0);
    int32 Guests = 0;
    if (Known)
    {
        for (const auto& L : Known->Lights)
        {
            auto* Light = NewObject<UPointLightComponent>(Actor);
            Light->SetupAttachment(Root);
            Light->SetRelativeLocation(Base+L.Key);
            Light->SetAttenuationRadius(620);
            Light->SetIntensity(2400);
            Light->SetLightColor(FLinearColor::FromSRGBColor(L.Value));
            Light->SetCastShadows(false);
            Light->RegisterComponent();
            Visit.Lights.Add(Light);
        }
        for (const auto& S : Known->Spots)
        {
            const FRoomSpot Set{S.Kind,Parlour+S.At,S.Yaw};
            Visit.Spots.Add(Set);
            if (S.Kind==TEXT("door"))
            {
                Door = Set.At;
                continue;
            }
            const std::uint32_t Roll = Terra::Hash(Place*97+MarkId,Visit.Spots.Num(),17);
            FPerson Who;
            Who.bRoom = true;
            Who.Place = Place;
            Who.Mark = MarkId*16+Visit.Spots.Num();
            Who.At = Set.At;
            Who.Yaw = S.Yaw;
            Who.Name = Names[P.Realm][Roll%12];
            Who.Work = Chores[(Roll>>8)%UE_ARRAY_COUNT(Chores)];
            Who.Clock = 4;
            const FString Local = Realm+FString::Printf(TEXT("Folk%d"),(Roll>>4)%8);
            if (S.Kind==TEXT("keeper"))
            {
                Who.Role = Visit.Kind==FVisit::Shop ? FPerson::Keeper : Visit.Kind==FVisit::Inn ? FPerson::Host : FPerson::Folk0;
                Who.Folk = Visit.Kind==FVisit::Shop ? Realm+TEXT("Keeper") : Visit.Kind==FVisit::Inn ? Realm+TEXT("Host") : Local;
            }
            else if (S.Kind==TEXT("master"))
            {
                Who.Role = Visit.Kind==FVisit::Court ? FPerson::Ruler : FPerson::Master;
                Who.Folk = Realm+(Visit.Kind==FVisit::Court ? TEXT("Ruler") : TEXT("Master"));
                Who.Work = NAME_None;
            }
            else if (S.Kind==TEXT("envoy"))
            {
                Who.Role = Visit.Kind==FVisit::Court ? FPerson::Ruler : FPerson::Member;
                Who.Folk = Realm+TEXT("Envoy");
            }
            else if (S.Kind==TEXT("guest") && (Visit.Kind!=FVisit::House || Roll%3) && Guests++<4) Who.Role = Visit.Kind==FVisit::Hall ? FPerson::Member : FPerson::Folk0, Who.Folk = Local;
            else continue;
            People.Add(MoveTemp(Who));
        }
    }
    Owner.ClearCombat();
    Owner.RoomIndex = ACyradilController::WideRoom;
    Owner.Hero->bOutside = false;
    Arrive(Door+FVector(0,0,103),0);
}

void FWideWorld::Arrive(FVector At, float Yaw)
{
    auto* Move = Owner.Hero->GetCharacterMovement();
    Move->StopMovementImmediately();
    Owner.Hero->ConsumeMovementInputVector();
    bSwimming = false;
    Move->SetMovementMode(MOVE_Walking);
    Owner.Hero->SetActorLocationAndRotation(At,FRotator(0,Yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    Owner.Trail.Reset();
    Owner.Swings.Reset();
    Owner.SetOverlay(Owner.Hud());
}

/** Takes the room down. Move puts the heir back on the doorstep. */
void FWideWorld::StepOutside(bool Move)
{
    if (Visit.Place==INDEX_NONE) return;
    Leave(false);
    for (int32 I=People.Num()-1; I>=0; --I)
        if (People[I].bRoom)
        {
            Dismiss(People[I]);
            People.RemoveAt(I);
        }
    for (auto* Piece : Visit.Parts) Piece->DestroyComponent();
    for (auto* Light : Visit.Lights) Light->DestroyComponent();
    const FVector Back = Visit.Outside;
    Visit = {};
    if (!Move) return;
    Owner.ClearCombat();
    Owner.RoomIndex = INDEX_NONE;
    Owner.Hero->bOutside = true;
    Arrive(Back,180);
}

void FWideWorld::StepOut() { StepOutside(true); }

void FWideWorld::OpenChest(int32 Place, int32 Id)
{
    const auto& P = Land.Places[Place];
    const auto& Mark = Plans[Place].Marks[Id];
    Look().Drain(ChestKey(Place,Id));
    Spill(Spot(Mark.X,Mark.Y,Land.Height(Mark.X,Mark.Y)),P.Low+(P.High-P.Low)*FMath::Min(Mark.Tag+1,3)/3,Mark.Tag);
}

void FWideWorld::OpenBoard(int32 Place)
{
    BoardPlace = Place;
    BoardNote.Reset();
    Owner.bBoard = true;
    Owner.Hero->GetCharacterMovement()->StopMovementImmediately();
    ShowBoard();
}

FString FWideWorld::JobTitle(const Contract::FJob& J) const
{
    const FString There = Title(J.To);
    switch (J.Kind)
    {
    case Contract::Cull: return FString::Printf(TEXT("Clear %d beasts at %s"),J.Need,*There);
    case Contract::Bounty: return TEXT("Bring down the leader at ")+There;
    case Contract::Parcel: return TEXT("Carry a parcel to ")+There;
    case Contract::Gather: return FString::Printf(TEXT("Gather %d %s"),J.Need,UTF8_TO_TCHAR(Contract::Grown[J.Item].Name));
    case Contract::Delve: return TEXT("Reach the bottom of ")+There;
    default: return {};
    }
}

FString FWideWorld::JobRoad(const Contract::FJob& J) const
{
    if (J.Kind==Contract::Gather) return TEXT("Near ")+Title(J.From);
    const auto M = Meters(Owner.RoomIndex==INDEX_NONE ? Owner.Hero->GetActorLocation() : Visit.Outside);
    const auto& P = Land.Places[J.To];
    return FString::Printf(TEXT("%.1f km %s"),std::hypot(P.X-M.X,P.Y-M.Y)*.001,*Bearing(P.X-M.X,P.Y-M.Y));
}

void FWideWorld::ShowBoard()
{
    using namespace Guild;
    FLayout UI;
    constexpr float W = 1160, H = 700;
    auto& Book = Look();
    const auto& P = Land.Places[BoardPlace];
    UI.Panel(0,0,W,H,FString::Printf(TEXT("%s    ·    Contracts"),*Title(BoardPlace)));
    UI.Text(30,70,520,30,TEXT("Pinned up today"),18,Gold,HAlign_Left);
    UI.Text(610,70,520,30,TEXT("Your contracts"),18,Gold,HAlign_Left);
    const bool Small = !Terra::Settled(P.Kind);
    const auto Posted = Contract::Board(Land,BoardPlace,Book.Day(),Small ? 2 : Contract::Offers);
    auto Card=[&](float X, float Y, const Contract::FJob& J, const FString& Note, FLinearColor Tint) {
        UI.Box(X,Y,520,84,Color(0x2d2838));
        UI.Box(X,Y,6,84,Tint);
        UI.Text(X+18,Y+5,380,28,JobTitle(J),16,Paper,HAlign_Left);
        UI.Text(X+18,Y+32,380,24,FString::Printf(TEXT("%s    ·    Level %d    ·    %s"),UTF8_TO_TCHAR(Contract::Labels[J.Kind]),J.Level,*Note),13,Soft,HAlign_Left);
        UI.Text(X+18,Y+55,380,24,FString::Printf(TEXT("%d gold    %d XP    %d reputation"),J.Gold,J.Xp,J.Fame),13,Gold,HAlign_Left);
    };
    for (int32 I=0; I<int32(Posted.size()); ++I)
    {
        const float Y = 106+94*I;
        const auto& J = Posted[I];
        const bool Taken = Book.HasSigned(BoardPlace,I);
        Card(30,Y,J,JobRoad(J),J.Level>Owner.Look->Level+6 ? Red : Gold);
        UI.Button(440,Y+20,100,44,Taken ? TEXT("Taken") : FString::Printf(TEXT("Sign %d"),I+1),[this,I,J] {
            BoardNote = Look().Free()<0 ? TEXT("Six contracts are all one person can carry.") : Look().Sign(BoardPlace,I,J) ? TEXT("Signed. Mind the road.") : TEXT("That one is gone.");
            Owner.Save();
            ShowBoard();
        },false,!Taken);
    }
    int32 Row = 0;
    for (int32 I=0; I<Contract::Slots; ++I)
    {
        const auto& J = Book.Held[I];
        if (!J.Kind) continue;
        const float Y = 106+88*Row++;
        const int32 Have = J.Kind==Contract::Gather ? FMath::Min(Holding(J),J.Need) : J.Have;
        const bool Ready = Have>=J.Need, Here2 = Book.Settles(Land,J,BoardPlace);
        Card(610,Y,J,Ready ? (Here2 ? FString(TEXT("Done")) : TEXT("Done. Any board of the ")+FString(RealmName(Land.Places[J.From].Realm))) :
            J.Need>1 ? FString::Printf(TEXT("%d of %d    ·    %s"),Have,J.Need,*JobRoad(J)) : JobRoad(J),Ready ? Green : Brass);
        UI.Button(1020,Y+20,100,44,Ready && Here2 ? FString::Printf(TEXT("Claim %d"),I+1) : FString::Printf(TEXT("Drop %d"),I+1),[this,I,Ready,Here2] {
            if (Ready && Here2) Settle(I);
            else Look().Held[I] = {}, BoardNote = TEXT("Torn up.");
            Owner.Save();
            ShowBoard();
        },Ready && Here2);
    }
    if (!Row) UI.Text(610,140,520,40,TEXT("Nothing signed yet"),15,Soft);
    UI.Text(30,H-62,800,40,BoardNote.IsEmpty() ? FString(TEXT("Fresh work is pinned up every morning. Any board in the same realm pays out.")) : BoardNote,15,BoardNote.IsEmpty() ? Soft : Gold,HAlign_Left);
    UI.Button(W-200,H-72,170,50,TEXT("Esc   Close"),[this] { Owner.ClosePanels(); });
    Owner.ShowPanel(SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(16)[UI.Fit(W,H)]);
}

void FWideWorld::Settle(int32 Slot)
{
    auto& J = Look().Held[Slot];
    if (J.Kind==Contract::Gather && !Deliver(J)) return;
    Owner.Look->Gold += J.Gold;
    Owner.Look->Village.State.Reputation += J.Fame;
    Owner.GainXp(J.Xp);
    Credit(J.From,J.Fame);
    BoardNote = FString::Printf(TEXT("%s    ·    +%d gold    +%d XP    +%d reputation"),*JobTitle(J),J.Gold,J.Xp,J.Fame);
    J = {};
    ++Look().Done;
}

/** Notices where the heir has got to: names, first visits and parcels handed over. */
void FWideWorld::Note(float Delta)
{
    auto& Book = Look();
    Book.Clock += Delta;
    if ((NoteClock-=Delta)>0) return;
    NoteClock = .4f;
    if (Owner.RoomIndex==INDEX_NONE || Owner.RoomIndex<ACyradilController::WideRoom)
        Book.Out = Owner.RoomIndex==INDEX_NONE && !InVale(Owner.Hero->GetActorLocation());
    if (Owner.RoomIndex!=INDEX_NONE) return;
    const FVector At = Owner.Hero->GetActorLocation();
    const auto M = Meters(At);
    Book.X = M.X;
    Book.Y = M.Y;
    const int32 Now = InVale(At) ? INDEX_NONE : PlaceAt(At);
    if (Now==Around || (Now!=INDEX_NONE && Owner.NoticeTime>0)) return;
    Around = Now;
    if (Around==INDEX_NONE) return;
    const auto& P = Land.Places[Around];
    const bool Fresh = Book.See(Around);
    FString Text = Title(Around);
    if (P.Kind==Terra::Capital) Text += FString(TEXT("    ·    Seat of the "))+RealmName(P.Realm);
    Text += FString::Printf(TEXT("    ·    Level %d-%d"),P.Low,P.High);
    if (Fresh) Text += TEXT("    ·    Discovered");
    if (Book.Reach(Around,Contract::Parcel)) Text = TEXT("Parcel delivered to ")+Title(Around)+TEXT("    ·    Claim at the board");
    Say(Text,4);
    if (Fresh) Owner.Save();
}
