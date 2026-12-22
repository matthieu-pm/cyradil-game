#pragma once

#include "CoreMinimal.h"
#include "Trades.h"
#include "Crafting.generated.h"

namespace Trades
{
/** Name and use of whatever isn't gear or a material. */
FString Title(const Loot::FItem& Item);
FString Describe(const Loot::FItem& Item);
}

/** Everything the trades remember, kept beside the village in an heir's save. */
USTRUCT()
struct FTradeSave
{
    GENERATED_BODY()

    Trades::FState State;
    bool operator==(const FTradeSave&) const = default;
    /** Lists carry their length, so a save outlives new materials, trades and people. */
    bool Serialize(FArchive& Ar)
    {
        auto& S=State;
        int32 Version=1;
        Ar << Version;
        auto List=[&Ar](auto& Values,auto Each) {
            int32 Count=int32(std::size(Values));
            Ar << Count;
            for (int32 I=0; I<Count; ++I)
            {
                std::decay_t<decltype(Values[0])> Spare{};
                Each(I<int32(std::size(Values)) ? Values[I] : Spare);
            }
        };
        auto Grown=[&Ar](auto& Values,auto Each) {
            int32 Count=int32(Values.size());
            Ar << Count;
            if (Ar.IsLoading()) Values.resize(FMath::Clamp(Count,0,4096));
            for (auto& Value : Values) Each(Value);
        };
        auto Skill=[&Ar](Trades::FSkill& K) { Ar << K.Level << K.Xp; };
        auto Number=[&Ar](auto& Value) { Ar << Value; };
        List(S.Hero,Skill);
        int32 Regulars=Briar::Members, Count=Trades::Hands;
        Ar << Regulars << Count;
        for (int32 I=0; I<Count; ++I)
        {
            // The named recruits follow the members, however many of those a save was made with.
            const int32 At=I<Regulars ? (I<Briar::Members ? I : Trades::Hands) : I-Regulars+Briar::Members;
            Trades::FHand Spare;
            auto& H=At<Trades::Hands ? S.Hand[At] : Spare;
            List(H.Skill,Skill);
            Ar << H.Recipe << H.Pattern << H.Order << H.Left;
        }
        List(S.Job,Number);
        List(S.Store,Number);
        Grown(S.Shelf,[&](Loot::FItem& Item) {
            Ar << Item.Kind << Item.Type << Item.Base << Item.Rarity << Item.Count << Item.Set;
            List(Item.Bonus,Number);
        });
        Grown(S.Orders,[&Ar](Trades::FOrder& O) {
            Ar << O.Id << O.Recipe << O.Pattern << O.Count << O.Made << O.Priority << O.Repeat;
        });
        Ar << S.NextOrder << S.Meal << S.MealLeft << S.Arrows << S.Shots << S.Tack;
        List(S.Brew,Number);
        Ar << S.Seed;
        return true;
    }
};

template<> struct TStructOpsTypeTraits<FTradeSave> : public TStructOpsTypeTraitsBase2<FTradeSave>
{
    enum { WithSerializer=true, WithIdenticalViaEquality=true };
};
