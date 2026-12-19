void FSpellVisual::Warrior()
{
    const FVector Ground = O-Z*74;
    const float Rush = 1-FMath::Cube(1-T);
    const float Weight = K*Fade;
    switch (Id)
    {
    case 0: // Raking Cut
    {
        const FVector Claw = (D+Y).GetSafeNormal();
        for (int32 I=-1; I<=1; ++I)
        {
            const FVector Root = (Charging ? Tip : H+Y*(125*Rush-70)) + (D-Y)*(I*20);
            const FVector End = Root + Claw*(Charging ? 25+60*Q : 93) - Z*(Charging ? 10 : 55);
            Blade(Root-Claw*(Charging ? 10 : 91)+Z*30,End,11*Weight,I ? C : Light);
            if (!Charging)
                for (int32 J=0; J<=Rank; ++J)
                {
                    const FVector Coal = End-Claw*(30+J*50)+Z*(25+110*T);
                    Spike(Coal,Coal+Z*(47-I*12)-D*15,10*Weight,RGB(0xff9a32));
                }
        }
        break;
    }
    case 1: // Shin Sweep
    {
        const FVector Low = Ground+Z*19;
        const float Angle = R.Spread*(Charging ? -Q : 2*Rush-1);
        const float Radius = R.Reach*(.52f+.48f*Q);
        Spike(Low+Rad(Angle)*42,Low+Rad(Angle)*Radius,19*Weight,Light);
        for (int32 I=0; I<2+Rank; ++I)
            Slash(Low+Z*(5*I),D,Y,Radius-I*31,Angle,(Charging ? 32*Q : -2*R.Spread*Rush),Weight*(25-4*I),I ? Dark : C);
        break;
    }
    case 2: // Pommel Smash
    {
        const FVector Knob = Charging ? O+D*(100-50*Q)+Y*47 : H+D*(22-96*Rush);
        Rod(Knob-D*86,Knob,10*Weight,Dark);
        Block(Knob,FVector(20,25,25)*Weight,C,35*Rush);
        Gem(Knob+D*18,16*Weight,Light);
        for (int32 I=0; I<3+Rank; ++I)
        {
            const FVector Orbit = Rad(360.f*I/(3+Rank)+120*T);
            Star(Charging ? Knob+Orbit*(80-35*Q) : H+Z*107+Orbit*(45+45*Rush),D,Y,26*Weight,5,Light);
        }
        break;
    }
    case 3: // Driving Thrust
    {
        const FVector Point = O+D*(Charging ? 175-90*Q : R.Reach*(.42f+.58f*Rush));
        Spike(Point-D*(Charging ? 108 : 225),Point,23*Weight,C);
        for (int32 Side : {-1,1})
        {
            const FVector Rail = Point+Y*(Side*(Charging ? 80-50*Q : R.Spread));
            Rod(Rail-D*126,Rail,5*Weight,Light);
            for (int32 I=0; I<=Rank; ++I)
                Blade(Rail-D*(65+I*43),Point-D*(I*43),10*Weight,I ? Dark : Light);
        }
        break;
    }
    case 4: // Rib Cracker
    {
        for (int32 Side : {-1,1})
            for (int32 I=0; I<3+Rank; ++I)
            {
                const FVector Rib = H+Y*(Side*(Charging ? 85-85*Q : 93*Rush))+Z*(50-I*28);
                Arc(Rib,D,Y,72-I*5,10+Side*Rush*28,Side*151,11*Weight,I%2 ? Light : C);
                if (!Charging) Spike(Rib+D*42,Rib+D*17-Y*(Side*41),10*Weight,Light);
            }
        if (!Charging) Blade(O+D*36,H+D*94,18*Weight,Dark);
        break;
    }
    case 5: // Crosscut Flurry
    {
        for (int32 I=0; I<2+Rank; ++I)
        {
            const int32 Side = I%2 ? 1 : -1;
            const FVector Tilt = (Y+Z*(.62*Side)).GetSafeNormal();
            const float Beat = FMath::Clamp(6*T-I*.64f,0.f,1.f);
            const float Span = Charging ? 71*Q : R.Reach*FMath::Sin(FMath::DegreesToRadians(float(R.Spread)));
            const FVector Pivot = Charging ? O+D*(50+I*18)+Y*(Side*(120-50*Q)) : O+D*(R.Reach*.61f+I*23)+Tilt*(Side*(85-150*Beat));
            Blade(Pivot-Tilt*Span,Pivot+Tilt*Span,Weight*(Charging ? 10 : 17),I%2 ? Light : C);
        }
        break;
    }
    case 6: // Split the Guard
    {
        for (int32 Side : {-1,1})
        {
            const FVector Plate = H+Y*(Side*(Charging ? 93-57*Q : 36+105*Rush));
            Block(Plate,FVector(13,31,46)*Weight,Dark,Side*55*Rush);
            Blade(Plate+Z*85,Plate-Z*77,23*Weight,C);
            Rod(Plate+D*47,Plate-Y*(Side*29)+Z*55,7*Weight,Light);
        }
        const FVector Edge = H+Z*(Charging ? 185-95*Q : 90-140*Rush);
        Blade(Edge-D*89,Edge+D*89,17*Weight,Light);
        if (!Charging && R.Shape==Spells::Line) Spike(Ground,Ground+D*R.Reach,24*Weight,C);
        break;
    }
    case 7: // Millwheel Slash
    {
        const int32 Vanes = 4+Rank;
        const float Radius = Charging ? 67+51*Q : 118+(R.Reach-118)*Rush;
        for (int32 I=0; I<Vanes; ++I)
        {
            const float Angle = I*360.f/Vanes+Q*185+T*405;
            const FVector Hub = O+Rad(Angle)*Radius-Z*25;
            Slash(O-Z*25,D,Y,Radius,Angle,-302.f/Vanes,28*Weight,C);
            Blade(Hub,Hub-Rad(Angle-26)*(Radius*.65f),15*Weight,Light);
        }
        break;
    }
    case 8: // Anvil Drop
    {
        const FVector Iron = H+Z*(Charging ? 230-255*FMath::Square(Q) : -25+33*FMath::Sin(T*PI));
        Block(Iron-Z*36,FVector(39,46,10)*Weight,Dark);
        Block(Iron,FVector(25,27,30)*Weight,C);
        Block(Iron+Z*36,FVector(39,61,15)*Weight,Light);
        Spike(Iron+Z*36+Y*54,Iron+Z*43+Y*128,25*Weight,C);
        if (Charging) Ring(H-Z*73,R.Spread,5+7*Q,Dark);
        else
        {
            Ring(H-Z*73,R.Spread*Rush,18*Weight,C);
            Burst(H-Z*52,14+5*Rank,R.Spread,14,Light);
        }
        break;
    }
    case 9: // Headsman's Stroke
    {
        const float Swing = Charging ? -25-95*Q : -120+226*Rush;
        const FVector Haft = Charging ? O : H-D*104;
        const FVector Axe = Haft+Rad(Swing)*123+Z*(Q*65-100*Rush);
        Rod(Haft,Axe,10*Weight,Dark);
        Gem(Axe,24*Weight,Light);
        Slash(Axe,D,Y,61,Swing+21,135,44*Weight,C);
        if (!Charging)
            for (int32 I=0; I<=Rank; ++I)
                Slash(Haft+Z*(48-100*Rush+I*17),D,Y,121+I*22,Swing,-175*Rush,17*Weight,I ? Dark : Light);
        break;
    }
    case 10: // Call Them Out
    {
        const FVector Mark = H+Z*(Charging ? 212-70*Q : 142-41*Rush);
        const FVector Call = O+(H-O)*(Charging ? Q*.55f : .55f+.45f*Rush);
        for (int32 Side : {-1,1})
        {
            Rod(Call-D*48+Y*(Side*55),Call,8*Weight,Light);
            Blade(Mark+Y*(Side*(112-52*Q))+Z*42,Mark-Z*23,14*Weight,C);
        }
        Spike(Mark+Z*99,Mark+Z*18,19*Weight,Light);
        Gem(Mark,12*Weight,Light);
        if (!Charging && R.Shape==Spells::Burst) Ring(H-Z*67,R.Spread*Rush,13*Weight,C);
        break;
    }
    case 11: // Iron Tortoise
    {
        const int32 Plates = 6+2*Rank;
        for (int32 I=0; I<Plates; ++I)
        {
            const float Angle = 360.f*I/Plates;
            const FVector Normal = Rad(Angle);
            const FVector Shield = Ground+Normal*(148-36*Q-8*Rush)+Z*(25+55*Q-36*T-(Normal.X<-.4 ? 47 : 0));
            Block(Shield,FVector(9,24,41)*Fade,Dark,Angle);
            Gem(Shield+Normal*11,15*Weight,Light);
            Rod(Shield+Z*36,Shield+Z*65-Normal*(10+27*Rush),12*Weight,C);
        }
        break;
    }
    case 12: // Cast the Net
    {
        const FVector Hub = Charging ? Tip+(H-Tip)*Q*Q+Z*(105*Q) : H+Z*(105-157*Rush);
        const float Size = R.Spread*(.21f+.79f*Q-.17f*Rush);
        const int32 Knots = 3+Rank;
        for (int32 I=-Knots; I<=Knots; ++I)
        {
            const float Offset = I*Size/(Knots+.2f);
            const float Half = FMath::Sqrt(Size*Size-Offset*Offset);
            for (int32 J=0; J<2; ++J)
            {
                const FVector Cross = Rad(90*J+65*Q);
                const FVector Mid = Hub+Cross*Offset;
                const FVector Rim = Mid-Z*(55*(1-Rush));
                const FVector Cord = Rad(90*J+65*Q+90)*Half;
                Rod(Rim-Cord,Mid,5*Fade,C);
                Rod(Mid,Rim+Cord,5*Fade,C);
                for (int32 Side : {-1,1}) Gem(Rim+Cord*Side,11*Fade,Light);
            }
        }
        break;
    }
    case 13: // Double Time
    {
        for (int32 I=0; I<3+Rank; ++I)
        {
            const FVector Lead = Ground+D*(Charging ? 53-59*Q-I*36 : 253*Rush-I*45);
            for (int32 Side : {-1,1})
                Rod(Lead-D*38+Y*(Side*65),Lead,10*Weight,I ? C : Light);
        }
        for (int32 Side : {-1,1})
            Spike(O+Y*(Side*78)-Z*39,O+Y*(Side*78)-D*(74+156*Rush),13*Weight,Dark);
        break;
    }
    case 14: // Bellow of Dread
    {
        const FVector Mouth = O+D*45+Z*54;
        for (int32 I=-3; I<=3; ++I)
            for (int32 Side : {-1,1})
            {
                const FVector Fang = Mouth+Y*(I*21)+Z*(Side*(18+54*Q-37*Rush-2*I*I));
                Spike(Fang,Fang+D*36-Z*(Side*(15+2*I*I)),11*Weight,Light);
            }
        if (!Charging)
            for (int32 I=0; I<3+Rank; ++I)
            {
                const float Wave = FMath::Clamp(2.4f*T-I*.15f,0.f,1.f);
                Arc(O+Z*(45-91*Wave),D,Y,61+(R.Reach-61)*Wave,-R.Spread,2*R.Spread,17*Weight,I%2 ? Dark : C);
            }
        break;
    }
    case 15: // Second Wind
    {
        for (int32 Side : {-1,1})
        {
            const FVector Breath = Ground+Y*(Side*(127-62*Q))+Z*(75*Q+131*T);
            Slash(Breath,D,Y,62,Side*180*(Q+T),Side*236,14*Weight,C);
            for (int32 I=0; I<=Rank; ++I)
            {
                const FVector Heal = Breath-D*(I*60)+Z*(I*27);
                Rod(Heal-D*24,Heal+D*24,8*Fade,Light);
                Rod(Heal-Y*24,Heal+Y*24,8*Fade,Light);
            }
        }
        break;
    }
    case 16: // Break Their Ranks
    {
        const int32 Steps = 5+Rank;
        for (int32 I=0; I<Steps; ++I)
        {
            const FVector Rift = Ground+D*((I+1.f)*R.Reach/Steps);
            const float Lift = FMath::Clamp(5*T-2.f*I/Steps,0.f,1.f);
            for (int32 Side : {-1,1})
            {
                const FVector Wall = Rift+Y*(Side*(R.Spread*(.28f+.72f*Lift)));
                Block(Wall+Z*Lift*30,FVector(15,18,8+32*Lift)*Weight,Dark,Side*Lift*35);
                Spike(Wall,Wall+D*(32+33*Q)+Z*(126*Lift),Weight*(9+19*Lift),I%2 ? C : Light);
            }
        }
        break;
    }
    case 17: // Boar Stance
    {
        for (int32 Side : {-1,1})
        {
            const FVector Jaw = O+Y*(Side*(58+37*Q))-Z*(56-54*Rush);
            const FVector Bend = Jaw+D*(54+31*Rush)+Y*(Side*37);
            Rod(Jaw,Bend,20*Weight,C);
            Spike(Bend,Bend+D*49-Y*(Side*17)+Z*(44+77*Q),22*Weight,Light);
            for (int32 I=0; I<3+Rank; ++I)
            {
                const FVector Bristle = Jaw-D*(I*31);
                Spike(Bristle,Bristle-D*(51+66*Rush)+Z*(75-10*I),15*Weight,Dark);
            }
        }
        break;
    }
    case 18: // Rout the Wounded
    {
        const int32 Teeth = 2+Rank;
        for (int32 I=-Teeth; I<=Teeth; ++I)
        {
            const FVector Hunt = Rad(I*R.Spread/float(Teeth));
            const FVector Hook = Ground+Hunt*(R.Reach*(Charging ? .4f+.6f*Q : 1-.64f*Rush));
            const FVector Barb = Hook-Hunt*(Charging ? 49 : 97)+Z*(12+82*Rush);
            Blade(Hook+Z*(112-81*Rush),Barb,18*Weight,I%2 ? Dark : C);
            Spike(Barb,Barb+Hunt*45+Z*35,12*Weight,Light);
        }
        break;
    }
    case 19: // Last Stand
    {
        const FVector Foot = Ground-FVector(0,98,0);
        const FVector Crown = Foot+Z*(91+163*Q);
        Rod(Foot,Crown,9*Weight,Light);
        Gem(Crown,17*Weight,C);
        for (int32 I=0; I<6; ++I)
        {
            const FVector Cloth = Crown+FVector(19*FMath::Sin(8*(Q+T)-I*.8f),-11-22*I,0)-Z*54;
            Block(Cloth,FVector(5,12,39-I*3)*Fade,I==2 ? Light : C);
        }
        const int32 Towers = 10+2*Rank;
        for (int32 I=0; I<Towers; ++I)
        {
            const float Angle = I*360.f/Towers;
            const float Radius = 79+29*Q+(R.Reach-108)*Rush;
            const FVector BannerPost = Ground+Rad(Angle)*Radius;
            Block(BannerPost+Z*33*Rush,FVector(11,14,9+37*Rush)*Weight,C,Angle);
            Arc(Ground+Z*29*Rush,D,Y,Radius,Angle,360.f/Towers,12*Weight,Dark);
            if (!Charging) Spike(BannerPost+Z*65*Rush,BannerPost+Z*138*Rush,14*Weight,Light);
        }
        break;
    }
    }
}
