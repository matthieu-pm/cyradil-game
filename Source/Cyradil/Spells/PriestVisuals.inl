void FSpellVisual::Priest()
{
    const FLinearColor Gold = RGB(0xffd65a), Holy = RGB(0xfff6d8), Feather = RGB(0xfffcf2), Dusk = RGB(0x4a2a55);
    const float Travel = .12f;

    /** A beam of light standing on Floor, Width half wide, at Age 0..1 of its life. */
    auto Pillar = [&](const FVector& Floor, float Width, float Height, const FLinearColor& Color, float Age)
    {
        if (!Live(Age)) return;
        const float W = Width*FMath::SmoothStep(0.f,.12f,Age)*(1-FMath::SmoothStep(.55f,1.f,Age))+.5f;
        TArray<FVector, TInlineAllocator<2>> Beam = {Floor+Z*Height,Floor};
        Path(Look(Stroke,Color,Age,1,{.3f,0}),Beam,[W](float T) { return W*(.55f+.45f*T); });
        Path(Look(GlowStroke,Color,Age),Beam,[W](float) { return W*2.6f; },true);
    };
    /** A healing cross Size tall, as two short bars. */
    auto Plus = [&](const FVector& At, float Size, const FLinearColor& Color, float Opacity)
    {
        if (Opacity<=0 || Size<=1) return;
        const float W = Size*.32f;
        TArray<FVector, TInlineAllocator<2>> Bar = {At+Z*Size,At-Z*Size};
        Path(Look(Stroke,Color,0,Opacity,{.3f,0}),Bar,[W](float) { return W; });
        Bar = {At+Right*Size,At-Right*Size};
        Path(Look(Stroke,Color,0,Opacity,{.3f,0}),Bar,[W](float) { return W; });
    };
    /** A chain of round links From → To, the first Grow of it drawn. */
    auto Chain = [&](const FVector& From, const FVector& To, float Link, const FLinearColor& Color, float Grow, float Opacity)
    {
        const FVector Axis = To-From;
        const float Length = Axis.Size();
        if (Length<1 || Grow<=0) return;
        const FVector Dir = Axis/Length;
        const FVector Side = FVector::CrossProduct(Dir,Z).GetSafeNormal();
        const int32 Links = FMath::Max(2,int32(Length/(Link*1.5f)));
        for (int32 I=0; I<Links*FMath::Min(1.f,Grow); ++I)
        {
            const FVector P = From+Axis*((I+.5f)/Links)+Z*(FMath::Sin(I*.9f+Clock*8)*Link*.3f);
            Arc(Look(Stroke,Color,0,Opacity,{.3f,0}),P,Dir,I%2 ? Z : Side,Link,0,330,Link*.42f);
        }
    };
    /** A see-through ward: a wall with a pointed roof, Radius wide, at Age 0..1 of its life. */
    auto Dome = [&](const FVector& Floor, float Radius, const FLinearColor& Color, float Age, float Bands)
    {
        if (!Live(Age)) return;
        const float Grow = 1-FMath::Square(1-FMath::Min(1.f,Age/.2f));
        const float Fade = 1-FMath::SmoothStep(.7f,1.f,Age);
        FLook L = Look(SpellFx::Funnel,Color,Age,Fade,{Bands,0});
        L.Seed = .18f;
        L.Color.A = .22f;
        Ring(L,Lift(Floor,1),Radius*Grow,Radius*.92f*Grow,Radius*.55f*Grow,28,Clock*.15f,1,.3f);
        Ring(L,Lift(Floor,1)+Z*(Radius*.5f*Grow),Radius*.92f*Grow,Radius*.12f*Grow,Radius*.5f*Grow,28,-Clock*.15f,1,-.3f);
    };

    switch (Id)
    {
    case 0: // First Light: a ray of dawn darts from the staff and a sunbeam marks the target.
    {
        if (Charging)
        {
            Gather(Tip,34*K,C,6);
            Sigil(Foot,(55+10*Rank)*K,Gold,Q*.25f,6,6,Q*2);
            Halo(Tip,40*K*Q,Gold);
            break;
        }
        const bool Line = R.Shape==Spells::Line;
        const FVector End = Line ? O+D*R.Reach+Z*10 : H;
        const float A = After(0,.3f);
        if (Live(A)) Streak(Look(Stroke,Gold,A,1-A,{1,0}),FMath::Lerp(Tip,End,FMath::SmoothStep(.2f,1.f,A)),Fly(Tip,End,0,Travel),(8+2*Rank)*K);
        const int32 Beams = Line ? 4 : 1;
        for (int32 I=0; I<Beams; ++I)
        {
            const FVector Floor = Line ? FMath::Lerp(Foot,FVector(End.X,End.Y,Foot.Z),(I+1.f)/Beams) : HitFoot;
            Pillar(Floor,(12+3*Rank)*K,320,C,After(Travel+I*.04f,.7f));
            Ripple(Floor,(55+10*Rank)*K,C,Travel+I*.04f,.5f,8);
        }
        Sigil(HitFoot,(60+10*Rank)*K,Gold,After(Travel,1.1f),6,6,S*1.5f);
        Flash(End,90*K,C,Travel,4);
        Spray(End,Holy,{.Style = Glint,.Count = 6+2*Rank,.Start = Travel,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 120,
                        .Gravity = FVector(0,0,60),.Radius = 30,.Size = 16,.bLight = true});
        break;
    }
    case 1: // Prayer of Dawn: a mint dawn rises round the caster and lifts healing light.
    {
        if (Charging)
        {
            Sigil(Foot,(90+15*Rank)*K,C,Q*.25f,4,8,Q);
            Spray(Foot,C,{.Style = Glint,.Count = 6,.Life = .6f,.MinSpeed = 60,.MaxSpeed = 120,.Spread = 10,.Gravity = FVector::ZeroVector,
                          .Radius = 70,.Size = 12,.bLoop = true,.bLight = true});
            break;
        }
        const float A = After(0,1.15f);
        Sigil(Foot,(95+15*Rank)*K,C,.25f+.75f*A,4,8,1+S);
        Funnel(Foot,60*K,75*K,190*K,C,After(0,1.f),4,.5f,1.2f,.18f,0,.3f,.9f,.25f,.8f);
        Ripple(Foot,150*K,C,0,.6f,10);
        for (int32 I=0; I<4+Rank; ++I)
        {
            const float T = After(.05f+I*.09f,.7f);
            if (!Live(T)) continue;
            const FVector P = O+Rad(I*137.5f)*(40+I%3*15)+Z*(-20+130*T);
            Plus(P,(9+I%2*3)*K,I%2 ? Holy : C,1-FMath::SmoothStep(.6f,1.f,T));
        }
        Halo(O,110*K,C,1-A);
        Spray(Foot,C,{.Style = Leaf,.Count = 6+2*Rank,.Life = 1.f,.Window = .3f,.MinSpeed = 60,.MaxSpeed = 140,.Spread = 25,
                      .Gravity = FVector(0,0,30),.Damping = 40,.Radius = 60,.Size = 8});
        break;
    }
    case 2: // Blinding Halo: a halo over the head flares and a ring of light blinds all around.
    {
        const FVector Head = O+Z*95;
        if (Charging)
        {
            Arc(Look(Stroke,Gold,0,1,{.3f,0}),Head,D,Y,(22+8*Q)*K,Clock*300,330,(3+3*Q)*K,true);
            Gather(Head,30*K,C,6);
            break;
        }
        const float A = After(0,.6f);
        if (Live(A)) Arc(Look(Stroke,Gold,A,1-A,{.3f,0}),Head+Z*20*A,D,Y,(30+40*A)*K,S*400,340,6*K*(1-A),true);
        Crown(Foot,40*K,R.Reach,40*K,C,After(0,.55f),0,.1f,.5f);
        const int32 Rays = 10+2*Rank;
        for (int32 I=0; I<Rays; ++I)
        {
            const FVector Out = Rad(I*360.f/Rays);
            const float T = After(I%2*.03f,.45f);
            Wisp(O+Out*(30+R.Reach*FMath::Min(1.f,T*1.5f))-Z*30,Out,R.Reach*.5f,8*K,I%2 ? C : Gold,T);
        }
        Flash(O+Z*30,200*K,C,0,6,.3f);
        Ripple(Foot,R.Reach,Gold,.05f,.5f,Rays);
        Spray(O+Z*40,Holy,{.Style = Glint,.Count = 10+3*Rank,.Life = .8f,.MinSpeed = 200,.MaxSpeed = 380,.Gravity = FVector::ZeroVector,
                           .Damping = 250,.Size = 18,.bLight = true});
        break;
    }
    case 3: // Solar Flare: a little sun forms at the staff, falls and bursts in a corona of fire.
    {
        const FVector Sun = H+Z*(Charging ? 260 : 60);
        if (Charging)
        {
            Swirl(Tip,(45+25*Q)*K,C,At(Q),1,8,.8f,false,true);
            Sprite(Look(Blob,Gold,.2f,1,{0,1}),Tip,(8+16*Q)*K);
            for (int32 I=0; I<5; ++I) Fire(Tip+(Right*FMath::Cos(Clock*5+I*1.26f)+Up*FMath::Sin(Clock*5+I*1.26f))*30*K,8*K*Q,C,.2f);
            Halo(Tip,50*K*Q,C);
            break;
        }
        if (S<Travel)
        {
            const FVector P = Fly(Tip,H,0,Travel,120);
            Sprite(Look(Blob,Gold,.2f,1,{0,1}),P,18*K);
            Fire(P-Z*15,22*K,C,.1f);
        }
        Swirl(H,R.Spread*.8f,C,Travel,.5f,10,.3f);
        Splash(H,R.Spread*.6f,Gold,Travel,.35f,12);
        const int32 Count = 10+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float A = After(Travel+I%3*.03f,.8f);
            Fire(HitFoot+Rad(I*360.f/Count)*R.Spread*(.5f+.4f*FMath::Min(1.f,A*3)),(16+I%2*8)*K,I%2 ? C : Gold,A);
        }
        Cracks(HitFoot,R.Spread*.9f,C,Travel,1.f,10,.25f);
        Flash(Sun,150*K,Gold,Travel,6,.3f);
        Spray(H,Gold,{.Style = Flame,.Count = 8+2*Rank,.Start = Travel,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 400,.Spread = 70,
                      .Gravity = FVector(0,0,-300),.Size = 12});
        break;
    }
    case 4: // Noonday Lance: a golden lance of light shoots down the line, raising sunbeams behind it.
    {
        const FTones Sun = FTones::From(C);
        if (Charging)
        {
            Crystal(Sun,Tip-D*20*Q,Tip+D*(20+70*Q)*K,(4+5*Q)*K,4,.3f,.6f,Holy);
            Gather(Tip,38*K,C,5);
            Swirl(Tip,50*K,Gold,At(Q),1,5,.6f,false,true);
            break;
        }
        const FVector End = O+D*R.Reach+Z*20;
        const float Run = FMath::Min(1.f,S/.18f);
        const FVector Head = FMath::Lerp(Tip,End,Run);
        const float Fade = 1-FMath::SmoothStep(.4f,.9f,S);
        if (Fade>0)
        {
            const float W = (10+3*Rank)*Fade;
            TArray<FVector, TInlineAllocator<2>> Beam = {Head,Tip};
            Path(Look(Stroke,C,0,1,{.3f,0}),Beam,[W](float T) { return W*(.4f+.6f*T); });
            Path(Look(GlowStroke,Gold,0),Beam,[W](float) { return W*2.4f; },true);
        }
        if (S<.3f) Crystal(Sun,Head-D*90*K,Head+D*20,10*K,4,.7f,.8f,Holy);
        const int32 Beams = 4+Rank;
        for (int32 I=0; I<Beams; ++I)
        {
            const float F = (I+1.f)/(Beams+1);
            const FVector Floor = FMath::Lerp(Foot,FVector(End.X,End.Y,Foot.Z),F);
            Pillar(Floor,(7+Rank)*K,200+I%2*60,Gold,After(.18f*F,.55f));
        }
        Flash(End,120*K,Gold,.18f,4);
        Splash(End,70*K,C,.18f,.35f,10);
        Ripple(End-Z*97,(90+15*Rank)*K,C,.18f,.5f,10);
        break;
    }
    case 5: // Gilded Chains: golden chains lash out across the cone and shackle what they catch.
    {
        if (Charging)
        {
            for (int32 I=0; I<3; ++I)
                Arc(Look(Stroke,I%2 ? C : Gold,0,1,{.3f,0}),Tip,Right,Up,(22+9*I)*K*(.5f+.5f*Q),Clock*360*(I%2 ? 1 : -1)+I*120,220,5*K);
            Gather(Tip,28*K,Gold,4);
            break;
        }
        const int32 Count = 3+Rank;
        const float Grow = FMath::Min(1.f,S/.2f);
        const float Fade = 1-FMath::SmoothStep(.75f,1.15f,S);
        for (int32 I=0; I<Count; ++I)
        {
            const float F = Count>1 ? float(I)/(Count-1)*2-1 : 0;
            const FVector End = Foot+Z*30+Rad(F*R.Spread*.8f)*R.Reach*(.75f+.2f*(I%2));
            Chain(Tip,End,11*K,I%2 ? C : Gold,Grow,Fade);
            if (Grow>=1) Ripple(FVector(End.X,End.Y,Foot.Z),40*K,Gold,.2f,.5f,6);
        }
        Sigil(O+D*R.Reach*.6f-Z*77,R.Reach*.35f,C,After(.15f,1.f),4,8,S);
        Flash(Tip,70*K,Gold,0,4);
        Spray(O+D*R.Reach*.6f,Gold,{.Style = Glint,.Count = 8+2*Rank,.Start = .15f,.Life = .6f,.MinSpeed = 20,.MaxSpeed = 80,
                                    .Radius = R.Reach*.3f,.Size = 14,.bLight = true});
        break;
    }
    case 6: // Harvest the Sun: a sun-flower blooms under the target and its petals of light fly home.
    {
        if (Charging)
        {
            Sigil(HitFoot,70*K,C,Q*.25f,5,10,Q*2);
            Gather(Tip,26*K,C,5);
            break;
        }
        const float A = After(0,1.1f);
        Sigil(HitFoot,(95+15*Rank)*K,Gold,.25f+.75f*A,5,10,2+S);
        Swirl(HitFoot,(110+10*Rank)*K,C,0,.7f,7,.6f,true);
        Swirl(H,100*K,Gold,0,.5f,7,.6f);
        Flash(H,90*K,Gold,0,5);
        const int32 Petals = 6+2*Rank;
        for (int32 I=0; I<Petals; ++I)
        {
            const float T = FMath::Clamp(After(.1f+I*.035f,.45f),0.f,1.f);
            if (T<=0 || T>=1) continue;
            const float Side = I%2 ? 1 : -1;
            const FVector P = FMath::Lerp(H,O+Z*20,T)+Z*(90*FMath::Sin(PI*T))+Y*(Side*(30+I*6)*FMath::Sin(PI*T));
            FLook Petal = Look(Leaf,I%3 ? C : Gold,T,1,{FMath::Cos(Clock*10+I),.5f});
            Sprite(Petal,P,16*K,Clock*6+I);
        }
        Halo(O,80*K,C,FMath::SmoothStep(.3f,.6f,S)*(1-A));
        Ripple(Foot,90*K,C,.45f,.5f,8);
        break;
    }
    case 7: // Crown of Rays: radiant crystals crown the caster and rays flood out.
    {
        const int32 Points = 5+Rank;
        const FTones Glass = FTones::From(C);
        const FVector Head = O+Z*105;
        const float Rise = Charging ? Q : 1.f;
        for (int32 I=0; I<Points; ++I)
        {
            const FVector Out = Rad(I*360.f/Points+Clock*30);
            const float Tall = (I%2 ? 22 : 34)*K*Rise;
            const float Burn = Charging ? 0 : FMath::SmoothStep(.85f,1.2f,S);
            Crystal(Glass,Head+Out*20*K,Head+Out*26*K+Z*Tall,5*K,4,.3f,.7f,Holy,Burn,uint32(I));
        }
        Arc(Look(Stroke,Gold,0,1,{.3f,0}),Head,D,Y,22*K,0,360,4*K,true);
        if (Charging)
        {
            Gather(Head,34*K,C,Points);
            break;
        }
        const int32 Rays = 2*Points+2;
        for (int32 I=0; I<Rays; ++I)
        {
            const FVector Out = Rad(I*360.f/Rays+10);
            const float T = After(I%3*.02f,.5f);
            Wisp(Head+Out*(R.Reach*FMath::Min(1.f,T*1.4f))-Z*(60*T),Out-Z*.15f,R.Reach*.45f,7*K,I%2 ? C : Holy,T,10);
        }
        Ripple(Foot,R.Reach,C,.05f,.55f,Rays);
        Sigil(Foot,90*K,C,After(0,1.1f),Points,Rays,.2f);
        Flash(Head,140*K,C,0,Points);
        break;
    }
    case 8: // Last Sundown: a blood-red sun sinks at the end of the cone and its last rays cut through.
    {
        const FVector Sun = O+D*R.Reach*.85f+Z*(Charging ? 160-80*Q : 80-90*FMath::Min(1.f,S/1.1f));
        if (Charging)
        {
            Sprite(Look(Blob,C,.2f,1,{0,1}),Sun,(20+30*Q)*K);
            Halo(Sun,(80+80*Q)*K,C,Q);
            Gather(Tip,30*K,C,5);
            break;
        }
        const float A = After(0,1.1f);
        Sprite(Look(Blob,C,.2f,1-FMath::SmoothStep(.7f,1.f,A),{0,1}),Sun,50*K);
        Halo(Sun,190*K,RGB(0xff9a4a),1-A);
        const int32 Rays = 6+2*Rank;
        for (int32 I=0; I<Rays; ++I)
        {
            const float F = float(I)/(Rays-1)*2-1;
            const FVector Out = Rad(F*R.Spread);
            const float T = After(FMath::Abs(F)*.06f,.55f);
            Wisp(O+Out*(R.Reach*FMath::Min(1.f,T*1.5f)),Out,R.Reach*.6f,(12-4*FMath::Abs(F))*K,I%2 ? C : RGB(0xffa64d),T);
        }
        const float Cut = After(.15f,.4f);
        if (Live(Cut)) Streak(Look(Stroke,Holy,Cut,1-Cut,{.2f,0}),H+Z*(260-200*Cut),H+Z*(260-260*FMath::Min(1.f,Cut*2)),14*K*(1-Cut));
        Cracks(HitFoot,110*K,C,.25f,.9f,8,.2f);
        Spray(O+D*R.Reach*.5f,Dusk,{.Style = Puff,.Count = 6,.Start = .1f,.Life = .8f,.MinSpeed = 40,.MaxSpeed = 120,.Spread = 70,
                                    .Gravity = FVector(0,0,40),.Damping = 80,.Radius = R.Reach*.3f,.Size = 26*K,.Opacity = .7f});
        break;
    }
    case 9: // Heaven Opens: clouds part over the target and a great column of light falls with feathers.
    {
        const FVector Sky = HitFoot+Z*420;
        if (Charging)
        {
            Sigil(HitFoot,R.Spread*Q,C,Q*.25f,6,12,Q);
            Spray(Sky,Holy,{.Style = Puff,.Count = 8,.Life = 1.f,.MinSpeed = 20,.MaxSpeed = 60,.Gravity = FVector::ZeroVector,
                            .Radius = 160,.Size = 40*K,.bLoop = true});
            Gather(Tip,30*K,C,6);
            break;
        }
        const float A = After(0,1.15f);
        Funnel(HitFoot,R.Spread*.35f,R.Spread*.5f,420,C,After(0,1.f),5,.15f,.6f,.16f,0,.35f,.9f,.08f,.75f);
        Pillar(HitFoot,(30+6*Rank)*K,420,Holy,After(0,.8f));
        for (int32 I=0; I<3+Rank; ++I)
        {
            const FVector Floor = HitFoot+Rad(I*360.f/(3+Rank)+30)*R.Spread*.8f;
            Pillar(Floor,10*K,320,C,After(.08f+I*.05f,.6f));
            Ripple(Floor,50*K,C,.08f+I*.05f,.45f,6);
        }
        Sigil(HitFoot,R.Spread,C,.25f+.75f*A,6,12,1+S*.5f);
        Ripple(HitFoot,R.Spread*1.2f,Holy,.03f,.6f,16);
        Flash(H,220*K,Holy,0,6,.35f);
        Spray(Sky,Holy,{.Style = Puff,.Count = 8,.Life = .9f,.MinSpeed = 150,.MaxSpeed = 260,.Direction = FVector(0,0,-1),.Spread = 80,
                        .Gravity = FVector::ZeroVector,.Damping = 200,.Radius = 120,.Size = 42*K,.Opacity = .8f});
        Spray(Sky-Z*60,Feather,{.Style = Leaf,.Count = 12+3*Rank,.Life = 1.2f,.Window = .3f,.MinSpeed = 40,.MaxSpeed = 120,
                                .Gravity = FVector(0,0,-260),.Damping = 60,.Radius = R.Spread*.6f,.Size = 12});
        break;
    }
    case 10: // Veil of Faith: a glassy ward closes over the caster in rings of light.
    {
        const float Radius = (85+10*Rank)*K;
        if (Charging)
        {
            Sigil(Foot,Radius,C,Q*.25f,6,6,-Q);
            Crown(Foot,Radius,Radius,40*K*Q,C,.2f,0,0);
            break;
        }
        const float A = After(0,1.15f);
        Dome(Foot,Radius,C,A,6+Rank);
        Sigil(Foot,Radius,C,.25f+.75f*A,6,6,-1-S*.4f);
        Ripple(Foot,Radius*1.4f,Holy,0,.5f,12);
        for (int32 I=0; I<3; ++I)
        {
            const float T = After(I*.12f,.6f);
            if (Live(T)) Arc(Look(Stroke,Holy,T,1-T,{.3f,0}),Foot+Z*(10+Radius*.9f*T),D,Y,Radius*(1-.75f*T),Clock*120+I*120,240,5*K,true);
        }
        Flash(O,110*K,C,0,6);
        Spray(O,Holy,{.Style = Glint,.Count = 8+2*Rank,.Life = .9f,.MinSpeed = 10,.MaxSpeed = 40,.Gravity = FVector::ZeroVector,
                      .Radius = Radius,.Size = 14,.bLight = true});
        break;
    }
    case 11: // Seal of Guilt: rings of a judging seal lock round the target and stamp its mark.
    {
        const bool Burst = R.Shape==Spells::Burst;
        const float Radius = Burst ? R.Spread*.7f : (55+10*Rank)*K;
        if (Charging)
        {
            Sigil(HitFoot,Radius,C,Q*.25f,4,4,Q*3);
            Gather(Tip,26*K,C,4);
            break;
        }
        const float A = After(0,1.1f);
        const float Lock = FMath::SmoothStep(0.f,.25f,S);
        for (int32 I=0; I<2+Rank; ++I)
        {
            const FVector Axis = Rad(I*180.f/(2+Rank)+S*200*(1-Lock));
            Arc(Look(Stroke,I%2 ? C : Gold,A,1-FMath::SmoothStep(.7f,1.f,A),{.3f,0}),H,Axis,Z,(70-25*Lock)*K,S*300+I*90,320,5*K);
        }
        for (int32 I=0; I<4; ++I)
        {
            const FVector Out = Rad(45+I*90);
            const float Drop = FMath::Min(1.f,After(.05f+I*.03f,.12f));
            if (Drop<=0) continue;
            const FVector Base = HitFoot+Out*Radius;
            Crystal(FTones::From(C),Base+Z*(160*(1-Drop)),Base+Z*(160*(1-Drop)+55*K),8*K,4,.35f,.5f,Gold,FMath::SmoothStep(.8f,1.f,A),uint32(I));
        }
        Sigil(HitFoot,Radius*1.1f,C,.25f+.75f*A,4,4,3);
        Ripple(HitFoot,Radius*1.4f,C,.15f,.45f,4);
        Flash(H,90*K,C,.15f,4);
        Spray(H,C,{.Style = Shard,.Count = 8+2*Rank,.Start = .15f,.Life = .5f,.MinSpeed = 200,.MaxSpeed = 380,.Spread = 70,.Size = 5});
        break;
    }
    case 12: // Litany of Peace: a hymn of soft ribbons and feathers drifts over the cone and calms it.
    {
        if (Charging)
        {
            for (int32 I=0; I<3; ++I)
                Wisp(Tip+Up*(15*I)+Right*FMath::Sin(Clock*6+I)*18,Up,70*K,7*K,I%2 ? C : Holy,FMath::Frac(Q*1.5f+I*.3f),24);
            Sigil(Foot,(70+10*Rank)*K,C,Q*.25f,3,7,-Q);
            Gather(Tip,28*K,C,3);
            break;
        }
        const int32 Count = 5+Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float F = Count>1 ? float(I)/(Count-1)*2-1 : 0;
            const FVector Out = Rad(F*R.Spread*.8f);
            const float T = After(I%2*.08f,.95f);
            const FVector Head = O+Out*(R.Reach*FMath::Min(1.f,T*1.2f))+Z*(10+20*FMath::Sin(Clock*4+I));
            Wisp(Head,Out+Z*.2f*FMath::Sin(Clock*5+I),R.Reach*.5f,11*K,I%2 ? C : Holy,T,(I%2 ? 1 : -1)*30.f);
        }
        Sigil(O+D*R.Reach*.55f-Z*77,R.Reach*.4f,C,.25f+.75f*After(0,1.1f),3,7,-1-S*.3f);
        for (int32 I=0; I<2; ++I)
            Ripple(O+D*R.Reach*.55f-Z*77,R.Reach*(.35f+.15f*I),C,.1f+I*.15f,.8f,0,.1f);
        Spray(O+D*R.Reach*.5f+Z*60,Feather,{.Style = Leaf,.Count = 8+2*Rank,.Life = 1.1f,.Window = .3f,.MinSpeed = 30,.MaxSpeed = 90,
                                             .Gravity = FVector(0,0,-90),.Damping = 50,.Radius = R.Reach*.35f,.Size = 15});
        Spray(O+D*R.Reach*.55f,C,{.Style = Puff,.Count = 5,.Life = 1.f,.MinSpeed = 20,.MaxSpeed = 60,.Spread = 60,
                                  .Gravity = FVector(0,0,20),.Damping = 40,.Radius = R.Reach*.3f,.Size = 26*K,.Opacity = .6f});
        break;
    }
    case 13: // Mercy's Blessing: holy water gathers overhead, rains down and pools round the caster.
    {
        const FVector Cloud = O+Z*130;
        if (Charging)
        {
            Sprite(Look(Blob,C,.2f,1,{.6f,1}),Cloud,(10+18*Q)*K);
            Swirl(Cloud,(50-15*Q)*K,C,At(Q),1,5,.7f,false,true);
            break;
        }
        const float A = After(0,1.15f);
        Splash(Cloud,60*K,C,0,.3f,10);
        Spray(Cloud,C,{.Style = Blob,.Count = 12+3*Rank,.Life = .5f,.Window = .25f,.MinSpeed = 120,.MaxSpeed = 260,.Direction = FVector(0,0,-1),
                       .Spread = 40,.Radius = 25,.Size = 5,.Aspect = 2});
        Crown(Foot,45*K,(95+15*Rank)*K,55*K,C,After(.15f,.6f),12,.15f,.6f);
        Puddle(Foot,(90+15*Rank)*K,C,.12f,1.f,6);
        Ripple(Foot,(140+20*Rank)*K,Holy,.15f,.55f,0,.12f);
        for (int32 I=0; I<3+Rank; ++I)
        {
            const float T = After(.2f+I*.1f,.6f);
            if (Live(T)) Plus(O+Rad(I*110.f)*45+Z*(-10+110*T),9*K,I%2 ? Holy : C,1-FMath::SmoothStep(.6f,1.f,T));
        }
        Halo(O,100*K,C,1-A);
        break;
    }
    case 14: // Warden's Crozier: a crook of light sweeps the line and raises crystal posts of a ward.
    {
        const FTones Ward = FTones::From(C);
        if (Charging)
        {
            Arc(Look(Stroke,C,0,1,{.3f,0}),Tip+Up*28*K,Right,Up,28*K,-90,40+270*Q,8*K);
            Sigil(Foot,(65+10*Rank)*K,C,Q*.25f,6,6,Q);
            Gather(Tip,30*K,C,4);
            break;
        }
        const FVector End = FVector(O.X,O.Y,Foot.Z)+D*R.Reach;
        const int32 Posts = 3+Rank;
        TArray<FVector, TInlineAllocator<8>> Tops;
        for (int32 I=0; I<Posts; ++I)
        {
            const float F = (I+1.f)/Posts;
            const FVector Base = FMath::Lerp(Foot,End,F)+Y*((I%2 ? 1 : -1)*R.Spread*.4f);
            const float T = After(F*.12f,1.1f);
            const float Rise = FMath::Min(1.f,T/.12f);
            if (T<=0) continue;
            Crystal(Ward,Base,Base+Z*(110*Rise*K),16*K,6,.25f,.6f,Holy,FMath::SmoothStep(.8f,1.f,T),uint32(I));
            Ripple(Base,60*K,C,F*.12f,.45f,6);
            Sigil(Base,40*K,C,T,6,6,S);
            Tops.Add(Base+Z*(100*Rise*K));
        }
        const float Fade = 1-FMath::SmoothStep(.7f,1.1f,S);
        if (Tops.Num()>1 && Fade>0)
        {
            Path(Look(Stroke,Holy,0,Fade,{.3f,0}),Tops,[this](float) { return 7*K; });
            Path(Look(GlowStroke,C,0,Fade),Tops,[this](float) { return 12*K; },true);
        }
        const float A = After(0,.35f);
        if (Live(A)) Arc(Look(Stroke,C,A,1-A,{1,0}),O,D,Y,R.Reach*.5f,-60,120,10*K*(1-A),true);
        Flash(Tip,70*K,C,0,4);
        break;
    }
    case 15: // Blood Tithe: the target bleeds a red pool and its drops arc home to the caster.
    {
        const FLinearColor Blood = RGB(0xc0163c);
        if (Charging)
        {
            for (int32 I=0; I<3+Rank; ++I)
                Sprite(Look(Blob,Blood,.2f,1,{0,1}),Tip+(Right*FMath::Cos(Clock*8+I*2)+Up*FMath::Sin(Clock*8+I*2))*35*K,8*K);
            Swirl(Tip,45*K,Blood,At(Q),1,5,.7f,false,true);
            Gather(Tip,28*K,C,4);
            break;
        }
        Splash(H,70*K,Blood,0,.35f,9);
        Puddle(HitFoot,(60+10*Rank)*K,Blood,0,1.1f,5);
        Flash(H,80*K,C,0,3);
        const float Link = After(.05f,.6f);
        if (Live(Link)) Streak(Look(Stroke,C,Link,1-Link,{.4f,0}),H,O+Z*10,4*K*(1-Link),25);
        for (int32 I=0; I<5+2*Rank; ++I)
        {
            const float T = FMath::Clamp(After(.08f+I*.04f,.4f),0.f,1.f);
            if (T<=0 || T>=1) continue;
            const FVector P = FMath::Lerp(H,O+Z*10,T)+Z*(100*FMath::Sin(PI*T))+Y*((I%2 ? 1 : -1)*(20+I*5)*FMath::Sin(PI*T));
            const FVector Next = FMath::Lerp(H,O+Z*10,T+.05f)+Z*(100*FMath::Sin(PI*(T+.05f)));
            Along(Look(Blob,I%2 ? C : Blood,T,1,{-2,1}),P,Next-P,6*K,10*K);
        }
        Halo(O,70*K,C,FMath::SmoothStep(.3f,.5f,S)*(1-After(0,1.1f)));
        Ripple(Foot,70*K,C,.4f,.4f,6);
        break;
    }
    case 16: // Oath of Zeal: a blade of light erupts at the caster in a ring of zealous fire.
    {
        if (Charging)
        {
            for (int32 I=0; I<6; ++I) Fire(Foot+Rad(I*60+Q*120)*(50+20*Q),(8+10*Q)*K,I%2 ? C : Gold,.2f);
            Gather(Tip,28*K,C,5);
            break;
        }
        const float A = After(0,1.1f);
        const float Rise = FMath::Min(1.f,S/.1f);
        Crystal(FTones::From(Holy),Foot+D*35,Foot+D*35+Z*(150*Rise*K),12*K,4,.15f,1-A,C,FMath::SmoothStep(.75f,1.f,A));
        Box(FTones::From(Gold),Foot+D*35+Z*(28*Rise*K),FVector(5,26,4)*K,FQuat(Z,FMath::Atan2(D.Y,D.X)),.5f,C);
        const int32 Count = 8+2*Rank;
        for (int32 I=0; I<Count; ++I)
            Fire(Foot+Rad(I*360.f/Count)*(80*K),(18+I%2*10)*K,I%2 ? C : Gold,After(I%2*.04f,.9f));
        Flash(O+Z*40,140*K,C,0,4);
        Ripple(Foot,130*K,C,0,.5f,Count);
        Spray(Foot,Gold,{.Style = Stroke,.Count = 10+2*Rank,.Life = .5f,.Window = .3f,.MinSpeed = 300,.MaxSpeed = 500,.Spread = 15,
                         .Gravity = FVector::ZeroVector,.Radius = 70,.Size = 3,.Aspect = 6});
        break;
    }
    case 17: // Cathedral Bell: a great golden bell tolls over the caster and its peals stun all around.
    {
        const FVector Bell = O+Z*(Charging ? 110+60*(1-Q) : 110);
        const float Swing = Charging ? 0 : FMath::Sin(S*18)*FMath::Max(0.f,1-S*1.5f)*25;
        const float Fade = Charging ? 1 : 1-FMath::SmoothStep(.8f,1.15f,S);
        FLook Body = Look(Band,Gold,.4f,Fade,{0,6});
        Ring(Body,Bell-Z*55*K+Y*Swing,45*K,20*K,60*K,20);
        Sprite(Look(Blob,Gold,.2f,Fade,{0,1}),Bell-Z*55*K+Y*Swing*1.4f,7*K);
        if (Charging)
        {
            Gather(Bell,40*K,Gold,6);
            break;
        }
        for (int32 I=0; I<2+Rank; ++I)
        {
            Ripple(Foot,R.Reach*(1-I*.15f),I%2 ? C : Gold,I*.12f,.55f,I ? 0 : 12);
            const float T = After(I*.12f,.5f);
            if (Live(T)) Arc(Look(Stroke,Holy,T,1-T,{.3f,0}),Bell-Z*40,D,Y,(60+R.Reach*.8f*T),Clock*90,360,6*K*(1-T),true);
        }
        Flash(Bell,150*K,Gold,0,6);
        Spray(O+Z*70,Gold,{.Style = Glint,.Count = 8+2*Rank,.Life = .8f,.MinSpeed = 150,.MaxSpeed = 300,.Gravity = FVector::ZeroVector,
                           .Damping = 200,.Size = 16,.bLight = true});
        break;
    }
    case 18: // Weight of Sin: violet slabs of judgement crash down on the target and crush the floor.
    {
        const FTones Slab = FTones::From(RGB(0x7a5a96));
        if (Charging)
        {
            Sigil(HitFoot,R.Spread*Q,C,Q*.25f,4,8,-Q);
            Box(Slab,H+Z*(320-40*Q),FVector(40,40,14)*K*Q,FQuat(Z,Q*2),Q,C);
            Gather(Tip,28*K,C,4);
            break;
        }
        const int32 Count = 3+Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector At = HitFoot+(I ? Rad(I*360.f/(Count-1))*R.Spread*.6f : FVector::ZeroVector);
            const float Fall = FMath::Clamp(After(I*.05f,.14f),0.f,1.f);
            const float Size = (I ? 26 : 42)*K;
            if (After(I*.05f,.14f)<0) continue;
            const float Sink = FMath::SmoothStep(.6f,1.1f,S-I*.05f);
            Box(Slab,At+Z*(Size*.5f+300*(1-Fall*Fall)-Size*1.2f*Sink),FVector(Size,Size,Size*.5f),FQuat(Z,I*.7f),(1-Sink)*.6f,C);
            if (Fall>=1)
            {
                Cracks(At,Size*2.6f,C,I*.05f+.14f,.9f,8,.25f);
                Spray(At+Z*10,RGB(0x6a5a78),{.Style = Chips,.Count = 4+Rank,.Start = I*.05f+.14f,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 420,
                                             .Spread = 55,.Gravity = FVector(0,0,-1200),.Radius = 20,.Size = 6});
            }
        }
        Ripple(HitFoot,R.Spread*1.2f,C,.14f,.5f,8);
        Spray(HitFoot,RGB(0x9b88a8),{.Style = Puff,.Count = 7,.Start = .14f,.Life = .8f,.MinSpeed = 80,.MaxSpeed = 200,.Spread = 80,
                                     .Gravity = FVector(0,0,30),.Damping = 150,.Radius = R.Spread*.5f,.Size = 30*K});
        Sigil(HitFoot,R.Spread,C,.25f+.75f*After(0,1.1f),4,8,-1);
        break;
    }
    case 19: // Final Judgment: a great sword of light hangs over the target and falls in judgement.
    {
        const bool Line = R.Shape==Spells::Line;
        const FTones Blade = FTones::From(Holy);
        const int32 Count = Line ? 2+Rank : 1;
        auto Spot = [&](int32 I) { return Line ? FMath::Lerp(Foot,FVector(O.X,O.Y,Foot.Z)+D*R.Reach,(I+1.f)/Count) : HitFoot; };
        if (Charging)
        {
            for (int32 I=0; I<Count; ++I)
            {
                const FVector Floor = Spot(I);
                const FVector Hilt = Floor+Z*(420-40*Q);
                Crystal(Blade,Hilt-Z*(200*Q*K),Hilt,(10+6*Q)*K,4,.12f,Q,Gold);
                Sigil(Floor,(80+20*Rank)*K,C,Q*.25f,4,8,Q);
            }
            Gather(Tip,30*K,Gold,6);
            break;
        }
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Floor = Spot(I);
            const float Delay = I*.05f;
            const float Fall = FMath::Clamp(After(Delay,.12f),0.f,1.f);
            const float A = After(Delay,1.1f);
            const FVector Tip2 = Floor+Z*(380*(1-Fall*Fall)-30*Fall);
            Crystal(Blade,Tip2,Tip2+Z*(200*K),16*K,4,.12f,1-A,Gold,FMath::SmoothStep(.75f,1.f,A),uint32(I));
            Box(FTones::From(Gold),Tip2+Z*(200*K),FVector(6,36,6)*K,FQuat(Z,FMath::Atan2(D.Y,D.X)),.4f,Holy);
            if (Fall<1) continue;
            Pillar(Floor,(24+4*Rank)*K,380,Holy,After(Delay+.12f,.6f));
            Cracks(Floor,(120+20*Rank)*K,Gold,Delay+.12f,1.f,12,.22f);
            Ripple(Floor,(170+20*Rank)*K,C,Delay+.12f,.5f,12);
            Flash(Floor+Z*40,180*K,Holy,Delay+.12f,6,.3f);
        }
        Sigil(Spot(Count-1),(90+20*Rank)*K,Gold,.25f+.75f*After(0,1.1f),4,8,1);
        Spray(Spot(Count-1)+Z*200,Feather,{.Style = Leaf,.Count = 10+3*Rank,.Start = .12f,.Life = 1.f,.MinSpeed = 120,.MaxSpeed = 300,
                                            .Gravity = FVector(0,0,-300),.Damping = 80,.Radius = 60,.Size = 12});
        break;
    }
    }
}
