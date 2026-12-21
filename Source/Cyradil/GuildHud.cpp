#include "Cyradil.h"
#include "GuildLayout.h"
#include "SpellIcon.h"
#include "WildWolf.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "ProceduralMeshComponent.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"

class SGuildMarkers : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SGuildMarkers) {}
    SLATE_END_ARGS()
    void Construct(const FArguments&,ACyradilController* Owner)
    {
        Player = Owner;
        SetVisibility(EVisibility::HitTestInvisible);
        ForceVolatile(true);
        for (const TCHAR* Name : {TEXT("heart"),TEXT("mana"),TEXT("stamina"),TEXT("book"),
            TEXT("potion"),TEXT("bag"),TEXT("wing"),TEXT("wingR")})
            Art.Add(Name,GuildArt::Icon(Name));
        Art.Add(TEXT("weapon"),GuildArt::Weapon(Owner->Look->Held));
        Art.Add(TEXT("portrait"),GuildArt::Icon(TEXT("SK_")+Owner->Look->OutfitModel()));
        RegisterActiveTimer(0,Guild::AfterDress([this] {
            if (!Player.IsValid() || !Player->Hero) return true;
            auto Portrait = GuildArt::Character(*Player->Hero,GuildArt::EView::Portrait,13);
            if (!Portrait) return false;
            Art[TEXT("portrait")] = Portrait;
            return true;
        }));
    }
    FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
    int32 OnPaint(const FPaintArgs&,const FGeometry& Bounds,const FSlateRect&,FSlateWindowElementList& Out,
        int32 Layer,const FWidgetStyle&,bool) const override
    {
        using namespace Guild;
        const auto* P = Player.Get();
        if (!P || !P->Hero || !P->Look) return Layer;
        const auto& Heir = *P->Look;
        const float Scale = FMath::Clamp(Bounds.GetLocalSize().Y/750.f,.8f,1.25f);
        const auto Geo = Bounds.MakeChild(Bounds.GetLocalSize()/Scale,FSlateLayoutTransform(Scale));
        const auto Size = Geo.GetLocalSize();
        const float W=Size.X, H=Size.Y;
        const auto Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
        const auto* White = FCoreStyle::Get().GetBrush("WhiteBrush");
        auto Rect = [&](float X,float Y,float Width,float Height) {
            return Geo.ToPaintGeometry(FVector2f(Width,Height),FSlateLayoutTransform(FVector2f(FMath::RoundToFloat(X),FMath::RoundToFloat(Y))));
        };
        auto Box = [&](float X,float Y,float Width,float Height,FLinearColor Tint) {
            if (Width>0 && Height>0) FSlateDrawElement::MakeBox(Out,++Layer,Rect(X,Y,Width,Height),White,ESlateDrawEffect::None,Tint);
        };
        auto Image = [&](FName Name,float X,float Y,float Width,float Height) {
            const auto& Brush = Art.FindChecked(Name);
            if (Brush) FSlateDrawElement::MakeBox(Out,++Layer,Rect(X,Y,Width,Height),Brush->GetSlateBrush());
        };
        auto Label = [&](const FString& Text,float X,float Y,float Pixels,FLinearColor Tint,float Limit = 0.f) {
            auto Style = Font(Pixels);
            auto Extent = Measure->Measure(Text,Style);
            if (Limit>0 && Extent.X>Limit)
            {
                Style = Font(Pixels*Limit/Extent.X);
                Extent = Measure->Measure(Text,Style);
            }
            X-=Extent.X*.5f;
            Y-=Extent.Y*.5f;
            for (const auto& Shift : {FVector2f(-1,0),FVector2f(1,0),FVector2f(0,-1),FVector2f(0,2),FVector2f(0,0)})
                FSlateDrawElement::MakeText(Out,++Layer,Rect(X+Shift.X,Y+Shift.Y,Extent.X,Extent.Y),
                    Text,Style,ESlateDrawEffect::None,Shift.IsZero() ? Tint : Edge);
        };
        auto Frame = [&](float X,float Y,float Width,float Height,FLinearColor Border,FLinearColor Fill) {
            Box(X+3,Y,Width-6,Height,Edge);
            Box(X,Y+3,Width,Height-6,Edge);
            Box(X+2,Y+2,Width-4,Height-5,Border);
            Box(X+3,Y+4,Width-6,Height-8,Color(0x7d4032));
            Box(X+5,Y+5,Width-10,Height-12,Fill);
            Box(X+6,Y+2,Width-12,1,Gold);
        };
        auto Bar = [&](float X,float Y,float Width,float Height,float Fraction,FLinearColor Tint) {
            const float Fill = (Width-4)*FMath::Clamp(Fraction,0.f,1.f);
            Box(X,Y,Width,Height,Edge);
            Box(X+2,Y+2,Fill,Height-4,Tint);
            Box(X+2,Y+2,Fill,1,FLinearColor(1,1,1,.42f));
            Box(X+2,Y+Height-4,Fill,2,FLinearColor(.01f,.01f,.03f,.28f));
        };
        int32 ScreenX, ScreenY;
        P->GetViewportSize(ScreenX,ScreenY);
        auto Project = [&](const FVector& World,FVector2D& At) {
            if (!ScreenX || !ScreenY || !P->ProjectWorldLocationToScreen(World,At,true)) return false;
            At.X *= W/ScreenX;
            At.Y *= H/ScreenY;
            return At.X>0 && At.Y>-55 && At.X<W && At.Y<H;
        };
        auto Overhead = [&](FVector World,const FString& Name,int32 Level,int32 Current,int32 Max,FLinearColor Tint,bool Elite=false) {
            FVector2D At;
            if (Current<=0 || !Project(World,At)) return;
            const float Width = Elite ? 124 : 102;
            float X = FMath::Clamp(float(At.X)-Width/2,1.f,W-Width-1);
            float Y = FMath::Max(23.f,float(At.Y)-12);
            const float BelowPortrait = Heir.Burdened() ? 162.f : 139.f;
            if (X<265 && Y<BelowPortrait)
            {
                if (265-X < BelowPortrait-Y) X = 265;
                else Y = BelowPortrait;
            }
            const auto Title = Level>0 ? FString::Printf(TEXT("%s  Lv.%d"),*Name,Level) : Name;
            Label(Title,X+Width/2,Y-10,13,Elite ? Gold : Paper,Width-2);
            Box(X-1,Y-1,Width+2,12,Elite ? Gold : Brass);
            Bar(X,Y,Width,10,float(Current)/Max,Tint);
            for (int32 I=1; I<5; ++I) Box(X+I*Width/5,Y+2,1,6,FLinearColor(0,0,0,.4f));
        };
        const auto Blood = Color(0xf14354);
        if (P->RoomIndex==0)
        {
            for (const auto& Enemy : P->Goblins)
            {
                const auto& Foe = Enemy.Fighter;
                const bool Elite = Foe.Kind==Goblin::EKind::Knuckle;
                Overhead(Enemy.Position()+FVector(0,0,Elite?184:151),Enemy.Name,Foe.Attributes.Level,
                    Foe.Health,Foe.Attributes.Health,Blood,Elite);
            }
            if (P->Target.Health<100)
                Overhead(P->Dummy->GetComponentLocation()+FVector(0,0,210),TEXT("Training dummy"),0,P->Target.Health,100,Blood);
        }
        else if (P->RoomIndex==INDEX_NONE)
        {
            for (const auto& Wolf : P->Pack)
            {
                if (!Wolf->CanSee(P->Hero)) continue;
                const bool Elite = Wolf->Rank==Wolves::ERank::Elite;
                const auto& Combat = Wolf->Combat;
                Overhead(Wolf->GetActorLocation()+FVector(0,0,98),Elite ? TEXT("Alpha wolf") : TEXT("Wolf"),
                    Combat.Stats.Level,Combat.Health,Combat.Stats.Health,Blood,Elite);
            }
        }
        if (P->RoomIndex==INDEX_NONE || P->RoomIndex==0)
        {
            TArray<FVector2D,TInlineAllocator<12>> Names;
            for (int32 I=0; I<P->Walkers.Num(); ++I)
            {
                const auto At=P->Walkers[I]->GetActorLocation();
                if (FVector::Dist2D(At,P->Hero->GetActorLocation())>550) continue;
                const int Id=P->WalkerIds[I];
                FVector2D Point;
                if (!Project(At+FVector(0,0,148),Point)) continue;
                if (Names.ContainsByPredicate([&](FVector2D N){
                    return FMath::Abs(N.X-Point.X)<105 && FMath::Abs(N.Y-Point.Y)<24;
                })) continue;
                Names.Add(Point);
                Label(P->WorkerName(Id),Point.X,Point.Y,14,Id<Briar::Members ? Green : Gold,100);
            }
        }
        if (P->RoomIndex==INDEX_NONE)
        {
            for (int32 I=0; I<P->Family.Num(); ++I)
            {
                if (!P->NameVisible(I)) continue;
                const auto State = P->Family[I]->Allegiance;
                const auto Tint = State==AHeir::EAllegiance::Recruited ? Color(0x55cc71) :
                    State==AHeir::EAllegiance::Recruitable ? Color(0x359eff) : Color(0xffcd48);
                Overhead(P->Family[I]->GetActorLocation()+FVector(0,0,132),P->ResidentName(I),0,100,100,Tint);
            }
        }
        Frame(22,20,236,92,Brass,Face);
        Frame(18,18,78,94,Gold,Color(0xac573e));
        Image(TEXT("portrait"),24,24,66,73);
        Frame(34,93,47,22,Gold,Edge);
        Label(FString::Printf(TEXT("Lv. %d"),Heir.Level),57,103,12,Gold);
        Label(Heir.HeirName,140,36,16,Gold,82);
        const float XP = Heir.Level>=Training::MaxLevel ? 1.f : float(Heir.Xp)/Training::XpToNext(Heir.Level);
        Label(TEXT("XP"),191,37,10,Gold);
        Bar(202,32,46,9,XP,Gold);
        auto Meter = [&](int32 Y,const TCHAR* Id,float Current,int32 Max,FLinearColor Tint) {
            Image(Id,99,Y,16,16);
            Bar(118,Y,130,16,Current/Max,Tint);
            for (int32 I=1; I<10; ++I) Box(120+I*12.6f,Y+2,1,12,FLinearColor(0,0,0,.24f));
            Label(FString::Printf(TEXT("%d / %d"),FMath::FloorToInt(Current),Max),183,Y+7,11,Paper);
        };
        Meter(48,TEXT("heart"),P->Health,Heir.Effective().MaxHealth(),Blood);
        Meter(66,TEXT("mana"),P->Resources.Mana,100,Color(0x298af5));
        Meter(84,TEXT("stamina"),P->Resources.Stamina,100,Color(0x55cc71));
        if (Heir.Burdened()) Label(TEXT("Over-encumbered"),135,128,14,Red);
        if (!P->Town && !P->Busy())
        {
            float Y=46;
            auto Track=[&](const FString& Text,FLinearColor Tint){
                Label(Text,W-139,Y,16,Tint,230);
                Y+=25;
            };
            const auto& G=Heir.Village.State;
            if (G.Kills>=0) Track(FString::Printf(TEXT("North hunt    %d / 3"),G.Kills),Gold);
            if (G.Supplies>=0) Track(FString::Printf(TEXT("Supply   %s    %d / 4"),UTF8_TO_TCHAR(Briar::Goods[G.Order()]),G.Progress(false)),Gold);
            for (int Id : Heir.Party) Track(P->WorkerName(Id),Green);
        }
        if (P->Busy() && P->Speaker==INDEX_NONE) return Layer;
        const float CX=W*.5f;
        const float Dock=H-82;
        if (P->Speaker!=INDEX_NONE)
        {
            Frame(CX-339,H-155,678,130,Brass,Face);
            Label(P->SpeakerName(),CX,H-129,19,Gold);
            Label(P->Dialogue(),CX,H-91,17,Paper,634);
            Label(P->Reply(),CX,H-52,14,Gold);
            return Layer;
        }
        Frame(CX-247,Dock,494,68,Brass,Color(0x543036));
        Image(TEXT("wing"),CX-276,Dock+19,40,20);
        Image(TEXT("wingR"),CX+236,Dock+19,40,20);
        auto Tile = [&](float X,const TCHAR* Id,const TCHAR* Key,float Side,FLinearColor Tint) {
            const float Y = Dock+32-Side/2;
            Frame(X,Y,Side,Side+3,Gold,Tint);
            Image(Id,X+6,Y+6,Side-12,Side-12);
            const float Half = FCString::Strlen(Key)>1 ? 21 : 10;
            Box(X+Side/2-Half,Y+Side-7,Half*2,16,Gold);
            Box(X+Side/2-Half+1,Y+Side-6,Half*2-2,14,Edge);
            Label(Key,X+Side/2,Y+Side,11,Gold);
        };
        Tile(CX-238,TEXT("book"),TEXT("C"),42,Face);
        Tile(CX-189,TEXT("weapon"),TEXT("Space"),49,Color(0x273440));
        Tile(CX-135,TEXT("book"),TEXT("K"),49,Face);
        for (int32 Key=0; Key<Spells::Slots; ++Key)
        {
            const float X = CX-81+54*Key;
            const int32 Id = Heir.BoundSpell(Key);
            const auto& Spell = Spells::Book[Heir.Job][Id];
            const auto Tint = Color(Spell.Color);
            Frame(X,Dock+8,49,52,Gold,FMath::Lerp(Edge,Tint,.18f));
            const auto Icon = Geo.MakeChild(FVector2f(36,36),FSlateLayoutTransform(FVector2f(X+6,Dock+14)));
            Layer = SSpellIcon::DrawGlyph(Icon,Out,Layer+1,Spells::Glyphs[Heir.Job][Id],Tint,36);
            const float Left = P->Resources.Cooldown[Heir.Job][Id];
            const bool Locked = !Spells::Available(Id,Heir.Level);
            const float Pool = Spells::Magic(Heir.Job) ? P->Resources.Mana : P->Resources.Stamina;
            if (Locked || Left>0 || Pool<Spell.Cost())
            {
                Box(X+5,Dock+13,39,39,FLinearColor(.01f,.01f,.02f,.72f));
                const FString Text = Locked ? FString::Printf(TEXT("Lv %d"),Spells::Levels[Id]) :
                    Left>0 ? FString::FromInt(FMath::CeilToInt(Left)) : FString::FromInt(Spell.Cost());
                Label(Text,X+24,Dock+30,15,!Locked && Left<=0 ? Red : Paper,36);
            }
            Box(X+14,Dock+50,21,16,Gold);
            Box(X+15,Dock+51,19,14,Edge);
            Label(FString::FromInt(Key+1),X+24,Dock+57,11,Gold);
        }
        Tile(CX+194,TEXT("potion"),TEXT("Q"),42,Color(0x502436));
        Tile(W-68,TEXT("bag"),TEXT("I"),44,Color(0x493037));
        Label(FString::FromInt(Heir.Count(Loot::Potion,Loot::Minor)+Heir.Count(Loot::Potion,Loot::Greater)),CX+231,Dock+46,13,Paper);
        if (P->PotionTime>0) Label(FString::FromInt(FMath::CeilToInt(P->PotionTime)),CX+215,Dock+28,17,Paper);
        if (P->Target.Recovery>0 || !P->Resources.Ready(Heir.Held))
            Box(CX-184,Dock+12,39,36,FLinearColor(.01f,.01f,.02f,.58f));
        const int32 Bag = P->NearbyBag(), Person = P->NearbyVillager(), Door = P->NearbyDoor();
        FString Message = P->Prompt();
        FVector2D Pos(CX,Dock-31);
        bool Practice = false;
        FVector2D Point;
        if (Bag!=INDEX_NONE && Project(P->Bags[Bag].Position+FVector(0,0,90),Point)) Pos = Point;
        else if (Person!=INDEX_NONE && Door==INDEX_NONE && Project(P->Family[Person]->GetActorLocation()+FVector(0,0,132),Point))
            Pos = Point-FVector2D(0,62);
        if (P->RoomIndex==0 && Message.IsEmpty() && P->Target.Reset<=0 &&
            FVector::Dist2D(P->Hero->GetActorLocation(),P->Dummy->GetComponentLocation())<=Heir.Gear().Skill.Reach && P->ClosestTarget()==INDEX_NONE &&
            Project(P->Dummy->GetComponentLocation()+FVector(0,0,202),Point))
        {
            Pos = Point;
            Pos.Y-=P->Target.Health<100 ? 70 : 42;
            Message = TEXT("Space   Practice attack");
            Practice = true;
        }
        if (Practice || Message.StartsWith(TEXT("E   ")))
        {
            const float Width = Measure->Measure(Message,Font(14)).X+30;
            if (Pos.Y<24 || (Pos.X-Width/2<265 && Pos.Y<160)) Pos = FVector2D(CX,Dock-31);
            const float X = FMath::Clamp(float(Pos.X),Width/2+5,W-Width/2-5);
            const float Y = FMath::Clamp(float(Pos.Y),30.f,Dock-25);
            Frame(X-Width/2,Y-19,Width,40,Brass,Face);
            Label(Message,X,Y,14,Gold);
        }
        else if (P->Upstairs() || Message.StartsWith(TEXT("Building plot")))
            Label(Message,CX,Dock-30,14,Gold);
        if (P->NoticeTime>0 || P->NoteTime>0)
            Label(P->NoticeTime>0 ? P->Notice : P->CombatNote,CX,Dock-67,17,Gold,W-50);
        return Layer;
    }
private:
    TWeakObjectPtr<ACyradilController> Player;
    TMap<FName,GuildArt::FImage> Art;
};

TSharedRef<SWidget> ACyradilController::Hud()
{
    return SNew(SGuildMarkers,this);
}
