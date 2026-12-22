#include "Cyradil.h"
#include "GuildLayout.h"
#include "Engine/Texture2D.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Creatures.h"
#include "WideWorld.h"

void ACyradilController::ToggleWorldMap()
{
    if (bWorldMap) { ClosePanels(); return; }
    if (Town || !Hero || Hero->bCreating || Dying>0 || Busy() || Target.Impact>0) return;
    bWorldMap=true;
    Hero->GetCharacterMovement()->StopMovementImmediately();
    if (Wide && Wide->Abroad()) Wide->ShowChart();
    else ShowValeMap(InTheWild() ? LastPlace : 0);
}

void ACyradilController::ShowValeMap(int32 Selected)
{
    using namespace Guild;
    // The chart covers 624 m from east to west at 1300 pixels, centred a little northwest of the well.
    constexpr float Left=24, Top=70, Width=689, Tall=477, Ratio=Width/1300, Pixels=2.0833f*Ratio*.01f;
    auto Project=[=](FVector At) {
        return FVector2D(Left+Width/2+(At.Y+12000)*Pixels,Top+Tall/2-(At.X-2400)*Pixels);
    };
    FLayout UI;
    UI.Panel(0,0,970,636,TEXT("Briarwell and the western vale"));
    UI.Button(910,14,42,38,TEXT("X"),[this]{ClosePanels();});
    UI.Button(18,14,150,38,TEXT("World map"),[this]{Wide->ShowChart();});
    UI.Box(Left-4,Top-4,Width+8,Tall+8,Brass);
    UI.Art(Left,Top,Width,Tall,GuildArt::Icon(TEXT("vale")));
    auto Dot=[&](FVector2D At,float Size,FLinearColor Tint) {
        UI.Box(At.X-Size/2-2,At.Y-Size/2-2,Size+4,Size+4,Edge);
        UI.Box(At.X-Size/2,At.Y-Size/2,Size,Size,Tint);
    };
    for (int32 I=0; I<Places.Num(); ++I)
    {
        const auto P=Project(Places[I].At);
        Dot(P,I==Selected ? 9 : 6,I==Selected ? Gold : Paper);
        UI.Hit(P.X-10,P.Y-10,20,20,[this,I]{ShowValeMap(I);},Places[I].Name);
    }
    for (int32 I=0; I<Recruit::Count; ++I)
        if (const auto* Camp=FindSpot(TEXT("recruit"),UTF8_TO_TCHAR(Recruit::Band[I].Look)); Camp && !Look->Village.Band.Joined[I])
            Dot(Project(Camp->At)+FVector2D(9,-9),6,Color(0x359eff));
    if (Look->Village.State.Restored(Briar::Watchtower))
        for (const auto& Den : Dens)
            if (!Den.bInside && Den.Empty<=0 && Beast::Species[Den.Species].Rank!=Beast::Common)
                Dot(Project(Den.At-Square)+FVector2D(-9,-9),7,Color(0xf14354));
    int32 Number=0;
    for (const auto& Q : Look->Village.Board.Slot)
    {
        if (!Q.Kind || Q.State==Quest::Open) continue;
        ++Number;
        FVector At;
        if (InOven() || !QuestPoint(Q,At)) continue;
        const auto P=Project(At-Square)+FVector2D(0,14);
        Dot(P,15,QuestReady(Q) ? Color(0x2f7a4d) : Color(0x894627));
        UI.Text(P.X-9,P.Y-10,18,20,FString::FromInt(Number),12,Gold);
    }
    const auto Cursor=Project(RoomIndex==INDEX_NONE && !Wide->Abroad() ? Hero->GetActorLocation()-Square : InOven() ? OvenDoor : Doorsteps[0]);
    UI.Box(Cursor.X-9,Cursor.Y-2,18,4,Color(0xe2301c));
    UI.Box(Cursor.X-2,Cursor.Y-9,4,18,Color(0xe2301c));
    if (Places.IsValidIndex(Selected))
    {
        const auto P=Project(Places[Selected].At);
        const float X=FMath::Clamp(float(P.X)-90,Left+4,Left+Width-184);
        const float Y=P.Y<Top+60 ? P.Y+12 : P.Y-40;
        UI.Box(X,Y,180,26,Edge);
        UI.Text(X+3,Y,174,26,Places[Selected].Name,15,Gold);
    }
    for (int32 I=0; I<Places.Num(); ++I)
    {
        const float Y=70+I*28;
        UI.Button(724,Y,166,26,Places[I].Name,[this,I]{ShowValeMap(I);},I==Selected);
        UI.Text(893,Y,58,25,TEXT("Lv. ")+Places[I].Levels,14,I==Selected ? Gold : Paper);
    }
    UI.Text(24,553,922,28,TEXT("Red cross   You        Blue   Someone who may join        Numbers   Your missions")+
        FString(Look->Village.State.Restored(Briar::Watchtower) ? TEXT("        Red   Elite beasts") : TEXT("")),15,Soft);
    UI.Text(24,583,922,33,TEXT("Select a place to highlight it.      M or Esc    Close map"),16,Soft);
    ShowPanel(UI.Fit(970,636));
}
