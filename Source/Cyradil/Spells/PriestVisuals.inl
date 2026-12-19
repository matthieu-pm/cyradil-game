void FSpellVisual::Priest()
{
    const float Scale = K*Fade;
    const float Rise = FMath::Sin(PI*T);
    const float Travel = 1-FMath::Square(1-FMath::Min(1.f,T*1.7f));
    const FVector Ground = O-Z*77;
    const FVector Up = D*.6+Z*.8;
    const FLinearColor Gold = RGB(0xffc04b);

    switch (Id)
    {
    case 0: // First Light
    {
        const FVector East = H+Z*(112*Q-40+68*Travel);
        Rod(East-Y*109,East+Y*109,6*Scale,Gold);
        Arc(East,Y,Up,44,0,180,22*Scale,Light);
        for (int32 I=1; I<8; ++I)
        {
            const float Angle = PI*I/8;
            const FVector Out = Y*FMath::Cos(Angle)+Up*FMath::Sin(Angle);
            Spike(East+Out*62,East+Out*(78+Q*30+Rise*(I%2 ? 31 : 64)),10*Scale,C);
        }
        if (!Charging)
            Blade(Tip,R.Shape==Spells::Line ? O+D*R.Reach : H,16*Scale,C);
        break;
    }
    case 1: // Prayer of Dawn
    {
        const FVector Cross = O+Z*(48*Q+105*Travel)+D*46;
        Rod(Cross-Up*(92*Q),Cross+Up*44,11*Scale,C);
        Rod(Cross-Y*(17+37*Q),Cross+Y*(17+37*Q),11*Scale,Light);
        for (int32 Side : {-1,1})
            for (int32 I=0; I<4+Rank; ++I)
            {
                const FVector Base = Ground+Y*(Side*(92-I*11))+Z*(33*I*Q+128*Travel);
                Blade(Base,Base+Y*(43*Side)+Z*55-D*(I*9),14*Scale,I%2 ? C : Light);
            }
        break;
    }
    case 2: // Blinding Halo
    {
        const FVector Halo = O+Z*(70+55*Q-128*Travel);
        const float Radius = 48+46*Q+(R.Reach-94)*Travel;
        Ring(Halo,Radius,25*Scale,C);
        Ring(Halo,Radius-28,6*Scale,Gold);
        for (int32 I=0; I<16; ++I)
        {
            const FVector Out = Rad(I*22.5f+90*Q+32*Travel);
            Blade(Halo+Out*(Radius-16),Halo+Out*(Radius+32+Rise*(I%2 ? 35 : 85)),9*Scale,Light);
        }
        break;
    }
    case 3: // Solar Flare
    {
        const FVector Sun = H+Z*(180-100*Q-115*Travel);
        Gem(Sun,(25+42*Q+23*Rise)*Scale,Gold);
        for (int32 I=0; I<7+Rank*2; ++I)
        {
            const FVector Out = Rad(I*360.f/(7+Rank*2)+Q*90);
            const float Radius = 43+(R.Spread*.5f-43)*Travel;
            Slash(Sun+Out*Radius,Out,Z,Radius,180,-205,24*Scale,I%2 ? C : RGB(0xff5532));
            if (!Charging) Spike(Sun+Out*(2*Radius),Sun+Out*(2*Radius)+Z*(144*Rise),15*Scale,C);
        }
        break;
    }
    case 4: // Noonday Lance
    {
        const FVector Point = O+D*(98+112*Q+(R.Reach-210)*Travel);
        const FVector Guard = Point-D*146;
        Rod(Charging ? Point-D*255 : O,Guard,9*Scale,Gold);
        Blade(Guard,Point,25*Scale,Light);
        for (int32 I=0; I<4; ++I)
        {
            const float Angle = PI*(Q+I*.5f+T*1.5f);
            const FVector Out = Y*FMath::Cos(Angle)+Z*FMath::Sin(Angle);
            Blade(Guard+Out*8,Guard+Out*R.Spread-D*76,15*Scale,C);
        }
        break;
    }
    case 5: // Gilded Chains
    {
        const float Length = 90+92*Q+(R.Reach-182)*Travel;
        for (int32 I=-2; I<=2; ++I)
        {
            const FVector Out = Rad(I*R.Spread*(.35f+.15f*Q));
            const FVector ChainSide = FVector::CrossProduct(Z,Out);
            for (int32 J=0; J<6; ++J)
            {
                const FVector Mid = O+Out*((J+.5f)*Length/6)-Z*(42*Travel);
                const FVector Along = Out*(Length*.102f);
                const FVector Side = (J%2 ? Z : ChainSide)*(10+17*Travel);
                for (int32 Sign : {-1,1})
                {
                    Rod(Mid-Along,Mid+Side*Sign,6*Scale,J%2 ? C : Gold);
                    Rod(Mid+Along,Mid+Side*Sign,6*Scale,J%2 ? Light : C);
                }
            }
        }
        break;
    }
    case 6: // Harvest the Sun
    {
        const FVector Seed = FMath::Lerp(H,O,Travel)+Z*(76+92*Rise);
        Star(Seed,D,Y,(54+18*Q)*Scale,9,Gold);
        Gem(Seed,36*Scale,Light);
        for (int32 I=0; I<=Rank; ++I)
        {
            const FVector Pivot = H+Z*(I*23-10);
            const float Angle = 172*Q+T*210+I*28;
            Rod(Pivot-Rad(Angle)*50,Pivot+Rad(Angle)*118,6*Scale,Dark);
            Slash(Pivot,D,Y,118,Angle,138,26*Scale,C);
        }
        break;
    }
    case 7: // Crown of Rays
    {
        const FVector Circlet = O+Z*(125+77*Q+26*Rise);
        Ring(Circlet,68,9*Scale,Gold);
        for (int32 I=0; I<8+Rank*2; ++I)
        {
            const FVector Out = Rad(I*360.f/(8+Rank*2)+Q*45);
            const FVector Jewel = Circlet+Out*94+Z*((I%2 ? 38 : 82)*Q);
            Spike(Circlet+Out*68,Jewel,18*Scale,C);
            Gem(Jewel,11*Scale,Light);
            if (!Charging) Blade(Jewel,Ground+Out*(94+(R.Reach-94)*Travel),15*Scale,I%2 ? Gold : C);
        }
        break;
    }
    case 8: // Last Sundown
    {
        const float HalfAngle = R.Spread*(.5f+.5f*Q);
        const FVector Horizon = O+D*(R.Reach*FMath::Cos(FMath::DegreesToRadians(HalfAngle)));
        const float HalfWidth = R.Reach*FMath::Sin(FMath::DegreesToRadians(HalfAngle));
        const FVector Sun = Horizon+Z*(186-110*Q-151*Travel);
        for (int32 I=-3; I<=3; ++I)
        {
            const FVector Stripe = Sun+Up*(I*22);
            const FVector Span = Y*((96-I*I*5)*K);
            Rod(Stripe-Span,Stripe+Span,9*Scale,I>0 ? Gold : C);
        }
        Rod(Horizon-Y*HalfWidth,Horizon+Y*HalfWidth,8*Scale,Dark);
        if (!Charging)
            for (int32 I=-4; I<=4; ++I)
                Blade(O-Z*44,O+Rad(I*HalfAngle*.25f)*R.Reach,18*Scale,I%2 ? C : Gold);
        break;
    }
    case 9: // Heaven Opens
    {
        const FVector Gate = H+Z*(333-96*Q);
        for (int32 Side : {-1,1})
        {
            const FVector Lintel = Gate+Y*(Side*(12+56*Q+150*Travel));
            Rod(Lintel-D*146,Lintel+D*146,13*Scale,Light);
            for (int32 I=-3; I<=3; ++I)
            {
                const FVector P = Lintel+D*(I*43);
                Spike(P,P+Y*(Side*(134-I*I*10)),21*Scale,C);
                if (!Charging) Blade(P,H+Rad(90*Side+I*24)*R.Spread-Z*62,22*Scale,I%2 ? Light : C);
            }
        }
        if (!Charging)
        {
            Rod(Gate,H-Z*67,19*Scale,Light);
            Ring(H-Z*69,R.Spread*Travel,15*Scale,C);
        }
        break;
    }
    case 10: // Veil of Faith
    {
        const float Height = 130+100*Q+34*Rise;
        const FVector Peak = Ground+Z*Height;
        for (int32 I=0; I<8+Rank*2; ++I)
        {
            const FVector Out = Rad(I*360.f/(8+Rank*2)+Q*60);
            if (Out.X < -.38) continue;
            const FVector Corner = Peak+Out*(97+34*Travel)-Z*48;
            Rod(Peak,Corner,6*Scale,Light);
            Spike(Corner,Ground+Out*(85+38*Travel),15*Scale,C);
            Gem(Corner,12*Scale,Gold);
        }
        break;
    }
    case 11: // Seal of Guilt
    {
        const FVector Seal = H+Z*(150-68*Q-152*Travel);
        const float Radius = 50+34*Q+R.Spread*.52f*Travel;
        Ring(Seal,Radius,15*Scale,C);
        for (int32 I=0; I<6; ++I)
        {
            const FVector Out = Rad(I*60+90*Q);
            Rod(Seal+Out*Radius,Seal+Rad(I*60+120+90*Q)*Radius,6*Scale,Light);
            Gem(Seal+Out*(Radius+16),12*Scale,Gold);
        }
        if (!Charging) Spike(Seal+Z*(110*Rise),Seal,22*Scale,Dark);
        break;
    }
    case 12: // Litany of Peace
    {
        const float Radius = 100+80*Q+(R.Reach-180)*Travel;
        for (int32 I=0; I<4; ++I)
            Arc(O,D,Y,Radius-I*24,-R.Spread,2*R.Spread,5*Scale,I%2 ? C : Dark);
        for (int32 I=0; I<5+Rank; ++I)
        {
            const FVector Note = O+Rad(R.Spread*(2.f*I/(4+Rank)-1))*(Radius-I%3*24);
            const FVector Stem = Note+Z*(65+26*FMath::Sin(I*3.f+Q*9+T*12));
            Gem(Note,17*Scale,Light);
            Rod(Note,Stem,6*Scale,Light);
            Spike(Stem,Stem+Y*38-Z*16,9*Scale,C);
        }
        break;
    }
    case 13: // Mercy's Blessing
    {
        for (int32 I=0; I<10+Rank*2; ++I)
        {
            const FVector Out = Rad(I*360.f/(10+Rank*2));
            const FVector Petal = Ground+Out*(68+96*Travel)+Z*((I%2 ? 152 : 102)*Q-55*Travel);
            Blade(Ground+Out*23,Petal,26*Scale,I%2 ? Dark : C);
            Gem(Petal+Z*(94*Travel),10*Scale,Light);
        }
        if (!Charging)
            for (int32 I=0; I<4; ++I)
            {
                const FVector P = O+Rad(I*90+T*90)*84+Z*(190*T-44);
                Rod(P-Up*27,P+Up*27,7*Scale,Light);
                Rod(P-Y*27,P+Y*27,7*Scale,Light);
            }
        break;
    }
    case 14: // Warden's Crozier
    {
        const float Radius = R.Spread*.76f;
        const FVector Hook = O+D*(125+55*Q+(R.Reach-180-Radius)*Travel);
        Rod(O-Y*Radius,Hook-Y*Radius,11*Scale,C);
        Arc(Hook,D,Y,Radius,-90,272,13*Scale,Light);
        Gem(Hook-D*Radius,18*Scale,Gold);
        for (int32 I=-1-Rank; I<=1+Rank; ++I)
        {
            const FVector P = Ground+Rad(I*28)*95;
            Blade(P,P+Z*(103*Q+95*Rise),18*Scale,C);
        }
        break;
    }
    case 15: // Blood Tithe
    {
        const FVector Chalice = Tip+Z*32;
        Rod(Tip-Z*30,Chalice,8*Scale,Gold);
        Spike(Chalice+Z*48,Chalice-Z*7,37*Scale,C);
        Ring(Chalice+Z*48,37,8*Scale,Gold);
        for (int32 I=0; I<8+Rank*2; ++I)
        {
            const float Fraction = FMath::Clamp(T*1.95f-I*.046f,0.f,1.f);
            const FVector Start = H+Rad(I*137.f+Q*120)*(116-48*Q);
            const FVector Drop = FMath::Lerp(Start,Chalice+Z*54,Fraction)+Z*(150*FMath::Sin(PI*Fraction)+I*6);
            Spike(Drop,Drop+Z*44+D*(Rise*47),15*Scale,I%2 ? C : RGB(0xc52055));
        }
        break;
    }
    case 16: // Oath of Zeal
    {
        for (int32 Side : {-1,1})
        {
            const FVector Hilt = O+Y*(Side*107)-Z*43+D*39;
            const FVector Edge = Up*.84-Y*(Side*(.17+.59*Q-.66*Travel));
            Rod(Hilt-Edge*53,Hilt,9*Scale,Dark);
            Rod(Hilt-Y*44,Hilt+Y*44,10*Scale,Gold);
            Blade(Hilt,Hilt+Edge*(235+114*Rise),22*Scale,C);
            for (int32 I=0; I<=Rank; ++I)
                Gem(Hilt-Edge*(17+I*18),12*Scale,Light);
        }
        Star(O+D*39+Up*151,Y,Up,(19+29*Rise)*Scale,4,Light);
        break;
    }
    case 17: // Cathedral Bell
    {
        const FVector Belfry = O+Z*(143+45*Q+55*Rise);
        const FVector Clapper = Belfry+Y*(69*FMath::Sin(Q*6+T*16))-Z*80;
        Arc(Belfry,Y,Z,74,0,180,17*Scale,C);
        Rod(Belfry,Clapper,8*Scale,Dark);
        Gem(Clapper,24*Scale,Gold);
        for (int32 Side : {-1,1})
            Rod(Belfry+Y*(Side*74),Belfry+Y*(Side*116)-Z*68,14*Scale,C);
        Rod(Belfry-Y*116-Z*68,Belfry+Y*116-Z*68,10*Scale,Gold);
        if (!Charging)
            for (int32 I=0; I<3+Rank; ++I)
                for (int32 J=0; J<4; ++J)
                    Arc(Ground+Z*(I*32),D,Y,R.Reach*Travel*(1-I*.13f),J*90+7,76,13*Scale,I%2 ? Gold : Light);
        break;
    }
    case 18: // Weight of Sin
    {
        const FVector Beam = H+Z*(180-66*Q-56*Travel);
        Rod(Beam-Z*136,Beam+Z*55,13*Scale,Gold);
        for (int32 Side : {-1,1})
        {
            const FVector End = Beam+Y*(Side*R.Spread*.68f)+Z*(Side*55*FMath::Sin(8*Q)*(1-Travel));
            const FVector Pan = End-Z*(67+64*Travel);
            Rod(Beam,End,10*Scale,Gold);
            for (int32 I=0; I<3; ++I)
                Rod(End,Pan+Rad(I*120)*65,6*Scale,Light);
            Ring(Pan,65,13*Scale,C);
            Block(Pan+Z*30,FVector(37,37,33)*Scale,Dark,45);
        }
        if (!Charging) Ring(H-Z*74,R.Spread*Travel,15*Scale,C);
        break;
    }
    case 19: // Final Judgment
    {
        const FVector Point = H+Z*(295-168*Q-198*FMath::Min(1.f,T*5));
        const FVector Hilt = Point+Z*273;
        Blade(Hilt,Point,39*Scale,Light);
        Rod(Hilt,Hilt+Z*93,13*Scale,Gold);
        Gem(Hilt+Z*96,23*Scale,C);
        for (int32 Side : {-1,1})
            for (int32 I=0; I<4+Rank; ++I)
                Blade(Hilt+Y*(Side*I*13),Hilt+Y*(Side*(172-I*17))+Z*(I*31-19),16*Scale,I ? C : Gold);
        if (!Charging)
        {
            Star(H-Z*70,D,Y,(81+111*Rise)*Scale,6,Gold);
            if (R.Shape==Spells::Line)
                for (int32 Side : {-1,1})
                    Blade(Ground,Ground+D*R.Reach+Y*(Side*R.Spread),18*Scale,Light);
        }
        break;
    }
    }
}
