#pragma once
#include "collision_runtime.hpp"
#include <thread>
#include <cstring>
namespace tttd::collision::test {
// Independently declared nontrivial one-byte return type. MSVC generates the
// hidden-buffer virtual ABI observed in the actual crash dump; this deliberately
// does NOT reuse the hook's function declaration as its own mock contract.
struct WireBool {std::uint8_t value;explicit WireBool(bool v):value(v?1:0){}WireBool(const WireBool& other):value(other.value){}};
static_assert(sizeof(WireBool)==1&&!std::is_trivially_copyable_v<WireBool>);
struct EngineFilter {virtual ~EngineFilter()=default;virtual WireBool Check(const RE::hkpCollidable&,const RE::hkpCollidable&)const=0;};
struct Engine final:EngineFilter {
 std::atomic_bool permit{true};mutable std::atomic<const RE::hkpCollidable*> lastA{},lastB{};
 WireBool Check(const RE::hkpCollidable& a,const RE::hkpCollidable& b)const override{lastA=&a;lastB=&b;return WireBool{permit.load()};}
};
inline bool run(){
 Engine engine;const auto* self=reinterpret_cast<const RE::hkpCollidableCollidableFilter*>(&engine);
 auto table=*reinterpret_cast<std::uintptr_t**>(&engine);auto prior=reinterpret_cast<Filter>(table[1]);
 RE::hkpCollidable tower{},otherTower{},enemy{},player{},ally{},unknown{},wall{};unknown.broadPhaseHandle.collisionFilterInfo.SetCollisionLayer(RE::COL_LAYER::kBiped);
 auto data=std::make_shared<Snapshot>();data->towers={&tower,&otherTower,nullptr};data->actors={{&enemy,true},{&player,false},{&ally,false}};
 std::array<std::byte,sizeof(tower)> before{};std::memcpy(before.data(),&tower,sizeof(tower));
 original.store(prior);suspend();
 auto call=[&](const auto& a,const auto& b,bool expected){struct Guard{std::uint8_t left=0xCA,value=0xEE,right=0xFE;} out;auto* returned=thunk(self,&out.value,a,b);return returned==&out.value&&out.value==static_cast<std::uint8_t>(expected)&&out.left==0xCA&&out.right==0xFE&&engine.lastA==&a&&engine.lastB==&b;};
 // No tower / loading: preserve original result and exact returned buffer.
 alignas(256) std::array<std::uint8_t,256> alignedOutput{};auto* addressEnding20=alignedOutput.data()+0x20;
 if((reinterpret_cast<std::uintptr_t>(addressEnding20)&255)!=0x20||thunk(self,addressEnding20,tower,player)!=addressEnding20)return false;
 if(!call(tower,player,true))return false;publishSnapshot(data);if(active||!call(tower,player,true))return false;
 resume();publishSnapshot(data);
 if(!call(tower,enemy,true)||!call(enemy,tower,true)||!call(tower,player,false)||!call(ally,tower,false)||!call(tower,otherTower,false)||!call(unknown,tower,false)||!call(wall,enemy,true))return false;
 engine.permit=false;if(!call(tower,enemy,false)||!call(wall,enemy,false))return false;engine.permit=true;
 std::array<std::byte,sizeof(tower)> after{};std::memcpy(after.data(),&tower,sizeof(tower));if(before!=after)return false;
 suspend();if(!call(tower,player,true)||active)return false;resume();if(!call(tower,player,true))return false;
 const auto retired=retireCollider(&tower);if(retired>=64||!call(tower,enemy,false)||!call(enemy,tower,false)||!call(wall,enemy,true))return false;
 suspend();if(!call(tower,enemy,true))return false;resume();releaseRetired(retired);if(retiredLimit||!call(tower,enemy,true))return false;
 std::atomic_bool bad{false};std::thread writer([&]{for(unsigned i=0;i<5000;i++){publishSnapshot(data);clear();}});std::thread reader([&]{for(unsigned i=0;i<5000;i++){std::uint8_t out=0xEE;auto* returned=thunk(self,&out,tower,player);if(returned!=&out||out>1)bad=true;}});writer.join();reader.join();suspend();original=nullptr;return !bad;
}
}
