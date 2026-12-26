#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
namespace tttd::blastVisual {
constexpr unsigned fireCount=1,hazeCount=0,count=1,frameCount=90;
constexpr float duration(bool){return .90f;}
constexpr float radius(bool fleet){return fleet?155.f:100.f;}
struct Sample {float x{},y{},z{},width{},height{},opacity{},roll{};unsigned frame{};bool smoke{};};
inline float random(unsigned i,unsigned salt){std::uint32_t n=(i+1)*747796405u+salt*2891336453u;n=((n>>((n>>28)+4))^n)*277803737u;return float((n>>22)^n)/4294967295.f;}
inline float smooth(float a,float b,float t){float v=std::clamp((t-a)/(b-a),0.f,1.f);return v*v*(3-2*v);}
inline Sample sample(unsigned i,float age,bool fleet){
 Sample s;if(i||!std::isfinite(age)||age<0||age>=duration(fleet))return s;
 // CP179: approved natural art, expanded envelope and in-place fade at 100 samples/s.
 s.width=radius(fleet)*2.8f*16.f/11.f;s.height=radius(fleet)*2.8f;
 s.opacity=1;s.frame=std::min(frameCount-1,unsigned(age*100.f));return s;
}
inline float shakeStrength(float distance,bool fleet){
 if(!std::isfinite(distance)||distance<0)return 0;
 const float range=fleet?1100.f:850.f,u=std::clamp(1-distance/range,0.f,1.f);
 // CP180: double CP179's distance-adjusted input, bounded to the camera API's 0..1 range.
 return std::min(1.f,2.f*(fleet?.90f:.65f)*u);
}
constexpr float shakeDuration(bool fleet){return fleet?.48f:.40f;}
inline float lightIntensity(float age,bool fleet){
 if(!std::isfinite(age)||age<0||age>=.38f)return 0;
 return (fleet?2.8f:2.1f)*std::exp(-age*8.f)*(1-smooth(.20f,.38f,age));
}
inline float glowStrength(float age){
 if(!std::isfinite(age)||age<0)return 1;
 return 1+1.5f*std::exp(-age*12.f)*(1-smooth(.22f,.45f,age));
}
}
