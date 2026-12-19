#pragma once

#include <algorithm>
#include <cmath>
#include <numbers>

namespace Stride
{
constexpr float Pi = std::numbers::pi_v<float>;
constexpr float Thigh = 48;
constexpr float Shin = 42;
constexpr float PlantReach = 36;

struct FLeg
{
    float Hip;
    float Knee;
    float Ankle;
};

struct FCycle
{
    float Phase;
    float Weight;
    float Run;
    float Crouch = 0;

    float Length() const { return 140 + 163*Run; }
    float Contact() const { return 2*PlantReach/Length(); }
    float Beat() const { return 2*Pi*(Phase-Contact()*.5f); }

    float Height() const
    {
        const float Wave = std::cos(2*Beat());
        const float WalkHeight = 83.5f+2.8f*Wave;
        const float RunHeight = 78.5f-3.5f*Wave;
        return std::lerp(Thigh+Shin,std::lerp(WalkHeight,RunHeight,Run),Weight)-Crouch;
    }

    FLeg Leg(int Side) const
    {
        const float T = std::fmod(Phase+.5f*Side,1.f);
        const float U = std::max(0.f,(T-Contact())/(1-Contact()));
        // Match ground speed through touchdown and toe-off, then fold the heel up.
        const float Swing = std::sin(Pi*U);
        const float Reach = (PlantReach-T*Length()+Length()*U*U*(3-2*U)-6*Run*Swing*Swing)*Weight;
        const float Lift = Swing*Weight*(10+Run*26)*(1.30f-.66f*U);
        const float Drop = Height()-Lift;
        const float Distance = std::clamp(std::hypot(Reach,Drop),Thigh-Shin+.001f,Thigh+Shin);
        const float Bend = std::acos(std::clamp((Distance*Distance-Thigh*Thigh-Shin*Shin)/(2*Thigh*Shin),-1.f,1.f));
        const float Hip = -std::atan2(Reach,Drop)-std::atan2(Shin*std::sin(Bend),Thigh+Shin*std::cos(Bend));
        const float Toe = Weight*Swing*(10+Run*42)*(1-1.25f*U);
        return {Hip*180/Pi, Bend*180/Pi, Toe-(Hip+Bend)*180/Pi};
    }
};
}
