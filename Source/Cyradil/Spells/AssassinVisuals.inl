void FSpellVisual::Assassin()
{
    const FLinearColor Steel = RGB(0xe9eef7), Shadow = RGB(0x3a2c55), Smoke = RGB(0x5d5672), Venom = RGB(0x8be04e),
                       Blood = RGB(0xe0284a), Sand = RGB(0xd9b77a);
    const FTones Blade = FTones::From(Steel);
    // A steel blade at Center pointing along Dir, crumbling away as Burn runs 0..1.
    auto Dagger = [&](const FVector& Center, const FVector& Dir, float Length, float Width, float Burn = 0)
    {
        const FVector N = Dir.GetSafeNormal();
        if (N.IsZero()) return;
        Crystal(Blade,Center-N*(Length*.35f),Center+N*(Length*.65f),Width,4,.2f,.35f,C,Burn,7);
    };
    // A blade thrown From → To, leaving Start seconds after the release and Travel seconds in the air; it sticks for Stay seconds.
    auto Throw = [&](const FVector& From, const FVector& To, float Start, float Travel, float Scale, const FLinearColor& Trail,
                     float Lob = 0, float Stay = .9f)
    {
        const float T = After(Start,Travel);
        if (T<0) return;
        const FVector Dir = (To-From).GetSafeNormal();
        if (T<1)
        {
            const FVector P = Fly(From,To,Start,Travel,Lob);
            const FVector Ahead = Fly(From,To,Start-.01f,Travel,Lob)-P;
            const FVector Heading = Ahead.IsNearlyZero() ? Dir : Ahead.GetSafeNormal();
            Dagger(P,Heading,34*Scale,4.5f*Scale);
            const float Run = FMath::Min(FVector::Dist(From,P),170*Scale);
            Streak(Look(Stroke,Trail,T,1,{1,0}),P-Heading*Run,P,5*Scale);
            return;
        }
        const float A = (S-Start-Travel)/Stay;
        if (A<1) Dagger(To-Dir*(10*Scale),Dir,34*Scale,4.5f*Scale,FMath::SmoothStep(.6f,1.f,A));
    };
    // A crescent cut through Center as seen on screen, rolled Roll degrees, Life seconds from Start.
    auto Slash = [&](const FVector& Center, float Radius, float Roll, float Width, const FLinearColor& Color, float Start,
                     float Life = .45f, float Sweep = 150)
    {
        const float A = After(Start,Life);
        if (!Live(A)) return;
        const float Turn = FMath::DegreesToRadians(Roll);
        const FVector U = Right*FMath::Cos(Turn)+Up*FMath::Sin(Turn), V = Up*FMath::Cos(Turn)-Right*FMath::Sin(Turn);
        const float Grow = FMath::SmoothStep(0.f,.25f,A), Fade = 1-FMath::SmoothStep(.65f,1.f,A);
        Arc(Look(Stroke,Color,A,Fade,{.6f,0}),Center-V*(Radius*.75f),U,V,Radius,90-Sweep*.5f,FMath::Max(Sweep*Grow,1.f),
            Width*(1-.4f*A));
    };
    const FVector End = R.Shape==Spells::Line ? FVector(O.X,O.Y,H.Z)+D*R.Reach : H;
    if (Charging && Id!=3 && Id!=4 && Id!=6 && Id!=12 && Id!=13 && Id!=19)
    {
        Swirl(Foot,(80+10*Rank)*K,C,At(Q),1,5,.5f,true,true);
        Halo(Tip,(20+20*Q)*K,C,.5f+.5f*Q);
    }
    switch (Id)
    {
    case 0: // Find the Seam: the eye finds the seam in the guard and two quick cuts open it.
    {
        Sigil(HitFoot,(55+10*Rank)*K,C,Charging ? Q*.25f : .25f+After(0,1.f)*.75f,4,4,Charging ? -Q*2 : S*2);
        if (Charging)
        {
            Gather(Tip,22*K,C,4);
            Streak(Look(Stroke,C,0,Q,{.3f,0}),H-Up*(50*Q*K),H+Up*(50*Q*K),3*K);
            break;
        }
        const float A = After(0,.8f);
        if (Live(A)) Streak(Look(Stroke,Pale,A,1-A,{.2f,0}),H-Up*(75*K),H+Up*(75*K),(5+Rank)*K*(1-A));
        Slash(H,75*K,35,17*K,C,0);
        Slash(H,75*K,-35,17*K,C,.06f);
        Slash(H,70*K,35,6*K,Steel,0,.4f);
        Slash(H,70*K,-35,6*K,Steel,.06f,.4f);
        Splash(H,70*K,C,.04f,.4f,4);
        Ripple(HitFoot,(90+12*Rank)*K,C,.04f,.5f,4);
        Flash(H,100*K,C,.03f,2);
        Spray(H,Steel,{.Style = Glint,.Count = 5+2*Rank,.Life = .5f,.MinSpeed = 60,.MaxSpeed = 160,.Gravity = FVector::ZeroVector,
                       .Damping = 200,.Size = 14,.bLight = true});
        Spray(H,C,{.Style = Shard,.Count = 6+2*Rank,.Life = .35f,.MinSpeed = 200,.MaxSpeed = 400,.Size = 4,.Aspect = 3});
        break;
    }
    case 1: // Fan of Razors: spinning razors whirl out across the cone and nick everything in it.
    {
        const int32 Count = 5+2*Rank;
        if (Charging)
        {
            for (int32 I=0; I<Count; ++I)
            {
                const FVector Out = Rad((float(I)/(Count-1)*2-1)*R.Spread*Q);
                Along(Look(Shard,I%2 ? C : Steel,.2f),Tip+Out*(16*K),Out,3*K,11*K);
            }
            Halo(Tip,30*K*Q,C);
            break;
        }
        const float Sweep = After(0,.6f);
        if (Live(Sweep))
            Arc(Look(Stroke,C,Sweep,1-Sweep,{.6f,0}),Foot+Z*4,D,Y,R.Reach*FMath::Min(1.f,.3f+Sweep*2),-R.Spread,2*R.Spread,
                16*K*(1-Sweep),true);
        for (int32 I=0; I<Count; ++I)
        {
            const float F = float(I)/(Count-1)*2-1;
            const FVector Out = Rad(F*R.Spread);
            const float A = After(FMath::Abs(F)*.03f,.5f);
            if (!Live(A)) continue;
            const FVector P = Tip+Out*(R.Reach*FMath::Sqrt(A));
            const float Spin = Clock*40+I;
            for (int32 Blade2=0; Blade2<2; ++Blade2)
            {
                const float W = Spin+Blade2*HALF_PI;
                Along(Look(Shard,I%2 ? C : Steel,A),P,Right*FMath::Cos(W)+Up*FMath::Sin(W),6*K,22*K);
            }
            Wisp(P,Out,R.Reach*.45f,9*K,I%2 ? C : Pale,A,(I%2 ? 1 : -1)*10.f);
        }
        Spray(O+D*R.Reach*.8f,C,{.Style = Shard,.Count = 10+2*Rank,.Start = .2f,.Life = .4f,.MinSpeed = 120,.MaxSpeed = 300,
                                 .Direction = D,.Spread = R.Spread,.Radius = R.Reach*.3f,.Size = 4,.Aspect = 3});
        Spray(O+D*R.Reach*.7f,Blood,{.Style = Blob,.Count = 6+2*Rank,.Start = .15f,.Life = .5f,.MinSpeed = 80,.MaxSpeed = 200,
                                     .Gravity = FVector(0,0,-700),.Radius = R.Reach*.25f,.Size = 4,.Aspect = 1.6f});
        break;
    }
    case 2: // Pin the Heel: a knife flies low and pins the target's heel to the floor in a ring of frost.
    {
        if (Charging)
        {
            Dagger(Tip,D,30*K*FMath::Max(Q,.3f),4*K);
            Gather(Tip,22*K,C,4);
            break;
        }
        const FVector Pin = HitFoot+Z*6-D*20;
        Throw(Tip,Pin,0,.1f,1.4f*K,C,0,1.f);
        Swirl(HitFoot,(90+12*Rank)*K,C,.1f,.9f,4,-.3f,true);
        Ripple(HitFoot,(110+15*Rank)*K,C,.1f,.7f,12+2*Rank);
        Ripple(HitFoot,(60+10*Rank)*K,Pale,.16f,.6f,0,.3f);
        Cracks(HitFoot,(90+12*Rank)*K,C,.1f,1.f,6+Rank,.15f);
        Splash(Pin+Z*20,60*K,Pale,.1f,.35f,6);
        Flash(Pin,70*K,C,.1f,4);
        Spray(Pin,Pale,{.Style = Shard,.Count = 8+2*Rank,.Start = .1f,.Life = .4f,.MinSpeed = 150,.MaxSpeed = 350,.Spread = 70,
                        .Size = 4,.Aspect = 2.5f});
        Spray(HitFoot,RGB(0xdff4ff),{.Style = Puff,.Count = 5,.Start = .1f,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 120,.Spread = 80,
                                     .Gravity = FVector(0,0,30),.Damping = 150,.Radius = 25,.Size = 20*K,.Opacity = .8f});
        break;
    }
    case 3: // Under the Ribs: the assassin vanishes in smoke, steps out behind and drives the blade up through the ribs.
    {
        const FVector Behind = H+D*60;
        if (Charging)
        {
            Swirl(Foot,90*K,Shadow,At(Q),1,6,.6f,true,true);
            Gather(Tip,22*K,C,4);
            break;
        }
        Spray(O,Shadow,{.Style = Puff,.Count = 7,.Life = .6f,.MinSpeed = 60,.MaxSpeed = 160,.Spread = 90,.Gravity = FVector(0,0,60),
                        .Damping = 150,.Radius = 30,.Size = 30*K});
        Spray(Behind-Z*40,Shadow,{.Style = Puff,.Count = 6,.Start = .03f,.Life = .6f,.MinSpeed = 50,.MaxSpeed = 140,.Spread = 90,
                                  .Gravity = FVector(0,0,60),.Damping = 150,.Radius = 25,.Size = 26*K});
        const float A = After(.04f,.35f);
        if (Live(A))
        {
            const FVector Low = Behind-Z*50, High = H-D*30+Z*40;
            Streak(Look(Stroke,C,A,1-A,{1,0}),Low,FMath::Lerp(Low,High,FMath::Min(1.f,A*3)),(12+2*Rank)*K*(1-.5f*A));
            Streak(Look(Stroke,Steel,A,1-A,{.2f,0}),Low,FMath::Lerp(Low,High,FMath::Min(1.f,A*3)),4*K);
        }
        Slash(H,65*K,75,13*K,C,.06f,.35f,170);
        Flash(H,100*K,C,.06f,4);
        Splash(H,70*K,Blood,.08f,.35f,7);
        Spray(H,Blood,{.Style = Blob,.Count = 8+3*Rank,.Start = .06f,.Life = .55f,.MinSpeed = 150,.MaxSpeed = 350,.Direction = -D+Z,
                       .Spread = 60,.Gravity = FVector(0,0,-900),.Size = 5,.Aspect = 1.6f});
        Puddle(HitFoot-D*30,(30+8*Rank)*K,Blood,.25f,1.f,4);
        break;
    }
    case 4: // Cut and Run: one spinning cut all round, then a dash away in a gust of speed.
    {
        if (Charging)
        {
            Swirl(Foot,R.Reach*.6f,C,At(Q),1,5,.5f,true,true);
            Gather(Tip,22*K,C,4);
            break;
        }
        const float A = After(0,.35f);
        if (Live(A))
        {
            const float Grow = FMath::SmoothStep(0.f,.4f,A);
            Arc(Look(Stroke,C,A,1-FMath::SmoothStep(.5f,1.f,A),{.6f,0}),Foot+Z*35,D,Y,R.Reach*.75f,0,360*Grow,(14+2*Rank)*K,true);
            Arc(Look(Stroke,Steel,A,1-A,{.2f,0}),Foot+Z*36,D,Y,R.Reach*.75f,0,360*Grow,5*K,true);
        }
        Ripple(Foot,R.Reach,C,0,.5f,10+2*Rank);
        for (int32 I=0; I<6+2*Rank; ++I)
        {
            const float W = After(.12f+I*.02f,.45f);
            const FVector Side = Y*((I%2 ? 1 : -1)*(15+I*6.f));
            Wisp(O+Side+Z*(I%3*20-20)-D*(40+260*W),-D,140,6*K,I%2 ? C : Pale,W);
        }
        Spray(Foot+Z*5,Sand,{.Style = Dust,.Count = 6+Rank,.Start = .1f,.Life = .6f,.MinSpeed = 150,.MaxSpeed = 300,.Direction = -D,
                             .Spread = 40,.Gravity = FVector::ZeroVector,.Damping = 250,.Radius = 20,.Size = 16*K,.Opacity = .8f});
        break;
    }
    case 5: // Wrist Nick: a flick of the blade at the wrist; the grip weakens and drips.
    {
        const FVector Wrist = H+Y*(28*K)-Z*10;
        if (Charging)
        {
            Gather(Tip,20*K,C,3);
            Arc(Look(Stroke,Pale,0,.6f,{.6f,0}),Tip,Right,Up,20*K,90,200*Q,3*K);
            break;
        }
        Slash(Wrist,45*K,120,13*K,C,0,.45f,220);
        Slash(Wrist,40*K,120,5*K,Steel,0,.4f,220);
        Splash(Wrist,50*K,C,.03f,.4f,5);
        Ripple(HitFoot,(70+10*Rank)*K,C,.05f,.5f,3+Rank);
        Flash(Wrist,70*K,C,.02f,2);
        Spray(Wrist,C,{.Style = Blob,.Count = 5+2*Rank,.Start = .04f,.Life = .7f,.Window = .4f,.MinSpeed = 10,.MaxSpeed = 40,
                       .Direction = -Z,.Spread = 25,.Gravity = FVector(0,0,-500),.Size = 4,.Aspect = 1.8f});
        Puddle(FVector(Wrist.X,Wrist.Y,HitFoot.Z),(32+8*Rank)*K,C,.08f,1.f,3);
        for (int32 I=0; I<2+Rank; ++I)
        {
            const float A = After(.08f+I*.08f,.4f);
            if (!Live(A)) continue;
            const FVector Top = H+Z*(60-60*A)+Y*((I-Rank*.5f)*20);
            Streak(Look(Stroke,C,A,1-A,{1,0}),Top+Z*30,Top,5*K);
        }
        break;
    }
    case 6: // Hold Your Breath: the shadows draw in, the assassin goes still, and the held breath hardens into power.
    {
        if (Charging)
        {
            Swirl(Foot,130*K,Shadow,At(Q),1,6,.7f,true,true);
            for (int32 I=0; I<6; ++I)
            {
                const FVector P = Foot+Rad(I*60+Q*90)*(130*(1-Q)+30)+Z*(30+I%3*25);
                Sprite(Look(Puff,Smoke,.3f+.4f*Q,1-.5f*Q),P,(26-10*Q)*K);
            }
            Halo(O,50*K*Q,C,.6f);
            break;
        }
        Funnel(Foot,48*K,62*K,(150+20*Rank)*K,C,After(0,1.1f),2,.8f,1.8f,.3f,0,.25f,.85f);
        Sigil(Foot,(90+15*Rank)*K,C,After(0,1.1f),5,10,S*.5f);
        Ripple(Foot,(140+20*Rank)*K,C,0,.5f,10);
        Halo(O,90*K,C,1-FMath::SmoothStep(.3f,1.f,S));
        for (int32 I=0; I<6+2*Rank; ++I)
        {
            const float A = After(.03f*I,.6f);
            const FVector Out = Rad(I*360.f/(6+2*Rank));
            Wisp(Foot+Out*(45*K)+Z*(20+180*A),Z,90,5*K,I%2 ? C : Pale,A);
        }
        Spray(O,Shadow,{.Style = Puff,.Count = 6,.Life = .7f,.MinSpeed = 120,.MaxSpeed = 220,.Spread = 90,.Gravity = FVector::ZeroVector,
                        .Damping = 200,.Radius = 30,.Size = 28*K,.Opacity = .8f});
        break;
    }
    case 7: // Twist the Knife: the blade goes in and turns, wringing out a spiral of red.
    {
        if (Charging)
        {
            const float W = Q*PI*3;
            Dagger(Tip,D*FMath::Cos(W)+Z*FMath::Sin(W),28*K,4*K);
            Gather(Tip,22*K,C,4);
            break;
        }
        const float In = FMath::Min(1.f,S/.06f);
        Dagger(H-D*(70-40*In),D,36*K,5*K,FMath::SmoothStep(.6f,1.f,After(0,1.f)));
        const float A = After(.04f,.7f);
        if (Live(A))
            for (int32 I=0; I<3; ++I)
                Arc(Look(Stroke,I ? C : Blood,A,1-FMath::SmoothStep(.6f,1.f,A),{.6f,0}),H,Right,Up,(70+10*Rank)*K,S*900+I*120,
                    220,(12+2*Rank)*K*(1-.5f*A),false,45*K);
        const float Wring = After(.04f,.5f);
        if (Live(Wring)) Sprite(Look(SpellFx::Swirl,C,Wring,1,{4,1.2f}),H,100*K,S*6);
        Splash(H,60*K,Blood,.06f,.4f,6);
        Flash(H,90*K,C,.04f,3);
        Spray(H,Blood,{.Style = Blob,.Count = 7+2*Rank,.Start = .05f,.Life = .55f,.MinSpeed = 120,.MaxSpeed = 300,.Spread = 120,
                       .Gravity = FVector(0,0,-800),.Size = 5,.Aspect = 1.6f});
        for (int32 I=0; I<2+Rank; ++I)
            Fire(HitFoot+Rad(I*120.f+40)*(28*K),(10+I%2*5)*K,I%2 ? C : Blood,After(.12f+I*.05f,.8f));
        break;
    }
    case 8: // Rain of Dirks: a sigil marks the ground and a hail of daggers drops into it.
    {
        const int32 Count = 8+3*Rank;
        Sigil(HitFoot,R.Spread,C,Charging ? Q*.25f : .25f+After(0,1.1f)*.75f,Count,Count,Charging ? Q : 1+S*.3f);
        if (Charging)
        {
            for (int32 I=0; I<Count; ++I)
            {
                const FVector P = HitFoot+Rad(I*137.5f)*(R.Spread*FMath::Sqrt(FMath::Frac(I*.618f)))+Z*(320+I%3*30);
                if (Q>I/float(Count)) Glow(Look(Glint,Steel,0),P,16);
            }
            Gather(Tip,24*K,C,5);
            break;
        }
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Floor = HitFoot+Rad(I*137.5f)*(R.Spread*FMath::Sqrt(FMath::Frac(I*.618f)))+Z*8;
            const float Start = I*.025f;
            Throw(Floor+Z*360+D*30,Floor+Z*10,Start,.12f,1.2f*K,I%2 ? C : Steel,0,.8f);
            Ripple(Floor-Z*8,40*K,C,Start+.12f,.4f,0,.3f);
        }
        Ripple(HitFoot,R.Spread*1.1f,C,.1f,.6f,Count);
        Spray(HitFoot,Sand,{.Style = Puff,.Count = 8,.Start = .12f,.Life = .7f,.Window = .25f,.MinSpeed = 40,.MaxSpeed = 120,.Spread = 80,
                            .Gravity = FVector(0,0,40),.Damping = 120,.Radius = R.Spread*.8f,.Size = 20*K,.Opacity = .8f});
        Spray(HitFoot,Steel,{.Style = Glint,.Count = Count,.Start = .12f,.Life = .5f,.Window = .3f,.MinSpeed = 20,.MaxSpeed = 60,
                             .Radius = R.Spread*.8f,.Size = 14,.bLight = true});
        break;
    }
    case 9: // Thread the Heart: a needle pulls a pink thread straight through the heart.
    {
        if (Charging)
        {
            Gather(Tip,24*K,C,5);
            Along(Look(Shard,Steel,.2f),Tip+D*(14*K),D,2*K,16*K*Q);
            Halo(Tip,(20+30*Q)*K,C);
            break;
        }
        const float Run = FMath::Min(1.f,S/.12f);
        const FVector Head = FMath::Lerp(Tip,End,1-FMath::Square(1-Run));
        const float Fade = 1-FMath::SmoothStep(.6f,1.f,S);
        if (Fade>0)
        {
            TArray<FVector, TInlineAllocator<24>> Thread;
            for (int32 I=0; I<=20; ++I)
            {
                const float T = I/20.f;
                const float Wave = FMath::Sin(T*18-Clock*24)*(14+4*Rank)*(1-Run*.6f)*FMath::Sin(PI*T);
                Thread.Add(FMath::Lerp(Head,Tip,T)+Y*Wave+Z*(Wave*.5f));
            }
            Path(Look(Stroke,C,0,Fade,{1,0}),Thread,[this](float) { return 6.f*K; });
            Streak(Look(Stroke,Steel,0,Fade,{.2f,0}),Head-D*(40*K),Head,6*K);
        }
        const float Hit = .12f*FVector::Dist(Tip,H)/FMath::Max(1.f,FVector::Dist(Tip,End));
        Flash(H,100*K,C,Hit,2);
        Splash(H,95*K,C,Hit,.45f,6);
        Halo(H,90*K,Blood,1-FMath::SmoothStep(.1f,.6f,S));
        Spray(H,Blood,{.Style = Blob,.Count = 6+2*Rank,.Start = Hit,.Life = .5f,.MinSpeed = 150,.MaxSpeed = 300,.Direction = D,.Spread = 50,
                       .Gravity = FVector(0,0,-900),.Size = 5,.Aspect = 1.6f});
        Ripple(FVector(End.X,End.Y,HitFoot.Z),(80+15*Rank)*K,C,.12f,.5f,6);
        break;
    }
    case 10: // Sleeve Knife: a blade slides out of the sleeve and is gone before anyone sees it.
    {
        if (Charging)
        {
            Along(Look(Shard,Steel,.2f),Tip+D*(8*K*Q),D,2.5f*K,(6+10*Q)*K);
            Glow(Look(Glint,Steel,0),Tip+Z*6,18*K*Q);
            Halo(Tip,24*K,C,Q);
            break;
        }
        Throw(Tip,End,0,.07f+.02f*Rank,1.3f*K,C,0,.6f);
        for (int32 I=0; I<2+Rank; ++I)
            Wisp(FMath::Lerp(Tip,End,FMath::Min(1.f,S/.09f))+Y*((I-1)*12.f),D,R.Reach*.5f,6*K,I%2 ? C : Steel,After(I*.02f,.5f));
        const float Hit = .07f+.02f*Rank;
        Flash(H,90*K,Steel,Hit,4);
        Splash(H,70*K,C,Hit,.4f,5);
        Ripple(HitFoot,(70+10*Rank)*K,C,Hit,.45f,5);
        Spray(H,Steel,{.Style = Stroke,.Count = 6+2*Rank,.Start = Hit,.Life = .3f,.MinSpeed = 200,.MaxSpeed = 450,.Size = 2,.Aspect = 5});
        if (R.Shape==Spells::Line) Ripple(FVector(End.X,End.Y,HitFoot.Z),80*K,C,Hit,.45f,6);
        break;
    }
    case 11: // Hemlock Dart: a dart dripping green finds its mark and the poison blooms.
    {
        if (Charging)
        {
            Spray(Tip,Venom,{.Style = Blob,.Count = 4,.Life = .3f,.Window = .2f,.MinSpeed = 0,.MaxSpeed = 20,.Direction = -Z,.Spread = 20,
                             .Gravity = FVector(0,0,-400),.Size = 3,.Aspect = 1.8f,.bLoop = true});
            Sprite(Look(Blob,Venom,.2f,1,{0,1}),Tip,(4+6*Q)*K);
            Gather(Tip,20*K,Venom,4);
            break;
        }
        const float Hit = .1f;
        const float T = After(0,Hit);
        if (Live(T))
        {
            const FVector P = Fly(Tip,H,0,Hit);
            Streak(Look(Stroke,Venom,T,1,{1,0}),P-D*(60*K),P,4*K);
            Along(Look(Shard,C,.2f),P,D,2.5f*K,12*K);
        }
        Splash(H,60*K,Venom,Hit,.35f,7);
        Flash(H,70*K,C,Hit,3);
        Puddle(HitFoot,(55+12*Rank)*K,RGB(0x6fd43a),Hit,1.1f,6+Rank);
        Spray(H,C,{.Style = Puff,.Count = 6+Rank,.Start = Hit,.Life = .9f,.Window = .2f,.MinSpeed = 30,.MaxSpeed = 90,.Spread = 90,
                   .Gravity = FVector(0,0,50),.Damping = 80,.Radius = 25,.Size = 24*K,.Opacity = .85f});
        Spray(H,Venom,{.Style = Blob,.Count = 6+2*Rank,.Start = Hit,.Life = .7f,.Window = .3f,.MinSpeed = 20,.MaxSpeed = 60,.Direction = -Z,
                       .Spread = 40,.Gravity = FVector(0,0,-500),.Radius = 15,.Size = 4,.Aspect = 1.8f});
        break;
    }
    case 12: // Scatter Caltrops: a handful of iron caltrops rains down all round the caster.
    {
        const int32 Count = 10+3*Rank;
        const FTones Iron = FTones::From(RGB(0x8a86a0));
        if (Charging)
        {
            Swirl(Foot,R.Reach*.5f,C,At(Q),1,5,.5f,true,true);
            for (int32 I=0; I<3+Rank; ++I)
            {
                const FVector P = Tip+Rad(I*120+Q*200)*(8*K);
                Crystal(Iron,P,P+Z*(8*K),4*K,3,.3f,Q,C,0,uint32(I));
            }
            break;
        }
        for (int32 I=0; I<Count; ++I)
        {
            const float Spot = FMath::Frac(I*.618f);
            const FVector Floor = Foot+Rad(I*360.f/Count+Spot*20)*(R.Reach*(.35f+.65f*Spot))+Z*2;
            const float Travel = .18f+.06f*Spot;
            const float T = After(0,Travel);
            const float Burn = FMath::SmoothStep(.7f,1.f,After(Travel,1.f));
            const FVector P = T<1 ? Fly(O,Floor,0,Travel,90) : Floor;
            const float Spin = T<1 ? S*20+I : I;
            const FVector Tilt = (Z+(Rad(Spin*60)*(T<1 ? .8f : .2f))).GetSafeNormal();
            Crystal(Iron,P,P+Tilt*(14*K),6*K,3,.25f,.4f,C,Burn,uint32(I));
            if (T<1) Streak(Look(Stroke,C,T,1,{1,0}),FMath::Lerp(O,P,.7f),P,3*K);
        }
        Ripple(Foot,R.Reach,C,.15f,.55f,Count);
        Spray(Foot,Sand,{.Style = Puff,.Count = 8,.Start = .18f,.Life = .6f,.Window = .1f,.MinSpeed = 30,.MaxSpeed = 90,.Spread = 80,
                         .Gravity = FVector(0,0,30),.Damping = 120,.Radius = R.Reach*.7f,.Size = 16*K,.Opacity = .75f});
        Flash(O,70*K,C,0,3);
        break;
    }
    case 13: // Rooftop Sprint: the assassin coils, then bolts, leaving afterimages and a wake of wind.
    {
        if (Charging)
        {
            Swirl(Foot,100*K,C,At(Q),1,6,.6f,true,true);
            Gather(O,30*K,C,4);
            break;
        }
        for (int32 I=0; I<8+2*Rank; ++I)
        {
            const float A = After(I*.025f,.45f);
            const FVector Side = Y*((I%2 ? 1 : -1)*(20+I%4*14.f));
            Wisp(O+Side+Z*(I%3*30-35)-D*(20+220*A),-D,160,(5+I%2*3)*K,I%3 ? C : Pale,A,(I%2 ? 1 : -1)*8.f);
        }
        for (int32 I=0; I<2+Rank; ++I)
        {
            const float A = After(.03f+I*.05f,.5f);
            if (Live(A)) Sprite(Look(Puff,C,.3f+.5f*A,(1-A)*.7f),O-D*(60+50*I)*K,(40-6*I)*K);
        }
        Ripple(Foot,(90+15*Rank)*K,C,0,.4f,8);
        Spray(Foot+Z*5,Sand,{.Style = Dust,.Count = 6+Rank,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 380,.Direction = -D+Z*.3f,.Spread = 35,
                             .Gravity = FVector::ZeroVector,.Damping = 250,.Radius = 20,.Size = 16*K,.Opacity = .8f});
        Flash(O,80*K,C,0,2);
        break;
    }
    case 14: // Pocket Sand: a fistful of sand bursts into a blinding cloud across the cone.
    {
        if (Charging)
        {
            Spray(Tip,Sand,{.Style = Dust,.Count = 4,.Life = .25f,.MinSpeed = 30,.MaxSpeed = 60,.Direction = -Z,.Spread = 30,
                            .Gravity = FVector(0,0,-300),.Size = 6,.bLoop = true});
            Sprite(Look(Puff,Sand,.3f),Tip,(8+8*Q)*K);
            break;
        }
        Spray(Tip,Sand,{.Style = Dust,.Count = 12+3*Rank,.Life = .6f,.MinSpeed = R.Reach*1.6f,.MaxSpeed = R.Reach*3.f,.Direction = D,
                        .Spread = R.Spread,.Gravity = FVector(0,0,-200),.Damping = 300,.Size = 18*K,.Opacity = .9f});
        Spray(O+D*R.Reach*.55f,C,{.Style = Puff,.Count = 7+2*Rank,.Start = .05f,.Life = .9f,.Window = .15f,.MinSpeed = 30,.MaxSpeed = 90,
                                  .Direction = D,.Spread = R.Spread,.Gravity = FVector(0,0,30),.Damping = 100,.Radius = R.Reach*.35f,
                                  .Size = 30*K,.Opacity = .85f});
        Spray(Tip,RGB(0xa88a55),{.Style = Shard,.Count = 14+4*Rank,.Life = .5f,.MinSpeed = 300,.MaxSpeed = 600,.Direction = D,
                                 .Spread = R.Spread,.Gravity = FVector(0,0,-600),.Size = 2.5f,.Aspect = 1.5f});
        const float A = After(0,.7f);
        if (Live(A))
            Arc(Look(Stroke,Sand,A,1-A,{.6f,0}),Foot+Z*3,D,Y,R.Reach*FMath::Min(1.f,.4f+A*2),-R.Spread,2*R.Spread,10*K*(1-A),true);
        break;
    }
    case 15: // False Opening: a pale feint draws the guard and the real cut comes from the other side.
    {
        if (Charging)
        {
            Arc(Look(Stroke,Pale,0,.6f,{.6f,0}),H+Y*(40*K),Right,Up,55*K,30,150*Q,6*K);
            Gather(Tip,22*K,C,4);
            break;
        }
        Spray(H+Right*(60*K),Smoke,{.Style = Puff,.Count = 6,.Life = .6f,.MinSpeed = 40,.MaxSpeed = 110,.Spread = 90,
                                    .Gravity = FVector(0,0,40),.Damping = 150,.Radius = 20,.Size = 32*K,.Opacity = .85f});
        Slash(H+Right*(60*K),55*K,60,8*K,Pale,0,.25f,140);
        Slash(H,(80+8*Rank)*K,-60,(17+2*Rank)*K,C,.05f,.45f,170);
        Slash(H,(75+8*Rank)*K,-60,6*K,Steel,.05f,.4f,170);
        Splash(H-Right*(20*K),70*K,C,.08f,.4f,5);
        Sigil(HitFoot,(85+12*Rank)*K,C,.25f+After(0,1.f)*.75f,3,3,S*-3);
        Flash(H,90*K,C,.06f,3);
        Spray(H,C,{.Style = Shard,.Count = 6+2*Rank,.Start = .06f,.Life = .4f,.MinSpeed = 200,.MaxSpeed = 400,.Direction = -Right,.Spread = 50,
                   .Size = 4,.Aspect = 3});
        break;
    }
    case 16: // Blackjack: a cosh cracks down on the head and stars spin round it.
    {
        const FTones Leather = FTones::From(RGB(0x6b4a3a));
        if (Charging)
        {
            const FVector Club = Tip+Z*(30*Q*K);
            Rock(Leather,Club,10*K,FVector(1,1,1.8f),3,FQuat(Y,Q*1.2f));
            Gather(Club,24*K,C,4);
            break;
        }
        if (S<.12f) Rock(Leather,H+Z*(60-40*FMath::Min(1.f,S/.06f)),11*K,FVector(1,1,1.8f),3,FQuat(Y,1.2f));
        Splash(H+Z*45,(100+12*Rank)*K,C,.04f,.45f,6);
        Flash(H+Z*45,100*K,RGB(0xfff1b0),.04f,4);
        const float A = After(.08f,1.1f);
        if (Live(A))
        {
            const float Spin = S*300;
            Arc(Look(Stroke,C,A,1-FMath::SmoothStep(.7f,1.f,A),{.6f,0}),H+Z*85,D,Y,(35+5*Rank)*K,Spin,260,4*K,true);
            for (int32 I=0; I<3+Rank; ++I)
                Glow(Look(Glint,RGB(0xffe680),0,1-FMath::SmoothStep(.7f,1.f,A)),
                     H+Z*85+Rad(Spin+I*360.f/(3+Rank))*((35+5*Rank)*K),22);
        }
        Ripple(HitFoot,(70+10*Rank)*K,C,.05f,.45f,6);
        Spray(H+Z*45,Steel,{.Style = Stroke,.Count = 6+Rank,.Start = .04f,.Life = .3f,.MinSpeed = 250,.MaxSpeed = 450,.Spread = 80,
                            .Gravity = FVector::ZeroVector,.Size = 3,.Aspect = 4});
        break;
    }
    case 17: // Knife Fan: a fan of knives spreads from the hand and stakes out the cone.
    {
        const int32 Count = 5+2*Rank;
        if (Charging)
        {
            for (int32 I=0; I<Count; ++I)
            {
                const FVector Out = Rad((float(I)/(Count-1)*2-1)*R.Spread*Q);
                Dagger(Tip+Out*(10*K),Out+Z*.3f,22*K,3*K);
            }
            Gather(Tip,26*K,C,5);
            break;
        }
        for (int32 I=0; I<Count; ++I)
        {
            const float F = float(I)/(Count-1)*2-1;
            const FVector Out = Rad(F*R.Spread);
            const float Reach = R.Reach*(.75f+.25f*FMath::Frac(I*.618f));
            Throw(Tip,Foot+Out*Reach+Z*16,FMath::Abs(F)*.02f,.14f,1.3f*K,I%2 ? C : Steel,20,.9f);
            Ripple(Foot+Out*Reach,40*K,C,.14f+FMath::Abs(F)*.02f,.45f,0,.3f);
        }
        const float Sweep = After(0,.5f);
        if (Live(Sweep))
            for (int32 I=0; I<2; ++I)
                Arc(Look(Stroke,I ? Steel : C,Sweep,1-Sweep,{.6f,0}),Foot+Z*(4+I),D,Y,(120+60*I)*K*(.6f+.4f*Sweep),-R.Spread,
                    2*R.Spread,(I ? 5 : 12)*K*(1-Sweep),true);
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad((float(I)/(Count-1)*2-1)*R.Spread);
            Wisp(Tip+Out*(R.Reach*.6f*FMath::Min(1.f,S/.14f)),Out,R.Reach*.4f,5*K,I%2 ? C : Steel,After(0,.45f));
        }
        Flash(Tip,90*K,Steel,0,4);
        Spray(O+D*R.Reach*.8f,Steel,{.Style = Glint,.Count = Count,.Start = .14f,.Life = .5f,.MinSpeed = 20,.MaxSpeed = 50,
                                     .Radius = R.Reach*.3f,.Size = 14,.bLight = true});
        break;
    }
    case 18: // Viper Flask: a flask of venom arcs over, shatters and floods the ground with hissing poison.
    {
        const float Travel = .2f;
        if (Charging)
        {
            Sprite(Look(Blob,C,.2f,1,{0,1}),Tip+Z*10,(8+8*Q)*K);
            Swirl(Tip+Z*10,40*K,C,At(Q),1,4,.6f,false,true);
            Halo(Tip+Z*10,40*K*Q,C);
            break;
        }
        const float T = After(0,Travel);
        if (Live(T))
        {
            const FVector P = Fly(Tip,H,0,Travel,140);
            Sprite(Look(Blob,C,.2f,1,{0,1}),P,14*K,S*12);
            Crystal(Blade,P+Z*(12*K),P+Z*(26*K),4*K,4,.3f,0,C);
            Streak(Look(Stroke,C,T,1,{1,0}),Fly(Tip,H,.05f,Travel,140),P,4*K);
        }
        const float Land = After(Travel,.6f);
        Crown(HitFoot,25*K,R.Spread*.55f,(60+10*Rank)*K,C,Land,9,.15f,.6f);
        Puddle(HitFoot,R.Spread*.85f,C,Travel,1.05f,8+Rank);
        Splash(H-Z*30,80*K,Venom,Travel,.4f,9);
        Flash(H,100*K,C,Travel,4);
        Spray(H,Steel,{.Style = Shard,.Count = 10,.Start = Travel,.Life = .45f,.MinSpeed = 200,.MaxSpeed = 450,.Size = 4,.Aspect = 2});
        Spray(HitFoot,C,{.Style = Puff,.Count = 7+Rank,.Start = Travel+.05f,.Life = .8f,.Window = .2f,.MinSpeed = 30,.MaxSpeed = 90,
                         .Spread = 70,.Gravity = FVector(0,0,60),.Damping = 80,.Radius = R.Spread*.5f,.Size = 26*K,.Opacity = .85f});
        for (int32 I=0; I<4+Rank; ++I)
        {
            const FVector Out = Rad(I*360.f/(4+Rank)+20);
            const float A = After(Travel+.05f+I*.02f,.5f);
            Wisp(HitFoot+Z*8+Out*(R.Spread*(.2f+.6f*FMath::Max(0.f,A))),Out,90,6*K,I%2 ? C : Venom,A,(I%2 ? 1 : -1)*30.f);
        }
        break;
    }
    case 19: // The Last Throw: shadows coil round one great blade, thrown with everything; it lands like a verdict.
    {
        const float Travel = .14f;
        if (Charging)
        {
            Sigil(Foot,(100+15*Rank)*K,C,Q*.25f,3,6,Q*2);
            Swirl(Tip,(90-40*Q)*K,Shadow,At(Q),1,6,.8f,false,true);
            Dagger(Tip+Z*20,Z+D*.3f,(30+40*Q)*K,(4+4*Q)*K);
            Halo(Tip,(40+60*Q)*K,C,Q);
            for (int32 I=0; I<5; ++I)
            {
                const FVector P = O+Rad(I*72+Q*120)*(110*(1-Q)+30)+Z*(I%2*30);
                Sprite(Look(Puff,Shadow,.3f+.4f*Q,1-.4f*Q),P,(28-10*Q)*K);
            }
            break;
        }
        const float T = After(0,Travel);
        if (Live(T))
        {
            const FVector P = Fly(Tip,H,0,Travel);
            Dagger(P,D,(70+10*Rank)*K,9*K);
            Streak(Look(Stroke,C,T,1,{1,0}),Tip,P,(16+3*Rank)*K);
            Streak(Look(Stroke,Steel,T,1,{.2f,0}),FMath::Lerp(Tip,P,.4f),P,5*K);
        }
        else Dagger(H-D*30,D,(70+10*Rank)*K,9*K,FMath::SmoothStep(.6f,1.f,After(Travel,1.f)));
        for (int32 I=0; I<4; ++I)
            Wisp(FMath::Lerp(Tip,H,FMath::Min(1.f,S/Travel))+Y*((I-1.5f)*18)+Z*((I%2)*20-10),D,R.Reach*.4f,4*K,I%2 ? C : Pale,
                 After(I*.02f,.4f));
        Slash(H,(80+10*Rank)*K,40,(15+2*Rank)*K,C,Travel,.4f,170);
        Slash(H,(80+10*Rank)*K,-40,(15+2*Rank)*K,C,Travel+.05f,.4f,170);
        Flash(H,(140+20*Rank)*K,C,Travel,4,.3f);
        Splash(H,90*K,Blood,Travel,.4f,9);
        Cracks(HitFoot,(110+15*Rank)*K,C,Travel,1.1f,9,.2f);
        Ripple(HitFoot,(160+20*Rank)*K,C,Travel,.5f,12);
        Ripple(HitFoot,(110+15*Rank)*K,Blood,Travel+.08f,.5f,0,.25f);
        Spray(H,Blood,{.Style = Blob,.Count = 10+3*Rank,.Start = Travel,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 450,.Direction = D+Z,
                       .Spread = 70,.Gravity = FVector(0,0,-900),.Size = 6,.Aspect = 1.6f});
        Spray(HitFoot,Shadow,{.Style = Puff,.Count = 8,.Start = Travel+.04f,.Life = .8f,.MinSpeed = 60,.MaxSpeed = 160,.Spread = 75,
                              .Gravity = FVector(0,0,50),.Damping = 120,.Radius = 40,.Size = 32*K,.Opacity = .85f});
        break;
    }
    }
}
