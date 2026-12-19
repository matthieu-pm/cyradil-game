void FSpellVisual::Archer()
{
    const FLinearColor Wood = RGB(0x8a5a32), Ember = RGB(0xffc23a), Soot = RGB(0x5a4842), Leafy = RGB(0x8fdc4c),
                       Chalk = RGB(0xf6f1e4), Earth = RGB(0x7a5a3e);

    /** An arrow with its head at Head flying along Dir: a glowing trail, a wooden shaft, a pale head and fletching. */
    auto Arrow = [&](const FVector& Head, const FVector& Dir, float Length, float Width, const FLinearColor& Color,
                     float Opacity = 1, bool bTrail = true, bool bHead = true)
    {
        const FVector N = Dir.GetSafeNormal();
        if (N.IsZero() || Opacity<=0) return;
        // Drawn thick: from the game camera a true-to-life shaft is a hairline.
        const float W = Width*1.7f;
        if (bTrail) Streak(Look(Stroke,Color,0,Opacity*.9f,{1,0}),Head-N*(Length*2.4f),Head-N*W,W*1.4f);
        Streak(Look(Stroke,Wood,0,Opacity,{.2f,0}),Head-N*Length,Head-N*(W*2),W*.7f);
        if (bHead) Along(Look(Shard,Pale,0,Opacity),Head,N,W*1.3f,W*2.8f);
        const FVector Side = FVector::CrossProduct(N,Forward).GetSafeNormal();
        for (int32 Wing : {-1,1})
            Along(Look(Shard,Color,0,Opacity),Head-N*(Length*.9f)+Side*(Wing*W*.9f),N-Side*(Wing*.6f),W*.7f,W*2.f);
    };
    /** An arrow loosed From → To, Start seconds after the release, Travel seconds long, lobbed Lob high. */
    auto Shot = [&](const FVector& From, const FVector& To, float Start, float Travel, float Width, const FLinearColor& Color,
                    float Lob = 0, float Length = 50)
    {
        const float T = After(Start,Travel);
        if (T<0 || T>=1) return false;
        const FVector P = FMath::Lerp(From,To,T)+Z*(Lob*4*T*(1-T));
        Arrow(P,(To-From)+Z*(Lob*4*(1-2*T)),Length*K,Width,Color);
        return true;
    };
    /** An arrow left standing where it struck, fading out at the end of Life. */
    auto Stuck = [&](const FVector& Head, const FVector& Dir, float Start, float Life, float Width, const FLinearColor& Color)
    {
        const float A = After(Start,Life);
        if (Live(A)) Arrow(Head,Dir,38*K,Width,Color,1-FMath::SmoothStep(.7f,1.f,A),false,false);
    };
    /** The windup: an arrow on the string, drawn back as Pull goes 0..1. */
    auto Nock = [&](const FVector& Dir, float Pull, float Width = 3.5f)
    {
        const FVector N = Dir.GetSafeNormal();
        Arrow(Tip+N*(25*K),N,(40+25*Pull)*K,Width*K*(.8f+.4f*Pull),C,1,false);
        Halo(Tip+N*(25*K),(14+20*Pull)*K,C,.4f+.6f*Pull);
    };
    /** Two crossed lines drawn flat on the floor, Size long, turned Turn degrees. */
    auto Cross = [&](const FVector& Floor, float Size, float Width, const FLinearColor& Color, float Age, float Opacity, float Turn = 45)
    {
        if (!Live(Age) || Opacity<=0) return;
        for (float Angle : {Turn,Turn+90})
        {
            const FVector Arm = Rad(Angle)*Size;
            const FVector Points[] = {Lift(Floor-Arm,4),Lift(Floor,4),Lift(Floor+Arm,4)};
            Path(Look(Stroke,Color,Age,Opacity,{.2f,0}),Points,[Width](float) { return Width; },false,true);
        }
    };
    /** Stars circling over a stunned head. */
    auto Dazed = [&](const FVector& Head, float Start, float Life, const FLinearColor& Color)
    {
        const float A = After(Start,Life);
        if (!Live(A)) return;
        const int32 Count = 3+Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float Angle = S*400+I*360.f/Count;
            const FVector P = Head+Rad(Angle)*(32*K)+Z*(6*FMath::Sin(FMath::DegreesToRadians(Angle*2)));
            Along(Look(Shard,Color,A,1-FMath::SmoothStep(.8f,1.f,A)),P,Rad(Angle+90),5*K,9*K);
        }
    };
    /** A heavy spear with its head at Head along Dir. */
    auto Spear = [&](const FVector& Head, const FVector& Dir, float Length, float Width, float Opacity = 1)
    {
        const FVector N = Dir.GetSafeNormal();
        Streak(Look(Stroke,Wood,0,Opacity,{.2f,0}),Head-N*Length,Head-N*(Width*3),Width*.6f);
        Streak(Look(Stroke,C,0,Opacity*.8f,{1,0}),Head-N*(Length*.45f),Head-N*(Width*3),Width*.9f);
        Along(Look(Shard,RGB(0xdfe6ee),0,Opacity),Head-N*Width,N,Width*1.6f,Width*4);
    };

    switch (Id)
    {
    case 0: // Snap Shot: a quick arrow snaps into the target with a puff of green.
    {
        if (Charging)
        {
            Nock(D,Q);
            Gather(Tip,22*K,C,4);
            break;
        }
        const float Travel = .1f;
        Shot(Tip,H,0,Travel,4*K,C,0,50);
        Wisp(Fly(Tip,H,0,Travel),D,140*K,5*K,Pale,After(0,.3f));
        Stuck(H+D*6,D,Travel,.9f,3.5f*K,C);
        Splash(H,55*K,C,Travel,.3f,7);
        Flash(H,70*K,Pale,Travel,4,.15f);
        Spray(H,C,{.Style = Shard,.Count = 6+2*Rank,.Start = Travel,.Life = .4f,.MinSpeed = 200,.MaxSpeed = 420,.Direction = -D,
                   .Spread = 70,.Size = 4,.Aspect = 2.5f});
        Ripple(HitFoot,(60+15*Rank)*K,C,Travel,.45f,6);
        break;
    }
    case 1: // Knee-High Volley: a fan of arrows skims the floor and pins the cone in frost.
    {
        if (Charging)
        {
            for (int32 I=-1; I<=1; ++I) Nock(Rad(I*12.f),Q,3);
            Gather(Tip,24*K,C,5);
            break;
        }
        const int32 Count = 5+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float F = float(I)/(Count-1)*2-1;
            const FVector Out = Rad(F*R.Spread*.9f);
            const float Start = FMath::Abs(F)*.03f, Travel = .16f;
            const FVector To = Foot+Out*(R.Reach*(.8f+.15f*FMath::Frac(I*.618f)))+Z*6;
            Shot(Tip-Z*30,To,Start,Travel,3*K,C,0,40);
            Stuck(To,Out-Z*.25f,Start+Travel,.9f,3*K,C);
            Ripple(To,45*K,Pale,Start+Travel,.45f,0,.25f);
            Wisp(Fly(Tip-Z*30,To,Start,Travel),Out,160*K,6*K,I%2 ? C : Pale,After(Start,Travel+.15f));
        }
        Swirl(Foot+D*(R.Reach*.6f),R.Reach*.45f,C,.12f,.85f,6,.3f,true);
        Spray(Foot+Z*15,Pale,{.Style = Dust,.Count = 6+Rank,.Life = .6f,.MinSpeed = 250,.MaxSpeed = 450,.Direction = D,.Spread = R.Spread*.8f,
                              .Gravity = FVector::ZeroVector,.Damping = 250,.Size = 18*K,.Opacity = .6f});
        Spray(Foot+D*(R.Reach*.6f),Pale,{.Style = Glint,.Count = 6+2*Rank,.Start = .15f,.Life = .7f,.MinSpeed = 20,.MaxSpeed = 60,
                                         .Gravity = FVector(0,0,40),.Radius = R.Reach*.3f,.Size = 14,.bLight = true});
        break;
    }
    case 2: // Pinning Shot: a golden arrow nails the target's shadow to the floor and stuns it.
    {
        if (Charging)
        {
            Nock(D,Q,4);
            Sigil(HitFoot,60*K,C,Q*.25f,4,4,Q);
            Gather(Tip,26*K,C,3);
            break;
        }
        const float Travel = .1f;
        const FVector Pin = HitFoot+D*(-12*K)+Z*4;
        Shot(Tip,Pin,0,Travel,5*K,C,0,60);
        Stuck(Pin,Pin-Tip,Travel,1.1f,5*K,C);
        Cracks(HitFoot,70*K,C,Travel,1.f,6,.15f);
        Ripple(HitFoot,(90+15*Rank)*K,C,Travel,.5f,12);
        Splash(Pin+Z*15,55*K,C,Travel,.3f,6);
        Flash(Pin+Z*20,90*K,Pale,Travel,4);
        Dazed(H+Z*55,Travel,1.f,Pale);
        Spray(Pin,Ember,{.Style = Glint,.Count = 6+2*Rank,.Start = Travel,.Life = .5f,.MinSpeed = 120,.MaxSpeed = 240,.Spread = 60,
                         .Gravity = FVector(0,0,-200),.Size = 14,.bLight = true});
        break;
    }
    case 3: // Full Draw: the bow is drawn to the ear and the arrow tears a ringing beam through the air.
    {
        if (Charging)
        {
            Arrow(Tip+D*(30*K),D,(50+60*Q)*K,(3+3*Q)*K,C,1,false);
            Halo(Tip+D*(30*K),(30+60*Q)*K,C,.5f+.5f*Q);
            Gather(Tip,(30+20*Q)*K,C,6);
            break;
        }
        const FVector End = R.Shape==Spells::Line ? Tip+D*R.Reach : H;
        const float A = After(0,.4f);
        if (Live(A))
        {
            Streak(Look(Stroke,C,A,1-A,{1,0}),Tip,End,(28+6*Rank)*K*(1-.6f*A));
            Streak(Look(Stroke,Pale,A,1-A,{.2f,0}),FMath::Lerp(Tip,End,FMath::SmoothStep(0.f,.6f,A)),End,10*K*(1-.6f*A));
            Halo(Tip,90*K,C,1-A);
        }
        Shot(Tip,End,0,.08f,6*K,C,0,90);
        for (int32 I=0; I<3+Rank; ++I)
        {
            const FVector Center = FMath::Lerp(Tip,End,(I+1.f)/(4+Rank));
            const float B = After(.02f*I,.55f);
            if (Live(B)) Arc(Look(Stroke,I%2 ? C : Pale,B,1-B,{.2f,0}),Center,Y,Z,(30+70*B)*K,I*40.f,340,(8*(1-B)+2)*K);
        }
        Flash(End,120*K,C,.08f,4,.25f);
        Splash(End,80*K,C,.08f,.35f,9);
        Ripple(Foot,90*K,C,0,.4f,0,.12f);
        Spray(End,Pale,{.Style = Shard,.Count = 8+2*Rank,.Start = .08f,.Life = .45f,.MinSpeed = 250,.MaxSpeed = 500,.Direction = D,
                        .Spread = 50,.Size = 5,.Aspect = 3});
        break;
    }
    case 4: // Rangefinder Shot: crosshairs close on the target and the arrow leaves it marked.
    {
        if (Charging)
        {
            Nock(D,Q);
            Sigil(HitFoot,(110-40*Q)*K,C,Q*.25f,4,4,Q*.5f);
            Cross(HitFoot,(90-30*Q)*K,3*K,C,.2f,Q,Q*90);
            Gather(Tip,22*K,C,4);
            break;
        }
        const float Travel = .12f;
        Shot(Tip,H,0,Travel,4*K,C,0,55);
        Stuck(H+D*6,D,Travel,.9f,4*K,C);
        const float A = After(0,1.2f);
        Sigil(HitFoot,70*K,C,.25f+.75f*A,4,4,.5f+S);
        Cross(HitFoot,60*K,3.5f*K,C,A,1-FMath::SmoothStep(.7f,1.f,A),45+S*90);
        const float Mark = After(Travel,1.f);
        if (Live(Mark))
            Along(Look(Shard,C,Mark,1-FMath::SmoothStep(.8f,1.f,Mark)),H+Z*(95+8*FMath::Sin(Clock*8)),-Z,10*K,16*K);
        Ripple(HitFoot,(80+15*Rank)*K,C,Travel,.5f,4);
        Flash(H,80*K,C,Travel,4);
        Spray(H,C,{.Style = Glint,.Count = 5+2*Rank,.Start = Travel,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 90,.Direction = Z,.Spread = 40,
                   .Gravity = FVector::ZeroVector,.Radius = 30,.Size = 14,.bLight = true});
        break;
    }
    case 5: // Covering Volley: arrows go up high and rain down over the area, sapping the foe.
    {
        if (Charging)
        {
            Nock(D*.4f+Z*.9f,Q);
            Sigil(HitFoot,R.Spread*.8f,C,Q*.25f,3,10,Q);
            Gather(Tip,26*K,C,5);
            break;
        }
        for (int32 I=0; I<3; ++I) Shot(Tip,Tip+Z*450+D*80+Y*((I-1)*40.f),I*.03f,.15f,3*K,C,0,40);
        const int32 Count = 8+3*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Land = HitFoot+Rad(I*137.5f)*(R.Spread*.8f*FMath::Sqrt(FMath::Frac(I*.618f+.1f)))+Z*4;
            const FVector From = Land+Z*520-D*60;
            const float Start = .12f+I*.012f;
            Shot(From,Land,Start,.12f,3*K,C,0,45);
            Stuck(Land,Land-From,Start+.12f,.9f,3*K,C);
            Ripple(Land,22*K,Pale,Start+.12f,.35f);
        }
        Ripple(HitFoot,R.Spread,C,.15f,.6f,16,.12f);
        Spray(HitFoot,RGB(0x5a5f9e),{.Style = Puff,.Count = 6+Rank,.Start = .2f,.Life = .8f,.MinSpeed = 40,.MaxSpeed = 100,.Spread = 70,
                                     .Gravity = FVector(0,0,50),.Damping = 100,.Radius = R.Spread*.5f,.Size = 24*K,.Opacity = .8f});
        break;
    }
    case 6: // Steady Aim: the archer stills, a crosshair settles round them and focus rises like light.
    {
        if (Charging)
        {
            Swirl(Foot,90*K,C,At(Q),1,5,.6f,true,true);
            Sigil(Foot,(70+30*Q)*K,C,Q*.25f,4,4,Q);
            Halo(Tip,30*K*Q,C);
            break;
        }
        const float A = After(0,1.1f);
        Sigil(Foot,110*K,C,.25f+.75f*A,4,8,.3f+S*.5f);
        Cross(Foot,(80+15*Rank)*K,4*K,C,A,1-FMath::SmoothStep(.7f,1.f,A),S*60);
        Funnel(Foot,45*K,55*K,170*K,C,After(0,.9f),2,.4f,1.5f,.22f,4,.05f);
        Flash(O,100*K,Pale,0,4);
        Ripple(Foot,140*K,C,0,.5f,8);
        Spray(Foot,C,{.Style = Stroke,.Count = 8+2*Rank,.Life = .7f,.Window = .4f,.MinSpeed = 150,.MaxSpeed = 260,.Direction = Z,.Spread = 8,
                      .Gravity = FVector::ZeroVector,.Radius = 60,.Size = 3,.Aspect = 7});
        Spray(O,Pale,{.Style = Glint,.Count = 8,.Life = .8f,.Window = .5f,.MinSpeed = 60,.MaxSpeed = 120,.Direction = Z,.Spread = 20,
                      .Gravity = FVector::ZeroVector,.Radius = 50,.Size = 14,.bLight = true});
        break;
    }
    case 7: // Skewer the Ranks: a drilling arrow bores down the line, bursting through everything in its path.
    {
        if (Charging)
        {
            Nock(D,Q);
            Arc(Look(Stroke,C,0,1,{.2f,0}),Tip+D*(30*K),Y,Z,(10+6*Q)*K,Clock*720,220,3*K);
            Gather(Tip,24*K,C,4);
            break;
        }
        const float Travel = .22f;
        const FVector End = Tip+D*R.Reach;
        const FVector Head = FMath::Lerp(Tip,End,FMath::Min(1.f,S/Travel));
        if (S<Travel)
        {
            Arrow(Head,D,70*K,5*K,C);
            for (int32 J=0; J<2; ++J)
                Arc(Look(Stroke,Pale,0,1,{.2f,0}),Head-D*20,Y,Z,22*K,Clock*900+J*180,200,5*K);
        }
        const float Fade = 1-FMath::SmoothStep(.35f,.7f,S);
        if (Fade>0)
        {
            Streak(Look(Stroke,C,0,Fade,{1,0}),FMath::Lerp(Tip,Head,FMath::SmoothStep(.15f,.5f,S)),Head,(20+3*Rank)*K*Fade);
            Streak(Look(Stroke,Pale,0,Fade,{.2f,0}),FMath::Lerp(Tip,Head,FMath::SmoothStep(.1f,.45f,S)),Head,7*K*Fade);
        }
        for (int32 I=0; I<3+Rank; ++I)
        {
            const float T = (I+1.f)/(4+Rank);
            const FVector P = FMath::Lerp(Tip,End,T);
            Splash(P,65*K,C,Travel*T,.35f,6);
            Ripple(FVector(P.X,P.Y,Foot.Z),70*K,C,Travel*T,.5f,6);
        }
        Flash(End,100*K,C,Travel,4);
        Dazed(End+Z*30,Travel,.9f,Pale);
        Spray(Head,C,{.Style = Shard,.Count = 10+3*Rank,.Life = .4f,.Window = Travel,.MinSpeed = 150,.MaxSpeed = 350,.Direction = D,
                      .Spread = 70,.Size = 4,.Aspect = 2});
        break;
    }
    case 8: // Heartseeker: a crimson arrow curves home to the heart and bursts it open.
    {
        if (Charging)
        {
            Nock(D,Q,5);
            Swirl(Tip,(40+20*Q)*K,C,At(Q),1,5,.6f,false,true);
            Sigil(HitFoot,70*K,C,Q*.25f,5,10,-Q);
            Halo(Tip,(30+20*FMath::Abs(FMath::Sin(Clock*9)))*K,C);
            break;
        }
        const float Travel = .14f;
        Shot(Tip,H,0,Travel,6*K,C,60,80);
        Stuck(H+D*8,D,Travel,.9f,5*K,C);
        Splash(H,110*K,C,Travel,.45f,10);
        Flash(H,170*K,C,Travel,5,.3f);
        const float A = After(Travel,.45f);
        if (Live(A))
        {
            const float Grow = FMath::Min(1.f,A*4);
            for (const FVector& Slash : {Up+Right,Up-Right})
                Streak(Look(Stroke,Pale,A,1-A,{1,0}),H-Slash*(60*K*Grow),H+Slash*(60*K*Grow),8*K*(1-A));
        }
        Puddle(HitFoot,(60+10*Rank)*K,RGB(0xb0132e),Travel,1.1f,6);
        Ripple(HitFoot,120*K,C,Travel,.5f,10);
        Spray(H,C,{.Style = Blob,.Count = 10+3*Rank,.Start = Travel,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 450,.Size = 6,.Aspect = 1.6f});
        break;
    }
    case 9: // Blacken the Sky: a hail of arrows goes up, its shadow falls and the sky comes down on the area.
    {
        const FLinearColor Shade = RGB(0x24405a);
        if (Charging)
        {
            Nock(D*.4f+Z*.9f,Q);
            Spray(Tip,C,{.Style = Stroke,.Count = 8,.Life = .35f,.MinSpeed = 900,.MaxSpeed = 1200,.Direction = Z,.Spread = 10,
                         .Gravity = FVector::ZeroVector,.Size = 3,.Aspect = 9,.bLoop = true});
            Flat(Look(Pool,Shade,.3f*Q,.4f,{0,.65f}),Lift(HitFoot,2),R.Spread*Q);
            Gather(Tip,28*K,C,5);
            break;
        }
        const float A = After(0,1.2f);
        if (Live(A)) Flat(Look(Pool,Shade,.3f+.7f*A,.4f,{0,.65f}),Lift(HitFoot,2),R.Spread);
        const int32 Count = 16+5*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Land = HitFoot+Rad(I*137.5f)*(R.Spread*.9f*FMath::Sqrt(FMath::Frac(I*.618f+.05f)))+Z*4;
            const FVector From = Land+Z*600-D*80;
            const float Start = I*.012f;
            Shot(From,Land,Start,.1f,3*K,C,0,45);
            Stuck(Land,Land-From,Start+.1f,.8f,3*K,C);
            if (I%2==0) Ripple(Land,24*K,C,Start+.1f,.3f);
        }
        Ripple(HitFoot,R.Spread,C,.1f,.6f,20,.1f);
        Spray(HitFoot,RGB(0x8f8478),{.Style = Puff,.Count = 8+2*Rank,.Start = .12f,.Life = .7f,.Window = .2f,.MinSpeed = 50,.MaxSpeed = 120,
                                     .Spread = 70,.Gravity = FVector(0,0,40),.Damping = 120,.Radius = R.Spread*.7f,.Size = 22*K,.Opacity = .8f});
        Spray(HitFoot+Z*8,Earth,{.Style = Chips,.Count = 6+2*Rank,.Start = .1f,.Life = .6f,.Window = .2f,.MinSpeed = 200,.MaxSpeed = 400,
                                 .Spread = 45,.Gravity = FVector(0,0,-1200),.Radius = R.Spread*.6f,.Size = 5});
        break;
    }
    case 10: // Barbed Broadhead: a barbed head bites in, its barbs fly loose and the wound bleeds.
    {
        if (Charging)
        {
            Nock(D,Q,4);
            for (int32 Wing : {-1,1})
                Along(Look(Shard,C,0),Tip+D*(26*K)+Y*(Wing*7*K),-D+Y*(Wing*.8f),3*K,7*K);
            Gather(Tip,22*K,C,4);
            break;
        }
        const float Travel = .1f;
        Shot(Tip,H,0,Travel,5*K,C,0,55);
        Stuck(H+D*8,D,Travel,1.f,4.5f*K,C);
        Splash(H,60*K,C,Travel,.3f,7);
        Flash(H,90*K,C,Travel,3);
        Spray(H,C,{.Style = Shard,.Count = 8+2*Rank,.Start = Travel,.Life = .5f,.MinSpeed = 250,.MaxSpeed = 500,.Size = 6,.Aspect = 1.8f});
        Spray(H,RGB(0xc2263f),{.Style = Blob,.Count = 8+2*Rank,.Start = .12f,.Life = .5f,.Window = .6f,.MinSpeed = 20,.MaxSpeed = 60,
                               .Direction = -Z,.Spread = 30,.Gravity = FVector(0,0,-900),.Radius = 15,.Size = 4,.Aspect = 1.5f});
        Puddle(HitFoot,(45+10*Rank)*K,RGB(0xa31a35),.15f,1.f,4);
        break;
    }
    case 11: // Hare's Pace: speed lines stream off the archer, dust and leaves kicked up behind.
    {
        if (Charging)
        {
            Swirl(Foot,80*K,C,At(Q),1,6,.6f,true,true);
            Halo(O,40*K*Q,C,.5f);
            break;
        }
        const int32 Count = 8+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector P = O+Rad(I*360.f/Count)*((40+25*(I%3))*K)+Z*((I%4)*25-30.f);
            const float A = After(I*.03f,.45f);
            Wisp(P-D*(A*120*K),-D,110*K,5*K,I%2 ? C : Pale,A);
        }
        const float A = After(0,1.f);
        if (Live(A))
            for (int32 J=0; J<2; ++J)
                Arc(Look(Stroke,J ? Pale : C,A,1-FMath::SmoothStep(.6f,1.f,A),{1,0}),Foot+Z*(10+J*14),D,Y,(45+J*8)*K,Clock*600+J*180,
                    240,5*K,true);
        Ripple(Foot,100*K,C,0,.4f,8);
        Flash(O,70*K,Pale,0,3);
        Spray(Foot,RGB(0xcdbb9a),{.Style = Dust,.Count = 8,.Life = .6f,.MinSpeed = 150,.MaxSpeed = 300,.Direction = -D,.Spread = 50,
                                  .Gravity = FVector::ZeroVector,.Damping = 200,.Radius = 30,.Size = 16*K,.Opacity = .7f});
        Spray(Foot+Z*20,Leafy,{.Style = Leaf,.Count = 6+2*Rank,.Life = .8f,.MinSpeed = 150,.MaxSpeed = 300,.Direction = Z*.5f-D,.Spread = 40,
                               .Gravity = FVector(0,0,-200),.Damping = 150,.Size = 8});
        break;
    }
    case 12: // Bow Limb Sweep: the bow swings round in a wide arc that knocks the front rank flat.
    {
        if (Charging)
        {
            Arc(Look(Stroke,C,Q,.4f+.6f*Q,{1,0}),O+Z*10,D,Y,R.Reach*.6f,R.Spread+60,-40*Q-5,(4+4*Q)*K);
            Gather(Tip,20*K,C,4);
            break;
        }
        const float A = After(0,.35f);
        if (Live(A))
        {
            const float Grow = FMath::Min(1.f,A*2.5f), Fade = 1-FMath::SmoothStep(.6f,1.f,A);
            Arc(Look(Stroke,C,A,Fade,{1,0}),O+Z*5,D,Y,R.Reach*.75f,R.Spread,-2*R.Spread*Grow,(14+3*Rank)*K*(1-.5f*A));
            Arc(Look(Stroke,Pale,A,Fade,{.2f,0}),O+Z*5,D,Y,R.Reach*.62f,R.Spread,-2*R.Spread*Grow,5*K);
        }
        Ripple(Foot,R.Reach,C,0,.4f,10,.12f);
        Splash(O+Rad(-R.Spread*.5f)*(R.Reach*.75f),60*K,C,.08f,.3f,7);
        Dazed(H+Z*55,.1f,.9f,Pale);
        Spray(Foot+Z*15,RGB(0xcdbb9a),{.Style = Dust,.Count = 6+2*Rank,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 380,.Direction = D,
                                       .Spread = R.Spread,.Gravity = FVector::ZeroVector,.Damping = 220,.Size = 18*K,.Opacity = .7f});
        Spray(O+D*(R.Reach*.6f),C,{.Style = Shard,.Count = 8+2*Rank,.Life = .45f,.MinSpeed = 200,.MaxSpeed = 400,.Direction = D,
                                   .Spread = R.Spread,.Size = 5,.Aspect = 2});
        break;
    }
    case 13: // Chalk Arrow: a chalk-tipped arrow bursts into a cloud and chalks a target round the area.
    {
        if (Charging)
        {
            Nock(D,Q);
            Spray(Tip+D*(25*K),Chalk,{.Style = Puff,.Count = 3,.Life = .5f,.MinSpeed = 20,.MaxSpeed = 50,.Gravity = FVector(0,0,40),
                                     .Size = 8*K,.bLoop = true});
            Gather(Tip,22*K,C,4);
            break;
        }
        const float Travel = .12f;
        Shot(Tip,H,0,Travel,4*K,C,0,50);
        Spray(Fly(Tip,H,0,Travel),Chalk,{.Style = Dust,.Count = 5,.Life = .4f,.Window = Travel,.MinSpeed = 20,.MaxSpeed = 60,
                                         .Gravity = FVector::ZeroVector,.Size = 10,.Opacity = .7f});
        Spray(H,Chalk,{.Style = Puff,.Count = 8+2*Rank,.Start = Travel,.Life = .8f,.MinSpeed = 150,.MaxSpeed = 350,.Gravity = FVector::ZeroVector,
                       .Damping = 300,.Size = 22*K});
        const float A = After(Travel,1.1f);
        Ripple(HitFoot,R.Spread,Chalk,Travel,1.f,24,.06f);
        Cross(HitFoot,R.Spread*.45f,4*K,Chalk,A,1-FMath::SmoothStep(.7f,1.f,A),0);
        Sigil(HitFoot,R.Spread*.6f,C,A,3,12,0);
        Flash(H,90*K,Chalk,Travel,4);
        break;
    }
    case 14: // Yarrow Poultice: leaves gather round the archer and bloom into a healing flower.
    {
        if (Charging)
        {
            Swirl(Foot,90*K,Leafy,At(Q),1,5,.7f,true,true);
            Spray(Foot+Z*120,Leafy,{.Style = Leaf,.Count = 5,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 90,.Gravity = FVector(0,0,-100),
                                    .Radius = 90,.Size = 8,.bLoop = true});
            Gather(Tip,24*K,C,5);
            break;
        }
        const float A = After(0,1.2f);
        Puddle(Foot,90*K,C,0,1.2f,9);
        if (Live(A))
        {
            const float Bloom = 1-FMath::Square(1-FMath::Min(1.f,A*3)), Wilt = 1-FMath::SmoothStep(.8f,1.f,A);
            const int32 Petals = 8+2*Rank;
            for (int32 I=0; I<Petals; ++I)
            {
                const float Angle = I*360.f/Petals+S*20;
                FLook Petal = Look(Leaf,I%2 ? C : RGB(0xfff6c8),A,1,{1,.5f+.3f*(I%2)});
                Sprite(Petal,Foot+Z*(15+20*Bloom)+Rad(Angle)*((20+40*Bloom)*K),14*K*Wilt,FMath::DegreesToRadians(Angle));
            }
            Sprite(Look(Blob,RGB(0xffe46b),.3f,1,{0,1}),Foot+Z*(25+20*Bloom),10*K*Wilt);
        }
        Flash(O,90*K,C,0,3);
        Ripple(Foot,120*K,C,0,.5f,8);
        Spray(Foot,C,{.Style = Leaf,.Count = 10+2*Rank,.Life = 1.f,.Window = .5f,.MinSpeed = 80,.MaxSpeed = 180,.Direction = Z,.Spread = 25,
                      .Gravity = FVector(0,0,30),.Damping = 50,.Radius = 60,.Size = 9});
        Spray(Foot,Pale,{.Style = Glint,.Count = 8,.Life = .9f,.Window = .5f,.MinSpeed = 60,.MaxSpeed = 120,.Direction = Z,.Spread = 15,
                         .Gravity = FVector::ZeroVector,.Radius = 70,.Size = 14,.bLight = true});
        break;
    }
    case 15: // Split Shaft: one arrow splits in mid-air into a spread of shafts.
    {
        if (Charging)
        {
            Nock(Rad(-4),Q,3);
            Nock(Rad(4),Q,3);
            Gather(Tip,22*K,C,4);
            break;
        }
        const FVector Split = FMath::Lerp(Tip,H,.45f);
        Shot(Tip,Split,0,.06f,4.5f*K,C,0,50);
        Flash(Split,60*K,Pale,.06f,3,.15f);
        Splash(Split,30*K,Pale,.06f,.2f,5);
        const int32 Count = 3+2*Rank;
        const float Wide = R.Shape==Spells::Burst ? R.Spread*.7f : 45*K;
        for (int32 I=0; I<Count; ++I)
        {
            const float F = float(I)/(Count-1)*2-1;
            const FVector Land = F==0 ? H : HitFoot+Y*(F*Wide)+D*(FMath::Abs(F)*-20)+Z*6;
            Shot(Split,Land,.06f,.08f,3.5f*K,I%2 ? Pale : C,0,40);
            Stuck(Land+(Land-Split).GetSafeNormal()*4,Land-Split,.14f,.8f,3.5f*K,C);
            Splash(Land,35*K,C,.14f,.3f,6);
        }
        Ripple(HitFoot,Wide+30,C,.14f,.5f,8);
        break;
    }
    case 16: // Briar Snare: thorny briars burst out of the floor in rings round the archer.
    {
        const FTones Thorns = FTones::From(RGB(0x3f8f4e));
        if (Charging)
        {
            for (int32 I=0; I<6; ++I)
            {
                const FVector Out = Rad(I*60+Q*30);
                Spike(Thorns,Foot+Out*(50*K),Z+Out*.3f,30*K,5*K,uint32(I),Q,0,0,FLinearColor::Black,.3f,.25f,1.8f,0);
            }
            Swirl(Foot,(80+40*Q)*K,C,At(Q),1,6,.5f,true,true);
            break;
        }
        const int32 Rings = Rank>0 ? 3 : 2;
        for (int32 Circle=0; Circle<Rings; ++Circle)
        {
            const int32 Count = 8+2*Rank+Circle*4;
            const float Radius = R.Reach*(.35f+.6f*Circle/(Rings-1));
            const float A = After(.03f+Circle*.06f,1.1f);
            if (!Live(A)) continue;
            for (int32 I=0; I<Count; ++I)
            {
                const FVector Out = Rad(I*360.f/Count+Circle*17);
                Spike(Thorns,Foot+Out*Radius,Z+Out*.35f,(40+I%3*15)*K,(6+I%2*2)*K,uint32(Circle*31+I),A/.12f,
                      FMath::SmoothStep(.75f,1.f,A),0,FLinearColor::Black,.35f,.35f,1.8f,0);
            }
        }
        for (int32 I=0; I<6+Rank; ++I)
        {
            const float A = After(I*.02f,.9f);
            if (Live(A))
                Arc(Look(Stroke,C,A,1-FMath::SmoothStep(.7f,1.f,A),{1,0}),Foot+Z*4+Rad(I*60.f)*(R.Reach*.5f),D,Y,R.Reach*.25f,
                    I*60.f,200*FMath::Min(1.f,A*3),6*K,true);
        }
        Ripple(Foot,R.Reach,C,0,.5f,12);
        Swirl(Foot,R.Reach*.9f,C,0,.8f,6,.3f,true);
        Spray(Foot+Z*20,Leafy,{.Style = Leaf,.Count = 8+2*Rank,.Life = .9f,.MinSpeed = 150,.MaxSpeed = 300,.Spread = 60,
                               .Gravity = FVector(0,0,-200),.Damping = 120,.Radius = R.Reach*.5f,.Size = 9});
        break;
    }
    case 17: // Whistling Arrow: a shrieking arrow sends rings of sound down the line, rattling the foe.
    {
        const float Travel = .28f;
        if (Charging)
        {
            Nock(D,Q);
            for (int32 J=0; J<2; ++J)
            {
                const float T = FMath::Frac(Clock*3+J*.5f);
                Arc(Look(Stroke,C,T,1-T,{.2f,0}),Tip+D*(40*K),Y,Z,(8+20*T)*K,0,350,2.5f*K);
            }
            Gather(Tip,22*K,C,4);
            break;
        }
        const FVector End = Tip+D*R.Reach;
        const FVector Head = FMath::Lerp(Tip,End,FMath::Min(1.f,S/Travel));
        if (S<Travel)
        {
            Arrow(Head,D,55*K,4*K,C);
            Wisp(Head,D,260*K,8*K,Pale,After(0,Travel+.1f),25);
        }
        for (int32 J=0; J<5+Rank; ++J)
        {
            const float Start = J*.05f;
            const FVector Center = FMath::Lerp(Tip,End,FMath::Min(1.f,Start/Travel));
            const float A = After(Start,.6f);
            if (Live(A))
                Arc(Look(Stroke,J%2 ? C : Pale,A,1-A,{.2f,0}),Center,Y,Z,(20+R.Spread*A)*K,J*30.f,340,(8*(1-A)+2)*K);
        }
        Spray(FMath::Lerp(Tip,End,.6f),RGB(0x6d5a9e),{.Style = Puff,.Count = 5+Rank,.Start = .15f,.Life = .7f,.MinSpeed = 30,.MaxSpeed = 80,
                                                       .Gravity = FVector(0,0,30),.Damping = 80,.Radius = R.Reach*.3f,.Size = 20*K,.Opacity = .7f});
        Flash(End,90*K,C,Travel,4);
        Splash(Tip+D*30,70*K,Pale,0,.35f,8);
        Flash(Tip+D*30,90*K,C,0,6,.2f);
        Ripple(Foot,(110+20*Rank)*K,C,0,.5f,16,.1f);
        for (int32 J=0; J<3; ++J)
        {
            const float A = After(J*.06f,.5f);
            if (Live(A)) Arc(Look(Stroke,J%2 ? C : Pale,A,1-A,{.2f,0}),Tip+D*30,Y,Z,(25+90*A)*K,J*50.f,300,(9*(1-A)+2)*K);
        }
        break;
    }
    case 18: // Boar Spear: a heavy spear is hurled into the floor and the ground bursts round it.
    {
        const FVector Lean = (D+Z*.15f).GetSafeNormal();
        if (Charging)
        {
            const FVector Head = O+Z*50-D*((20+30*Q)*K)+Lean*(80*K);
            Spear(Head,Lean,170*K,11*K);
            Gather(Head,26*K,C,4);
            break;
        }
        const float Travel = .12f;
        const FVector Start = O+Z*50+Lean*(60*K);
        const FVector End = Foot+D*R.Reach+Z*10;
        const float T = After(0,Travel);
        if (T<1)
        {
            const FVector P = FMath::Lerp(Start,End,FMath::Clamp(T,0.f,1.f))+Z*(30*4*T*(1-T));
            Spear(P,End-Start+Z*(30*4*(1-2*T)),170*K,11*K);
            Wisp(P,End-Start,220*K,8*K,C,FMath::Clamp(T,0.f,.9f));
        }
        else
        {
            const float A = After(Travel,1.f);
            if (Live(A)) Spear(End-Z*8,End-Start,170*K,11*K,1-FMath::SmoothStep(.7f,1.f,A));
        }
        const FVector Floor(End.X,End.Y,Foot.Z);
        Cracks(Floor,(110+15*Rank)*K,C,Travel,1.f,8,.2f);
        Splash(End,80*K,C,Travel,.35f,8);
        Ripple(Floor,130*K,C,Travel,.5f,10);
        Flash(End,110*K,C,Travel,4);
        Spray(Floor+Z*10,Earth,{.Style = Chips,.Count = 6+2*Rank,.Start = Travel,.Life = .7f,.MinSpeed = 300,.MaxSpeed = 600,.Spread = 45,
                                .Gravity = FVector(0,0,-1200),.Radius = 30,.Size = 7});
        Spray(Floor,RGB(0x9a8a7a),{.Style = Puff,.Count = 6,.Start = Travel,.Life = .8f,.MinSpeed = 80,.MaxSpeed = 180,.Spread = 75,
                                   .Gravity = FVector(0,0,40),.Damping = 150,.Radius = 40,.Size = 26*K});
        break;
    }
    case 19: // Firepot Arrow: a lobbed firepot arrow bursts into flames across the area.
    {
        const float Travel = .18f;
        if (Charging)
        {
            Nock(D*.7f+Z*.5f,Q);
            const FVector Pot = Tip+(D*.7f+Z*.5f).GetSafeNormal()*(25*K);
            Sprite(Look(Blob,RGB(0x6b3b2a),.2f,1,{0,1}),Pot,6*K);
            Fire(Pot-Z*4,(8+6*Q)*K,Ember,.15f);
            Gather(Tip,24*K,C,4);
            break;
        }
        if (Shot(Tip,H,0,Travel,4*K,C,140,40))
        {
            const FVector P = Fly(Tip,H,0,Travel,140);
            Fire(P-Z*8,12*K,Ember,.2f);
            Sprite(Look(Puff,Soot,.3f,.7f),P-(H-Tip).GetSafeNormal()*30-Z*10,10*K);
        }
        Flash(H,160*K,Ember,Travel,5,.3f);
        Splash(H,110*K,C,Travel,.4f,9);
        Cracks(HitFoot,R.Spread*.6f,C,Travel,1.1f,9,.2f);
        const int32 Count = 8+3*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float A = After(Travel+I%3*.03f,.8f);
            const FVector P = HitFoot+Rad(I*137.5f)*(R.Spread*(.25f+.7f*FMath::Frac(I*.618f))*FMath::Min(1.f,A*3));
            Fire(P,(14+I%3*6)*K,I%2 ? C : Ember,A);
        }
        Spray(H,RGB(0x6b3b2a),{.Style = Chips,.Count = 6+Rank,.Start = Travel,.Life = .6f,.MinSpeed = 250,.MaxSpeed = 500,
                               .Gravity = FVector(0,0,-1100),.Size = 5});
        Spray(HitFoot,Soot,{.Style = Puff,.Count = 7,.Start = Travel+.05f,.Life = .8f,.MinSpeed = 60,.MaxSpeed = 160,.Spread = 60,
                            .Gravity = FVector(0,0,80),.Damping = 100,.Radius = R.Spread*.4f,.Size = 30*K});
        Spray(H,Ember,{.Style = Shard,.Count = 12,.Start = Travel,.Life = .6f,.MinSpeed = 300,.MaxSpeed = 650,.Size = 5});
        break;
    }
    default:
        Gather(Tip,30*K,C);
        if (Charging) break;
        Splash(H,60*K,C,0,.4f,8);
        break;
    }
}
