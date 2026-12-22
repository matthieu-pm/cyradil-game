#pragma once

#include "CoreMinimal.h"

class SButton;
class SWidget;

/** Finds a button by the name on it, so a scripted run can press it. */
TSharedPtr<SButton> FindControl(const TSharedRef<SWidget>& Root, FName Name);
