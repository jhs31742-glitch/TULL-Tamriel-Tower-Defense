#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <optional>
#include <string_view>
#include <string>
#include <type_traits>
#include "turret_profiles.hpp"

namespace tttd::growth {
// Engine-independent rules. The UI only presents these values; it cannot grant ranks.
inline constexpr std::uint32_t pointCap=50, rankCount=22;
enum Common:std::uint32_t {Capacity,AllLife,WrenchStrength,WrenchTime,PowerStrength,PowerTime};
enum Type:std::uint32_t {Damage,Rate,Range,Life};
constexpr std::uint32_t typeRank(std::uint32_t kind,Type field){return 6+kind*4+field;}
inline constexpr std::array<std::uint32_t,rankCount> maxima{2,4,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3};
struct State {
 std::uint32_t earned{},spent{},starter{},unlocked{},power{},toolClaimed{};
 std::array<std::uint32_t,rankCount> ranks{};
};
static_assert(std::is_trivially_copyable_v<State> && sizeof(State)==112);
inline std::uint32_t investment(const State& s){
 std::uint32_t n=s.power;
 for(auto r:s.ranks)n+=r;
 for(unsigned k=1;k<4;++k)n+=(s.unlocked>>k)&1;
 return n;
}
inline bool valid(const State& s){
 if(s.earned>pointCap||s.spent>s.earned||s.starter>1||s.power>1||s.toolClaimed>1||(s.unlocked&~15u)||bool(s.unlocked&1)!=bool(s.starter))return false;
 if((s.unlocked&14)&&!s.starter)return false;
 for(unsigned i=0;i<rankCount;++i)if(s.ranks[i]>maxima[i])return false;
 if(s.spent!=investment(s))return false;
 for(unsigned k=0;k<4;++k)if(!(s.unlocked&(1u<<k)))for(unsigned f=0;f<4;++f)if(s.ranks[6+k*4+f])return false;
 if(!s.power&&(s.ranks[PowerStrength]||s.ranks[PowerTime]))return false;
 return true;
}
inline void syncLevel(State& s,std::uint32_t level){s.earned=std::max(s.earned,std::min(level,pointCap));}
inline bool claim(State& s,bool tool){
 if(tool){if(s.toolClaimed)return false;s.toolClaimed=1;}
 else{if(s.starter)return false;s.starter=1;s.unlocked|=1;}
 return true;
}
inline std::uint32_t available(const State& s){return s.earned>=s.spent?s.earned-s.spent:0;}
inline std::uint32_t capacity(const State& s){return 1+s.ranks[Capacity];}
inline float lifetime(const State& s,TurretKind kind){return 30.f+5*s.ranks[AllLife]+3*s.ranks[typeRank(static_cast<unsigned>(kind),Life)];}
inline TurretProfile profile(const State& s,TurretKind kind){
 auto p=tttd::profile(kind);const auto k=static_cast<unsigned>(kind);
 p.baseDamage*=1.f+.1f*s.ranks[typeRank(k,Damage)];
 p.shotsPerSecond*=1.f+.08f*s.ranks[typeRank(k,Rate)];
 p.range*=1.f+.1f*s.ranks[typeRank(k,Range)];return p;
}
inline float buffAmount(const State& s,bool power){return .3f+.1f*s.ranks[power?PowerStrength:WrenchStrength];}
inline float buffTime(const State& s,bool power){return 20.f+5*s.ranks[power?PowerTime:WrenchTime];}
struct Buff {
 float left{},amount{},wrenchCD{};
 void tick(float dt){left=std::max(0.f,left-dt);wrenchCD=std::max(0.f,wrenchCD-dt);}
 bool apply(const State& s,bool power){
  if(!power&&wrenchCD>0)return false;
  amount=buffAmount(s,power);left=buffTime(s,power);
  if(!power)wrenchCD=60;return true;
 }
 float multiplier()const{return left>0?1+amount:1;}
};
// Seven verified vanilla material IDs. Inventory access belongs to the main thread adapter.
inline constexpr std::array<std::uint32_t,7> materialIDs{0xDB8A2,0x5ACE4,0x5ACE5,0x5AD93,0xC8861,0xAEBF1,0xC8868};
inline constexpr std::array<std::string_view,7> materialKeys{"dwemer","iron","steel","corundum","gear","cog","gyro"};
inline constexpr std::array<std::string_view,7> materialNames{"드웨머 금속","철","강철","강옥","드웨머 톱니","드웨머 코그","드웨머 회전축"};
struct Requirements {float sum{},smith{},enchant{};std::uint32_t perk{};};
struct Offer {
 std::uint32_t index{},rank{},max{}; // 0..21 ranks, 22..24 type unlock, 25 overdrive unlock
 std::string id,label,description;
 int kind{-1};
 Requirements needs;
 std::array<std::uint32_t,7> cost{};
 bool owned{true};
};
inline Offer offer(const State& s,unsigned index){
 Offer o;o.index=index;o.max=index<rankCount?maxima[index]:1;o.rank=index<rankCount?s.ranks[index]:index<25?((s.unlocked>>(index-21))&1):s.power;
 const unsigned r=o.rank;
 if(index==Capacity){o.id="capacity";o.label="동시 설치 한도";o.description="동시 설치 한도를 1기 늘립니다. 최대 3기.";o.needs={50.f+30*r,20.f+10*r,10.f+10*r,r?0xCB40Eu:0};o.cost={2,4,0,0,1,0,0};}
 else if(index==AllLife){o.id="all_life";o.label="공용 포탑 지속시간";o.description="모든 포탑의 기본 수명을 5초 늘립니다.";o.needs={30.f+25*r,0,20.f+10*r,r>=2?0xBEE97u:0};o.cost={1,0,0,1,0,2,0};}
 else if(index<6){
  constexpr std::array<std::string_view,4> ids{"wrench_strength","wrench_time","power_strength","power_time"},labels{"스패너 강화량","스패너 강화 지속시간","전장 강화량","전장 강화 지속시간"};
  constexpr std::array<float,4> sums{30,40,50,60};const auto j=index-2;
  o.id=ids[j];o.label=labels[j];o.description=(j%2)?"강화 지속시간을 5초 늘립니다.":"피해 강화량을 10%p 늘립니다.";
  o.needs={sums[j]+25*r,j==0?15.f+10*r:0,j==1?15.f+10*r:j>1?25.f+10*r:0,r>=2?(j<2?0xCB40Eu:0xBEE97u):0};
  constexpr std::array<std::array<std::uint32_t,7>,4> costs{{{0,5,3,0,1,0,0},{2,0,0,0,0,2,0},{3,0,0,0,0,0,1},{0,0,0,3,0,2,0}}};o.cost=costs[j];o.owned=j<2||s.power;
 }else if(index<rankCount){
  const unsigned k=(index-6)/4,f=(index-6)%4;
  constexpr std::array<std::string_view,4> types{"연사형","대구경형","장거리형","박격포형"},ids{"damage","rate","range","life"},labels{"기본 피해량","사격 속도","사거리","추가 지속시간"},desc{"기본 피해량을 10% 추가 강화합니다.","사격 속도를 8% 늘립니다.","사거리를 10% 늘립니다.","해당 종류만 수명을 3초 늘립니다."};
  constexpr std::array<float,4> sums{30,50,40,35},smith{20,25,0,0},ench{0,0,20,15};
  o.kind=k;o.id="t"+std::to_string(k)+"_"+std::string(ids[f]);o.label=std::string(types[k])+" "+std::string(labels[f]);o.description=desc[f];o.owned=s.unlocked&(1u<<k);
  o.needs={sums[f]+25*r,smith[f]?smith[f]+10*r:0,ench[f]?ench[f]+10*r:0,r>=2?(f<2?0xCB40Eu:0xBEE97u):0};
  constexpr std::array<std::array<std::uint32_t,7>,4> costs{{{2,3,0,0,0,0,0},{0,0,3,0,1,0,0},{0,0,0,2,0,0,1},{1,0,0,0,0,1,0}}};o.cost=costs[f];
 }else if(index<25){
  const unsigned k=index-21;o.kind=k;o.id="unlock_"+std::to_string(k);constexpr std::array<std::string_view,3> labels{"대구경형 설계 해금","장거리형 설계 해금","박격포형 설계 해금"};o.label=labels[k-1];o.description="해당 포탑의 손 장착 설치 주문을 습득합니다.";o.needs.sum=50.f*k;
  constexpr std::array<std::array<std::uint32_t,7>,3> costs{{{3,0,4,0,2,0,0},{5,0,0,3,0,0,2},{8,0,5,0,4,0,2}}};o.cost=costs[k-1];o.owned=s.starter;
 }else{o.id="unlock_power";o.label="전장 강화 능력 해금";o.description="Z 능력으로 모든 포탑 수명과 피해 강화를 갱신합니다.";o.needs={50,0,25,0xBEE97};o.cost={3,0,0,0,0,0,1};}
 for(auto& n:o.cost)n*=r+1;return o;
}
inline bool canBuy(const State& s,const Offer& o,float smith,float enchant,bool hasPerk,const std::array<std::uint32_t,7>& inventory){
 if(!std::isfinite(smith)||!std::isfinite(enchant))return false;
 if(o.index>25||o.rank>=o.max||!o.owned||!available(s)||smith<o.needs.smith||enchant<o.needs.enchant||smith+enchant<o.needs.sum||(o.needs.perk&&!hasPerk))return false;
 for(unsigned i=0;i<7;++i)if(inventory[i]<o.cost[i])return false;return true;
}
// Call only after a successful inventory transaction. No currency mutation on validation failure.
inline bool commit(State& s,unsigned index){
 if(index>25||!available(s))return false;auto copy=s;
 if(index<rankCount){if(copy.ranks[index]>=maxima[index])return false;++copy.ranks[index];}
 else if(index<25){const auto bit=1u<<(index-21);if(copy.unlocked&bit)return false;copy.unlocked|=bit;}
 else {if(copy.power)return false;copy.power=1;}
 ++copy.spent;if(!valid(copy))return false;s=copy;return true;
}
}
