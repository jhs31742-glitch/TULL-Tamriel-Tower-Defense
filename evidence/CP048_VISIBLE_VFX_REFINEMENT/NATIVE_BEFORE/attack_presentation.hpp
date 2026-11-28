#pragma once
#include <algorithm>
#include <cmath>
namespace tttd {
struct PulsePose {float length{},travel{},opacity{};};
inline PulsePose pulsePose(float span,float age,float duration,bool cold){
 if(!std::isfinite(span)||span<=0||!std::isfinite(age)||age<0||!std::isfinite(duration)||duration<=0)return {};
 const float size=std::min(span,cold?70.f:22.f),phase=std::clamp(age/duration,0.f,1.f);
 return {size,std::max(0.f,span-size)*phase,age<=duration?1.f:0.f};
}
}
