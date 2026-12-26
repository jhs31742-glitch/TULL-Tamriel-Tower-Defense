#pragma once
#include "progression_legacy.hpp"
namespace tttd::growth {
inline constexpr unsigned pointCap=50,rankCount=25,unlockFirst=25,offerCount=28;
enum Common:unsigned {Capacity,AllLife,MaintenanceStrength,MaintenanceTime,AllDurability,Repair};
enum Type:unsigned {Damage,Rate,Range,Deprecated};
enum Tactics:unsigned {BlastRadius=22,RedeployRepair,RecallSpeed};
constexpr unsigned typeRank(unsigned kind,Type field){return 6+kind*4+field;}
inline constexpr std::array<unsigned,rankCount> maxima{2,4,2,2,3,3,3,3,2,0,3,3,2,0,3,3,2,0,3,3,2,0,2,2,2};
constexpr unsigned pointCost(unsigned i){return i==AllLife||i>=unlockFirst?0u:1u;}
inline constexpr unsigned fullInvestmentCost=[](){unsigned n=0;for(unsigned i=0;i<rankCount;++i)n+=maxima[i]*pointCost(i);return n;}();
static_assert(fullInvestmentCost==50);
struct State{unsigned earned{},spent{},starter{},unlocked{},power{},toolClaimed{};std::array<unsigned,rankCount> ranks{};};
static_assert(sizeof(State)==124&&std::is_trivially_copyable_v<State>);
inline unsigned investment(const State& s){unsigned n=0;for(unsigned i=0;i<rankCount;++i)n+=s.ranks[i]*pointCost(i);return n;}
inline bool valid(const State& s){
 if(s.earned>50||s.spent>s.earned||s.starter>1||s.toolClaimed>1||s.power!=s.toolClaimed||(s.unlocked&~15u)||bool(s.unlocked&1)!=bool(s.starter)||((s.unlocked&14)&&!s.starter)||s.spent!=investment(s))return false;
 for(unsigned i=0;i<rankCount;++i)if(s.ranks[i]>maxima[i])return false;
 for(unsigned k=0;k<4;++k)if(!(s.unlocked&(1u<<k)))for(unsigned f=0;f<4;++f)if(s.ranks[6+k*4+f])return false;
 return true;
}
// Round upward where necessary: an already purchased effect must never decrease.
inline std::optional<State> migrateLegacy(legacy::State old,unsigned version){
 if(version==1){auto c=legacy::migrateV1(old);if(!c)return {};old=*c;}
 else if(version==2){auto c=legacy::migrateV2(old);if(!c)return {};old=*c;}
 else if(version!=3||!legacy::valid(old))return {};
 State s;s.earned=old.earned;s.starter=old.starter;s.unlocked=old.unlocked;s.power=old.power;s.toolClaimed=old.toolClaimed;
 std::copy(old.ranks.begin(),old.ranks.end(),s.ranks.begin());
 for(unsigned i:{2u,8u,12u,16u,20u})s.ranks[i]=std::min(2u,old.ranks[i]);
 s.ranks[3]=old.ranks[3]==3?2u:old.ranks[3]?1u:0u;s.spent=investment(s);
 if(!valid(s))return {};return s;
}
inline void syncLevel(State& s,unsigned level){s.earned=std::max(s.earned,std::min(50u,level));}
inline bool claim(State& s,bool tool){if(tool){if(s.toolClaimed)return false;s.toolClaimed=s.power=1;}else{if(s.starter)return false;s.starter=1;s.unlocked|=1;}return true;}
inline unsigned available(const State& s){return s.earned>=s.spent?s.earned-s.spent:0;}
inline unsigned capacity(const State& s){return 1+s.ranks[Capacity];}
inline float lifetime(const State& s,TurretKind){return 30.f+5*s.ranks[AllLife];}
inline float buffAmount(const State& s,bool){return .3f+.15f*s.ranks[MaintenanceStrength];}
inline float buffTime(const State& s,bool){constexpr float seconds[]{20,30,35};return seconds[s.ranks[MaintenanceTime]];}
inline float repairFraction(const State& s){return std::min(1.f,.1f+.3f*s.ranks[Repair]);}
inline float durabilityFlat(const State& s){return 50.f*s.ranks[AllDurability];}
inline float durabilityPercent(const State& s){return 10.f*s.ranks[AllDurability];}
inline float durability(const State& s,TurretKind k){constexpr std::array<float,4> base{300,1200,300,400};return (base[unsigned(k)]+durabilityFlat(s))*(1+durabilityPercent(s)/100);}
inline float tauntRange(const State& s){return 900.f*(1+.1f*s.ranks[typeRank(1,Rate)]);}
inline TurretProfile profile(const State& s,TurretKind kind){auto p=tttd::profile(kind);unsigned k=unsigned(kind);p.baseDamage*=1+.1f*s.ranks[typeRank(k,Damage)];if(k!=1)p.shotsPerSecond*=1+.08f*s.ranks[typeRank(k,Rate)];p.range=p.range*(1+.15f*s.ranks[typeRank(k,Range)])+tttd::maximumRangeBonus;return p;}
inline constexpr std::array<float,3> blastRadii{300.f,320.f,380.f};
inline float blastRadius(const State& s){return blastRadii[std::min<unsigned>(s.ranks[BlastRadius],2)];}
inline float redeployRepairFraction(const State& s){return .1f*s.ranks[RedeployRepair];}
inline float recallCooldown(const State& s){return 20.f-2*s.ranks[RecallSpeed];}
inline bool flameActive(float phase){return legacy::flameActive(phase);}
inline bool isOffer(unsigned i){return i<offerCount&&(i>=22||i<6||(i-6)%4!=3);}
struct Buff{float left{},amount{},wrenchCD{};void tick(float dt){left=std::max(0.f,left-dt);wrenchCD=std::max(0.f,wrenchCD-dt);}bool apply(const State& s,bool power){if(!power&&wrenchCD>0)return false;amount=buffAmount(s,power);left=buffTime(s,power);if(!power)wrenchCD=60;return true;}float multiplier()const{return left>0?1+amount:1;}};
inline constexpr unsigned materialCount=5;
inline constexpr std::array<unsigned,5> materialIDs{0xDB8A2,0x5ACE4,0x5ACE5,0x5AD93,0xF};
inline constexpr std::array<std::string_view,5> materialKeys{"dwemer","iron","steel","corundum","gold"},materialNames{"드웨머 주괴","철 주괴","강철 주괴","강옥","골드(셉팀)"};
struct Requirements{float sum{},smith{},enchant{};unsigned perk{},level{},perk2{},alternative{};};
template<class Has> inline bool meetsPerks(const Requirements& r,Has has){return (!r.perk||has(r.perk)||(r.alternative&&has(r.alternative)))&&(!r.perk2||has(r.perk2));}
struct Offer{unsigned index{},rank{},max{},points{1};std::string id,label,description;int kind{-1};Requirements needs;std::array<unsigned,5> cost{};bool owned{true};};
inline Offer offer(const State& s,unsigned index){
 Offer o;o.index=index;o.points=pointCost(index);if(!isOffer(index)){o.max=0;return o;}
 o.max=index<rankCount?maxima[index]:1;o.rank=index<rankCount?s.ranks[index]:((s.unlocked>>(index-unlockFirst+1))&1);
 if(index<6){constexpr std::string_view ids[]{"capacity","all_life","maintenance_amount","maintenance_time","all_durability","maintenance_repair"},labels[]{"동시 설치 한도","공용 포탑 지속시간","포탑 정비 숙련","포탑 정비 지속시간","공용 포탑 내구도","정비 시 내구도 회복"};o.id=ids[index];o.label=labels[index];o.owned=(index!=2&&index!=3&&index!=5)||s.toolClaimed;}
 else if(index<22){unsigned k=(index-6)/4,f=(index-6)%4;constexpr std::string_view types[]{"연사형","방사형","장거리형","박격포형"},ids[]{"damage","rate","range"},labels[]{"기본 피해량","사격 속도","사거리"};o.kind=k;o.id="t"+std::to_string(k)+"_"+std::string(ids[f]);o.label=std::string(types[k])+" "+std::string(k==1&&f==1?"도발 범위 증가":labels[f]);o.owned=s.unlocked&(1u<<k);}
 else if(index<25){constexpr std::string_view ids[]{"tactical_blast","tactical_redeploy","tactical_recall"},labels[]{"전폭 확장 프로토콜","재배치 복구 루틴","회수 사이클 최적화"};o.id=ids[index-22];o.label=labels[index-22];o.owned=s.starter;}
 else{unsigned k=index-unlockFirst+1;o.kind=k;o.id="unlock_"+std::to_string(k);constexpr std::string_view labels[]{"방사형 설계 해금","장거리형 설계 해금","박격포형 설계 해금"};o.label=labels[k-1];o.owned=s.starter&&(k==1||(s.unlocked&(1u<<(k==3?1:3))));}
 o.description=o.label;if(const auto* p=economyStage(index,std::min(o.rank+1,o.max))){o.points=p->points;o.needs={float(p->sum),float(p->smith),float(p->enchant),p->perk,p->level,p->perk2,p->alternative};o.cost=p->cost;}return o;
}
inline bool canBuy(const State& s,const Offer& o,float smith,float enchant,bool perks,const std::array<unsigned,5>& inventory,unsigned level=50){
 if(!std::isfinite(smith)||!std::isfinite(enchant)||!isOffer(o.index)||o.rank>=o.max||!o.owned||available(s)<o.points||level<o.needs.level||smith<o.needs.smith||enchant<o.needs.enchant||smith+enchant<o.needs.sum||((o.needs.perk||o.needs.perk2)&&!perks))return false;
 for(unsigned i=0;i<5;++i)if(inventory[i]<o.cost[i])return false;return true;
}
inline bool commit(State& s,unsigned index){if(!isOffer(index)||available(s)<pointCost(index))return false;auto c=s;if(index<rankCount){if(c.ranks[index]>=maxima[index])return false;++c.ranks[index];}else{unsigned bit=1u<<(index-unlockFirst+1);if(c.unlocked&bit)return false;c.unlocked|=bit;}c.spent+=pointCost(index);if(!valid(c))return false;s=c;return true;}
enum class Completion{All,Towers,Support,Tactics,Unlocks};
inline State complete(State s,Completion scope){
 if(scope==Completion::Tactics){s.starter=1;s.unlocked|=1;}
 if(scope==Completion::All||scope==Completion::Towers||scope==Completion::Unlocks){s.starter=1;s.unlocked=15;}
 if(scope==Completion::All||scope==Completion::Support)s.power=s.toolClaimed=1;
 for(unsigned i=0;i<rankCount;++i)if(scope==Completion::All||(scope==Completion::Towers&&i>=6&&i<22)||(scope==Completion::Support&&i<6)||(scope==Completion::Tactics&&i>=22))s.ranks[i]=maxima[i];
 s.spent=investment(s);s.earned=std::max(s.earned,s.spent);return s;
}
inline std::array<unsigned,5> remainingMaterials(const State& s){std::array<unsigned,5> total{};for(const auto& row:economyStages){bool done=row.index<rankCount?s.ranks[row.index]>=row.rank:bool(s.unlocked&(1u<<(row.index-unlockFirst+1)));if(!done)for(unsigned i=0;i<5;++i)total[i]+=row.cost[i];}return total;}
}
