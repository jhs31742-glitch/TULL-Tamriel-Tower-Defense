#pragma once
#include <RE/Skyrim.h>
#include <array>
#include <optional>
#include <cmath>
namespace tttd {
// A bounded history of positions actually occupied by a native projectile.
// No extrapolation to the muzzle or beyond the last flight sample.
struct VisualTrail {
 struct Sample {RE::NiPoint3 point;float time;};std::array<Sample,64> samples{};unsigned count{};
 void push(RE::NiPoint3 p,float time){
  if(!std::isfinite(time)||!std::isfinite(p.x)||!std::isfinite(p.y)||!std::isfinite(p.z)||(count&&time<=samples[count-1].time))return;
  if(count==samples.size()){for(unsigned i=1;i<count;++i)samples[i-1]=samples[i];--count;}samples[count++]={p,time};
 }
 std::optional<RE::NiPoint3> at(float time)const{
  if(!count||!std::isfinite(time)||time<samples[0].time||time>samples[count-1].time)return {};
  for(unsigned i=1;i<count;++i)if(samples[i].time>=time){auto& a=samples[i-1];auto& b=samples[i];return a.point+(b.point-a.point)*((time-a.time)/(b.time-a.time));}
  return samples[count-1].point;
 }
};
}
