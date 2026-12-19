#include "Stride.h"
#include <cassert>
#include <cstdio>

int main()
{
    for (float Run : {0.f,.25f,.5f,.75f,1.f})
    {
        float MaxBend=0;
        for (int Frame=0; Frame<1000; ++Frame)
        {
            Stride::FCycle Cycle{Frame/1000.f,1,Run};
            for (int Side : {0,1})
            {
                const auto Leg = Cycle.Leg(Side);
                const float Hip = Leg.Hip*Stride::Pi/180;
                const float Shin = Hip+Leg.Knee*Stride::Pi/180;
                const float Lift = Cycle.Height()-Stride::Thigh*std::cos(Hip)-Stride::Shin*std::cos(Shin);
                const float T = std::fmod(Cycle.Phase+Side*.5f,1.f);
                assert(std::isfinite(Leg.Ankle) && Lift > -.001f);
                if (T < Cycle.Contact())
                {
                    const float Reach = -Stride::Thigh*std::sin(Hip)-Stride::Shin*std::sin(Shin);
                    assert(std::abs(Reach+Cycle.Length()*T-Stride::PlantReach)<.001f);
                    assert(std::abs(Lift)<.001f);
                    assert(std::abs(Leg.Hip+Leg.Knee+Leg.Ankle)<.001f);
                }
                assert(Leg.Knee > 8 && Leg.Knee < 135);
                MaxBend=std::max(MaxBend,Leg.Knee);
            }
        }
        if (Run==1) assert(MaxBend>100);
        std::printf("Run %.2f  peak knee bend %.1f degrees\n",Run,MaxBend);
    }
}
