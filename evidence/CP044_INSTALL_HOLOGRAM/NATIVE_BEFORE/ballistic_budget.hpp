#pragma once
#include "turret_math.hpp"
namespace tttd {
// Integrate genuine arc travel for the one initial-movement accounting check.
inline std::optional<float> initialArcTravel(float horizontal,float vertical,float gravity,float time){
 if(!std::isfinite(horizontal)||!std::isfinite(vertical)||!std::isfinite(gravity)||!std::isfinite(time)||horizontal<0||gravity<=0||time<0||time>1.5f)return {};
 double total=0;constexpr int n=16;double step=time/n;
 for(int i=0;i<=n;++i)total+=(i==0||i==n?1:i%2?4:2)*std::hypot(horizontal,vertical-gravity*step*i);
 return float(total*step/3);
}
inline std::optional<float> initialTravelAccounting(float moved,float physicalChord,float horizontal,float vertical,float gravity,float time){
 auto expected=initialArcTravel(horizontal,vertical,gravity,time);
 if(!expected||!std::isfinite(moved)||!std::isfinite(physicalChord)||moved<0||physicalChord<0)return {};
 // Reject a real overshoot/teleport instead of relabelling it as an accounting offset.
 if(physicalChord>*expected+48.f||moved<=*expected+128.f)return {};
 return std::max(*expected,physicalChord);
}
// Target acquisition bounds actor positions. The engine's projectile
// travel budget must cover the complete rising/falling path to that target.
inline float lobTravelBudget(float targetRange,const Lob& arc,float gravity){
 if(!std::isfinite(targetRange)||!std::isfinite(arc.time)||!std::isfinite(arc.speed)||!std::isfinite(gravity)||targetRange<=0||arc.time<=0||arc.speed<=0||gravity<=0)return targetRange;
 const float horizontal=arc.speed*std::cos(arc.elevation),vertical=arc.speed*std::sin(arc.elevation);
 const float maxVertical=std::max(std::abs(vertical),std::abs(vertical-gravity*arc.time));
 return std::max(targetRange,std::hypot(horizontal,maxVertical)*arc.time+128.f);
}
}
