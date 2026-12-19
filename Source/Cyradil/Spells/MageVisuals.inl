void FSpellVisual::Mage()
{
    const FLinearColor Ember = RGB(0xffc23a), Smoke = RGB(0x5a4842), Ash = RGB(0x8f7f78), Frost = RGB(0xe8fbff);
    const FTones Ice = FTones::From(C);
    const float Travel = .1f;
    switch (Id)
    {
    case 0: // Cinder Tongue: a fireball bursts into licking flames and embers and scorches the floor.
    {
        Gather(Tip,30*K,C);
        if (Charging)
        {
            Fire(Tip-Up*14,(10+16*Q)*K,C,.2f);
            Swirl(Foot,(60+30*Q)*K,Ember,At(Q),1,5,.5f,true,true);
            Spray(Tip,Ember,{.Style = Glint,.Count = 6,.Life = .5f,.Window = .4f,.MinSpeed = 30,.MaxSpeed = 70,.Gravity = FVector(0,0,90),
                             .Size = 8,.bLoop = true,.bLight = true});
            break;
        }
        if (S<Travel)
        {
            const FVector Ball = Fly(Tip,H,0,Travel,30);
            Fire(Ball-Up*12,20*K,Ember,.1f);
            Halo(Ball,55*K,C);
        }
        const float Spread = R.Shape==Spells::Burst ? R.Spread : 60*K;
        Flash(H,110*K,Ember,Travel);
        Splash(H,80*K,C,Travel,.35f,7);
        for (int32 I=0; I<6+Rank*3; ++I)
        {
            const float A = After(Travel+I*.025f,.8f);
            const FVector P = HitFoot+Rad(I*137.5f)*(Spread*(.15f+.85f*FMath::Frac(I*.618f))*FMath::Min(1.f,A*4));
            Fire(P,(16+I%3*7)*K,I%2 ? C : Ember,A,(I%3-1)*.2f);
        }
        Spray(H,Ember,{.Style = Shard,.Count = 10+4*Rank,.Start = Travel,.Life = .55f,.MinSpeed = 250,.MaxSpeed = 600,.Size = 5});
        Spray(H,Smoke,{.Style = Puff,.Count = 5,.Start = Travel+.15f,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 110,
                       .Gravity = FVector(0,0,60),.Radius = Spread*.4f,.Size = 26*K});
        Cracks(HitFoot,Spread*1.1f+40,C,Travel,1.1f,8,.16f);
        break;
    }
    case 1: // Winter's Breath: a fan of freezing gusts raises ice spikes across the cone.
    {
        Gather(Tip,34*K,C,6);
        if (Charging)
        {
            Spray(Tip,Frost,{.Style = Dust,.Count = 5,.Life = .4f,.Window = .3f,.MinSpeed = 30,.MaxSpeed = 80,.Gravity = FVector::ZeroVector,
                             .Size = 14,.bLoop = true});
            Swirl(Foot,(70+30*Q)*K,Frost,At(Q),1,6,.4f,true,true);
            for (int32 I=0; I<4+Rank; ++I)
            {
                const FVector Out = Rad(I*360.f/(4+Rank)+20);
                Spike(Ice,Foot+Out*(48*K),Z+Out*.35f,(16+22*Q)*K,6*K,uint32(40+I),Q*1.4f,0,0,Frost,.2f,.05f,1.4f,0);
            }
            break;
        }
        const int32 Fan = 7+2*Rank;
        for (int32 I=0; I<Fan; ++I)
        {
            const float F = Fan>1 ? float(I)/(Fan-1)*2-1 : 0;
            const FVector Out = Rad(F*R.Spread);
            const float A = After(FMath::Abs(F)*.04f,.45f);
            Wisp(O+Out*(R.Reach*FMath::Min(1.f,A*1.6f)),Out,R.Reach*.55f,9*K,I%2 ? C : Frost,A,(I%2 ? 1 : -1)*14.f);
        }
        for (int32 Row=0; Row<3; ++Row)
        for (int32 I=0; I<3+Rank+Row; ++I)
        {
            const float F = (3+Rank+Row)>1 ? float(I)/(2+Rank+Row)*2-1 : 0;
            const float Range = R.Reach*(.38f+.26f*Row);
            const FVector Out = Rad(F*R.Spread*.85f);
            const float A = After(.04f+Row*.06f,.95f);
            if (!Live(A)) continue;
            Spike(Ice,Foot+Out*Range,FVector(Out*.3f+Z),(46+Row*16)*K,(13+Row*3)*K,uint32(Row*11+I),
                  A/.12f,FMath::SmoothStep(.7f,1.f,A),1-A,Frost,.25f,.08f,1.3f,0);
        }
        Spray(O+D*90,Frost,{.Style = Dust,.Count = 6,.Life = .7f,.MinSpeed = 250,.MaxSpeed = 450,.Direction = D,.Spread = R.Spread*.8f,
                            .Gravity = FVector::ZeroVector,.Damping = 300,.Size = 20*K,.Opacity = .7f});
        Spray(O+D*R.Reach*.5f,Frost,{.Style = Glint,.Count = 8+2*Rank,.Life = .7f,.MinSpeed = 20,.MaxSpeed = 60,.Gravity = FVector(0,0,-40),
                                     .Radius = R.Reach*.3f,.Size = 18,.bLight = true});
        break;
    }
    case 2: // Thunder Thread: a forking bolt cracks down the line and bursts at its end.
    {
        if (Charging)
        {
            Halo(Tip,40*K*Q,C);
            for (int32 I=0; I<2+Rank; ++I)
                Bolt(Tip,Tip+(Right*FMath::Cos(Clock*20+I*2.1f)+Up*FMath::Sin(Clock*17+I*2.1f))*(30+20*Q)*K,C,3,.25f,1,I);
            Gather(Tip,28*K,C,4);
            break;
        }
        const FVector End = O+D*R.Reach+Z*10;
        const float A = After(0,.42f);
        if (Live(A))
        {
            const float Opacity = 1-FMath::SmoothStep(.6f,1.f,A);
            Bolt(Tip,End,Pale,(7+2*Rank)*(1-.5f*A),.16f,Opacity,0);
            Bolt(Tip,End,C,4*K,.22f,Opacity*.8f,1);
            for (int32 I=1; I<=3+Rank; ++I)
            {
                const FVector From = FMath::Lerp(Tip,End,I/(4.f+Rank));
                Bolt(From,From+Rad((I%2 ? 1 : -1)*(25+15*I))*R.Spread*1.4f-Z*40,C,3.5f,.3f,Opacity,I+4);
            }
        }
        Flash(End,120*K,C,0,4,.25f);
        Ripple(End-Z*86,R.Spread*1.6f,C,.02f,.5f,12);
        Spray(End,Pale,{.Style = Stroke,.Count = 10+3*Rank,.Life = .35f,.MinSpeed = 300,.MaxSpeed = 700,.Size = 2.5f,.Aspect = 6});
        if (Rank==2) Sigil(End-Z*84,60,C,After(.05f,.9f),4,8,Clock*3);
        break;
    }
    case 3: // Phoenix Heart: flame wings unfold over the caster and shed burning feathers.
    {
        if (Charging)
        {
            Swirl(Foot,95*K,C,At(Q),1,6,.8f,true,true);
            for (int32 I=0; I<5; ++I) Fire(Foot+Rad(I*72+Q*90)*55,(10+8*Q)*K,I%2 ? C : Ember,.15f);
            break;
        }
        const float A = After(0,1.1f);
        const float Open = FMath::SmoothStep(0.f,.35f,A);
        for (int32 Side : {-1,1})
            for (int32 I=0; I<7+Rank; ++I)
            {
                const float F = float(I)/(6+Rank);
                const FVector P = O+Z*(10+Open*150*F*F*K)+Y*(Side*(20+Open*150*FMath::Sin(F*PI*.55f)*K))-D*20;
                Fire(P,(24-11*F)*K,F<.3f ? Ember : C,FMath::Max(A,F*.25f),-Side*(.2f+.6f*F));
            }
        Fire(O+Z*60,26*K,Ember,A);
        Flash(O+Z*40,130*K,Ember,0,4,.3f);
        Ripple(Foot,150*K,C,0,.6f,10);
        Spray(O+Z*90,C,{.Style = Leaf,.Count = 10+3*Rank,.Life = 1.f,.Jitter = .2f,.MinSpeed = 60,.MaxSpeed = 200,
                        .Gravity = FVector(0,0,-120),.Damping = 60,.Radius = 60,.Size = 11});
        Spray(Foot,Ember,{.Style = Glint,.Count = 8,.Life = .8f,.Window = .5f,.MinSpeed = 80,.MaxSpeed = 160,.Spread = 15,
                          .Gravity = FVector::ZeroVector,.Radius = 60,.Size = 14,.bLight = true});
        break;
    }
    case 4: // Glacier Fang: an ice fang flies true and jaws of ice snap shut round the target.
    {
        if (Charging)
        {
            Crystal(Ice,Tip-D*14*Q,Tip+D*(12+70*Q)*K,(5+10*Q)*K,6,.25f,.5f,Frost);
            Gather(Tip,34*K,C);
            Swirl(Foot,(70+30*Q)*K,Frost,At(Q),1,6,.4f,true,true);
            Halo(Tip+D*30*Q*K,45*K*Q,C,.7f);
            break;
        }
        const bool Line = R.Shape==Spells::Line;
        if (S<Travel)
        {
            const FVector P = Fly(Tip,H,0,Travel);
            Crystal(Ice,P-D*60*K,P+D*12,11*K,6,.6f,.6f,Frost);
            Wisp(P,D,160,7,Frost,.3f);
        }
        const int32 Teeth = 3+Rank;
        for (int32 Side : {-1,1})
            for (int32 I=0; I<Teeth; ++I)
            {
                const float A = After(Travel+I*.03f,.9f);
                if (!Live(A)) continue;
                const FVector Root = HitFoot+Y*(Side*(38+I*6)*K)+D*((I-Teeth*.5f)*26*K);
                Spike(Ice,Root,Z-Y*(Side*.55f),(60+I%2*20)*K,(15-I)*K,uint32(I*2+(Side>0)),A/.1f,FMath::SmoothStep(.7f,1.f,A),
                      1-A,Frost,.2f,.05f,1.4f,0);
            }
        if (Line)
            for (int32 I=0; I<5; ++I)
            {
                const float A = After(Travel+.03f*I,.8f);
                Spike(Ice,FMath::Lerp(Foot,FVector(O.X,O.Y,Foot.Z)+D*R.Reach,.3f+.14f*I),Z+Y*(I%2 ? .3f : -.3f),40*K,10*K,
                      uint32(20+I),A/.1f,FMath::SmoothStep(.7f,1.f,A),0);
            }
        Splash(H,70*K,Frost,Travel,.35f,9);
        Flash(H,90*K,C,Travel);
        Spray(H,Frost,{.Style = Shard,.Count = 12,.Start = Travel,.Life = .5f,.MinSpeed = 200,.MaxSpeed = 500,.Size = 6});
        Spray(HitFoot,Frost,{.Style = Puff,.Count = 6,.Start = Travel,.Life = .7f,.MinSpeed = 60,.MaxSpeed = 150,.Spread = 80,
                             .Gravity = FVector(0,0,40),.Damping = 120,.Radius = 30,.Size = 24*K});
        break;
    }
    case 5: // Squall Mantle: a gust spins up round the caster and blows out, leaves and all.
    {
        if (Charging)
        {
            Swirl(Foot,110*K,C,At(Q),1,6,.6f,true,true);
            for (int32 I=0; I<3; ++I)
                Arc(Look(Stroke,I%2 ? Frost : C,0,.4f+.6f*Q,{1,0}),O-Z*(50-I*28),D,Y,(60+I*8)*K,Clock*(320+I*60)+I*120,
                    80+40*Q,(4+2*Q)*K);
            Spray(Foot+Z*30,RGB(0x8fd46a),{.Style = Leaf,.Count = 5+Rank,.Life = .8f,.MinSpeed = 30,.MaxSpeed = 70,.Spread = 15,
                                         .Gravity = FVector(0,0,70),.Size = 7,.bLoop = true,.Annulus = {45,70},.Orbit = 330});
            Spray(Foot,C,{.Style = Stroke,.Count = 6,.Life = .35f,.MinSpeed = 120,.MaxSpeed = 220,.Spread = 10,.Gravity = FVector::ZeroVector,
                          .Radius = 50,.Size = 3,.Aspect = 8,.bLoop = true});
            break;
        }
        Funnel(Foot,55*K,70*K,140*K,C,After(0,.9f),3,1,3.2f,.32f,3,.08f);
        Swirl(Foot,R.Reach,C,0,.7f,7,.5f,true);
        Ripple(Foot,R.Reach,Frost,.05f,.5f,16,.12f);
        for (int32 I=0; I<8+2*Rank; ++I)
        {
            const float A = After(I*.02f,.5f);
            const FVector Out = Rad(I*360.f/(8+2*Rank)+20);
            Wisp(Foot+Z*(20+I%3*25)+Out*(50+R.Reach*.9f*FMath::Min(1.f,A*1.5f)),Out+Rad(I*360.f/(8+2*Rank)+110)*.6f,
                 120,8*K,I%2 ? C : Frost,A,20);
        }
        Spray(Foot+Z*20,RGB(0x8fdc4c),{.Style = Leaf,.Count = 10+2*Rank,.Life = .9f,.Jitter = .2f,.MinSpeed = 250,.MaxSpeed = 450,
                                         .Spread = 70,.Gravity = FVector(0,0,-200),.Damping = 250,.Radius = 50,.Size = 10});
        break;
    }
    case 6: // Kiln of Glass: glowing glass panes stand up round the caster as the kiln fires.
    {
        const int32 Count = 6+Rank;
        const float A = After(0,1.15f);
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad(I*360.f/Count+30*Q);
            const float Rise = Charging ? Q*.5f : .5f+.5f*FMath::Min(1.f,S/.15f);
            const float Burn = Charging ? 0 : FMath::SmoothStep(.75f,1.f,A);
            Crystal(FTones::From(I%2 ? C : Ember),Foot+Out*(85*K),Foot+Out*(85*K)+Z*(90*Rise*K)-Out*12,
                    13*K,4,.15f,Charging ? Q : 1-A*.7f,Ember,Burn,uint32(I));
        }
        if (Charging)
        {
            Sigil(Foot,110*K,C,Q*.25f,4,Count,Q);
            break;
        }
        Sigil(Foot,120*K,Ember,.25f+A*.75f,4,Count,.5f);
        for (int32 I=0; I<Count; ++I)
            Fire(Foot+Rad(I*360.f/Count+180.f/Count)*(80*K),15*K,I%2 ? C : Ember,After(I*.03f,.8f));
        Flash(O,120*K,Ember,0,4);
        Spray(Foot,Ember,{.Style = Shard,.Count = 10+2*Rank,.Life = .9f,.Window = .4f,.MinSpeed = 120,.MaxSpeed = 260,.Spread = 20,
                          .Gravity = FVector(0,0,50),.Radius = 80,.Size = 4,.Aspect = 2});
        break;
    }
    case 7: // Bell of Frost: a ringing bell of ice drops over the target and frost rings out.
    {
        const FVector Bell = H+Z*(Charging ? 220-60*Q : 160);
        if (Charging)
        {
            Crown(HitFoot+Z*(220-60*Q),60*K,60*K,80*K*Q,C,.2f,0,0);
            Sigil(HitFoot,R.Spread*.6f,C,Q*.3f,6,12,Q);
            break;
        }
        const float Drop = FMath::Min(1.f,S/.12f);
        Crown(FMath::Lerp(Bell,HitFoot,Drop),60*K,(70+30*Drop)*K,90*K,C,After(0,.5f),0,.05f,.6f);
        for (int32 I=0; I<2+Rank; ++I)
            Ripple(HitFoot,R.Spread*(1-I*.2f),I%2 ? C : Frost,.1f+I*.09f,.6f,I ? 0 : 18);
        Splash(H-Z*40,90*K,Frost,.1f,.4f,10);
        Flash(H,100*K,Frost,.1f,4);
        for (int32 I=0; I<8+2*Rank; ++I)
        {
            const FVector Out = Rad(I*360.f/(8+2*Rank));
            const float A = After(.12f+I*.01f,.85f);
            Spike(Ice,HitFoot+Out*R.Spread*.75f,Z+Out*.4f,30*K,8*K,uint32(I),A/.1f,FMath::SmoothStep(.7f,1.f,A),0);
        }
        Spray(H,Frost,{.Style = Glint,.Count = 10,.Start = .1f,.Life = .7f,.MinSpeed = 40,.MaxSpeed = 120,.Gravity = FVector(0,0,-60),
                       .Radius = R.Spread*.5f,.Size = 16,.bLight = true});
        break;
    }
    case 8: // Skybreaker: lightning splits the sky over the target and shatters the floor.
    {
        const FVector Sky = H+Z*560;
        if (Charging)
        {
            Sigil(HitFoot,90*K,C,Q*.25f,5,10,-Q*2);
            if (Q>.5f) Bolt(Sky,Sky+(Right*FMath::Sin(Clock*13)-Z)*90,C,3,.3f,(Q-.5f)*2);
            Gather(Tip,30*K,C);
            break;
        }
        const float A = After(0,.4f);
        if (Live(A))
        {
            Bolt(Sky,HitFoot,Pale,(14+4*Rank)*(1-.6f*A),.1f,1-FMath::SmoothStep(.5f,1.f,A),0);
            Bolt(Sky,HitFoot,C,8*K,.18f,1-A,1);
            Bolt(Sky-Z*200,Sky-Z*200+Rad(60)*120-Z*90,C,4,.3f,1-A,2);
        }
        Flash(H,170*K,C,0,4,.3f);
        Cracks(HitFoot,140*K,C,0,1.15f,10,.24f);
        Ripple(HitFoot,180*K,C,.03f,.5f,14);
        Spray(HitFoot+Z*10,RGB(0x8d8699),{.Style = Chips,.Count = 8+2*Rank,.Life = .75f,.MinSpeed = 300,.MaxSpeed = 650,.Spread = 50,
                                           .Gravity = FVector(0,0,-1200),.Radius = 30,.Size = 8});
        Spray(HitFoot,Ash,{.Style = Puff,.Count = 7,.Start = .05f,.Life = .8f,.MinSpeed = 80,.MaxSpeed = 200,.Spread = 75,
                           .Gravity = FVector(0,0,40),.Damping = 150,.Radius = 40,.Size = 30*K});
        break;
    }
    case 9: // Caldera Crown: the floor splits and a crown of fire erupts round the caster.
    {
        if (Charging)
        {
            Cracks(Foot,160*K*(.5f+.5f*Q),C,At(.3f+.5f*Q,1.2f),1.2f,10,.18f);
            Swirl(Foot,(90+40*Q)*K,Ember,At(Q),1,6,.5f,true,true);
            for (int32 I=0; I<6; ++I) Fire(Foot+Rad(I*60+Q*40)*(70+40*Q),(8+12*Q)*K,I%2 ? C : Ember,.2f);
            Gather(Tip,30*K,C);
            break;
        }
        Cracks(Foot,R.Reach,C,0,1.2f,12,.2f);
        Puddle(Foot,R.Reach*.28f,RGB(0xff4a12),0,1.2f,8);
        const int32 Count = 12+Rank*3;
        for (int32 I=0; I<Count; ++I)
        {
            const float A = After(I%3*.04f,.85f);
            const float Out = R.Reach*(.35f+.6f*FMath::Min(1.f,A*2.5f));
            Fire(Foot+Rad(I*360.f/Count)*Out,(18+I%2*12)*K,I%2 ? C : Ember,A);
        }
        Flash(O,160*K,Ember,0,5,.3f);
        Spray(Foot+Z*10,RGB(0x6b4a3a),{.Style = Chips,.Count = 6+2*Rank,.Life = .9f,.MinSpeed = 350,.MaxSpeed = 650,.Spread = 35,
                                         .Gravity = FVector(0,0,-1200),.Radius = 120,.Size = 9});
        Spray(Foot,Smoke,{.Style = Puff,.Count = 8,.Start = .2f,.Life = .8f,.MinSpeed = 60,.MaxSpeed = 160,.Spread = 60,
                          .Gravity = FVector(0,0,80),.Damping = 100,.Radius = R.Reach*.5f,.Size = 34*K});
        Spray(Foot,Ember,{.Style = Shard,.Count = 14,.Life = .7f,.MinSpeed = 300,.MaxSpeed = 700,.Spread = 40,.Radius = 100,.Size = 5});
        break;
    }
    case 10: // Astral Compass: a star compass turns under the target and its needle strikes true.
    {
        const float Turn = Charging ? Q*4 : 4+S*.6f;
        Sigil(HitFoot,(90+20*Rank)*K,C,Charging ? Q*.25f : .25f+After(0,1.f)*.75f,4,8,Turn);
        if (Charging)
        {
            Gather(Tip,26*K,C);
            break;
        }
        const FVector End = R.Shape==Spells::Line ? O+D*R.Reach : H;
        const float A = After(0,.35f);
        if (Live(A)) Streak(Look(Stroke,Frost,A,1-A,{1,0}),Tip,End,(9+2*Rank)*(1-A));
        Flash(H,110*K,C,0,4,.3f);
        Spray(H,Frost,{.Style = Glint,.Count = 8+2*Rank,.Life = .6f,.MinSpeed = 120,.MaxSpeed = 260,.Gravity = FVector::ZeroVector,
                       .Damping = 300,.Size = 18,.bLight = true});
        Ripple(HitFoot,120*K,C,.02f,.5f,8);
        break;
    }
    case 11: // Borrowed Hour: a golden clock face spins backwards under the caster.
    {
        const float Turn = Charging ? Q*2 : 2-S*9;
        Sigil(Foot,120*K,C,Charging ? Q*.25f : .25f+After(0,1.1f)*.75f,6,12,Turn);
        const float Hands[] = {Turn*3,Turn*.25f};
        for (int32 I=0; I<2; ++I)
        {
            const FVector Hand = Rad(FMath::RadiansToDegrees(Hands[I]))*((I ? 60 : 95)*K);
            Streak(Look(Stroke,I ? C : Ember,0),Foot+Z*6,Foot+Z*6+Hand,(I ? 7 : 5)*K);
        }
        if (Charging) break;
        Arc(Look(Stroke,Ember,0,1-After(0,1.f)),Foot+Z*8,D,Y,135*K,FMath::RadiansToDegrees(Turn),-160,9*K,true);
        Ripple(Foot,150*K,C,0,.55f,12);
        Spray(Foot,Ember,{.Style = Glint,.Count = 10+2*Rank,.Life = .9f,.Window = .4f,.MinSpeed = 80,.MaxSpeed = 160,.Spread = 10,
                          .Gravity = FVector::ZeroVector,.Radius = 100,.Size = 14,.bLight = true});
        Flash(O,100*K,C,0,6);
        break;
    }
    case 12: // Prism Fan: a prism splits the light into a fan of rainbow rays.
    {
        const FLinearColor Spectrum[] = {RGB(0xff6b8b),RGB(0xffb84d),RGB(0xfff066),RGB(0x6dff9e),RGB(0x5cc8ff),RGB(0xa57bff)};
        const FVector Prism = Tip+D*20;
        if (Charging)
        {
            Crystal(FTones::From(C),Prism-Z*20*Q*K,Prism+Z*20*Q*K,10*Q*K,3,.5f,.5f,Frost);
            Gather(Prism,34*K,C,6);
            break;
        }
        const int32 Count = 6+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float F = float(I)/(Count-1)*2-1;
            const FVector Out = Rad(F*R.Spread);
            const float A = After(.01f*I,.5f);
            Wisp(Prism+Out*(R.Reach*FMath::Min(1.f,A*1.8f)),Out,R.Reach*.7f,10*K,Spectrum[I%6],A);
        }
        Flash(Prism,90*K,C,0,3);
        Spray(O+D*R.Reach*.6f,C,{.Style = Shard,.Count = 12+2*Rank,.Life = .6f,.MinSpeed = 80,.MaxSpeed = 250,.Direction = D,
                                 .Spread = R.Spread,.Gravity = FVector(0,0,-300),.Radius = R.Reach*.3f,.Size = 6});
        Spray(O+D*R.Reach*.6f,Frost,{.Style = Glint,.Count = 8,.Start = .1f,.Life = .6f,.MinSpeed = 20,.MaxSpeed = 60,.Radius = R.Reach*.35f,
                                     .Size = 16,.bLight = true});
        break;
    }
    case 13: // Gravity Well: space folds into a dark core and drags the debris in.
    {
        const float Radius = R.Spread*(Charging ? .5f+.5f*Q : 1.f);
        Swirl(HitFoot,Radius,C,Charging ? At(Q*.8f) : -.2f,Charging ? 1 : 1.2f,8,-1.2f,true,true);
        const float A = Charging ? Q*.3f : After(0,1.1f);
        if (Live(A) || Charging)
        {
            FLook Core = Look(Blob,RGB(0x2c1458),.3f,1,{0,1});
            Sprite(Core,H-Z*20,(18+30*Q+12*FMath::Sin(Clock*14))*K*(1-FMath::SmoothStep(.8f,1.f,A)));
        }
        if (Charging) break;
        for (int32 I=0; I<10+3*Rank; ++I)
        {
            const float Angle = I*137.5f+S*(240+I*12);
            const float In = FMath::Clamp(1-S/.9f,0.f,1.f);
            const FVector P = HitFoot+Rad(Angle)*(Radius*(.35f+.6f*FMath::Frac(I*.618f))*In)+Z*(20+I%4*22)*In;
            Rock(FTones::From(RGB(0x8b80a8)),P,(5+I%3*3)*In*K,FVector(1),uint32(I),FQuat(FVector(1,1,0).GetSafeNormal(),S*5+I));
            if (I%3==0) Arc(Look(Stroke,C,0,In),HitFoot+Z*10,D,Y,Radius*(.4f+.15f*(I%4))*In+20,Angle-140,-110,6*K,true,-30);
        }
        Ripple(HitFoot,Radius,C,0,.5f,10);
        Flash(H,90*K,C,.05f,3);
        break;
    }
    case 14: // Comet Tail: a comet streaks down the line trailing sparks.
    {
        if (Charging)
        {
            Gather(Tip,30*K,C);
            Sprite(Look(Blob,C,.2f,1,{0,1}),Tip,10*Q*K);
            break;
        }
        const float Run = FMath::Min(1.f,S/.22f);
        const FVector Start = Tip;
        const FVector End = O+D*R.Reach+Z*20;
        const FVector Head = FMath::Lerp(Start,End,1-FMath::Square(1-Run));
        const float Fade = 1-FMath::SmoothStep(.35f,.8f,S);
        if (Fade>0)
        {
            Streak(Look(Stroke,C,0,Fade,{1,0}),FMath::Lerp(Start,Head,FMath::SmoothStep(.2f,.8f,S)),Head,(18+3*Rank)*K*Fade);
            Streak(Look(Stroke,Frost,0,Fade,{.2f,0}),FMath::Lerp(Start,Head,FMath::SmoothStep(.1f,.7f,S)),Head,7*K*Fade);
            if (S<.3f) Sprite(Look(Blob,Frost,.2f,1,{0,1}),Head,20*K);
            Halo(Head,70*K,C,Fade);
        }
        Spray(Head,C,{.Style = Shard,.Count = 14+4*Rank,.Life = .45f,.Window = .3f,.MinSpeed = 40,.MaxSpeed = 140,.Gravity = FVector(0,0,-200),
                      .Size = 5,.Aspect = 2});
        Splash(End,70*K,C,.22f,.35f,8);
        Flash(End,90*K,Frost,.22f,4);
        Ripple(End-Z*96,100*K,C,.22f,.5f,10);
        break;
    }
    case 15: // Geode Heart: a ring of crystals bursts up round the caster as a ward.
    {
        const int32 Count = 7+2*Rank;
        const FTones Rose = FTones::From(C);
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad(I*360.f/Count);
            const float A = Charging ? 0 : After(I*.015f,1.1f);
            const float Rise = Charging ? Q*.35f : FMath::Min(1.f,.35f+S/.12f);
            Spike(Rose,Foot+Out*(70*K),Z+Out*.45f,(60+I%2*25)*K,(14+I%2*4)*K,uint32(I),Rise,FMath::SmoothStep(.75f,1.f,A),
                  Charging ? Q : .6f,Frost,.15f,.05f,1.2f,0);
        }
        if (Charging)
        {
            Gather(Tip,28*K,C);
            break;
        }
        Ripple(Foot,R.Reach,C,0,.55f,14);
        Sigil(Foot,90*K,C,After(0,1.1f),6,Count,.3f);
        Flash(O,110*K,Frost,0,3);
        Spray(Foot+Z*20,C,{.Style = Shard,.Count = 12+2*Rank,.Life = .6f,.MinSpeed = 250,.MaxSpeed = 500,.Spread = 70,.Radius = 60,.Size = 6});
        break;
    }
    case 16: // Rift Stitch: a tear opens in the air and its life threads back to the caster.
    {
        const FVector Cut = Up*95*K+Right*35*K;
        if (Charging)
        {
            Streak(Look(Stroke,C,0,1,{.4f,0}),H-Cut*Q,H+Cut*Q,(4+8*Q)*K);
            Gather(Tip,24*K,C);
            break;
        }
        const float A = After(0,.9f);
        if (Live(A))
        {
            const float Open = 1-FMath::SmoothStep(.6f,1.f,A);
            Streak(Look(Stroke,RGB(0x1b1240),A,Open,{.2f,0}),H-Cut,H+Cut,26*K*Open);
            Halo(H,120*K,C,Open);
            Streak(Look(Stroke,C,A,Open,{1,0}),H-Cut*1.1f,H+Cut*1.1f,9*K*Open);
            for (int32 I=-2-Rank; I<=2+Rank; ++I)
            {
                const FVector P = H+Cut*(I/(3.f+Rank));
                const FVector Thread = Right*22*FMath::Sin(Clock*20+I);
                Streak(Look(Stroke,Pale,A,Open,{1,0}),P-Thread*1.6f,P+Thread*1.6f,5);
            }
        }
        for (int32 I=0; I<4+Rank; ++I)
        {
            const float T = FMath::Clamp(After(.08f+I*.05f,.4f),0.f,1.f);
            if (T<=0 || T>=1) continue;
            const FVector P = FMath::Lerp(H,Tip,T)+Z*(80*FMath::Sin(PI*T))+Y*((I%2 ? 1 : -1)*40*FMath::Sin(PI*T));
            Sprite(Look(Blob,RGB(0xff5a7a),T,1,{0,1}),P,14*K);
        }
        Flash(H,90*K,C,0,3);
        Spray(H,C,{.Style = Stroke,.Count = 8+2*Rank,.Life = .4f,.MinSpeed = 200,.MaxSpeed = 420,.Size = 2.5f,.Aspect = 5});
        break;
    }
    case 17: // Stilled Moment: a cage of time crystals freezes the target in place.
    {
        const float Radius = R.Shape==Spells::Burst ? R.Spread*.8f : 75*K;
        const int32 Count = 6+2*Rank;
        Sigil(HitFoot,Radius*1.25f,C,Charging ? Q*.25f : .25f+After(0,1.1f)*.75f,4,Count,Charging ? Q : 1);
        if (Charging)
        {
            Gather(Tip,26*K,C);
            break;
        }
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad(I*360.f/Count+15);
            const float A = After(I*.02f,1.1f);
            if (!Live(A)) continue;
            const float Rise = FMath::Min(1.f,A/.1f);
            Crystal(Ice,HitFoot+Out*Radius,HitFoot+Out*Radius*.85f+Z*(110*Rise*K),12*K,4,.2f,.4f,Frost,FMath::SmoothStep(.75f,1.f,A),uint32(I));
        }
        Ripple(HitFoot,Radius*1.3f,C,0,.6f,Count);
        Flash(H,90*K,Frost,0,4,.3f);
        Spray(H,Frost,{.Style = Glint,.Count = 8+2*Rank,.Life = .9f,.MinSpeed = 10,.MaxSpeed = 30,.Gravity = FVector::ZeroVector,
                       .Radius = Radius*.6f,.Size = 16,.bLight = true});
        break;
    }
    case 18: // Quasar: twin rings spin up at the staff and a searing beam lances out.
    {
        const FVector Focus = Tip+D*40;
        if (Charging)
        {
            for (int32 I=0; I<2+Rank; ++I)
            {
                const FVector Axis = Rad(I*180.f/(2+Rank)+Clock*240);
                Arc(Look(Stroke,I%2 ? C : Ember,0),Focus,Axis,Z,(70-30*Q)*K,Clock*500+I*90,250,5*K);
            }
            Halo(Focus,(30+50*Q)*K,C);
            Sprite(Look(Blob,Frost,.2f,1,{0,1}),Focus,(6+10*Q)*K);
            break;
        }
        const FVector End = R.Shape==Spells::Line ? O+D*R.Reach : H;
        const float A = After(0,.5f);
        if (Live(A))
        {
            const float Width = (22+4*Rank)*(1-FMath::SmoothStep(.4f,1.f,A));
            TArray<FVector, TInlineAllocator<2>> Beam = {End,Focus};
            Path(Look(Stroke,C,A,1,{.3f,0}),Beam,[Width](float T) { return Width*(.7f+.3f*T); });
            Path(Look(GlowStroke,C,A),Beam,[Width](float) { return Width*2.6f; },true);
            Streak(Look(Stroke,Frost,A,1,{.2f,0}),Focus,End,Width*.4f);
        }
        Flash(Focus,90*K,Ember,0,4);
        Flash(End,140*K,C,.02f,4,.3f);
        Splash(End,70*K,Ember,.04f,.35f,10);
        Spray(End,Ember,{.Style = Stroke,.Count = 12+3*Rank,.Life = .4f,.Window = .25f,.MinSpeed = 250,.MaxSpeed = 550,
                         .Size = 3,.Aspect = 5});
        break;
    }
    case 19: // Death of a Star: a star collapses over the target and blows apart in a nova.
    {
        const FVector Star = H+Z*(Charging ? 200-90*Q : 110);
        if (Charging)
        {
            Swirl(Star,(170-80*Q)*K,C,At(Q),1,8,1.2f,false,true);
            Sprite(Look(Blob,Pale,.2f,1,{0,1}),Star,(14+24*Q)*K);
            Halo(Star,(60+100*Q)*K,C);
            Sigil(HitFoot,R.Spread,C,Q*.24f,5,10,-Q);
            break;
        }
        Flash(Star,220*K,C,0,4,.35f);
        Splash(Star,140*K,C,0,.45f,12);
        Swirl(Star,190*K,Ember,.02f,.55f,8,.5f);
        Ripple(HitFoot,R.Spread*1.1f,C,.04f,.6f,20);
        Ripple(HitFoot,R.Spread*.7f,Ember,.12f,.5f,0);
        Cracks(HitFoot,R.Spread*.7f,C,.05f,1.15f,12,.2f);
        Spray(Star,C,{.Style = Shard,.Count = 18+4*Rank,.Life = .7f,.MinSpeed = 350,.MaxSpeed = 800,.Gravity = FVector(0,0,-500),.Size = 7});
        Spray(Star,Ember,{.Style = Glint,.Count = 10+2*Rank,.Life = .9f,.MinSpeed = 150,.MaxSpeed = 450,.Gravity = FVector(0,0,-300),
                          .Damping = 300,.Size = 22,.bLight = true});
        break;
    }
    }
}
