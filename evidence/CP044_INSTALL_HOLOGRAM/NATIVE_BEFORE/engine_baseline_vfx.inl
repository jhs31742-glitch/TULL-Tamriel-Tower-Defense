// One known-good TOAM ARTO control, isolated from damage. This is a diagnostic
// presentation baseline, not the approved flame/meteor art implementation.
namespace approvedVfx {
RE::TESEffectShader* buffShader{};RE::TESObjectLIGH *warmLight{},*coldLight{};
std::array<RE::BGSArtObject*,3> auraArts{};
struct AuraLease {RE::ObjectRefHandle owner;RE::NiPointer<RE::ModelReferenceEffect> effect;float wait{};bool submitted{},failed{},logged{};};
std::array<AuraLease,3> auras;
void finishAura(AuraLease& lease){if(lease.effect)lease.effect->finished=true;lease={};}
struct Control {RE::NiPointer<RE::ModelReferenceEffect> effect;RE::ActorHandle owner;RE::NiPoint3 origin,direction;float length{},waiting{},visibleAge{};bool requested{},done{};} control;
void finish(){if(control.effect)control.effect->finished=true;control.effect.reset();control.requested=false;}
void clear(){finish();control={};for(auto& a:auras)finishAura(a);}
void retireOwner(RE::ObjectRefHandle owner){for(auto& a:auras)if(a.owner==owner)finishAura(a);}
void charge(Slot&,unsigned,RE::NiPoint3,bool,float){}
void flame(Slot&,unsigned,RE::NiPoint3,RE::NiPoint3,float,bool,float){}
void buff(Slot& slot,unsigned index,float dt){
 if(index>=auras.size())return;auto owner=slot.turret.get();auto& lease=auras[index];
 const bool active=owner&&!owner->IsDisabled()&&slot.buff.left>0&&auraArts[index];
 if(!active||lease.owner!=slot.turret){finishAura(lease);if(!active)return;lease.owner=slot.turret;}
 if(lease.failed)return;
 if(!lease.submitted){
  using Fn=bool(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);static REL::Relocation<Fn> apply{REL::RelocationID(22289,22769)};
  lease.submitted=true;lease.failed=!apply(owner.get(),auraArts[index],1.5f,nullptr,false,false,owner->Get3D(),false);
  SKSE::log::info("AURA_ART_REQUEST owner={:08X} slot={} accepted={} surfaceShader=false",owner->GetFormID(),index,!lease.failed);
 }
 if(!lease.effect){lease.wait+=std::min(dt,.1f);if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){if(effect&&!effect->finished&&effect->artObject==auraArts[index]&&effect->target==lease.owner){lease.effect.reset(effect);return RE::BSContainer::ForEachResult::kStop;}return RE::BSContainer::ForEachResult::kContinue;});
  if(!lease.effect&&lease.wait>1.5f){lease.failed=true;SKSE::log::warn("AURA_ART_TIMEOUT owner={:08X}",owner->GetFormID());return;}}
 if(lease.effect){if(lease.effect->finished){lease.failed=true;return;}lease.effect->lifetime=lease.effect->age+1.5f;
  if(!lease.logged&&lease.effect->Get3D()){lease.logged=true;SKSE::log::info("AURA_ART_MODEL_READY owner={:08X} pixels=UNVERIFIED authoredScale=1.7",owner->GetFormID());}}
}
void shot(RE::TESObjectREFR*,RE::ProjectileHandle,tttd::TurretKind kind,RE::NiPoint3 from,RE::NiPoint3 to){
 if(kind!=tttd::TurretKind::Rapid||control.done||control.requested)return;
 control.done=true;auto* player=RE::PlayerCharacter::GetSingleton();if(!player||!frostChargeArt)return;
 for(const char* path:{"meshes\\TOAM\\VFX\\Beams\\Beam_Body_Unit_Static.nif","meshes\\TTTD\\CP030_ControlBeam.nif","meshes\\TTTD\\CP030_RebuiltFire.nif","meshes\\TTTD\\CP026_Fire.nif"}){
  RE::BSResourceNiBinaryStream stream(path);RE::NiPointer<RE::NiNode> node;RE::BSModelDB::DBTraits::ArgsType args{};auto result=RE::BSModelDB::Demand(path,node,args);SKSE::log::info("ENGINE_BASELINE path={} resource={} demand={} root={} pixels=UNVERIFIED",path,stream.good(),static_cast<int>(result),bool(node));
 }
 auto d=to-from;const float distance=length(d);if(distance<1)return;
 control.owner=player->GetHandle();control.origin=from;control.direction=d*(1.f/distance);control.length=distance;
 using Fn=bool(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);static REL::Relocation<Fn> apply{REL::RelocationID(22289,22769)};
 control.requested=apply(player,frostChargeArt,1.5f,nullptr,false,false,player->Get3D(false),false);
 SKSE::log::info("ENGINE_ART_CONTROL_REQUEST accepted={} art={:08X} damage=false oncePerWorld=true",control.requested,frostChargeArt->GetFormID());
}
void bounds(RE::NiAVObject* n,RE::NiPoint3 center,float radius){if(!n)return;n->worldBound.center=center;n->worldBound.radius=radius;if(auto* node=n->AsNode())for(auto& c:node->GetChildren())if(c)bounds(c.get(),center,radius);}
void tick(float dt,RE::NiCamera*){
 if(!control.requested)return;auto owner=control.owner.get();if(!owner||owner->IsDead()||!owner->Get3D(false)||(control.effect&&control.effect->finished)){finish();return;}
 control.waiting+=std::min(dt,.1f);
 if(!control.effect){if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachModelEffect([&](RE::ModelReferenceEffect* e){if(e&&!e->finished&&e->artObject==frostChargeArt&&e->target.get().get()==owner.get()){control.effect.reset(e);return RE::BSContainer::ForEachResult::kStop;}return RE::BSContainer::ForEachResult::kContinue;});if(control.waiting>1){SKSE::log::warn("ENGINE_ART_CONTROL_TIMEOUT");finish();return;}}
 auto* root=control.effect?control.effect->Get3D():nullptr;auto* axis=root?root->GetObjectByName("AS_BeamAxis"):nullptr;if(!axis||!axis->parent){if(control.waiting>1.5f){SKSE::log::warn("ENGINE_ART_CONTROL_MODEL_TIMEOUT");finish();}return;}
 if(control.visibleAge==0)SKSE::log::info("ENGINE_ART_CONTROL_READY pixels=UNVERIFIED");control.visibleAge+=std::min(dt,.1f);if(control.visibleAge>.4f){finish();return;}
 auto direction=control.direction;RE::NiPoint3 x{direction.y,-direction.x,0};float n=length(x);x=n>.001f?x*(1/n):RE::NiPoint3{1,0,0};RE::NiPoint3 z{x.y*direction.z-x.z*direction.y,x.z*direction.x-x.x*direction.z,x.x*direction.y-x.y*direction.x};
 const std::array<float,3> side{x.x,x.y,x.z},forward{direction.x,direction.y,direction.z},up{z.x,z.y,z.z};RE::NiMatrix3 rotation;for(int row=0;row<3;row++){rotation.entry[row][0]=side[row]*1.5f;rotation.entry[row][1]=forward[row]*control.length/512.f;rotation.entry[row][2]=up[row]*1.5f;}
 const auto parent=axis->parent->world;const auto inv=parent.rotate.Transpose();if(std::abs(parent.scale)<.001f)return;
 axis->local.translate=inv*(control.origin-parent.translate)*(1/parent.scale);axis->local.rotate=inv*rotation;axis->local.scale=1/parent.scale;control.effect->lifetime=control.effect->age+1.5f;
 RE::NiUpdateData update{};root->Update(update);bounds(root,control.origin+direction*(control.length*.5f),control.length*.5f+20);
}
}
