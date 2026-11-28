#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
namespace tttd::flameVisual {
constexpr unsigned fireCount=40,hazeCount=8,count=fireCount+hazeCount;
struct Sample {float x{},y{},z{},width{},height{},opacity{},roll{};unsigned frame{};};
inline float random(unsigned i,unsigned salt){std::uint32_t n=(i+1)*747796405u+salt*2891336453u;n=((n>>((n>>28)+4))^n)*277803737u;return float((n>>22)^n)/4294967295.f;}
inline Sample sample(unsigned i,float time,float range){
 Sample s;if(i>=count||!std::isfinite(time)||!std::isfinite(range)||time<0||range<=0)return s;
 const bool haze=i>=fireCount;const unsigned j=haze?i-fireCount:i,n=haze?hazeCount:fireCount;
 const float life=haze?.8f:.55f,delay=life*float(j)/n;if(time<delay)return s;
 const float t=std::fmod(time-delay,life)/life,angle=random(i,2)*6.283185307f;
 const float travel=(haze?.4f:.88f)*range*t,spread=travel*(haze?.2f:.145f)*std::sqrt(random(i,3));
 const float swirl=std::sin(t*9+random(i,4)*6.28f)*travel*.018f;
 s.x=std::cos(angle)*spread+swirl;s.y=6+travel;s.z=std::sin(angle)*spread+swirl*.6f+(haze?t*t*range*.06f:0);
 const float size=range*(haze?.07f+.11f*t:.012f+.14f*std::pow(t,.8f))*(.75f+.5f*random(i,5));
 s.width=size;s.height=size*(haze?1.1f:1.3f);s.opacity=(haze?.055f:.58f)*std::min(1.f,t/(haze?.15f:.055f))*std::min(1.f,(1-t)/(haze?.5f:.28f));
 s.roll=(random(i,6)-.5f)*(haze?3.1f:1.2f)+t*(random(i,7)-.5f);
 s.frame=std::min(31u,unsigned(t*32));return s;
}
}
