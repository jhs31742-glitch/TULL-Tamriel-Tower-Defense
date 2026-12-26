#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <mutex>
#include <optional>

namespace tttd::budget {
// Losing an actual target can request one immediate scan. Staying targetless
// must not erase the retry delay. Tracking/aiming itself is never throttled.
inline bool scanDue(float& remaining,float dt,bool lostTarget){
 remaining-=std::max(0.f,dt);if(lostTarget)remaining=0;
 if(remaining>0)return false;remaining=.5f;return true;
}
struct RayBudget {
 unsigned left=256;
 bool reserve(unsigned maximum){if(left<maximum)return false;left-=maximum;return true;}
};
template<class Sample>void buildSamples(unsigned& completed,bool minimum,RayBudget& budget,Sample sample){
 while(completed<65&&budget.reserve(minimum?8u:32u)){const auto index=completed++;sample(index);}
}
// Entries remain occupied until the VM completion callback releases them.
// Expiry invalidates an action, not the outstanding-work accounting.
class TauntGate {
 struct Entry{std::int32_t ticket{};std::uint32_t enemy{},proxy{};std::uint64_t epoch{};double expires{};bool allowed{};};
 std::array<Entry,32> entries{};std::uint32_t sequence{};mutable std::mutex mutex;
public:
 static constexpr unsigned capacity=32;
 std::optional<std::int32_t> reserve(std::uint32_t enemy,std::uint32_t proxy,std::uint64_t epoch,double now){
  std::lock_guard lock(mutex);
  if(!enemy||!proxy)return {};
  for(const auto& e:entries)if(e.ticket&&e.enemy==enemy)return {};
  auto slot=std::find_if(entries.begin(),entries.end(),[](auto e){return !e.ticket;});if(slot==entries.end())return {};
  do{sequence=sequence>=0x7fffffffu?1u:sequence+1u;}while(std::any_of(entries.begin(),entries.end(),[&](auto e){return e.ticket==std::int32_t(sequence);}));
  *slot={std::int32_t(sequence),enemy,proxy,epoch,now+2.,true};return slot->ticket;
 }
 bool accepts(std::int32_t ticket,std::uint32_t enemy,std::uint32_t proxy,std::uint64_t epoch,double now)const{
  std::lock_guard lock(mutex);return std::any_of(entries.begin(),entries.end(),[&](const auto& e){return e.ticket==ticket&&ticket>0&&e.allowed&&e.enemy==enemy&&e.proxy==proxy&&e.epoch==epoch&&now<=e.expires;});
 }
 void complete(std::int32_t ticket){std::lock_guard lock(mutex);for(auto& e:entries)if(e.ticket==ticket)e={};}
 void invalidateProxy(std::uint32_t proxy){std::lock_guard lock(mutex);for(auto& e:entries)if(e.proxy==proxy)e.allowed=false;}
 void invalidateAll(){std::lock_guard lock(mutex);for(auto& e:entries)e.allowed=false;}
 unsigned outstanding()const{std::lock_guard lock(mutex);return unsigned(std::count_if(entries.begin(),entries.end(),[](auto e){return e.ticket!=0;}));}
};
}
