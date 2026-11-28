#pragma once
#include "turret_math.hpp"
namespace tttd {
// Target acquisition range is horizontal game balance. The engine's projectile
// travel budget must cover the complete rising/falling path to that target.
inline float lobTravelBudget(float targetRange,const Lob& arc,float gravity){
 if(!std::isfinite(targetRange)||!std::isfinite(arc.time)||!std::isfinite(arc.speed)||!std::isfinite(gravity)||targetRange<=0||arc.time<=0||arc.speed<=0||gravity<=0)return targetRange;
 const float horizontal=arc.speed*std::cos(arc.elevation),vertical=arc.speed*std::sin(arc.elevation);
 const float maxVertical=std::max(std::abs(vertical),std::abs(vertical-gravity*arc.time));
 return std::max(targetRange,std::hypot(horizontal,maxVertical)*arc.time+128.f);
}
}
