#pragma once
#include <algorithm>
#include <cmath>
namespace tttd::combat {
inline constexpr float sightGrace=.75f;
inline float tolerance(float height,float distance){
 if(!std::isfinite(height)||!std::isfinite(distance)||height<=180)return .035f;
 return std::clamp(std::atan2(std::min(height*.12f,120.f),std::max(distance,1.f)),.035f,.12f);
}
inline bool retain(bool valid,bool visible,float& lost,float dt){
 lost=visible?0.f:lost+std::max(0.f,dt);return valid&&(visible||lost<sightGrace);
}
// Charge is paid once per shot, rather than restarted by animation/LOS jitter.
inline void charge(bool& started,float& remaining,float cooldown,float dt){
 if(!started&&cooldown<=.6f){started=true;remaining=.6f;}
 if(started)remaining=std::max(0.f,remaining-std::max(0.f,dt));
}
}
