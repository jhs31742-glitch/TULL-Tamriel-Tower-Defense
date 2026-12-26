#pragma once
#include <array>
#include <cmath>
#include <cstdint>
#include <algorithm>
namespace tttd::expedition {
using U=std::uint32_t;
inline constexpr U capacity=1500;
inline constexpr std::array<U,14> form={0x071cf3,0x05acdb,0x02e4e4,0x063b46,0x05acdc,0x05ace2,0x02e4e6,0x063b45,0x06851f,0x02e4fc,0x03ada4,0x03ada3,0x02e500,0x03ad5b};
inline constexpr std::array<U,14> weight={1,1,2,2,4,3,4,5,8,9,10,9,15,15};
inline constexpr std::array<U,2> periods={60,60};
inline constexpr U saveVersion=2;
struct State {
 std::array<U,14> count{};
 U route{},seed{0x95da31b7},ticks{};
 float elapsed{};
 U used() const {U total=0;for(unsigned i=0;i<count.size();++i)total+=count[i]*weight[i];return total;}
 bool valid() const {
  for(auto n:count)if(n>capacity)return false;
  return route<2&&seed&&std::isfinite(elapsed)&&elapsed>=0&&elapsed<periods[route]&&used()<=capacity;
 }
 // Version 1 stored deep progress in seconds out of 300.
 bool restoreProgress(U version){
  if(version==1 && route==1){
   if(!std::isfinite(elapsed)||elapsed<0||elapsed>=300.f)return false;
   elapsed/=5.f;
  }else if(version!=1 && version!=saveVersion)return false;
  return valid();
 }
 void select(U r){if(r<2&&r!=route){route=r;elapsed=0;}}
 U roll(U limit){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed%limit;}
 U advance(float seconds){
  if(!std::isfinite(seconds)||seconds<=0)return 0;
  U room=capacity-used();if(!room)return 0;
  elapsed+=seconds;
  U awarded=0;
  while(room&&elapsed>=periods[route]){
   elapsed-=periods[route];++ticks;++awarded;
   auto add=[&](U first,U size){
    auto id=first+roll(size);
    if(weight[id]<=room){++count[id];room-=weight[id];}
    else if(!first&&room){++count[0];--room;}
   };
   for(U i=0;i<(route?1u:3u)&&room;i++)add(0,4);
   if(roll(1000)<(route?170u:400u))add(4,4);
   if(roll(1000)<(route?120u:30u))add(8,4);
   if(roll(1000)<(route?30u:5u))add(12,2);
  }
  if(!room)elapsed=0;
  return awarded;
 }
 template<class Grant> U claim(Grant grant){
  U total=0;
  for(unsigned i=0;i<count.size();++i)if(count[i]){
   U given=std::min(count[i],grant(form[i],count[i]));count[i]-=given;total+=given;
  }
  return total;
 }
};
}
