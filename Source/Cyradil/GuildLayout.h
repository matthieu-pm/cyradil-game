#pragma once

#include "GuildArt.h"
#include "Slate/DeferredCleanupSlateBrush.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SConstraintCanvas.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Text/STextBlock.h"

namespace Guild
{
inline constexpr const TCHAR* Classes[] = {TEXT("Mage"),TEXT("Warrior"),TEXT("Priest"),TEXT("Assassin"),TEXT("Archer")};
inline FLinearColor Color(uint32 RGB)
{
    return FLinearColor::FromSRGBColor(FColor(RGB>>16,RGB>>8,RGB));
}
inline const auto Edge = Color(0x100e20);
inline const auto Face = Color(0x232339);
inline const auto Paper = Color(0xfff6de);
inline const auto Gold = Color(0xffdf8f);
inline const auto Brass = Color(0xb67848);
inline const auto Soft = Color(0xc9bfd4);
inline const auto Red = Color(0xff8581);
inline const auto Green = Color(0x79ffa6);

TSharedRef<SWidget> Figure(AHeir* Hero,float* Degrees,GuildArt::EView View);

// A freshly dressed skeletal mesh needs a frame to pose and another to stream its materials.
inline FWidgetActiveTimerDelegate AfterDress(TFunction<bool()> Draw)
{
    return FWidgetActiveTimerDelegate::CreateLambda([Draw=MoveTemp(Draw),Frame=GFrameCounter,First=true,Elapsed=0.f]
        (double,float Delta) mutable {
        if (IsEngineExitRequested()) return EActiveTimerReturnType::Stop;
        if (GFrameCounter-Frame<2) return EActiveTimerReturnType::Continue;
        Elapsed+=Delta;
        if (First || Elapsed>.3f)
        {
            // A cold shader cache can outlast the first two captures.
            if (!Draw() && Elapsed<5.f) return EActiveTimerReturnType::Continue;
            First=false;
        }
        return Elapsed>.3f ? EActiveTimerReturnType::Stop : EActiveTimerReturnType::Continue;
    });
}

inline FSlateFontInfo Font(float Size)
{
    if (Size<22) return FCoreStyle::GetDefaultFontStyle("Regular",Size*.78f);
    static const auto Heading = MakeShared<FCompositeFont>(FName("Regular"),
        FPaths::ProjectContentDir()/TEXT("Guildkeeper/AlegreyaSC-Bold.ttf"),EFontHinting::Auto,EFontLoadingPolicy::LazyLoad);
    return FSlateFontInfo(Heading,Size*.84f);
}

struct FLayout
{
    TSharedRef<SConstraintCanvas> Canvas = SNew(SConstraintCanvas);
    void Put(float X,float Y,float W,float H,TSharedRef<SWidget> Child)
    {
        Canvas->AddSlot().Anchors(FAnchors(0,0)).Alignment(FVector2D::ZeroVector).Offset(FMargin(X,Y,W,H))[Child];
    }
    void Box(float X,float Y,float W,float H,FLinearColor Tint)
    {
        Put(X,Y,W,H,SNew(SImage).Image(FCoreStyle::Get().GetBrush("WhiteBrush")).ColorAndOpacity(Tint)
            .Visibility(EVisibility::HitTestInvisible));
    }
    void Art(float X,float Y,float W,float H,GuildArt::FImage Brush,FLinearColor Tint = FLinearColor::White)
    {
        if (Brush) Put(X,Y,W,H,SNew(SImage).Image_Lambda([Brush]{ return Brush->GetSlateBrush(); })
            .ColorAndOpacity(Tint).Visibility(EVisibility::HitTestInvisible));
    }
    void Icon(float X,float Y,float Size,const FString& Name)
    {
        Art(X,Y,Size,Size,GuildArt::Icon(Name));
    }
    void Text(float X,float Y,float W,float H,const FString& Value,float Size=16,FLinearColor Tint=Paper,
        EHorizontalAlignment Align=HAlign_Center)
    {
        Put(X,Y,W,H,SNew(SBox).VAlign(VAlign_Center).HAlign(Align).Visibility(EVisibility::HitTestInvisible)
            [SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
                [SNew(STextBlock).Text(FText::FromString(Value)).Font(Font(Size)).ColorAndOpacity(Tint)
                    .ShadowOffset(Tint.GetLuminance()<.2f ? FVector2D::ZeroVector : FVector2D(0,1)).ShadowColorAndOpacity(Edge)]]);
    }
    void Live(float X,float Y,float W,float H,TFunction<FString()> Value,float Size=16,FLinearColor Tint=Paper)
    {
        Put(X,Y,W,H,SNew(SBox).VAlign(VAlign_Center).HAlign(HAlign_Center).Visibility(EVisibility::HitTestInvisible)
            [SNew(STextBlock).Font(Font(Size)).ColorAndOpacity(Tint).Text_Lambda([Value]{return FText::FromString(Value());})
                .ShadowOffset(FVector2D(0,2)).ShadowColorAndOpacity(Edge)]);
    }
    void Plate(float X,float Y,float W,float H,FLinearColor Fill=Face,bool Bright=false)
    {
        Box(X+4,Y,W-8,H,Edge);
        Box(X,Y+4,W,H-8,Edge);
        Box(X+4,Y+2,W-8,H-5,Bright ? Gold : Brass);
        Box(X+2,Y+4,W-4,H-9,Bright ? Gold : Brass);
        Box(X+4,Y+4,W-8,H-10,Fill);
        Box(X+5,Y+4,W-10,2,FLinearColor(1,1,1,.12f));
        Box(X+4,Y+H-8,W-8,3,Color(0x572e34));
    }
    void Panel(float X,float Y,float W,float H,const FString& Heading)
    {
        Plate(X,Y,W,H,Color(0x8c4937),true);
        Box(X+8,Y+8,W-16,H-18,Edge);
        Box(X+10,Y+10,W-20,H-22,Face);
        Box(X+10,Y+10,W-20,48,Color(0x4a2d3f));
        Box(X+10,Y+58,W-20,2,Brass);
        Text(X+15,Y+10,W-30,48,Heading,23,Gold);
    }
    void Hit(float X,float Y,float W,float H,TFunction<void()> Action,const FString& Tip={},FName Id=NAME_None)
    {
        static const FButtonStyle Style = [] {
            FButtonStyle Result;
            FSlateBrush Hover = *FCoreStyle::Get().GetBrush("WhiteBrush");
            Hover.TintColor = FLinearColor(1,.8f,.45f,.17f);
            Result.SetNormal(FSlateNoResource()).SetHovered(Hover).SetPressed(Hover);
            return Result;
        }();
        Put(X,Y,W,H,SNew(SButton).Tag(Id).ButtonStyle(&Style).IsFocusable(false).ToolTipText(FText::FromString(Tip))
            .OnClicked_Lambda([Action]{ Action(); return FReply::Handled(); }));
    }
    void Button(float X,float Y,float W,float H,const FString& Value,TFunction<void()> Action,bool Selected=false,bool Enabled=true)
    {
        Plate(X,Y,W,H,Selected ? Color(0x894627) : Color(0x322940),Selected);
        Text(X+3,Y,W-6,H-3,Value,H>48 ? 21 : 16,Selected ? Gold : Paper);
        if (Enabled) Hit(X,Y,W,H,Action,{},FName(*Value));
        else Box(X,Y,W,H,FLinearColor(.01f,.01f,.03f,.62f));
    }
    TSharedRef<SWidget> Fit(float W,float H)
    {
        return SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
            [SNew(SBox).WidthOverride(W).HeightOverride(H)[Canvas]];
    }
};
}
