#pragma once

#include "Spells/Glyphs.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"
#include "Styling/CoreStyle.h"

class SSpellIcon : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SSpellIcon) {}
        SLATE_ARGUMENT(int32, Job)
        SLATE_ARGUMENT(int32, SpellId)
        SLATE_ARGUMENT(FLinearColor, Tint)
        SLATE_ARGUMENT(float, Size)
    SLATE_END_ARGS()

    void Construct(const FArguments& Args)
    {
        Glyph = &Spells::Glyphs[Args._Job][Args._SpellId];
        Tint = Args._Tint;
        Size = Args._Size;
    }

    FVector2D ComputeDesiredSize(float) const override { return FVector2D(Size,Size); }

    int32 OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Out,
                  int32 Layer, const FWidgetStyle&, bool) const override
    {
        return DrawGlyph(G,Out,Layer,*Glyph,Tint,Size);
    }

    static int32 DrawGlyph(const FGeometry& G,FSlateWindowElementList& Out,int32 Layer,
                           const Spells::FGlyph& Icon,FLinearColor ColorTint,float Width)
    {
        constexpr int32 Side = Spells::FGlyph::Side;
        const float Step = Width/(Side+2);
        const auto* Brush = FCoreStyle::Get().GetBrush("WhiteBrush");
        const float Light = ColorTint.GetLuminance() < .05f ? .055f : .65f;
        const FLinearColor Highlight = FMath::Lerp(ColorTint,FLinearColor(1,1,1,ColorTint.A),Light);
        const FLinearColor Shadow(ColorTint.R*.35f,ColorTint.G*.35f,ColorTint.B*.35f,ColorTint.A);
        for (int32 Y = 0; Y < Side; ++Y)
        {
            const auto& Row = Icon.Rows[Y];
            for (int32 X = 0; X < Side; )
            {
                const int32 Start = X;
                const char Pixel = Row[X++];
                while (X < Side && Row[X] == Pixel) ++X;
                if (Pixel == '.') continue;
                const auto& Color = Pixel == '+' ? Highlight : Pixel == 'o' ? Shadow : ColorTint;
                const FVector2f P((Start+1)*Step,(Y+1)*Step);
                const FVector2f Extent((X-Start)*Step,Step);
                const auto Tile = G.ToPaintGeometry(Extent,FSlateLayoutTransform(P));
                FSlateDrawElement::MakeBox(Out,Layer,Tile,Brush,ESlateDrawEffect::None,Color);
            }
        }
        return Layer;
    }
private:
    const Spells::FGlyph* Glyph = nullptr;
    FLinearColor Tint;
    float Size = 0;
};
