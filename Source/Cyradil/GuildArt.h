#pragma once

#include "CoreMinimal.h"

class UHeirSave;
class FDeferredCleanupSlateBrush;
struct FHeirItem;

namespace GuildArt
{
using FImage = TSharedPtr<FDeferredCleanupSlateBrush>;
enum class EView { Full, Face, Portrait, Swatch };
FImage Icon(const FString& Name);
FImage Weapon(int32 Held);
FImage Item(const FHeirItem& Item, int32 Body);
FImage Character(const UHeirSave& Look, EView View, float Degrees, int32 Race = -1, int32 Hair = -1);
}
