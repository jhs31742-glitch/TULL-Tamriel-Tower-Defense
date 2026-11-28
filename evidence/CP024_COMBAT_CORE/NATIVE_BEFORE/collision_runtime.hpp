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
inline std::array<std::atomic<const RE::hkpCollidable*>,3> towerKeys{};
inline std::atomic_bool active{false},suspended{true};
inline std::atomic_uint64_t allowed{},denied{};
// The shipped SDK declares this virtual as bool. The SE crash dump proves an
// explicit result-buffer ABI: RCX=this, RDX=one-byte output, R8=A, R9=B,
// RAX=the SAME output pointer. Do not infer this ABI from that bool declaration.
using Result=std::uint8_t;
using Filter=Result*(*)(const RE::hkpCollidableCollidableFilter*,Result*,const RE::hkpCollidable&,const RE::hkpCollidable&);
inline std::atomic<Filter> original{};
// Quarantined colliders pass through everyone during the selection grace period.
inline std::array<std::atomic<const RE::hkpCollidable*>,64> retiredKeys{};
inline std::atomic_uint retiredLimit{};
inline unsigned retireCollider(const RE::hkpCollidable* key){if(!key)return 64;for(unsigned i=0;i<64;i++){const RE::hkpCollidable* empty=nullptr;if(retiredKeys[i].compare_exchange_strong(empty,key)){retiredLimit.store(std::max(retiredLimit.load(),i+1),std::memory_order_release);return i;}}return 64;}
inline void releaseRetired(unsigned i){if(i<64)retiredKeys[i].store(nullptr);unsigned n=retiredLimit.load();while(n&&!retiredKeys[n-1].load())--n;retiredLimit.store(n,std::memory_order_release);}
inline bool isRetired(const RE::hkpCollidable* key){for(unsigned i=0,n=retiredLimit.load(std::memory_order_acquire);i<n;i++)if(retiredKeys[i].load(std::memory_order_acquire)==key)return true;return false;}
inline RE::hkpCollidable* collidable(RE::Actor* actor){
 if(!actor)return nullptr;auto* controller=actor->GetCharController();if(!controller)return nullptr;
 if(auto* body=controller->GetRigidBody())return body->GetCollidableRW();
 if(auto* pc=skyrim_cast<RE::bhkCharProxyController*>(controller))if(auto* proxy=pc->GetCharacterProxy())if(proxy->shapePhantom)return proxy->shapePhantom->GetCollidableRW();return nullptr;
}
inline void clear(){active.store(false,std::memory_order_release);for(auto& key:towerKeys)key.store(nullptr,std::memory_order_release);snapshot.store({},std::memory_order_release);}
inline void suspend(){suspended.store(true,std::memory_order_release);clear();for(auto& key:retiredKeys)key.store(nullptr);retiredLimit=0;}
inline void resume(){clear();suspended.store(false,std::memory_order_release);}
inline bool characterLayer(RE::COL_LAYER l){return l==RE::COL_LAYER::kBiped||l==RE::COL_LAYER::kCharController||l==RE::COL_LAYER::kBipedNoCC||l==RE::COL_LAYER::kDeadBip;}
inline bool containsTower(const RE::hkpCollidable* shape){for(auto& key:towerKeys)if(key.load(std::memory_order_acquire)==shape)return true;return false;}
inline Result* thunk(const RE::hkpCollidableCollidableFilter* self,Result* output,const RE::hkpCollidable& a,const RE::hkpCollidable& b){
 auto prior=original.load(std::memory_order_acquire);
 // Preserve the engine's result pointer and its existing collision exclusions.
 auto* result=prior?prior(self,output,a,b):output;if(!prior&&output)*output=1;
 if(result&&!suspended.load(std::memory_order_acquire)&&(isRetired(&a)||isRetired(&b))){*result=0;return result;}
 if(!result||suspended.load(std::memory_order_acquire)||!active.load(std::memory_order_acquire)||(!containsTower(&a)&&!containsTower(&b)))return result;
 auto data=snapshot.load(std::memory_order_acquire);if(!data)return result;
 const bool ta=std::find(data->towers.begin(),data->towers.end(),&a)!=data->towers.end(),tb=std::find(data->towers.begin(),data->towers.end(),&b)!=data->towers.end();
 if(!ta&&!tb)return result;
 if(ta&&tb){*result=0;++denied;return result;}
 const auto* other=ta?&b:&a;const auto actor=data->actors.find(other);
 if(actor!=data->actors.end()){if(!actor->second){*result=0;++denied;}else ++allowed;}
 else if(characterLayer(other->GetCollisionLayer())){*result=0;++denied;}
 return result;
}
inline bool install(){
 if(original.load(std::memory_order_acquire))return true;auto* filter=RE::bhkCollisionFilter::GetSingleton();if(!filter)return false;
 static REL::Relocation<std::uintptr_t> table{RE::VTABLE_bhkCollisionFilter[1]};auto* subobject=static_cast<RE::hkpCollidableCollidableFilter*>(filter);
 if(*reinterpret_cast<std::uintptr_t*>(subobject)!=table.address()){SKSE::log::error("COLLISION_HOOK rejected unexpected filter vtable");return false;}
 const auto previous=reinterpret_cast<Filter*>(table.address())[1];if(!previous)return false;original.store(previous,std::memory_order_release);
 const auto chained=reinterpret_cast<Filter>(table.write_vfunc(1,thunk));original.store(chained,std::memory_order_release);
 SKSE::log::info("COLLISION_HOOK ABI=result-buffer/4-registers; loading=pass-through; SE/AE prior={}",chained!=nullptr);return chained!=nullptr;
}
inline void publishSnapshot(std::shared_ptr<const Snapshot> next){
 if(suspended.load(std::memory_order_acquire)||!next){clear();return;}
 active.store(false,std::memory_order_release);snapshot.store(next,std::memory_order_release);bool any=false;
 for(unsigned j=0;j<3;j++){towerKeys[j].store(next->towers[j],std::memory_order_release);any|=next->towers[j]!=nullptr;}
 active.store(any,std::memory_order_release);
}
inline void publish(const std::array<RE::ActorHandle,3>& handles,RE::PlayerCharacter* player){
 if(suspended.load(std::memory_order_acquire)||!player||std::none_of(handles.begin(),handles.end(),[](const auto& handle){return bool(handle);})){clear();return;}auto next=std::make_shared<Snapshot>();bool any=false;
 for(unsigned j=0;j<3;j++)if(auto actor=handles[j].get()){next->towers[j]=collidable(actor.get());any|=next->towers[j]!=nullptr;}
 if(!any){clear();return;}if(auto* shape=collidable(player))next->actors.emplace(shape,false);
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* actor){if(actor&&actor!=player)if(auto* shape=collidable(actor)){const bool hostile=!actor->IsDead()&&!actor->IsDisabled()&&!actor->IsGhost()&&!actor->IsPlayerTeammate()&&actor->IsHostileToActor(player);next->actors.emplace(shape,hostile);}return RE::BSContainer::ForEachResult::kContinue;});
 publishSnapshot(std::move(next));
}
}
