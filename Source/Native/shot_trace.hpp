#pragma once
#include <RE/Skyrim.h>
#include <SKSE/SKSE.h>
#include <mutex>
#include <vector>
#include <atomic>
namespace tttd::trace {
#ifndef TTTD_DETAILED_DIAGNOSTICS
#define TTTD_DETAILED_DIAGNOSTICS 0
#endif
inline constexpr bool enabled=bool(TTTD_DETAILED_DIAGNOSTICS);
// Hooks enqueue POD only. Actor values and projectile handles are read on the
// existing main-thread tick. No new engine hooks, damage writes or game tasks.
struct Event {unsigned type;RE::FormID projectile,target;RE::NiPoint3 point;float damage;std::uint32_t nativeHandle{};};
inline std::mutex eventLock;inline std::vector<Event> events;inline std::atomic_uint dropped{};
inline thread_local RE::FormID processingProjectile{};inline thread_local std::uint32_t processingHandle{};
struct ContactScope {RE::FormID previous;std::uint32_t previousHandle;ContactScope(RE::FormID id,std::uint32_t handle):previous(processingProjectile),previousHandle(processingHandle){processingProjectile=id;processingHandle=handle;}~ContactScope(){processingProjectile=previous;processingHandle=previousHandle;}};
inline void enqueue(Event e){if constexpr(!enabled)return;std::lock_guard guard(eventLock);if(events.size()<256)events.push_back(e);else ++dropped;}
struct Shot {std::uint64_t id;RE::FormID reference;RE::ProjectileHandle handle;RE::ActorHandle target;unsigned kind;RE::NiPoint3 start,last;float age{},nextSample{},deadline{},before{},budget{};bool loaded{},gone{},impact{},stalled{};float goneAge{};RE::FormID contactTarget{};};
inline std::vector<Shot> shots;inline std::uint64_t sequence{};
inline void clear(){shots.clear();std::lock_guard guard(eventLock);events.clear();}
inline void begin(RE::ProjectileHandle h,RE::Actor* target,unsigned kind,RE::NiPoint3 start,float flightTime,float budget){
 if constexpr(!enabled)return;auto p=h.get();if(!p)return;if(shots.size()>=128){++dropped;return;}auto* values=target?target->AsActorValueOwner():nullptr;
 Shot s{++sequence,p->GetFormID(),h,target?target->GetHandle():RE::ActorHandle{},kind,start,start};s.deadline=std::clamp(flightTime+2.f,2.f,12.f);s.before=values?values->GetActorValue(RE::ActorValue::kHealth):-1;s.budget=budget;
 shots.push_back(s);SKSE::log::info("SHOT_BEGIN id={} ref={:08X} kind={} target={:08X} plannedFlight={} travelBudget={} position=({},{},{})",s.id,s.reference,kind,target?target->GetFormID():0,flightTime,budget,start.x,start.y,start.z);
}
inline void tick(float dt){
 if constexpr(!enabled)return;
 std::vector<Event> incoming;{std::lock_guard guard(eventLock);incoming.swap(events);}
 for(const auto& e:incoming){auto shot=std::find_if(shots.begin(),shots.end(),[&](const auto& s){return s.reference==e.projectile && e.nativeHandle && s.handle.native_handle()==e.nativeHandle;});if(shot==shots.end())continue;
  if(e.type==0){shot->impact=true;shot->contactTarget=e.target;auto intended=shot->target.get();SKSE::log::info("SHOT_CONTACT id={} ref={:08X} target={:08X} point=({},{},{}) age={} intended={:08X} intendedMatch={}",shot->id,e.projectile,e.target,e.point.x,e.point.y,e.point.z,shot->age,intended?intended->GetFormID():0,intended&&intended->GetFormID()==e.target);}
  else SKSE::log::info("SHOT_DAMAGE_CHAIN id={} ref={:08X} victim={:08X} requestedDamage={} chain=forwarded result=NOT_PROVEN",shot->id,e.projectile,e.target,e.damage);
 }
 for(auto& s:shots){s.age+=dt;auto p=s.handle.get();
  if(p){auto& d=p->GetProjectileRuntimeData();s.last=p->GetPosition();s.loaded|=p->Get3D()!=nullptr;
   if(s.age>=s.nextSample){s.nextSample=s.age+.25f;SKSE::log::info("SHOT_MOVE id={} age={} loaded={} life={} distance={} range={} position=({},{},{}) flags={:08X}",s.id,s.age,p->Get3D()!=nullptr,d.livingTime,d.distanceMoved,d.range,s.last.x,s.last.y,s.last.z,d.flags.underlying());}
   auto delta=s.last-s.start;if(!s.stalled&&s.age>.3f&&delta.x*delta.x+delta.y*delta.y+delta.z*delta.z<1){s.stalled=true;SKSE::log::warn("SHOT_STALLED id={} age={} loaded={} queued={}",s.id,s.age,s.loaded,bool(d.projectileDBFiles));}
  }else if(!s.gone){s.gone=true;s.goneAge=s.age;SKSE::log::info("SHOT_GONE id={} age={} contactRecorded={} everLoaded={} lastPosition=({},{},{}) cause=UNDETERMINED",s.id,s.age,s.impact,s.loaded,s.last.x,s.last.y,s.last.z);}
 }
 std::erase_if(shots,[](const auto& s){const bool done=(s.gone&&s.age>s.goneAge+.3f)||s.age>s.deadline;if(!done)return false;auto target=s.target.get();auto* values=target?target->AsActorValueOwner():nullptr;SKSE::log::info("SHOT_END id={} age={} contact={} hpBefore={} hpAfter={} attribution=UNPROVEN",s.id,s.age,s.impact,s.before,values?values->GetActorValue(RE::ActorValue::kHealth):-1);return true;});
 if(auto lost=dropped.exchange(0))SKSE::log::warn("SHOT_TRACE_DROPPED count={}",lost);
}
}
