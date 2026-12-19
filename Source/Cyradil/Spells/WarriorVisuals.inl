void FSpellVisual::Warrior()
{
    const FLinearColor Steel = RGB(0xeef4fa), Spark = RGB(0xfff0b0), Dirt = RGB(0xb89a74), Grit = RGB(0x8d8699),
                       Gloom = RGB(0x4a2a55), Gold = RGB(0xffd24f);
    const FTones Iron = FTones::From(RGB(0x8f9aa8)), Ground = FTones::Earth();
    const FQuat Facing = FRotationMatrix::MakeFromXZ(D,Z).ToQuat();
    // In front of the target, so its body doesn't hide the strokes drawn on it.
    const FVector Front = H-D*40;

    // A blade arc round Center: it sweeps in over the first third of its life, then thins and fades.
    auto Slash = [&](const FVector& Center, const FVector& U, const FVector& V, float Radius, float From, float Sweep,
                     float Width, const FLinearColor& Color, float A, bool bFlat)
    {
        if (!Live(A)) return;
        const float Fade = 1-FMath::SmoothStep(.45f,1.f,A);
        const float Swept = Sweep*FMath::Min(1.f,A*3.5f);
        Arc(Look(Stroke,Color,A,Fade,{1,0}),Center,U,V,Radius,From,Swept,Width*(.55f+.45f*Fade),bFlat);
        Arc(Look(Stroke,Steel,A,Fade,{.2f,0}),Center,U,V,Radius+Width*.35f,From+Sweep*.25f,Swept*.75f,Width*.3f*Fade,bFlat);
    };
    // A straight cut drawn head first from Tail to End, its tail catching up as it fades.
    auto Cut = [&](const FVector& Tail, const FVector& End, float Width, const FLinearColor& Color, float A, float Bend)
    {
        if (!Live(A)) return;
        const float Fade = 1-FMath::SmoothStep(.4f,1.f,A);
        const FVector Head = FMath::Lerp(Tail,End,FMath::Min(1.f,A*4));
        const FVector Back = FMath::Lerp(Tail,End,.85f*FMath::SmoothStep(.3f,1.f,A));
        Streak(Look(Stroke,Color,A,Fade,{1,0}),Back,Head,Width*(.5f+.5f*Fade),Bend);
        Streak(Look(Stroke,Steel,A,Fade,{.2f,0}),FMath::Lerp(Back,Head,.3f),Head,Width*.35f*Fade,Bend*.7f);
    };
    // Dust kicked up off the floor.
    auto Kick = [&](const FVector& Floor, float Radius, int32 Count, float Start, const FVector& Direction, float Spread)
    {
        Spray(Floor+Z*10,Dirt,{.Style = Puff,.Count = Count,.Start = Start,.Life = .8f,.MinSpeed = 80,.MaxSpeed = 220,
                               .Direction = Direction,.Spread = Spread,.Gravity = FVector(0,0,60),.Damping = 160,.Radius = Radius,
                               .Size = 22*K});
    };
    // Stars reeling round a stunned head.
    auto Dazed = [&](const FVector& Head, float Radius, int32 Count, float A)
    {
        if (!Live(A)) return;
        const float Fade = 1-FMath::SmoothStep(.75f,1.f,A);
        for (int32 I=0; I<Count; ++I)
        {
            const float Angle = Clock*5+I*UE_TWO_PI/Count;
            const FVector Round = D*FMath::Cos(Angle)+Y*FMath::Sin(Angle);
            const FVector P = Head+Round*Radius+Z*(6*FMath::Sin(Angle*2));
            Along(Look(Shard,Spark,.2f,Fade),P,FVector::CrossProduct(Z,Round),5*K,10*K);
            Glow(Look(Glint,Spark,.1f,Fade),P,12*K);
        }
    };
    // A blacksmith's anvil standing on At.
    auto Anvil = [&](const FVector& At, float Scale, float Heat)
    {
        Box(Iron,At+Z*(7*Scale),FVector(20,14,7)*Scale,Facing,Heat,C);
        Box(Iron,At+Z*(20*Scale),FVector(10,8,6)*Scale,Facing,Heat,C);
        Box(Iron,At+Z*(33*Scale),FVector(26,13,7)*Scale,Facing,Heat,C);
        Crystal(Iron,At+Z*(33*Scale)+D*(24*Scale),At+Z*(31*Scale)+D*(50*Scale),6*Scale,4,.05f,Heat,C);
    };

    switch (Id)
    {
    case 0: // Raking Cut: burning claws rake across the target and leave it smouldering.
    {
        if (Charging)
        {
            Fire(Tip-Up*12,(10+14*Q)*K,C,.2f);
            Swirl(Foot,(60+40*Q)*K,C,At(Q),1,5,.5f,true,true);
            Gather(Tip,34*K,C,4);
            break;
        }
        const int32 Claws = 3+Rank;
        const FVector Across = (Right+Up).GetSafeNormal();
        for (int32 I=0; I<Claws; ++I)
        {
            const FVector Shift = Across*((I-(Claws-1)*.5f)*22*K);
            const float A = After(I*.03f,.45f);
            Cut(Front+(Up*60-Right*70)*K+Shift,Front+(Right*70-Up*60)*K+Shift,10*K,I%2 ? Pale : C,A,10);
            Fire(Front+Shift-Up*10,(10+I%2*5)*K,I%2 ? C : Spark,After(.08f+I*.03f,.75f),.2f);
        }
        Flash(H,95*K,Spark,0,4);
        Spray(H,Spark,{.Style = Shard,.Count = 10+2*Rank,.Life = .5f,.MinSpeed = 220,.MaxSpeed = 480,.Gravity = FVector(0,0,-900),
                       .Size = 4,.Aspect = 3});
        Spray(H,C,{.Style = Glint,.Count = 6,.Life = .6f,.MinSpeed = 60,.MaxSpeed = 140,.Gravity = FVector(0,0,60),.Radius = 30,
                   .Size = 14,.bLight = true});
        break;
    }
    case 1: // Shin Sweep: a low sweep scythes across the cone and kicks up a wall of dust.
    {
        if (Charging)
        {
            Swirl(Foot,(80+40*Q)*K,C,At(Q),1,5,.5f,true,true);
            Arc(Look(Stroke,C,0,1,{1,0}),Foot+Z*16,D,Y,70*K,-160,-60*Q,(4+8*Q)*K,true);
            Spray(Foot,Dirt,{.Style = Dust,.Count = 4,.Life = .35f,.MinSpeed = 60,.MaxSpeed = 140,.Direction = -D,.Spread = 60,
                             .Gravity = FVector::ZeroVector,.Damping = 120,.Radius = 30,.Size = 14,.bLoop = true});
            break;
        }
        const float Wide = R.Spread+15;
        Slash(Foot+Z*16,D,Y,R.Reach*.75f,-Wide,2*Wide,16*K,C,After(0,.45f),true);
        Slash(Foot+Z*10,D,Y,R.Reach*.45f,-Wide,2*Wide,9*K,Pale,After(.04f,.4f),true);
        const float A = After(.06f,.5f);
        if (Live(A))
            Arc(Look(Stroke,C,A,1-A,{1,0}),Foot+Z*4,D,Y,R.Reach*(.5f+.5f*A),-Wide,2*Wide,6*K*(1-A),true);
        const int32 Count = 4+Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad((float(I)/(Count-1)*2-1)*R.Spread);
            Kick(Foot+Out*(R.Reach*.75f),15,2,.03f*I,Out,50);
        }
        Spray(Foot+D*R.Reach*.4f,Dirt,{.Style = Dust,.Count = 8+2*Rank,.Life = .7f,.MinSpeed = 200,.MaxSpeed = 400,.Direction = D,
                                       .Spread = R.Spread,.Gravity = FVector::ZeroVector,.Damping = 250,.Radius = 40,.Size = 22*K,
                                       .Aspect = 2.5f,.Opacity = .8f});
        break;
    }
    case 2: // Pommel Smash: a blunt blow rings off the target's head and leaves it seeing stars.
    {
        if (Charging)
        {
            Halo(Tip,(20+20*Q)*K,C);
            Sprite(Look(Blob,Steel,.2f,1,{0,1}),Tip,(6+6*Q)*K);
            Gather(Tip,22*K,C,3);
            break;
        }
        Flash(H,110*K,Steel,0,4,.2f);
        Splash(Front,70*K,C,0,.35f,6);
        Ripple(HitFoot,110*K,C,0,.45f,10,.25f);
        Ripple(HitFoot,80*K,Steel,.06f,.45f,0,.12f);
        Cracks(HitFoot,60*K,C,0,1,6,.15f);
        Dazed(H+Z*70,28*K,3+Rank,After(.05f,1.1f));
        Spray(H,Steel,{.Style = Shard,.Count = 8+2*Rank,.Life = .4f,.MinSpeed = 250,.MaxSpeed = 500,.Gravity = FVector(0,0,-600),
                       .Size = 4,.Aspect = 2.5f});
        break;
    }
    case 3: // Driving Thrust: a lunge punches down the line through rings of torn air.
    {
        if (Charging)
        {
            Streak(Look(Stroke,C,0,1,{.3f,0}),Tip-D*(20+50*Q),Tip+D*10,(5+6*Q)*K);
            for (int32 I=0; I<4; ++I)
                Wisp(Tip+(Y*(I%2 ? 1 : -1)+Z*(I/2 ? 1 : -1))*(25*K)-D*(60*Q),-D,70,4*K,Pale,FMath::Frac(Q*1.5f+I*.25f));
            Gather(Tip,32*K,C);
            break;
        }
        const FVector End = Tip+D*(R.Reach-40);
        const float A = After(0,.4f);
        if (Live(A))
        {
            const float Fade = 1-FMath::SmoothStep(.45f,1.f,A);
            const FVector Head = FMath::Lerp(Tip,End,FMath::Min(1.f,A*5));
            TArray<FVector, TInlineAllocator<10>> Lance;
            for (int32 I=0; I<=8; ++I) Lance.Add(FMath::Lerp(Head,Tip,I/8.f));
            const float Thick = (22+4*Rank)*Fade;
            Path(Look(Stroke,C,A,Fade,{1,0}),Lance,[Thick](float T) { return Thick*(T<.08f ? FMath::Sqrt(T/.08f) : 1-.7f*T); },false,true);
            Streak(Look(Stroke,Pale,A,Fade,{1,0}),Tip,Head,Thick*.6f);
            Streak(Look(Stroke,Steel,A,Fade,{.2f,0}),FMath::Lerp(Tip,Head,.4f),Head,8*K*Fade);
            for (int32 I=0; I<3+Rank; ++I)
            {
                const float T = (I+1.f)/(4+Rank);
                if (T>FMath::Min(1.f,A*5)) continue;
                Arc(Look(Stroke,Pale,A,Fade,{.5f,0}),FMath::Lerp(Tip,End,T),Y,Z,(24+10*T*R.Spread/50)*K,-60,300,6*K*Fade);
            }
        }
        for (int32 I=0; I<4; ++I)
            Wisp(Tip+D*(R.Reach*FMath::Min(1.f,After(I*.02f,.35f)*1.4f))+(Y*(I%2 ? 1 : -1)+Z*(I/2 ? 1 : -1))*R.Spread*.3f,D,
                 R.Reach*.4f,5*K,Pale,After(I*.02f,.35f));
        Splash(End,(80+10*Rank)*K,C,.08f,.4f,7);
        Flash(End,110*K,Pale,.06f,4);
        Ripple(FVector(End.X,End.Y,Foot.Z),R.Spread*1.6f,C,.08f,.5f,8);
        Spray(Foot+D*R.Reach*.5f,Dirt,{.Style = Dust,.Count = 6,.Life = .6f,.MinSpeed = 150,.MaxSpeed = 300,.Direction = D,.Spread = 20,
                                       .Gravity = FVector::ZeroVector,.Damping = 200,.Radius = 30,.Size = 18*K,.Opacity = .7f});
        break;
    }
    case 4: // Rib Cracker: a rising scoop cracks the target's guard and a sickly haze leaks out.
    {
        if (Charging)
        {
            Halo(Tip,30*K*Q,C,.8f);
            Swirl(Foot,(70+40*Q)*K,C,At(Q),1,4,.4f,true,true);
            Gather(Tip,32*K,C,4);
            break;
        }
        Slash(Front,Right,Up,95*K,-125,165,22*K,C,After(0,.5f),false);
        const float A = After(.05f,.35f);
        if (Live(A))
            for (int32 I=0; I<3+Rank; ++I)
            {
                const FVector Out = (Right*FMath::Cos(I*2.1f+.4f)+Up*FMath::Sin(I*2.1f+.4f))*(45*K);
                Bolt(Front,Front+Out,Pale,2.5f,.3f,1-A,I);
            }
        Flash(H,100*K,C,0,4);
        Spray(H,Steel,{.Style = Shard,.Count = 10,.Life = .45f,.MinSpeed = 250,.MaxSpeed = 500,.Direction = Z,.Spread = 50,.Size = 5});
        Spray(H,C,{.Style = Puff,.Count = 6+2*Rank,.Start = .05f,.Life = .9f,.MinSpeed = 40,.MaxSpeed = 120,.Spread = 90,
                   .Gravity = FVector(0,0,-60),.Damping = 80,.Radius = 25,.Size = 18*K});
        Ripple(HitFoot,90*K,C,.05f,.5f,6);
        break;
    }
    case 5: // Crosscut Flurry: a storm of crossing cuts fills the cone, each one throwing sparks.
    {
        if (Charging)
        {
            for (int32 Sign : {-1,1})
                Streak(Look(Stroke,Sign>0 ? C : Pale,0,1,{.4f,0}),Tip-(Right+Up*Sign)*(32*Q*K),Tip+(Right+Up*Sign)*(32*Q*K),5*K);
            Gather(Tip,32*K,C,4);
            break;
        }
        const int32 Count = 4+Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector P = O+Rad(((I*.618f-FMath::FloorToFloat(I*.618f))*2-1)*R.Spread)*(R.Reach*(.45f+.15f*(I%3)));
            const FVector Dir = (Right+(I%2 ? Up : -Up)).GetSafeNormal();
            Cut(P-Dir*55*K,P+Dir*55*K,9*K,I%2 ? C : Pale,After(I*.045f,.4f),8);
            Flash(P,45*K,Spark,I*.045f+.03f,4,.15f);
        }
        Spray(O+D*R.Reach*.6f,Spark,{.Style = Shard,.Count = 12+2*Rank,.Life = .45f,.Window = .2f,.MinSpeed = 200,.MaxSpeed = 450,
                                     .Gravity = FVector(0,0,-800),.Radius = 50,.Size = 4,.Aspect = 3});
        Spray(Foot,C,{.Style = Glint,.Count = 6,.Life = .8f,.MinSpeed = 80,.MaxSpeed = 160,.Spread = 15,.Gravity = FVector::ZeroVector,
                      .Radius = 50,.Size = 14,.bLight = true});
        Ripple(Foot+D*R.Reach*.6f,80*K,C,.1f,.5f,8);
        break;
    }
    case 6: // Split the Guard: an overhead chop cleaves the guard in two and brands the target.
    {
        if (Charging)
        {
            Halo(Tip,30*K*Q,C,.7f);
            Gather(Tip,24*K,C,4);
            Sigil(HitFoot,50*K,C,Q*.25f,4,4,Q);
            break;
        }
        Cut(Front+Z*140*K,FVector(Front.X,Front.Y,HitFoot.Z+5),20*K,C,After(0,.55f),0);
        Flash(H,100*K,C,0,4);
        const float T = FMath::Clamp(S/.6f,0.f,1.f);
        if (S>.04f && T<1)
            for (int32 Side : {-1,1})
            {
                const FVector P = H+Y*(Side*(12+90*T)*K)+Z*(50*T-160*T*T);
                const FQuat Spin = FQuat(D,Side*T*2.5f)*Facing;
                Box(FTones::From(RGB(0xffe9a0)),P,FVector(3,14,24)*K,Spin,1-T,Spark);
            }
        Cracks(HitFoot,90*K,C,0,1.1f,6,.1f);
        if (R.Shape==Spells::Line)
            for (int32 I=0; I<4; ++I)
                Cracks(Foot+D*R.Reach*(.3f+.17f*I),50*K,C,.03f*I,1,5,.08f);
        Sigil(HitFoot,60*K,C,.25f+.75f*FMath::Clamp(After(0,1.1f),0.f,1.f),4,4,.5f);
        const float M = After(.1f,1.f);
        if (Live(M)) Along(Look(Shard,C,.2f,1-FMath::SmoothStep(.8f,1.f,M)),H+Z*(95+6*FMath::Sin(Clock*8)),-Z,9*K,16*K);
        Spray(H,Gold,{.Style = Shard,.Count = 10+2*Rank,.Life = .5f,.MinSpeed = 200,.MaxSpeed = 450,.Gravity = FVector(0,0,-700),
                      .Size = 5,.Aspect = 2});
        break;
    }
    case 7: // Millwheel Slash: the blade wheels round twice and throws a ring of wind and dust.
    {
        if (Charging)
        {
            Swirl(Foot,90*K,C,At(Q),1,6,.7f,true,true);
            Arc(Look(Stroke,C,0,1,{1,0}),O-Z*20,D,Y,60*K,-Q*200,-120*Q,8*K,true);
            break;
        }
        const float A = After(0,.6f);
        if (Live(A))
        {
            const float Fade = 1-FMath::SmoothStep(.5f,1.f,A);
            const float Reach = R.Reach*(.5f+.45f*FMath::Min(1.f,A*2));
            const float Spin = S*1500;
            Arc(Look(Stroke,C,A,Fade,{1,0}),O-Z*20,D,Y,Reach,-Spin,-280,(16+3*Rank)*Fade,true,Reach*.25f);
            Arc(Look(Stroke,Pale,A,Fade,{.2f,0}),O-Z*20,D,Y,Reach*.7f,-Spin+120,-200,7*K*Fade,true,Reach*.15f);
        }
        Swirl(Foot,R.Reach,C,0,.6f,8,.8f,true);
        Ripple(Foot,R.Reach,C,.05f,.5f,16);
        Spray(Foot,Dirt,{.Style = Dust,.Count = 10+2*Rank,.Life = .7f,.MinSpeed = 250,.MaxSpeed = 450,.Spread = 90,
                         .Gravity = FVector::ZeroVector,.Damping = 250,.Radius = 50,.Size = 20*K,.Opacity = .8f});
        Spray(O-Z*20,Steel,{.Style = Shard,.Count = 10,.Life = .4f,.MinSpeed = 300,.MaxSpeed = 500,.Spread = 90,.Gravity = FVector(0,0,-500),
                            .Radius = 60,.Size = 4,.Aspect = 3});
        break;
    }
    case 8: // Anvil Drop: an anvil falls out of the sky, cracks the floor and stuns all round.
    {
        if (Charging)
        {
            Anvil(HitFoot+Z*(280-50*Q),1.5f*K,Q*.4f);
            Halo(HitFoot+Z*(305-50*Q),60*K,C,.6f);
            Sigil(HitFoot,R.Spread*.6f,C,Q*.25f,4,8,Q);
            break;
        }
        const float Fall = FMath::Min(1.f,S/.1f);
        const FVector At = HitFoot+Z*(230*FMath::Square(1-Fall)-50*FMath::SmoothStep(.75f,1.2f,S));
        Anvil(At,1.5f*K,1-FMath::Clamp(After(.1f,.6f),0.f,1.f));
        if (Fall<1) Wisp(At+Z*70,-Z,140,6*K,Pale,.3f);
        Cracks(HitFoot,R.Spread,C,.1f,1.1f,12,.25f);
        Ripple(HitFoot,R.Spread*1.2f,C,.1f,.5f,16);
        Ripple(HitFoot,R.Spread*.8f,Steel,.14f,.45f,0,.12f);
        Flash(H,150*K,Spark,.1f,4);
        Spray(HitFoot+Z*10,Grit,{.Style = Chips,.Count = 8+2*Rank,.Start = .1f,.Life = .75f,.MinSpeed = 300,.MaxSpeed = 650,.Spread = 50,
                                 .Gravity = FVector(0,0,-1200),.Radius = 40,.Size = 9});
        Spray(HitFoot,Dirt,{.Style = Puff,.Count = 8,.Start = .1f,.Life = .8f,.MinSpeed = 80,.MaxSpeed = 220,.Spread = 80,
                            .Gravity = FVector(0,0,40),.Damping = 150,.Radius = R.Spread*.4f,.Size = 34*K});
        Dazed(H+Z*80,30*K,2+R.Seconds,After(.15f,1.f));
        break;
    }
    case 9: // Headsman's Stroke: a towering blade falls in one crimson crescent and splits the floor.
    {
        if (Charging)
        {
            Streak(Look(Stroke,C,0,1,{.4f,0}),Tip,Tip+Z*(60+80*Q)*K-D*20,(5+6*Q)*K);
            Halo(Tip+Z*60*Q,40*K*Q,C);
            Sigil(HitFoot,70*K,C,Q*.25f,3,6,-Q);
            break;
        }
        Slash(Front+Z*20,Y,Z,110*K,120,-220,22*K,C,After(0,.45f),false);
        Flash(H,160*K,C,.04f,5,.3f);
        Splash(H,90*K,C,.04f,.4f,9);
        Cracks(HitFoot,130*K,C,.05f,1.1f,8,.12f);
        Ripple(HitFoot,140*K,C,.05f,.5f,12);
        Spray(H,C,{.Style = Shard,.Count = 14+2*Rank,.Start = .04f,.Life = .5f,.MinSpeed = 300,.MaxSpeed = 650,.Gravity = FVector(0,0,-900),
                   .Size = 5,.Aspect = 3});
        Spray(HitFoot,Gloom,{.Style = Puff,.Count = 6,.Start = .1f,.Life = .8f,.MinSpeed = 60,.MaxSpeed = 160,.Spread = 70,
                             .Gravity = FVector(0,0,50),.Damping = 120,.Radius = 40,.Size = 26*K});
        break;
    }
    case 10: // Call Them Out: a war cry rolls out in rings and marks the target.
    {
        const FVector Mouth = O+Z*50+D*25;
        if (Charging)
        {
            Halo(Mouth,40*K*Q,C,.8f);
            Ripple(Foot,80*K,C,At(Q),1,8);
            Arc(Look(Stroke,C,0,1,{1,0}),Mouth,Y,Z,(10+12*Q)*K,-150,300,4*K);
            break;
        }
        for (int32 I=0; I<3+Rank; ++I)
        {
            const float T = After(I*.06f,.5f);
            if (!Live(T)) continue;
            const FVector Center = FMath::Lerp(Mouth,H,T);
            Arc(Look(Stroke,I%2 ? Pale : C,T,1-FMath::SmoothStep(.6f,1.f,T),{1,0}),Center,Y,Z,(20+50*T)*K,-150,300,(7-3*T)*K);
            Wisp(Center+Y*(I%2 ? 30 : -30),D,100,4*K,Pale,T);
        }
        Flash(Mouth,70*K,C,0,6,.2f);
        const float Mark = After(.2f,1.f);
        Sigil(HitFoot,R.Shape==Spells::Burst ? R.Spread*.6f : 55*K,C,.25f+.75f*FMath::Clamp(Mark,0.f,1.f),4,6,Clock);
        if (Live(Mark))
        {
            const float Fade = 1-FMath::SmoothStep(.8f,1.f,Mark);
            const float Pop = 1+.4f*(1-FMath::Min(1.f,Mark*6));
            Streak(Look(Stroke,C,0,Fade,{1,0}),H+Z*150*Pop,H+Z*108,9*K*Pop);
            Sprite(Look(Blob,C,.2f,Fade,{0,1}),H+Z*90,7*K*Pop);
        }
        Flash(H,80*K,C,.2f,4);
        if (R.Shape==Spells::Burst) Ripple(HitFoot,R.Spread,C,.2f,.5f,12);
        break;
    }
    case 11: // Iron Tortoise: iron plates rise round the warrior into a shell.
    {
        const int32 Count = 6+Rank;
        const float Rise = Charging ? Q : 1;
        const float Sink = 70*FMath::SmoothStep(.85f,1.25f,S);
        for (int32 Row=0; Row<2; ++Row)
            for (int32 I=0; I<Count; ++I)
            {
                const FVector Out = Rad(I*360.f/Count+Row*180.f/Count);
                const FQuat Tilt = FQuat(FVector::CrossProduct(Z,Out),-.35f-.45f*Row)*FRotationMatrix::MakeFromXZ(Out,Z).ToQuat();
                const FVector P = Foot+Out*((68-18*Row)*K)+Z*((28+48*Row)*K*Rise-Sink);
                Box(FTones::From(RGB(0x5d7088)),P,FVector(3,20,17)*K,Tilt,Charging ? 0 : 1-FMath::Clamp(After(0,.5f),0.f,1.f),C);
            }
        if (Charging)
        {
            Sigil(Foot,100*K,C,Q*.25f,6,6,Q);
            break;
        }
        const float A = After(0,1.1f);
        Crown(Foot,70*K,95*K,40*K,C,After(0,.6f),0,.1f,.7f);
        Sigil(Foot,100*K,C,.25f+.75f*FMath::Clamp(A,0.f,1.f),6,6,.3f);
        Ripple(Foot,140*K,Steel,0,.5f,12);
        Flash(O,110*K,Steel,0,6);
        Spray(O,Steel,{.Style = Glint,.Count = 6+Rank,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 100,.Gravity = FVector::ZeroVector,
                       .Radius = 70,.Size = 14,.bLight = true});
        break;
    }
    case 12: // Cast the Net: a weighted net spins out over the target and pins it to the floor.
    {
        if (Charging)
        {
            for (int32 I=0; I<3; ++I)
                Arc(Look(Stroke,I ? C : Pale,0,1,{.5f,0}),Tip,Right,Up,(20+8*I)*K*(.6f+.4f*Q),Clock*400+I*120,200,5*K);
            Halo(Tip,34*K,C,.6f);
            Swirl(Foot,(70+40*Q)*K,C,At(Q),1,5,.5f,true,true);
            break;
        }
        const float Flight = .18f;
        const float T = FMath::Min(1.f,S/Flight);
        const float Unfold = FMath::SmoothStep(0.f,1.f,T);
        const FVector Center = FMath::Lerp(Tip,HitFoot+Z*4,T)+Z*(90*4*T*(1-T));
        const float Radius = FMath::Lerp(12.f,R.Spread*.75f,Unfold);
        const float Fade = 1-FMath::SmoothStep(.95f,1.25f,S);
        const int32 Lines = 5+Rank;
        for (int32 Axis=0; Axis<2; ++Axis)
        {
            const FVector Along_ = Axis ? D : Y, Across = Axis ? Y : D;
            for (int32 J=0; J<Lines; ++J)
            {
                const float Offset = (float(J)/(Lines-1)*2-1)*Radius*.9f;
                const float Half = FMath::Sqrt(FMath::Max(Radius*Radius-Offset*Offset,1.f));
                TArray<FVector, TInlineAllocator<8>> Points;
                for (int32 P=0; P<=6; ++P)
                {
                    const float F = P/6.f*2-1;
                    Points.Add(Center+Across*Offset+Along_*(F*Half)+Z*((1-T)*-20*(1-F*F)));
                }
                Path(Look(Stroke,C,0,Fade,{.5f,0}),Points,[this](float) { return 2.6f*K; },false,T>=1);
            }
        }
        for (int32 I=0; I<6+Rank; ++I)
            Rock(Iron,Center+Rad(I*360.f/(6+Rank))*Radius+Z*4,5*K,FVector(1),uint32(I),FQuat(Z,I+S*4*(1-T)));
        Ripple(HitFoot,R.Spread,C,Flight,.5f,10);
        Kick(HitFoot,R.Spread*.5f,6,Flight,Z,70);
        Swirl(HitFoot,R.Spread*.8f,C,Flight,.8f,6,-.6f,true);
        break;
    }
    case 13: // Double Time: the warrior bursts into a sprint, speed lines tearing past.
    {
        if (Charging)
        {
            Swirl(Foot,(80+40*Q)*K,C,At(Q),1,5,.6f,true,true);
            for (int32 I=0; I<4; ++I) Wisp(O+Rad(I*90+Q*120)*40+Z*(-40+100*Q),Z,60,4*K,I%2 ? C : Pale,.3f);
            Halo(O,40*K*Q,C,.6f);
            break;
        }
        const int32 Count = 8+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float A = After(I*.025f,.45f);
            const float Side = (I%2 ? 1 : -1)*(25+I*7.f);
            Wisp(O+Y*Side+Z*(FMath::Fmod(I*37.f,110.f)-50)+D*(40+220*FMath::Min(1.f,A*1.5f)),D,140,6*K,I%3 ? C : Pale,A,
                 (I%2 ? 1 : -1)*6.f);
        }
        Sigil(Foot,80*K,C,.25f+.75f*FMath::Clamp(After(0,.9f),0.f,1.f),6,12,Clock*6);
        Ripple(Foot,120*K,C,0,.4f,12);
        Spray(Foot,Dirt,{.Style = Dust,.Count = 6,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 350,.Direction = -D,.Spread = 30,
                         .Gravity = FVector::ZeroVector,.Damping = 200,.Radius = 20,.Size = 18*K,.Opacity = .8f});
        Spray(Foot,Pale,{.Style = Glint,.Count = 8,.Life = .7f,.MinSpeed = 100,.MaxSpeed = 200,.Spread = 20,.Gravity = FVector::ZeroVector,
                         .Radius = 50,.Size = 14,.bLight = true});
        break;
    }
    case 14: // Bellow of Dread: a roar rolls over the cone in shuddering waves of dread.
    {
        const FVector Mouth = O+Z*45+D*20;
        if (Charging)
        {
            Halo(Mouth,45*K*Q,C,.8f);
            Ripple(Foot,90*K,Gloom,At(Q),1,0,.25f);
            Spray(Mouth,Gloom,{.Style = Puff,.Count = 3,.Life = .4f,.MinSpeed = 20,.MaxSpeed = 50,.Gravity = FVector(0,0,30),
                               .Radius = 10,.Size = 10*K,.bLoop = true});
            break;
        }
        for (int32 I=0; I<4+Rank; ++I)
        {
            const float T = After(I*.07f,.6f);
            if (!Live(T)) continue;
            const float Shake = 4*FMath::Sin(Clock*40+I);
            Arc(Look(Stroke,I%2 ? Gloom : C,T,1-FMath::SmoothStep(.6f,1.f,T),{1,0}),O-Z*10+Y*Shake,D,Y,R.Reach*(.12f+.88f*T),
                -R.Spread,2*R.Spread,(12-5*T)*K,false);
        }
        for (int32 I=0; I<5+Rank; ++I)
        {
            const FVector Out = Rad((float(I)/(4+Rank)*2-1)*R.Spread*.8f);
            const float A = After(.03f*I,.55f);
            Wisp(Mouth+Out*(R.Reach*FMath::Min(1.f,A*1.6f)),Out,R.Reach*.35f,6*K,I%2 ? C : Pale,A,(I%2 ? 1 : -1)*16.f);
        }
        Flash(Mouth,80*K,C,0,6);
        Spray(O+D*R.Reach*.6f,Gloom,{.Style = Puff,.Count = 6+2*Rank,.Start = .15f,.Life = .9f,.MinSpeed = 30,.MaxSpeed = 90,
                                      .Gravity = FVector(0,0,-30),.Damping = 60,.Radius = R.Reach*.35f,.Size = 22*K});
        Spray(O+D*90,C,{.Style = Dust,.Count = 6,.Life = .6f,.MinSpeed = 250,.MaxSpeed = 450,.Direction = D,.Spread = R.Spread*.8f,
                        .Gravity = FVector::ZeroVector,.Damping = 250,.Size = 22*K,.Opacity = .7f});
        break;
    }
    case 15: // Second Wind: a green gust spirals up round the warrior and fills their lungs.
    {
        if (Charging)
        {
            Swirl(Foot,90*K,C,At(Q),1,6,.6f,true,true);
            Spray(Foot,C,{.Style = Leaf,.Count = 4,.Life = .5f,.MinSpeed = 60,.MaxSpeed = 120,.Spread = 15,.Gravity = FVector::ZeroVector,
                          .Radius = 60,.Size = 8,.bLoop = true});
            break;
        }
        Funnel(Foot,45*K,70*K,150*K,C,After(0,1.f),3,1.2f,3,.28f,2,.1f);
        Ripple(Foot,130*K,C,0,.6f,10);
        Halo(O,90*K,C,1-FMath::Clamp(After(0,.8f),0.f,1.f));
        Flash(O,100*K,Pale,0,6);
        Spray(Foot+Z*20,RGB(0x6fcf5a),{.Style = Leaf,.Count = 10+2*Rank,.Life = 1.f,.Jitter = .2f,.MinSpeed = 120,.MaxSpeed = 260,
                                         .Spread = 30,.Gravity = FVector(0,0,-60),.Damping = 120,.Radius = 50,.Size = 10});
        Spray(Foot,Pale,{.Style = Glint,.Count = 8,.Life = .8f,.Window = .4f,.MinSpeed = 80,.MaxSpeed = 160,.Spread = 15,
                         .Gravity = FVector::ZeroVector,.Radius = 60,.Size = 14,.bLight = true});
        break;
    }
    case 16: // Break Their Ranks: a charge rips the floor open down the line in a wave of rock.
    {
        if (Charging)
        {
            Cracks(Foot,(60+60*Q)*K,C,At(Q*.15f,1.2f),1.2f,8,.15f);
            Ripple(Foot+D*60,90*K,C,At(Q),1,8);
            Gather(Tip,32*K,C);
            break;
        }
        const int32 Count = 6+2*Rank;
        const FVector Base = FVector(O.X,O.Y,Foot.Z);
        for (int32 I=0; I<Count; ++I)
        {
            const float Side = (I%2 ? 1.f : -1.f);
            const FVector P = Base+D*(R.Reach*(I+1.f)/Count)+Y*(Side*R.Spread*.35f);
            const float A = After(I*.035f,.9f);
            if (Live(A))
                Spike(Ground,P,Z+Y*(Side*.35f)+D*.25f,(40+I%3*15)*K,12*K,uint32(I),A/.1f,FMath::SmoothStep(.75f,1.f,A),1-A,C);
            Cracks(P-Y*(Side*R.Spread*.35f),55*K,C,I*.035f,1,6,.1f);
        }
        for (int32 I=0; I<3; ++I)
            Wisp(Base+Z*(20+I*20)+D*(R.Reach*FMath::Min(1.f,After(I*.03f,.4f)*1.3f)),D,R.Reach*.4f,6*K,I%2 ? C : Pale,After(I*.03f,.4f));
        const FVector End = Base+D*R.Reach+Z*60;
        Flash(End,100*K,C,.25f,4);
        Spray(Base+D*R.Reach*.5f,Grit,{.Style = Chips,.Count = 8+2*Rank,.Life = .8f,.Window = .25f,.MinSpeed = 300,.MaxSpeed = 600,
                                       .Spread = 40,.Gravity = FVector(0,0,-1200),.Radius = R.Reach*.4f,.Size = 8});
        Kick(Base+D*R.Reach*.5f,R.Reach*.4f,8,.05f,Z,70);
        Dazed(H+Z*80,26*K,3,After(.25f,.9f));
        break;
    }
    case 17: // Boar Stance: the warrior stamps down, flaring a red aura of rage and steam.
    {
        if (Charging)
        {
            for (int32 I=0; I<6; ++I) Fire(Foot+Rad(I*60+Q*60)*(40+20*Q)*K,(6+8*Q)*K,I%2 ? C : Spark,.2f);
            Gather(Tip,24*K,C);
            break;
        }
        const int32 Count = 8+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad(I*360.f/Count);
            Fire(Foot+Out*(48*K),(16+I%2*10)*K,I%2 ? C : Spark,After(I%3*.03f,.9f),-.3f*FVector::DotProduct(Out,Right));
        }
        Cracks(Foot,120*K,C,0,1.1f,10,.2f);
        Ripple(Foot,150*K,C,0,.5f,14);
        Flash(O,120*K,C,0,5);
        Spray(Foot+Z*10,Grit,{.Style = Chips,.Count = 6+2*Rank,.Life = .7f,.MinSpeed = 250,.MaxSpeed = 500,.Spread = 45,
                              .Gravity = FVector(0,0,-1200),.Radius = 60,.Size = 7});
        Spray(O+Z*30,Pale,{.Style = Puff,.Count = 6,.Start = .1f,.Life = .8f,.MinSpeed = 60,.MaxSpeed = 140,.Spread = 40,
                           .Gravity = FVector(0,0,120),.Damping = 100,.Radius = 30,.Size = 20*K});
        break;
    }
    case 18: // Rout the Wounded: a huge cleave sweeps the cone and hurls a crescent of force after it.
    {
        if (Charging)
        {
            Arc(Look(Stroke,C,0,1,{1,0}),O-Z*25,D,Y,110*K,80,100*Q,(8+12*Q)*K,true);
            Swirl(Foot,(80+40*Q)*K,C,At(Q),1,6,.5f,true,true);
            Gather(Tip,34*K,C);
            break;
        }
        const float Wide = R.Spread+20;
        Slash(O-Z*25,D,Y,R.Reach*.8f,-Wide,2*Wide,24*K,C,After(0,.45f),true);
        const float T = After(.08f,.45f);
        if (Live(T))
        {
            const FVector Center = O-Z*25+D*(R.Reach*.7f*T);
            Arc(Look(Stroke,Pale,T,1-T,{1,0}),Center,D,Y,R.Reach*.55f,-R.Spread,2*R.Spread,(14-8*T)*K,true);
            Arc(Look(Stroke,C,T,1-T,{.2f,0}),Center-D*12,D,Y,R.Reach*.5f,-R.Spread,2*R.Spread,(8-5*T)*K,true);
        }
        Flash(H,110*K,C,.05f,4);
        Spray(O+D*R.Reach*.6f,C,{.Style = Shard,.Count = 12+2*Rank,.Start = .05f,.Life = .5f,.MinSpeed = 250,.MaxSpeed = 500,
                                 .Direction = D,.Spread = R.Spread,.Gravity = FVector(0,0,-700),.Radius = 40,.Size = 5,.Aspect = 3});
        Spray(Foot+D*R.Reach*.5f,Dirt,{.Style = Dust,.Count = 6,.Life = .6f,.MinSpeed = 200,.MaxSpeed = 350,.Direction = D,
                                       .Spread = R.Spread,.Gravity = FVector::ZeroVector,.Damping = 220,.Radius = 40,.Size = 20*K,
                                       .Opacity = .7f});
        break;
    }
    case 19: // Last Stand: a war banner plants itself and raises a golden dome over the warrior.
    {
        const float Rise = Charging ? Q : 1;
        const FVector Base = Foot-D*30+Y*35;
        const float Pole = 150*K*Rise;
        Box(Iron,Base+Z*(Pole*.5f),FVector(2.5f,2.5f,FMath::Max(Pole*.5f,1.f)),Facing);
        for (int32 J=0; J<4; ++J)
        {
            const float Wave = FMath::Sin(Clock*8-J*1.1f)*5*J/3.f;
            Box(FTones::From(J%2 ? C : Gold),Base+Z*(Pole-22*K)+Y*((J*13+8)*K)+D*Wave,FVector(1.5f,6.5f,20)*K*Rise,Facing,
                Charging ? 0 : 1-FMath::Clamp(After(0,.5f),0.f,1.f),Spark);
        }
        if (Charging)
        {
            Sigil(Foot,90*K,C,Q*.25f,5,10,Q);
            break;
        }
        const float A = After(0,1.1f);
        Crown(Foot,90*K,R.Reach*.5f,60*K,C,After(0,.7f),0,.1f,.7f);
        Ripple(Foot,R.Reach,C,0,.55f,16);
        Sigil(Foot,120*K,C,.25f+.75f*FMath::Clamp(A,0.f,1.f),5,10,.4f);
        Flash(O,150*K,Spark,0,8,.3f);
        Halo(O,120*K,C,1-FMath::Clamp(A,0.f,1.f));
        Spray(Foot,Gold,{.Style = Shard,.Count = 10+2*Rank,.Life = .7f,.MinSpeed = 150,.MaxSpeed = 300,.Spread = 25,
                         .Gravity = FVector(0,0,-200),.Radius = R.Reach*.4f,.Size = 5,.Aspect = 2});
        Spray(Foot,Spark,{.Style = Glint,.Count = 8,.Life = .8f,.Window = .4f,.MinSpeed = 80,.MaxSpeed = 160,.Spread = 15,
                          .Gravity = FVector::ZeroVector,.Radius = R.Reach*.4f,.Size = 14,.bLight = true});
        break;
    }
    }
}
