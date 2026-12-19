void FSpellVisual::Archer()
{
    const float S = Fade*K;
    const float Fly = FMath::SmoothStep(.53f,1.f,Q);
    const float Ease = T*(2-T);
    const float Span = FVector::Dist(O,H);
    const FVector Draw = Charging ? FMath::Lerp(Tip,H,Fly) : H;
    const FVector Ground = O-Z*76;
    switch (Id)
    {
    case 0: // Snap Shot
        Arrow(Draw+D*(T*90),D,118,9*S,C);
        for (int32 I=0; I<2+Rank; ++I)
            for (float Sign : {-1.f,1.f})
            {
                const FVector P = Draw-D*(30+I*38)+Y*Sign*(14+Ease*53);
                Blade(P-D*51,P+D*37,(6-I)*S,I%2 ? Light : C);
            }
        break;
    case 1: // Knee-High Volley
        for (int32 I=-2-Rank; I<=2+Rank; ++I)
        {
            const FVector Ray = Rad(R.Spread*I/(2.f+Rank));
            const float Distance = Charging ? 65+Fly*(FMath::Min(Span,float(R.Reach))-65) :
                FMath::Lerp(Span,double(R.Reach),Ease);
            const FVector P = O+Ray*Distance-Z*(52*(Charging ? Q : 1));
            Arrow(P,Ray,104,8*S,C);
            if (!Charging) Slash(P-Z*22,Ray,Z,28,-108,135,10*S,Light);
        }
        break;
    case 2: // Pinning Shot
        for (int32 I=-1-Rank; I<=1+Rank; ++I)
        {
            const FVector Axis = (D+Y*(I*.39)-Z*1.6).GetSafeNormal();
            const FVector Foot = H+Y*I*32-Z*72;
            Arrow(Foot-Axis*(220*(1-Q)),Axis,155,10*S,C);
            if (!Charging) Block(Foot,FVector(20,18,8)*S,Dark,45);
        }
        if (!Charging) Rod(H-Y*86-Z*46,H+Y*86-Z*46,7*S,Light);
        break;
    case 3: // Full Draw
    {
        const FVector End = Draw+D*(Rank ? (R.Reach-Span)*Ease : 40*T);
        Arrow(End,D,134+Q*64,13*S,C);
        for (int32 I=0; I<=Rank+1; ++I)
            Arc(End-D*(42+I*56),Y,Z,15+Q*(40-I*9)+T*58,0,360,7*S,I ? C : Light);
        if (!Charging) Blade(O,End,12*S,Light);
        break;
    }
    case 4: // Rangefinder Shot
        for (int32 I=0; I<4; ++I)
        {
            const FVector Axis = Rad(I*90);
            const float Radius = 73+(1-Q)*94+Ease*24;
            Arc(H,D,Y,Radius,I*90-30,60,8*S,C);
            Rod(H+Axis*(Radius-24),H+Axis*(Radius+19),6*S,Light);
        }
        if (Charging) Arrow(Draw,D,95,6*S,C);
        else Star(H+Z*108,Y,Z,32*S,4,C);
        break;
    case 5: // Covering Volley
        for (int32 I=-3-Rank; I<=3+Rank; ++I)
        {
            const float Step = FMath::Clamp(Q*.84f+T-I%2*.08f,0.f,1.f);
            const FVector P = FMath::Lerp(O,H+Y*(R.Spread*.18*I)-Z*65,Step)+Z*(880*Step*(1-Step));
            Arrow(P,D+Z*(3-6*Step),115,8*S,I%2 ? Light : C);
            if (Step==1) Slash(P,D,Z,38,-12,175,10*S,C);
        }
        break;
    case 6: // Steady Aim
        for (float Sign : {-1.f,1.f})
        {
            const FVector P = O+Y*Sign*(78+64*(1-Q))+Z*(12+T*70);
            Blade(P-D*32+Y*Sign*30,P,11*S,C);
            Blade(P+D*32+Y*Sign*30,P,11*S,C);
            for (int32 I=0; I<=Rank; ++I) Gem(P+Z*(I+1)*25,8*S,Light);
        }
        Star(O+Z*114,D,Y,34*S,4,Light);
        break;
    case 7: // Skewer the Ranks
    {
        const float Travel = Charging ? Fly*Span : Span+(R.Reach-Span)*Ease;
        const FVector P = O+D*(65+Travel);
        if (!Charging)
            for (float Sign : {-1.f,1.f})
                for (int32 I=0; I<4+Rank; ++I)
                {
                    const FVector Barb = O+D*(90+I*54)+Y*(Sign*(34+12*T));
                    Spike(Barb,Barb+D*66+Y*Sign*43,10*S,I%2 ? Light : C);
                }
        Rod(P-D*195,P,11*S,Dark);
        Spike(P-D*90,P+D*42,23*S,Light);
        for (int32 I=0; I<3+Rank; ++I)
            for (float Sign : {-1.f,1.f})
                Spike(P-D*(I*37),P-D*(54+I*37)+Y*Sign*52,11*S,C);
        break;
    }
    case 8: // Heartseeker
    {
        const float Pulse = (1.f+.2f*FMath::Sin(19*(Q+T)))*S;
        const FVector P = H+Z*106;
        for (float Sign : {-1.f,1.f})
        {
            const FVector Lobe = P+Y*(Sign*22*Pulse);
            Gem(Lobe,28*Pulse,C);
            Spike(Lobe+Z*10,P-Z*49*Pulse,27*Pulse,C);
        }
        Arrow(Draw+Z*(95*Fly)+D*Ease*60,D+Z*.22,139,8*S,Light);
        break;
    }
    case 9: // Blacken the Sky
        for (int32 I=0; I<20+Rank*8; ++I)
        {
            const FVector Offset = Rad(I*137.5f)*R.Spread*FMath::Sqrt((I+.5)/(20+Rank*8));
            const float Altitude = Charging ? 180+(I%6)*29-100*Q : FMath::Max(-65.f,80+I%6*29-T*580);
            const FVector P = H+Offset+Z*Altitude;
            Arrow(P,D*.18-Z,127,7*S,I%4 ? Dark : C);
            if (Altitude<=-65) Gem(P,12*S,Light);
        }
        break;
    case 10: // Barbed Broadhead
        Arrow(Draw,D,125,13*S,C);
        for (int32 I=0; I<4+Rank*2; ++I)
        {
            const FVector Out = FRotator(0,0,I*360.f/(4+Rank*2)+180*T).RotateVector(Z);
            const FVector Axis = Y*Out.Y+Z*Out.Z;
            Spike(Draw,Draw-D*78+Axis*(39+93*Ease),13*S,C);
            if (!Charging) Gem(H+Axis*90-Z*T*80,14*S,RGB(0xfa2547));
        }
        break;
    case 11: // Hare's Pace
        for (float Sign : {-1.f,1.f})
            for (int32 I=0; I<3+Rank; ++I)
            {
                const FVector Root = Ground+Y*Sign*(26+I*10)+Z*(20+11*I);
                Blade(Root+D*20,Root-D*(85*Q+I*18+Ease*150)+Z*30,(12-I)*S,I%2 ? Light : C);
            }
        break;
    case 12: // Bow Limb Sweep
        for (int32 I=0; I<=Rank+1; ++I)
            Slash(O-Z*(16*I),D,Y,(72+(R.Reach-72)*Ease)*Q,-R.Spread-62*(1-Q)+T*48,
                2*R.Spread, (I ? 10 : 30)*S,I ? C : Light);
        if (!Charging) Burst(H,7+Rank*3,88,9,C);
        break;
    case 13: // Chalk Arrow
        if (Charging)
        {
            Arrow(Draw,D,124,9*S,Dark);
            Block(Draw,FVector(18,13,13),Light);
        }
        else
        {
            Burst(H,34+Rank*12,R.Spread,12,C);
            for (float Sign : {-1.f,1.f})
                Blade(H+(-D+Y*Sign)*95,H+(D-Y*Sign)*95,15*S,Light);
        }
        break;
    case 14: // Yarrow Poultice
        for (int32 I=0; I<5+Rank; ++I)
        {
            const FVector Out = Rad(I*360.f/(5+Rank)+T*45);
            const FVector Root = Ground+Out*(47+32*Q);
            const FVector Petal = Root+Z*((58+I%3*24)*Q+83*Ease);
            Rod(Root,Petal,4*S,Dark);
            Blade(Root,Petal+Out*54,19*S,C);
            Star(Petal,D,Y,22*S,6,Light);
            Gem(Petal,9*S,RGB(0xffc549));
        }
        break;
    case 15: // Split Shaft
        for (int32 I=-1-Rank; I<=1+Rank; ++I)
        {
            const FVector Ray = Rad(23*I*Fly);
            Arrow(Draw+Ray*(Ease*(Rank ? R.Spread : 83)),Ray,110,8*S,I ? C : Light);
        }
        break;
    case 16: // Briar Snare
        for (int32 I=0; I<6+2*Rank; ++I)
        {
            const FVector Out = Rad(I*360.f/(6+2*Rank));
            const FVector Root = Ground+Out*(62*Q+Ease*(R.Reach-62));
            const FVector Tangent = Z.Cross(Out);
            Arc(Root,Tangent,Z,43,0,180+90*T,11*S,C);
            for (float Sign : {-1.f,1.f}) Spike(Root+Z*30,Root+Z*79+Tangent*Sign*44,10*S,Light);
        }
        break;
    case 17: // Whistling Arrow
    {
        const FVector P = Draw+D*(Ease*(R.Reach-Span));
        Arrow(P,D,122,8*S,Light);
        if (!Charging)
            for (int32 I=0; I<4+Rank; ++I)
                Arc(O+D*(110+I*47+92*T),Y,Z,25+9*I,T*240+I*54,248,7*S,C);
        for (int32 I=0; I<3+Rank; ++I)
            for (float Sign : {-1.f,1.f})
                Arc(P-D*(I*47),D,Y*Sign,(42+13*I)*Q,18,98,8*S,C);
        break;
    }
    case 18: // Boar Spear
    {
        const FVector P = O+D*(98*Q+(R.Reach-98)*Ease);
        Rod(O,P,10*S,Dark);
        Spike(P-D*48,P+D*53,21*S,Light);
        for (float Sign : {-1.f,1.f}) Arc(P-D*65,Y*Sign,D,45,-99,196,12*S,C);
        break;
    }
    case 19: // Firepot Arrow
        if (Charging)
        {
            const FVector P = Draw+Z*510*Fly*(1-Fly);
            Arrow(P,D+Z*(1-2*Fly),119,9*S,C);
            Block(P,FVector(22),Dark,Q*150);
            Spike(P,P+Z*72,15*S,RGB(0xffc933));
        }
        else
        {
            Burst(H,16+Rank*5,R.Spread,12,Dark);
            for (int32 I=0; I<15+Rank*5; ++I)
            {
                const FVector Out = Rad(I*137.5f);
                const FVector Base = H-Z*61+Out*(Ease*R.Spread*(.35+.15*(I%5)));
                Spike(Base,Base+Out*42+Z*(60+I%4*45)*S,27*S,I%3 ? C : RGB(0xffda49));
            }
        }
        break;
    }
}
