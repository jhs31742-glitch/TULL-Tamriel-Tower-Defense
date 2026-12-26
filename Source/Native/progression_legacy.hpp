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
#include "economy_schedule.hpp"

namespace tttd::growth::legacy {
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
inline float repairFraction(const State& s){return std::min(1.f,.1f+.3f*s.ranks[Repair]);}
inline float durabilityFlat(const State& s){return 50.f*s.ranks[AllDurability];}
inline float durabilityPercent(const State& s){return 10.f*s.ranks[AllDurability];}
inline float durability(const State& s,TurretKind k){constexpr std::array<float,4> base{300,1200,300,400};return (base[static_cast<unsigned>(k)]+durabilityFlat(s))*(1+durabilityPercent(s)/100);}
inline float tauntRange(const State& s){return 900.f*(1+.1f*s.ranks[typeRank(1,Rate)]);}
inline TurretProfile profile(const State& s,TurretKind kind){auto p=tttd::profile(kind);const auto k=static_cast<unsigned>(kind);p.baseDamage*=1+.1f*s.ranks[typeRank(k,Damage)];if(kind!=TurretKind::Heavy)p.shotsPerSecond*=1+.08f*s.ranks[typeRank(k,Rate)];p.range=p.range*(1+.1f*s.ranks[typeRank(k,Range)])+tttd::maximumRangeBonus;return p;}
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
}
