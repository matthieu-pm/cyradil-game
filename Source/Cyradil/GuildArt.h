#pragma once

#include "CoreMinimal.h"

class AHeir;
class FDeferredCleanupSlateBrush;
struct FHeirItem;

namespace GuildArt
{
using FImage = TSharedPtr<FDeferredCleanupSlateBrush>;
enum class EView { Full, Face, Portrait };
FImage Icon(const FString& Name);
FImage Weapon(int32 Held);
FImage Item(const FHeirItem& Item, int32 Body);
/** A model from Content/Voxels/Props. Roll tips long things over so they fill the tile. */
FImage Prop(const FString& Name, float Roll=0);
/** One of the village's own goods, by Briar::EKind. */
FImage Good(int32 Kind);
FImage Character(AHeir& Hero, EView View, float Degrees, bool WaitForTextures=false);
}
