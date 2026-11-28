#pragma once
#include <cmath>
#include <algorithm>
#include <numbers>
#include <optional>
namespace tttd {
struct Aim {float yaw,pitch; bool withinElevation;};
struct Ballistic {float elevation,time;};
struct Lob {float elevation,time,speed;};
inline std::optional<Lob> limitedLob(float horizontal,float vertical,float gravity){
 constexpr double rad=std::numbers::pi/180;
 if(!std::isfinite(horizontal)||!std::isfinite(vertical)||!std::isfinite(gravity)||horizontal<80||gravity<=0)return {};
 const double angle=std::clamp(50*rad+std::atan2(vertical,horizontal)*.35,45*rad,60*rad);
 const double c=std::cos(angle),denominator=2*c*c*(horizontal*std::tan(angle)-vertical);
 if(denominator<=0)return {};
 const double speed=std::sqrt(gravity*double(horizontal)*horizontal/denominator),time=horizontal/(speed*c);
 if(!std::isfinite(speed)||speed>3000||time>10)return {};
 return Lob{float(angle),float(time),float(speed)};
}
inline std::optional<Ballistic> highArc(float horizontal,float vertical,float speed,float gravity){
 if(horizontal<1||!std::isfinite(horizontal)||!std::isfinite(vertical)||!std::isfinite(speed)||!std::isfinite(gravity)||speed<=0||gravity<=0)return {};
 const double v2=double(speed)*speed,d=v2*v2-gravity*(gravity*double(horizontal)*horizontal+2*vertical*v2);
 if(d<0)return {};
 const float angle=static_cast<float>(std::atan((v2+std::sqrt(d))/(gravity*horizontal)));
 const float time=horizontal/(speed*std::cos(angle));
 if(!std::isfinite(time)||angle>std::numbers::pi_v<float>*85/180||time>15)return {};
 return Ballistic{angle,time};
}
inline Aim solve(float x,float y,float z) {
 constexpr float pi=std::numbers::pi_v<float>;
 const float elevation=std::atan2(z,std::hypot(x,y));
 return {std::atan2(x,y),-std::clamp(elevation,-pi/12,pi*85/180),elevation>=-pi/12&&elevation<=pi*85/180};
}
inline float damageMultiplier(float smithing,float enchanting) {
 return std::max(0.f,1.f+(smithing+enchanting)/100.f);
}
}
