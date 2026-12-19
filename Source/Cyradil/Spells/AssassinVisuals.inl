void FSpellVisual::Assassin()
{
    const FVector Floor = O-Z*73;
    const float Speed = 1-FMath::Square(1-T);
    const float Scale = K*Fade;
    switch (Id)
    {
    case 0: // Find the Seam
    {
        const FVector Stitch = Rad(35);
        const FVector Split = Rad(125);
        for (int32 Side : {-1,1})
        {
            const FVector Lip = H+Split*(Side*(Charging ? 63-53*Q : 10+58*Speed));
            Blade(Lip-Stitch*107,Lip+Stitch*107,10*Scale,C);
            for (int32 I=-2-Rank; I<=2+Rank; ++I)
            {
                const FVector Knot = Lip+Stitch*(I*25);
                Rod(Knot,Knot-Split*(Side*15)+Stitch*13,5*Fade,Light);
            }
        }
        if (!Charging) Star(H+Z*65,Stitch,Split,67*Scale,4,Light);
        break;
    }
    case 1: // Fan of Razors
    {
        const int32 Count = 2+Rank;
        for (int32 I=-Count; I<=Count; ++I)
        {
            const FVector Path = Rad(I*R.Spread*Q/Count);
            const FVector Disc = O+Path*(Charging ? 97 : 97+(R.Reach-97)*Speed)+Z*(I*12);
            const float Spin = Q*205+T*563+I*33;
            Star(Disc,Rad(Spin),Rad(Spin+90),Scale*(Charging ? 23 : 43),5,C);
            Gem(Disc,10*Scale,Light);
            if (!Charging) Spike(Disc,Disc-Path*(60+81*Speed),10*Scale,RGB(0xff762e));
        }
        break;
    }
    case 2: // Pin the Heel
    {
        const FVector Heel = H-Z*67;
        const FVector Nail = Charging ? Tip+(Heel-Tip)*Q+Z*(144*Q) : Heel+Z*(144*(1-FMath::Min(1.f,T*5)));
        Spike(Nail+Z*99-D*52,Nail,17*Scale,Light);
        Block(Nail+Z*99-D*52,FVector(26,26,8)*Scale,C);
        for (int32 I=0; I<4+Rank; ++I)
        {
            const FVector Link = Rad(I*360.f/(4+Rank));
            const FVector Anchor = Heel+Link*(129-58*Q);
            Gem(Anchor,14*Scale,C);
            Rod(Anchor,Anchor-Link*(Charging ? 27 : 71),7*Scale,Dark);
        }
        break;
    }
    case 3: // Under the Ribs
    {
        const FVector Grip = Charging ? O+D*44-Z*(65*Q) : H-D*60+Z*(126*Speed-59);
        const FVector Upcut = (D+Z*1.6).GetSafeNormal();
        Spike(Grip,Grip+Upcut*(75+85*Speed),19*Scale,Light);
        Rod(Grip-Y*39,Grip+Y*39,9*Scale,C);
        for (int32 I=0; I<=Rank; ++I)
            Slash(Grip+Y*(I*23),D,Z,88+I*18,-39,36*Q+119*Speed,22*Scale,I ? Dark : C);
        break;
    }
    case 4: // Cut and Run
    {
        for (int32 Side : {-1,1})
        {
            const float Turn = Side*90+Q*56+T*297;
            const float Range = Charging ? 142-61*Q : 81+(R.Reach-81)*Speed;
            Slash(O-Z*31,D,Y,Range,Turn,-154,21*Scale,C);
            Spike(O+Rad(Turn)*Range-Z*31,O+Rad(Turn+34)*Range,14*Scale,Light);
            for (int32 I=0; I<=Rank; ++I)
            {
                const FVector Wake = Floor+Y*(Side*(42+I*29));
                Blade(Wake+D*51,Wake-D*(39+189*Speed),8*Scale,Light);
            }
        }
        break;
    }
    case 5: // Wrist Nick
    {
        const FVector Wrist = H+Y*68;
        const FVector Cut = Rad(55);
        for (int32 Side : {-1,1})
        {
            const FVector Cuff = Wrist+Rad(145)*(Side*(Charging ? 42-42*Q : 92*Speed))-Z*(65*T*T);
            for (int32 I=0; I<=Rank; ++I)
                Arc(Cuff,D,Y,47+I*18,55+Side*75*T,Side*159,12*Scale,I ? Dark : C);
            Gem(Cuff+Cut*(Side*47),12*Scale,Light);
        }
        if (!Charging) Blade(Wrist-Cut*128,Wrist+Cut*148,15*Scale,Light);
        break;
    }
    case 6: // Hold Your Breath
    {
        for (int32 I=0; I<3+Rank; ++I)
        {
            const float Radius = 171-68*Q+I*7;
            const FVector Veil = O+Z*((I-1)*32-39+99*Speed);
            for (int32 Side : {-1,1})
                Slash(Veil,D,Y,Radius,Side*65+I*12+63*Q+71*T,97,10*Scale,I%2 ? Dark : C);
        }
        if (!Charging)
            for (int32 Side : {-1,1})
            {
                const FVector Lung = O+Y*(Side*70);
                Blade(Lung-Z*56,Lung+Z*(92+84*Speed),18*Scale,Light);
            }
        break;
    }
    case 7: // Twist the Knife
    {
        const float Spin = 92*Q+544*T;
        const FVector Hilt = H-D*(Charging ? 156-94*Q : 62-25*Speed);
        const FVector Guard = Y*FMath::Cos(FMath::DegreesToRadians(Spin))+Z*FMath::Sin(FMath::DegreesToRadians(Spin));
        Rod(Hilt-Guard*56,Hilt+Guard*56,12*Scale,C);
        Spike(Hilt,Hilt+D*132,19*Scale,Light);
        for (int32 I=0; I<3+Rank; ++I)
        {
            const FVector Coil = H+D*(I*29-48);
            Slash(Coil,Y,Z,41+I*11+23*Speed,Spin-I*57,183,17*Scale,I%2 ? C : RGB(0xff892f));
        }
        break;
    }
    case 8: // Rain of Dirks
    {
        const int32 Count = 9+Rank*4;
        for (int32 I=0; I<Count; ++I)
        {
            const float Fall = FMath::Clamp(2.6f*T-.23f*(I%4),0.f,1.f);
            const FVector Spot = H+Rad(I*137.5f+86*Q)*(R.Spread*FMath::Sqrt(float(I)/Count));
            const FVector Dirk = Spot+Z*(Charging ? 61+195*Q : 256-320*Fall);
            const FVector Handle = Dirk+Z*76-D*35;
            Spike(Handle,Dirk,12*Scale,I%2 ? C : Light);
            Rod(Handle-Y*18,Handle+Y*18,6*Fade,Dark);
            if (Fall>=1) Star(Spot-Z*68,D,Y,37*Scale,4,C);
        }
        break;
    }
    case 9: // Thread the Heart
    {
        const FVector Heart = H+Z*86;
        const FVector End = R.Shape==Spells::Line ? O+D*R.Reach : H+D*61;
        for (int32 Side : {-1,1})
        {
            const FVector Lobe = Heart+Y*(Side*30);
            Arc(Lobe,D,Y,34,-Side*90,Side*222,12*Scale,C);
            Rod(Lobe-D*23+Y*(Side*25),Heart-D*85,9*Scale,C);
            const FVector Thread = Charging ? Tip+Y*(Side*(83-79*Q)) : H+Y*(Side*(4+78*Speed));
            Rod(O,Thread,5*Scale,Light);
            Rod(Thread,End,5*Scale,Dark);
        }
        if (!Charging) Blade(H-D*111,End,13*Scale,Light);
        break;
    }
    case 10: // Sleeve Knife
    {
        const FVector Cuff = O+D*51+Y*38;
        const FVector End = R.Shape==Spells::Line ? O+D*R.Reach : H;
        const FVector Point = Charging ? Cuff+D*(23+68*Q) : Cuff+(End-Cuff)*FMath::Min(T*3.6f,1.f);
        Block(Cuff,FVector(28,19,17)*Scale,Dark);
        Blade(Point-D*111,Point,16*Scale,Light);
        Gem(Point-D*93,13*Scale,C);
        for (int32 I=0; I<=Rank; ++I)
            Rod(Cuff+Z*(I*17),Point+Z*(I*17),5*Fade,C);
        break;
    }
    case 11: // Hemlock Dart
    {
        const FVector Needle = Charging ? Tip+D*(54*Q) : Tip+(H-Tip)*FMath::Min(T*4,1.f);
        Spike(Needle-D*96,Needle,9*Scale,Light);
        for (int32 I=0; I<5+Rank; ++I)
        {
            const FVector Leaf = Rad(I*137.5f+95*Q);
            const FVector Root = Charging ? Needle-D*72 : Needle+Leaf*(25+91*Speed)+Z*(T*117-I*14);
            Blade(Root,Root+Leaf*41+Z*42,13*Scale,I%2 ? C : Dark);
            if (!Charging) Gem(Root-Z*(39*T),9*Scale,C);
        }
        break;
    }
    case 12: // Scatter Caltrops
    {
        const int32 Count = 12+Rank*4;
        for (int32 I=0; I<Count; ++I)
        {
            const float Radius = Charging ? 44+38*Q : 82+(R.Reach-82)*Speed*(1-.17f*(I%3));
            const float Hop = Charging ? 119-75*Q : 16+28*FMath::Abs(FMath::Sin(11*T))*(1-T);
            const FVector Trap = Floor+Rad(360.f*I/Count+147*Q+T*61)*Radius+Z*Hop;
            Spike(Trap,Trap+Z*56,10*Scale,Light);
            for (int32 J=0; J<3; ++J)
                Spike(Trap,Trap+Rad(I*73+J*120+T*285)*38-Z*17,9*Scale,C);
        }
        break;
    }
    case 13: // Rooftop Sprint
    {
        for (int32 I=0; I<5+Rank; ++I)
        {
            const int32 Side = I%2 ? 1 : -1;
            const float Step = (I+1.f)/(5+Rank);
            const FVector Sole = Floor+Y*(Side*31)+D*(Charging ? -Step*149*Q : 338*Speed-Step*149);
            Block(Sole,FVector(18,10,5)*Scale,C,Side*13);
            Block(Sole-D*27,FVector(6,9,5)*Scale,Light,Side*13);
            Blade(Sole-Y*(Side*45),Sole-Y*(Side*70)-D*(74+99*Speed)+Z*(31+I*11),9*Scale,Dark);
        }
        break;
    }
    case 14: // Pocket Sand
    {
        for (int32 I=0; I<42+Rank*13; ++I)
        {
            const float Fan = (I*41%97)/48.f-1;
            const float Travel = (.31f+.069f*(I%11))*Speed;
            const FVector Grain = Charging ? Tip+Rad(I*75+119*Q)*(19+I%6*7)+Z*((I%9-4)*9*Q)
                : O+Rad(Fan*R.Spread)*(39+(R.Reach-39)*Travel)+Z*(43+(I%9-4)*22*Speed-79*T*T);
            Block(Grain,FVector((5+I%7)*Fade),I%3 ? C : Light,I*57+T*251);
        }
        break;
    }
    case 15: // False Opening
    {
        const FVector Eye = H+Z*93;
        const float Blink = Charging ? 15+28*Q : 43-34*Speed;
        for (int32 Side : {-1,1})
        {
            Arc(Eye-D*(Side*71),D,Y,110,Side*90-90-Blink,2*Blink,12*Scale,C);
            const FVector Feint = O+Y*(Side*(55+75*Q));
            Blade(Feint,Charging ? Feint+D*82 : H+Y*(Side*15),13*Scale,Side>0 ? Dark : Light);
        }
        Gem(Eye+Y*(Charging ? 53-53*Q : 0),21*Scale,Light);
        break;
    }
    case 16: // Blackjack
    {
        const FVector Club = Charging ? Tip+Z*(98*Q) : H+Z*(151-113*FMath::Min(1.f,T*6));
        Rod(Club-D*91-Y*48,Club,11*Scale,Dark);
        Blade(Club-D*57,Club+D*48,37*Scale,C);
        if (!Charging)
            for (int32 I=0; I<6+Rank; ++I)
            {
                const FVector Bolt = Rad(I*360.f/(6+Rank));
                const FVector Elbow = Club+Bolt*(57+62*Speed);
                Rod(Elbow-Bolt*46,Elbow,7*Scale,Light);
                Spike(Elbow-Z*21,Elbow+Bolt*41+Z*46,15*Scale,C);
            }
        break;
    }
    case 17: // Knife Fan
    {
        const int32 Count = 3+Rank;
        for (int32 I=-Count; I<=Count; ++I)
        {
            const FVector Path = Rad(I*R.Spread/float(Count));
            const FVector Guard = Rad(I*R.Spread/float(Count)+90);
            const float Flight = FMath::Clamp(2.2f*T-.046f*(I+Count),0.f,1.f);
            const FVector Grip = O+Path*(62+(R.Reach-151)*Flight)+Z*(Charging ? 25*I*(1-Q) : 0);
            Rod(Grip-Guard*19,Grip+Guard*19,7*Scale,Dark);
            Rod(Grip-Path*32,Grip,7*Scale,C);
            Blade(Grip,Grip+Path*(49+40*Q),12*Scale,Light);
            if (!Charging) Spike(Grip,Grip-Path*(213*Flight),8*Scale,C);
        }
        break;
    }
    case 18: // Viper Flask
    {
        const FVector Pool = H-Z*66;
        if (Charging)
        {
            const FVector Bottle = Tip+(Pool-Tip)*Q+Z*(721*Q*(1-Q));
            Gem(Bottle,42*K,C);
            Block(Bottle+Z*39,FVector(14,14,18)*K,Light);
            Block(Bottle+Z*59,FVector(19,19,6)*K,Dark);
        }
        else
            for (int32 I=0; I<9+Rank*3; ++I)
            {
                const FVector Splash = Pool+Rad(I*137.5f)*R.Spread*Speed*(.4f+.19f*(I%4));
                Ring(Splash,27+36*T,11*Scale,Dark);
                Spike(Splash,Splash+Z*((58+I%5*21)*(1-T)),15*Scale,C);
                Gem(Splash+Z*(T*(417-391*T)+I%3*21),9*Scale,Light);
            }
        break;
    }
    case 19: // The Last Throw
    {
        const FVector Aim = Rad(360*Q);
        const FVector Point = Charging ? Tip+Aim*83+Z*(127*Q) : H+D*(151*Speed-53);
        const FVector Grip = Point-Aim*161;
        Blade(Grip,Point,22*Scale,Light);
        Rod(Grip,Grip-Aim*62,11*Scale,Dark);
        Blade(Grip+Rad(90+360*Q)*59,Grip-Rad(90+360*Q)*59,17*Scale,C);
        if (Charging) Slash(Tip+Z*(127*Q),D,Y,103,360*Q,-233,21*K,C);
        else
        {
            Rod(O+D*43,Point,7*Scale,C);
            Star(H+Z*83,D,Y,139*Scale,4,Light);
            for (int32 I=0; I<7+Rank*3; ++I)
            {
                const FVector Shard = H+D*(193*Speed)+Rad(I*137.5f)*(102*Speed);
                Spike(Shard,Shard+D*(75+I%3*41)+Z*(I%5*40-63),11*Scale,C);
            }
        }
        break;
    }
    }
}
