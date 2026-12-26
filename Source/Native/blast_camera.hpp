#pragma once
#include "blast_visual_math.hpp"
#include <array>
namespace tttd::blastCamera {
struct Pulse {float strength{},seconds{};};
struct Event {double start{};float peak{};bool fleet{},ship{};};
inline Pulse phase(const Event& e,double now){
 const double age=now-e.start,main=e.ship?.72:blastVisual::shakeDuration(e.fleet);
 if(e.peak<=0||!std::isfinite(age)||age<0||age>=main+.58)return {};
 const double end=age<main?main:age<main+.26?main+.26:main+.58;
 return {e.peak*(age<main?1.f:age<main+.26?(e.ship?.82f:.42f):(e.ship?.44f:.18f)),float(end-age)};
}
struct Mixer {
 std::array<Event,6> events{};double activeUntil{};float activeStrength{};
 void push(double now,float peak,bool fleet,bool ship=false){
  if(!std::isfinite(now)||!std::isfinite(peak)||peak<=0)return;
  auto* target=&events.front();
  for(auto& e:events){if(phase(e,now).strength<=0){target=&e;break;}if(e.peak<target->peak)target=&e;}
  if(phase(*target,now).strength>0&&target->peak>peak)return;
  *target={now,std::clamp(peak,0.f,1.f),fleet,ship};
 }
 Pulse next(double now){
  if(!std::isfinite(now))return {};
  Pulse best{};
  for(auto& e:events){const auto p=phase(e,now);if(p.strength>best.strength||(p.strength==best.strength&&p.seconds>best.seconds))best=p;}
  // One engine impulse at a time. A weak tail cannot overwrite a newer strong hit.
  if(best.strength<=0||(now<activeUntil&&best.strength<=activeStrength+.0001f))return {};
  activeStrength=best.strength;activeUntil=now+best.seconds;return best;
 }
};
}
