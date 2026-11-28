#pragma once
#include <RE/Skyrim.h>
#include <SKSE/SKSE.h>
#include <atomic>
#include <memory>
#include <unordered_map>
#include <array>
namespace tttd::collision {
struct Snapshot {std::array<const RE::hkpCollidable*,3> towers{};std::unordered_map<const RE::hkpCollidable*,bool> actors;};
inline std::atomic<std::shared_ptr<const Snapshot>> snapshot;
inline std::atomic_uint64_t allowed{},denied{};
inline RE::hkpCollidable* collidable(RE::Actor* actor){
 if(!actor)return nullptr;auto* controller=actor->GetCharController();if(!controller)return nullptr;
 if(auto* body=controller->GetRigidBody())return body->GetCollidableRW();
 if(auto* proxyController=skyrim_cast<RE::bhkCharProxyController*>(controller))if(auto* proxy=proxyController->GetCharacterProxy())if(proxy->shapePhantom)return proxy->shapePhantom->GetCollidableRW();return nullptr;
}
inline void clear(){snapshot.store({},std::memory_order_release);}
using Filter=bool(*)(const RE::hkpCollidableCollidableFilter*,const RE::hkpCollidable&,const RE::hkpCollidable&);
inline std::atomic<Filter> original{};
inline bool characterLayer(RE::COL_LAYER l){return l==RE::COL_LAYER::kBiped||l==RE::COL_LAYER::kCharController||l==RE::COL_LAYER::kBipedNoCC||l==RE::COL_LAYER::kDeadBip;}
inline bool thunk(const RE::hkpCollidableCollidableFilter* self,const RE::hkpCollidable& a,const RE::hkpCollidable& b){
 auto data=snapshot.load(std::memory_order_acquire);if(data){const bool ta=std::find(data->towers.begin(),data->towers.end(),&a)!=data->towers.end(),tb=std::find(data->towers.begin(),data->towers.end(),&b)!=data->towers.end();
 if(ta||tb){if(ta&&tb){++denied;return false;}const auto* other=ta?&b:&a;const auto actor=data->actors.find(other);if(actor!=data->actors.end()){if(actor->second){++allowed;return true;}++denied;return false;}if(characterLayer(other->GetCollisionLayer())){++denied;return false;}}
 }auto prior=original.load(std::memory_order_acquire);return prior?prior(self,a,b):true;
}
inline bool install(){
 if(original)return true;auto* filter=RE::bhkCollisionFilter::GetSingleton();if(!filter)return false;
 // SDK declares hkpCollidableCollidableFilter as the second base (+8).
 // Select its own vtable, not the primary hkReferencedObject table.
 static REL::Relocation<std::uintptr_t> table{RE::VTABLE_bhkCollisionFilter[1]};auto* subobject=static_cast<RE::hkpCollidableCollidableFilter*>(filter);
 if(*reinterpret_cast<std::uintptr_t*>(subobject)!=table.address()){SKSE::log::error("COLLISION_HOOK rejected unexpected filter vtable");return false;}
 const auto previous=reinterpret_cast<Filter*>(table.address())[1];if(!previous)return false;original.store(previous,std::memory_order_release);const auto chained=reinterpret_cast<Filter>(table.write_vfunc(1,thunk));original.store(chained,std::memory_order_release);SKSE::log::info("COLLISION_HOOK pair filter installed SE/AE, prior={}",chained!=nullptr);return chained!=nullptr;
}
inline void publish(const std::array<RE::ActorHandle,3>& handles,RE::PlayerCharacter* player){
 auto next=std::make_shared<Snapshot>();bool any=false;for(unsigned j=0;j<3;j++)if(auto actor=handles[j].get()){next->towers[j]=collidable(actor.get());any|=next->towers[j]!=nullptr;}
 if(!any||!player){clear();return;}if(auto* shape=collidable(player))next->actors.emplace(shape,false);
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* actor){if(actor&&actor!=player)if(auto* shape=collidable(actor)){const bool hostile=!actor->IsDead()&&!actor->IsDisabled()&&!actor->IsPlayerTeammate()&&actor->IsHostileToActor(player);next->actors.emplace(shape,hostile);}return RE::BSContainer::ForEachResult::kContinue;});
 snapshot.store(std::move(next),std::memory_order_release);
}
}
