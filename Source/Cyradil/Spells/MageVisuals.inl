void FSpellVisual::Mage()
{
    const float Scale = K*Fade;
    const float Wave = 1-FMath::Square(1-FMath::Min(1.f,T*1.6f));
    const float Lift = FMath::Sin(PI*T);
    const FVector Ground = O-Z*77;

    switch (Id)
    {
    case 0: // Cinder Tongue
    {
        const FVector Flame = Charging ? Tip : FMath::Lerp(Tip,H,FMath::Min(1.f,T*4));
        for (int32 I=0; I<7+Rank*3; ++I)
        {
            const FVector Out = Rad(I*137.f+Q*65+T*120);
            const FVector Base = Flame+Out*(22*Q+Wave*(R.Shape==Spells::Burst ? R.Spread-22 : 52))-Z*(55*Wave);
            Spike(Base,Base+Z*((58+I%3*28)*Q+70*Lift)+D*(45*Q-32*T)+Out*18,16*Scale,I%2 ? C : RGB(0xffcd39));
        }
        if (!Charging)
            for (int32 I=0; I<8; ++I)
            {
                const FVector P = FMath::Lerp(Tip,Flame,(I+1)/8.f)+Y*(19*FMath::Sin(I*1.2f-T*17));
                Spike(P,P-D*110+Z*(I%3*22),(9+I*2)*Scale,I%2 ? C : RGB(0xff4216));
            }
        break;
    }
    case 1: // Winter's Breath
    {
        const float Front = 64+83*Q+(R.Reach-147)*Wave;
        const float Angle = R.Spread*(.4f+.6f*Q);
        for (int32 I=-4-Rank; I<=4+Rank; ++I)
        {
            const FVector Out = Rad(Angle*I/(4+Rank));
            const FVector P = O+Out*Front+Z*(I%3*13-30*Wave);
            Blade(P-Out*(Front*.65f),P,13*Scale,I%2 ? Dark : C);
            for (int32 J=0; J<6; ++J)
                Rod(P,P+Rad(J*60+100*Q+T*150)*(9+21*Wave),4*Scale,Light);
        }
        break;
    }
    case 2: // Thunder Thread
    {
        FVector Prev = Tip;
        for (int32 I=1; I<=14; ++I)
        {
            const float Phase = I*1.7f-Q*13-T*46;
            const FVector P = FMath::Lerp(Tip,Charging ? Tip+D*(120*Q) : O+D*R.Reach,I/14.f)
                +Y*(R.Spread*.53f*FMath::Sin(Phase))+Z*(34*FMath::Cos(Phase));
            Rod(Prev,P,(I%2 ? 8 : 6)*Scale, I%2 ? Light : C);
            if (!Charging && I%3==0)
                Spike(P,P+D*90+Y*((I%2 ? 1 : -1)*R.Spread),10*Scale,RGB(0x9b59ff));
            Prev = P;
        }
        break;
    }
    case 3: // Phoenix Heart
    {
        const FVector Heart = O+Z*(109*Q+95*Wave)+D*34;
        Gem(Heart,26*Scale,RGB(0xff5322));
        Blade(Heart-D*105,Heart+D*(45+72*Q)+Z*30,19*Scale,Light);
        for (int32 Side : {-1,1})
            for (int32 I=0; I<6+Rank; ++I)
            {
                const FVector Root = Heart+Y*(Side*(17+I*6));
                const FVector Wing = Y*(Side*(48+135*Lift+I*8))+D*(105-I*30)+Z*(110*Q-80*Lift-I*10);
                Blade(Root,Root+Wing,17*Scale,I<2 ? Light : I%2 ? C : RGB(0xff6019));
            }
        break;
    }
    case 4: // Glacier Fang
    {
        const FVector Point = Charging ? Tip+D*(85*Q) : H;
        const FVector End = !Charging && R.Shape==Spells::Line ? O+D*R.Reach : Point;
        Blade(Charging ? Tip-D*70 : FMath::Lerp(Tip,Point,T),End,23*Scale,C);
        for (int32 Side : {-1,1})
            for (int32 I=0; I<3+Rank; ++I)
            {
                const FVector Jaw = Point-D*(I*42)+Y*(Side*(42+Q*80-Wave*82));
                Spike(Jaw+Z*42,Jaw+D*50-Y*(Side*(38+38*Q))-Z*50,(22-I*2)*Scale,I%2 ? Dark : Light);
            }
        break;
    }
    case 5: // Squall Mantle
    {
        for (int32 I=0; I<5+Rank; ++I)
        {
            const float Radius = 68+I*11+(R.Reach-79)*Wave*(I%2)*(1-.11f*(I-1));
            const FVector P = Ground+Z*(I*26+T*85);
            Slash(P,D,Y,Radius,235*Q+T*440-I*58,190+100*Q,16*Scale,I%2 ? C : Light);
        }
        break;
    }
    case 6: // Kiln of Glass
    {
        for (int32 I=0; I<6; ++I)
        {
            const float Angle = I*60+60*Q;
            const FVector P = Ground+Rad(Angle)*(125-52*Q+110*Wave);
            const float Height = (19+53*Q)*Fade;
            Block(P+Z*Height,FVector(9*Fade,33*Fade,Height),I%2 ? C : Dark,Angle+T*180);
            Block(P+Z*(2*Height),FVector(12*Fade,36*Fade,6*Fade),RGB(0xffc954),Angle+T*180);
            for (int32 J=0; J<=Rank; ++J)
                Gem(P+Z*(2*Height+24+J*30+Lift*90),12*Scale,Light);
        }
        break;
    }
    case 7: // Bell of Frost
    {
        const FVector Lip = H+Z*(205-113*Q-64*Wave)+Y*(42*FMath::Sin(10*Q+9*T));
        Ring(Lip,90*K,11*Scale,C);
        Gem(Lip-Z*17,23*Scale,Light);
        for (int32 I=0; I<8; ++I)
        {
            const FVector Out = Rad(I*45);
            Rod(Lip+Out*(90*K),Lip+Out*52+Z*68,8*Scale,C);
            Arc(Lip+Z*68,Out,Z,52,0,90,8*Scale,Light);
        }
        if (!Charging)
            for (int32 I=0; I<2+Rank; ++I)
                Ring(H-Z*(65-I*15),R.Spread*Wave*(1-I*.18f),9*Scale,I ? C : Light);
        break;
    }
    case 8: // Skybreaker
    {
        const FVector Apex = H+Z*(510-270*Q);
        for (int32 I=0; I<4+Rank; ++I)
        {
            const FVector Out = Rad(I*360.f/(4+Rank)+Q*95);
            Blade(Apex+Out*(190-80*Q)+Z*75,Apex,23*Scale,C);
            if (!Charging) Spike(H-Z*72,H+Out*(180*Lift)+Z*58,26*Scale,Dark);
        }
        const FVector Bend = Apex-Z*124-Y*58;
        Rod(Apex,Bend,21*Scale,Light);
        Spike(Bend,Bend+Y*95+Z*21,28*Scale,C);
        if (!Charging) Spike(Bend+Y*95+Z*21,H-Z*75,49*Scale,Light);
        break;
    }
    case 9: // Caldera Crown
    {
        const float Radius = 95+70*Q+(R.Reach-165)*Wave;
        const int32 Count = 12+Rank*2;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad(I*360.f/Count);
            const FVector Base = Ground+Out*Radius;
            const FVector Crest = Base+Z*((I%2 ? 82 : 153)*(Q*.6f+Lift))+Out*(66*Lift);
            Rod(Base,Ground+Rad((I+1)*360.f/Count)*Radius,19*Scale,RGB(0xff591e));
            Spike(Base,Crest,33*Scale,I%2 ? C : RGB(0xff922c));
            if (I%2==0) Gem(Crest,18*Scale,Light);
        }
        break;
    }
    case 10: // Astral Compass
    {
        const FVector Dial = H+Z*(65+24*Wave);
        const FVector Needle = Rad(360*Q*Q);
        Ring(Dial,76*K,6*Scale,Dark);
        for (int32 I=0; I<8; ++I)
        {
            const FVector Out = Rad(45*I);
            Spike(Dial+Out*(76*K),Dial+Out*((I%2 ? 99 : 134)*K),11*Scale,I%2 ? Dark : C);
        }
        Blade(Dial-Needle*78,Dial+Needle*(95+65*Wave),17*Scale,Light);
        if (!Charging) Rod(Tip,R.Shape==Spells::Line ? O+D*R.Reach : Dial,7*Scale,C);
        break;
    }
    case 11: // Borrowed Hour
    {
        const float Time = 120*Q-480*Wave;
        for (int32 I=0; I<12; ++I)
        {
            const FVector Out = Rad(I*30);
            Rod(Ground+Out*110,Ground+Out*(I%3 ? 134 : 159),8*Scale,I%3 ? C : Light);
            if (I%3==0) Gem(Ground+Out*154+Z*(164*Wave),14*Scale,C);
        }
        Rod(Ground,Ground+Rad(Time)*118,7*Scale,Light);
        Rod(Ground,Ground+Rad(Time/12-89)*87,11*Scale,C);
        Slash(Ground,D,Y,145,Time,135,13*Scale,Dark);
        break;
    }
    case 12: // Prism Fan
    {
        const FLinearColor Spectrum[] = {C,RGB(0x9d7aff),RGB(0x60dcff),RGB(0x6affe4),RGB(0xffda73)};
        const int32 Count = 7+2*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const float Fraction = float(I)/(Count-1);
            const FVector Out = Rad((Fraction*2-1)*R.Spread*(Q*.5f+.5f*Wave));
            const FVector End = O+Out*(155*Q+(R.Reach-155)*Wave);
            Blade(O+Out*50,End,21*Scale,Spectrum[I%5]);
            Gem(End+Z*(22*Lift),12*Scale,Light);
        }
        break;
    }
    case 13: // Gravity Well
    {
        const FVector Core = H-Z*48;
        Gem(Core,(12+Q*42+Wave*38)*Scale,RGB(0x321367));
        for (int32 I=0; I<16+Rank*4; ++I)
        {
            const float Angle = I*137+Q*95+T*310;
            const float Radius = R.Spread*(.55f+I%5*.11f)*(1-.86f*Wave);
            const FVector P = Core+Rad(Angle)*Radius+Z*((12+I%4*29)*(Q+Lift));
            Block(P,FVector(12,9,16)*Scale,I%3 ? Dark : Light,Angle+T*260);
            if (I%4==0) Slash(Core,D,Y,Radius,Angle-150,155,15*Scale,C);
        }
        break;
    }
    case 14: // Comet Tail
    {
        const float Run = 95*Q+(R.Reach-95)*FMath::Min(1.f,T*1.95f);
        const FVector Head = O+D*Run+Z*(70*FMath::Sin(PI*Run/R.Reach));
        Gem(Head,37*Scale,Light);
        for (int32 I=-2-Rank; I<=2+Rank; ++I)
        {
            const FVector Trail = Head-D*(Run*(.93f-.13f*FMath::Abs(I)))+Y*(I*24)+Z*(I%2*40);
            Spike(Head+Y*(I*8),Trail,(I ? 14 : 22)*Scale,I%2 ? Dark : C);
            Gem(Trail+D*20,9*Scale,Light);
        }
        break;
    }
    case 15: // Geode Heart
    {
        const int32 Count = 6+Rank*2;
        for (int32 I=0; I<Count; ++I)
        {
            const float Angle = I*360.f/Count;
            const FVector Out = Rad(Angle);
            const FVector Base = Ground+Out*(153-41*Q);
            Block(Base+Z*27,FVector(16,23,29)*Scale,RGB(0x883957),Angle);
            const float Height = Out.X < -.38 ? 54 : 45+Q*80+Lift*72;
            Blade(Base,Base+Z*Height-Out*21,19*Scale,C);
            if (!Charging)
                Blade(Base+Out*28,Ground+Out*(76+(R.Reach-76)*Wave)+Z*38,18*Scale,Light);
        }
        break;
    }
    case 16: // Rift Stitch
    {
        const FVector Cut = D*75+Y*90;
        Blade(H-Cut*Q,H+Cut*Q,25*Scale,RGB(0x302074));
        for (int32 I=-3-Rank; I<=3+Rank; ++I)
        {
            const FVector P = H+Cut*(I*.18f)+Z*22;
            const FVector Thread = (D*48-Y*25)*(1-Wave*.64f);
            Rod(P-Thread,P+Thread,6*Scale,C);
            const float Along = FMath::Clamp(T*2-I*.08f-.4f,0.f,1.f);
            Gem(FMath::Lerp(P,Tip,Along)+Z*(FMath::Sin(Along*PI)*104),11*Scale,Light);
        }
        if (!Charging) Blade(H,Tip,8*Scale,C);
        break;
    }
    case 17: // Stilled Moment
    {
        const float Radius = R.Shape==Spells::Burst ? R.Spread : 118;
        for (int32 I=0; I<8+Rank*4; ++I)
        {
            const float Angle = I*360.f/(8+Rank*4)+Q*145;
            const FVector P = H+Rad(Angle)*Radius;
            Block(P,FVector(11,11,24)*Scale,I%2 ? C : Light,Angle);
            if (!Charging) Rod(P-Z*62,P+Z*78,5*Scale,Dark);
        }
        for (int32 Side : {-1,1})
            Block(H+Z*102+Y*(Side*(92-65*Q)),FVector(65,13,16)*Scale,Light);
        break;
    }
    case 18: // Quasar
    {
        const FVector Focus = Tip+D*58;
        Gem(Focus,(17+24*Q)*Scale,Light);
        for (int32 I=0; I<2+Rank; ++I)
        {
            const FVector Axis = Rad(I*180.f/(2+Rank)+Q*180+T*230);
            Arc(Focus,Axis,Z,107-48*Q,0,360,7*Scale,I%2 ? C : RGB(0xff9733));
        }
        if (!Charging)
        {
            const FVector End = R.Shape==Spells::Line ? O+D*R.Reach : H;
            Rod(Focus,End,(32-19*T)*Scale,Light);
            for (int32 Side : {-1,1})
                Blade(Focus+Y*(Side*48),End,11*Scale,C);
            Star(End,D,Y,120*Scale,4,C);
        }
        break;
    }
    case 19: // Death of a Star
    {
        const FVector Core = H+Z*(165-108*Q);
        const float Size = (162-123*Q+98*Lift)*Scale;
        Star(Core,Rad(90*Q),Rad(90*Q+90),Size,8,C);
        Gem(Core,Size*.42f,Light);
        const int32 Count = 16+4*Rank;
        for (int32 I=0; I<Count; ++I)
        {
            const FVector Out = Rad(I*360.f/Count+Q*45);
            const FVector P = Core+Out*(R.Spread*(1-Q+Wave))+Z*((I%3-1)*110*Lift);
            Blade(P-Out*(68+Lift*74),P,16*Scale,I%2 ? C : RGB(0xffb661));
            if (!Charging && I%2==0) Star(P,D,Y,32*Scale,4,Light);
        }
        break;
    }
    }
}
