#include "Cyradil.h"
#include "Monster.h"
#include "Engine/World.h"

void ACyradilController::ReadWays()
{
    TArray<FString> Rows;
    FFileHelper::LoadFileToStringArray(Rows,*(FPaths::ProjectContentDir()/TEXT("Voxels/Village/roads.txt")));
    TMap<FIntPoint,int32> Known;
    auto Crossing=[&](FVector At) {
        const FIntPoint Key(FMath::RoundToInt(At.X),FMath::RoundToInt(At.Y));
        if (const int32* Id = Known.Find(Key)) return *Id;
        Links.AddDefaulted();
        return Known.Add(Key,Crossings.Add(At));
    };
    for (const auto& Row : Rows)
    {
        TArray<FString> Words;
        if (Row.ParseIntoArrayWS(Words)<5) continue;
        // Townsfolk keep to dry ground.
        if (Words[0]==TEXT("ford")) continue;
        const int32 Gate = Words[1]==TEXT("WestBridge") ? 1 : Words[1]==TEXT("EastBridge") ? 2 : 0;
        int32 Last = INDEX_NONE;
        for (int32 I=3; I<Words.Num(); ++I)
        {
            TArray<FString> XYZ;
            if (Words[I].ParseIntoArray(XYZ,TEXT(","))!=3) continue;
            const int32 Next = Crossing(FVector(FCString::Atod(*XYZ[0]),FCString::Atod(*XYZ[1]),FCString::Atod(*XYZ[2])));
            if (Last!=INDEX_NONE && Last!=Next)
            {
                const double Length = FVector::Dist2D(Crossings[Last],Crossings[Next]);
                Links[Last].Add({Next,Length,Gate});
                Links[Next].Add({Last,Length,Gate});
            }
            Last = Next;
        }
    }
    check(Crossings.Num()>100);
}

bool ACyradilController::FindWay(FVector From, FVector To, TArray<FVector>& Path) const
{
    auto Closest=[this](FVector At) {
        int32 Best = 0;
        for (int32 I=1; I<Crossings.Num(); ++I)
            if (FVector::DistSquared2D(Crossings[I],At)<FVector::DistSquared2D(Crossings[Best],At)) Best = I;
        return Best;
    };
    const int32 Start = Closest(From), End = Closest(To);
    const auto& G = Look->Village.State;
    const bool Open[] = {true,G.Restored(Briar::WestBridge),G.Restored(Briar::EastBridge)};
    TArray<double> Cost;
    TArray<int32> Back;
    Cost.Init(MAX_dbl,Crossings.Num());
    Back.Init(INDEX_NONE,Crossings.Num());
    using FStep = TPair<double,int32>;
    TArray<FStep> Queue;
    auto Sooner=[](const FStep& A, const FStep& B) { return A.Key<B.Key; };
    Cost[Start] = 0;
    Queue.HeapPush(FStep(0,Start),Sooner);
    while (!Queue.IsEmpty())
    {
        FStep Now;
        Queue.HeapPop(Now,Sooner);
        if (Now.Value==End) break;
        if (Now.Key>Cost[Now.Value]) continue;
        for (const auto& Link : Links[Now.Value])
        {
            const double Next = Now.Key+Link.Length;
            if (!Open[Link.Gate] || Next>=Cost[Link.To]) continue;
            Cost[Link.To] = Next;
            Back[Link.To] = Now.Value;
            Queue.HeapPush(FStep(Next,Link.To),Sooner);
        }
    }
    if (Cost[End]==MAX_dbl) return false;
    const int32 First = Path.Num();
    for (int32 I=End; I!=INDEX_NONE; I=Back[I]) Path.Insert(Crossings[I],First);
    return true;
}

const ACyradilController::FRoute& ACyradilController::Route(int32 Id, int32 Home, int32 Place)
{
    const auto& G = Look->Village.State;
    const uint32 Key = 1+Home+Place*64+G.Restored(Briar::WestBridge)*4096+G.Restored(Briar::EastBridge)*8192;
    auto& R = Routes.FindOrAdd(Id);
    if (R.Key==Key) return R;
    R = {Key};
    // With a bridge down, neighbours visit someone on their own bank instead.
    for (int32 Try=0; Try<Briar::West; ++Try)
    {
        const int32 Goal = Try ? (Place+Try)%Briar::West : Place;
        if (Goal==Home) continue;
        R.Path = {Front(Home)+FVector(-160,0,0)};
        if (!FindWay(Front(Home)+FVector(-420,0,0),Front(Goal)+FVector(-420,0,0),R.Path)) continue;
        R.Path.Add(Front(Goal)+FVector(-173,(Id%3-1)*105.,0));
        break;
    }
    for (int32 I=1; I<R.Path.Num(); ++I) R.Length += FVector::Dist2D(R.Path[I-1],R.Path[I]);
    return R;
}

void ACyradilController::Ground(FVector& At, double Up) const
{
    FHitResult Hit;
    FCollisionQueryParams Query(NAME_None,false,Hero);
    for (const auto& Beast : Pack) Query.AddIgnoredActor(Beast.Get());
    if (GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(0,0,Up),At-FVector(0,0,500),ECC_Visibility,Query) &&
        !Hit.bStartPenetrating) At.Z = Hit.ImpactPoint.Z;
}
