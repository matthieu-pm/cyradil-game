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
FImage Character(AHeir& Hero, EView View, float Degrees, bool WaitForTextures=false);
}
