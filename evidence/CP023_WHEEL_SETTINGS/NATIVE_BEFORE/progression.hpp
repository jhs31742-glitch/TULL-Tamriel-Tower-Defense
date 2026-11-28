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
enum Common:std::uint32_t {Capacity,AllLife,MaintenanceStrength,MaintenanceTime,AllDurability,Repair};
enum Type:std::uint32_t {Damage,Rate,Range,Deprecated};
constexpr std::uint32_t typeRank(std::uint32_t kind,Type field){return 6+kind*4+field;}
inline constexpr std::array<std::uint32_t,rankCount> maxima{2,4,3,3,3,3,3,3,3,0,3,3,3,0,3,3,3,0,3,3,3,0};
// Keep all stages: 3 blueprint unlocks and 4 shared-lifetime stages use materials/requirements only.
constexpr std::uint32_t pointCost(unsigned index){return index==AllLife||index>=22?0u:1u;}
inline constexpr std::uint32_t fullInvestmentCost=[](){std::uint32_t n=0;for(unsigned i=0;i<rankCount;++i)n+=maxima[i]*pointCost(i);return n;}();
static_assert(fullInvestmentCost==pointCap,"Every TTTD upgrade must fit exactly 50 points");
struct State {
 std::uint32_t earned{},spent{},starter{},unlocked{},power{},toolClaimed{};
 std::array<std::uint32_t,rankCount> ranks{};
};
static_assert(std::is_trivially_copyable_v<State> && sizeof(State)==112);
inline std::uint32_t legacyInvestment(const State& s){
 std::uint32_t n=0;
 for(auto r:s.ranks)n+=r;
 for(unsigned k=1;k<4;++k)n+=(s.unlocked>>k)&1;
 return n;
}
inline std::uint32_t investment(const State& s){std::uint32_t n=0;for(unsigned i=0;i<rankCount;++i)n+=s.ranks[i]*pointCost(i);return n;}
inline bool valid(const State& s){
 if(s.earned>pointCap||s.spent>s.earned||s.starter>1||s.power>1||s.toolClaimed>1||(s.unlocked&~15u)||bool(s.unlocked&1)!=bool(s.starter))return false;
 if((s.unlocked&14)&&!s.starter)return false;
 for(unsigned i=0;i<rankCount;++i)if(s.ranks[i]>maxima[i])return false;
 if(s.spent!=investment(s))return false;
 for(unsigned k=0;k<4;++k)if(!(s.unlocked&(1u<<k)))for(unsigned f=0;f<4;++f)if(s.ranks[6+k*4+f])return false;
 if(s.power!=s.toolClaimed)return false;
 return true;
}
inline std::optional<State> migrateV2(State s){
 if(s.spent>s.earned||s.spent!=legacyInvestment(s))return {};
 s.spent=investment(s);if(!valid(s))return {};return s;
}
inline void syncLevel(State& s,std::uint32_t level){s.earned=std::max(s.earned,std::min(level,pointCap));}
inline bool claim(State& s,bool tool){
 if(tool){if(s.toolClaimed)return false;s.toolClaimed=s.power=1;}
 else{if(s.starter)return false;s.starter=1;s.unlocked|=1;}
 return true;
}
inline std::uint32_t available(const State& s){return s.earned>=s.spent?s.earned-s.spent:0;}
inline std::uint32_t capacity(const State& s){return 1+s.ranks[Capacity];}
inline float lifetime(const State& s,TurretKind){return 30.f+5*s.ranks[AllLife];}
inline float buffAmount(const State& s,bool){return .3f+.1f*s.ranks[MaintenanceStrength];}
inline float buffTime(const State& s,bool){return 20.f+5*s.ranks[MaintenanceTime];}
inline float repairFraction(const State& s){return .3f*s.ranks[Repair];}
inline float durabilityFlat(const State& s){return 50.f*s.ranks[AllDurability];}
inline float durabilityPercent(const State& s){return 10.f*s.ranks[AllDurability];}
inline float durability(const State& s,TurretKind k){constexpr std::array<float,4> base{300,1000,220,350};return (base[static_cast<unsigned>(k)]+durabilityFlat(s))*(1+durabilityPercent(s)/100);}
inline float tauntRange(const State& s){return 900.f*(1+.1f*s.ranks[typeRank(1,Rate)]);}
inline TurretProfile profile(const State& s,TurretKind kind){auto p=tttd::profile(kind);const auto k=static_cast<unsigned>(kind);p.baseDamage*=1+.1f*s.ranks[typeRank(k,Damage)];if(kind!=TurretKind::Heavy)p.shotsPerSecond*=1+.08f*s.ranks[typeRank(k,Rate)];p.range*=1+.1f*s.ranks[typeRank(k,Range)];return p;}
inline bool flameActive(float phase){return std::fmod(std::max(0.f,phase),3.5f)<3.f;}
inline bool isOffer(unsigned i){return i<25&&(i<6||i>=22||(i-6)%4!=3);}
// v1 used duplicate wrench/power ranks and per-type lifetimes. Preserve stronger ranks,
// remove obsolete investments and refund their points instead of reinterpreting them as HP.
inline std::optional<State> migrateV1(State s){
 if(s.earned>50||s.spent>s.earned||s.starter>1||s.power>1||s.toolClaimed>1||(s.unlocked&~15u)||bool(s.unlocked&1)!=bool(s.starter)||((s.unlocked&14)&&!s.starter))return {};
 unsigned paid=s.power;for(unsigned i=0;i<22;i++){if(s.ranks[i]>(i==0?2u:i==1?4u:3u))return {};paid+=s.ranks[i];}for(unsigned k=1;k<4;k++)paid+=(s.unlocked>>k)&1;if(paid!=s.spent)return {};
 for(unsigned k=0;k<4;k++)if(!(s.unlocked&(1u<<k)))for(unsigned f=0;f<4;f++)if(s.ranks[6+k*4+f])return {};
 if(!s.power&&(s.ranks[4]||s.ranks[5]))return {};
 s.ranks[2]=std::max(s.ranks[2],s.ranks[4]);s.ranks[3]=std::max(s.ranks[3],s.ranks[5]);s.ranks[4]=s.ranks[5]=0;for(unsigned k=0;k<4;k++)s.ranks[6+k*4+3]=0;s.power=s.toolClaimed;s.spent=investment(s);if(!valid(s))return {};return s;
}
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
inline constexpr std::size_t materialCount=5;
inline constexpr std::array<std::uint32_t,5> materialIDs{0xDB8A2,0x5ACE4,0x5ACE5,0x5AD93,0xF};
inline constexpr std::array<std::string_view,5> materialKeys{"dwemer","iron","steel","corundum","gold"};
inline constexpr std::array<std::string_view,5> materialNames{"드웨머 주괴","철 주괴","강철 주괴","강옥","골드(셉팀)"};
struct Requirements {float sum{},smith{},enchant{};std::uint32_t perk{};};
struct Offer {
 std::uint32_t index{},rank{},max{}; // 0..21 ranks, 22..24 type unlock, 25 overdrive unlock
 std::uint32_t points{1};
 std::string id,label,description;
 int kind{-1};
 Requirements needs;
 std::array<std::uint32_t,5> cost{};
 bool owned{true};
};
inline Offer offer(const State& s,unsigned index){
 Offer o;o.index=index;o.points=pointCost(index);o.max=index<rankCount?maxima[index]:1;o.rank=index<rankCount?s.ranks[index]:((s.unlocked>>(index-21))&1);const unsigned r=o.rank;
 if(index<6){constexpr std::array<std::string_view,6> ids{"capacity","all_life","maintenance_amount","maintenance_time","all_durability","maintenance_repair"},labels{"동시 설치 한도","공용 포탑 지속시간","포탑 정비 숙련","포탑 정비 지속시간","공용 포탑 내구도","정비 시 내구도 회복"};o.id=ids[index];o.label=labels[index];o.description=o.label;
  constexpr std::array<float,6> sums{50,30,30,40,40,50},smith{20,0,15,0,20,20},ench{10,20,0,15,0,20};o.needs={sums[index]+25*r,smith[index]?smith[index]+10*r:0,ench[index]?ench[index]+10*r:0,r>=2?(index==AllLife||index==MaintenanceTime||index==Repair?0xBEE97u:0xCB40Eu):0};
  constexpr std::array<std::array<std::uint32_t,5>,6> costs{{{2,4,0,0,100},{1,0,0,1,75},{0,5,3,0,100},{2,0,0,1,150},{3,0,4,0,100},{3,0,0,2,200}}};o.cost=costs[index];o.owned=(index!=MaintenanceStrength&&index!=MaintenanceTime&&index!=Repair)||s.toolClaimed;
 }else if(index<22){const unsigned k=(index-6)/4,f=(index-6)%4;constexpr std::array<std::string_view,4> types{"연사형","방사형","장거리형","박격포형"};constexpr std::array<std::string_view,3> ids{"damage","rate","range"},labels{"기본 피해량","사격 속도","사거리"};if(f>=3){o.max=0;return o;}o.kind=k;o.id="t"+std::to_string(k)+"_"+std::string(ids[f]);o.label=std::string(types[k])+" "+std::string(k==1&&f==1?"도발 범위 증가":labels[f]);o.description=o.label;o.owned=s.unlocked&(1u<<k);o.needs={float(30+f*10+25*r),f<2?20.f+10*r:0,f==2?20.f+10*r:0,r>=2?(f<2?0xCB40Eu:0xBEE97u):0};constexpr std::array<std::array<std::uint32_t,5>,3> costs{{{2,3,0,0,80},{0,0,3,0,100},{0,0,0,2,120}}};o.cost=costs[f];
 }else {const unsigned k=index-21;o.kind=k;o.id="unlock_"+std::to_string(k);constexpr std::array<std::string_view,3> labels{"방사형 설계 해금","장거리형 설계 해금","박격포형 설계 해금"};o.label=labels[k-1];o.description="선택 휠의 해당 포탑과 업그레이드를 해금합니다.";o.needs.sum=50.f*k;o.cost={2+2*k,0,k,0,250*k};o.owned=s.starter;}
 for(auto& n:o.cost)n*=r+1;return o;
}
inline bool canBuy(const State& s,const Offer& o,float smith,float enchant,bool hasPerk,const std::array<std::uint32_t,5>& inventory){
 if(!std::isfinite(smith)||!std::isfinite(enchant))return false;
 if(!isOffer(o.index)||o.rank>=o.max||!o.owned||available(s)<o.points||smith<o.needs.smith||enchant<o.needs.enchant||smith+enchant<o.needs.sum||(o.needs.perk&&!hasPerk))return false;
 for(unsigned i=0;i<5;++i)if(inventory[i]<o.cost[i])return false;return true;
}
// Call only after a successful inventory transaction. No currency mutation on validation failure.
inline bool commit(State& s,unsigned index){
 if(!isOffer(index)||available(s)<pointCost(index))return false;auto copy=s;
 if(index<rankCount){if(copy.ranks[index]>=maxima[index])return false;++copy.ranks[index];}
 else {const auto bit=1u<<(index-21);if(copy.unlocked&bit)return false;copy.unlocked|=bit;}
 
 copy.spent+=pointCost(index);if(!valid(copy))return false;s=copy;return true;
}
}
