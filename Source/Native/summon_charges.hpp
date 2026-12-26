#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <optional>
#include <cstdint>
namespace tttd::summon {
// Native kind order: Rapid, Flame, LongRange, Mortar. One active recharge per kind. Slot indices remain stable for deployment rollback.
inline constexpr std::array<unsigned,4> maximum{5,2,2,2};
inline constexpr std::array<float,4> fullTime{90,135,135,120};
inline constexpr std::array<float,4> cooldown{18,67.5f,67.5f,60};
struct State {
 std::uint32_t initialized{};
 std::array<std::array<float,5>,4> remaining{};
 bool valid(bool legacy=false)const {if(initialized&~15u)return false;for(unsigned k=0;k<4;++k)for(unsigned i=0;i<5;++i){float v=remaining[k][i];if(!std::isfinite(v)||v<0||v>(legacy?fullTime[k]:cooldown[k])||(i>=maximum[k]&&v!=0))return false;}return true;}
 void sync(unsigned unlocked){for(unsigned k=0;k<4;++k)if((unlocked&(1u<<k))&&!(initialized&(1u<<k))){remaining[k]={};initialized|=1u<<k;}}
 unsigned available(unsigned k)const{if(k>=4||!(initialized&(1u<<k)))return 0;unsigned n=0;for(unsigned i=0;i<maximum[k];++i)if(remaining[k][i]<=0)++n;return n;}
 std::optional<unsigned> reserve(unsigned k){if(k>=4||!(initialized&(1u<<k)))return {};for(unsigned i=0;i<maximum[k];++i)if(remaining[k][i]<=0){remaining[k][i]=cooldown[k];return i;}return {};}
 void refund(unsigned k,unsigned i){if(k<4&&i<maximum[k])remaining[k][i]=0;}
 bool refundOne(unsigned k){
  if(k>=4||!(initialized&(1u<<k)))return false;
  auto& row=remaining[k];
  auto tail=std::max_element(row.begin(),row.begin()+maximum[k]);
  if(*tail<=0)return false;
  *tail=0;return true;
 }
 unsigned head(unsigned k)const{
  unsigned h=maximum[k];
  for(unsigned i=0;i<maximum[k];++i)
   if(remaining[k][i]>0 && (h==maximum[k]||remaining[k][i]<remaining[k][h]))h=i;
  return h;
 }
 void migrateParallel(){
  // v1 counted down every slot. Keep ready slots and the leading percentage.
  for(unsigned k=0;k<4;++k){
   const unsigned h=head(k);
   for(unsigned i=0;i<maximum[k];++i)if(remaining[k][i]>0)
    remaining[k][i]=i==h?remaining[k][i]/maximum[k]:cooldown[k];
  }
 }
 void tick(float dt){
  if(!std::isfinite(dt)||dt<=0)return;
  for(unsigned k=0;k<4;++k){
   float budget=dt;
   for(unsigned j=0;j<maximum[k]&&budget>0;++j){
    const unsigned h=head(k);
    if(h==maximum[k])break;
    auto& left=remaining[k][h];
    const float used=std::min(left,budget);
    left-=used;budget-=used;
   }
  }
 }
};
}
