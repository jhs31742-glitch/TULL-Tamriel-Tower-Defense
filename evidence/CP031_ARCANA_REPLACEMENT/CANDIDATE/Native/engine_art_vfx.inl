// Arcana/EngineCircle ownership: submit -> exact target/form -> 3D -> pose -> retire.
// Native projectiles and damage remain independent of presentation readiness.
namespace approvedVfx {
RE::TESEffectShader* buffShader{};RE::TESObjectLIGH *warmLight{},*coldLight{};
std::array<RE::BGSArtObject*,3> auraArts{};
std::array<RE::BGSArtObject*,30> attackArts{};
enum class Mode {Pulse,Meteor,Flame,Charge,Aura};
struct Lease {
 RE::NiPointer<RE::ModelReferenceEffect> effect;RE::ObjectRefHandle owner;RE::ProjectileHandle projectile;
 RE::BGSArtObject* form{};Mode mode{};RE::NiPoint3 position{},direction{0,1,0};
 float wait{},visibleAge{},refresh{},length{1},width{1};bool active{},cancelled{},posed{},modelLogged{};
};
std::array<Lease,33> leases{};
void finish(Lease& s){if(s.effect)s.effect->finished=true;s={};}
void cancel(Lease& s){if(s.effect)finish(s);else if(s.active)s.cancelled=true;}
void clear(){for(auto& s:leases)cancel(s);}
void retireOwner(RE::ObjectRefHandle owner){for(auto& s:leases)if(s.owner==owner)cancel(s);}
// Exact final TOAM EngineArtRequest contract. EAX/AL is not a defined status.
void submit(RE::PlayerCharacter* p,RE::BGSArtObject* art){
 using Fn=void(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);
 static REL::Relocation<Fn> apply{REL::RelocationID(22289,22769)};
 apply(p,art,2.f,nullptr,false,false,p->Get3D(false),false);
}
void request(unsigned i,RE::ObjectRefHandle owner,Mode mode,RE::NiPoint3 pos,RE::NiPoint3 direction,float span,float width){
 if(i>=leases.size())return;auto& s=leases[i];auto* form=i<30?attackArts[i]:auraArts[i-30];
 auto* player=RE::PlayerCharacter::GetSingleton();if(!form||!player||!player->Get3D(false))return;
 if(s.active&&(s.owner!=owner||s.mode!=mode)){cancel(s);return;}
 if(s.cancelled)return;
 if(!s.active){s={};s.active=true;s.owner=owner;s.mode=mode;s.form=form;submit(player,form);
  SKSE::log::info("ART_REQUEST slot={} form={:08X} mode={} owner={:08X} returnStatus=DISCARDED",i,form->GetFormID(),unsigned(mode),owner.get()?owner.get()->GetFormID():0);}
 const float n=length(direction);s.position=pos;s.direction=n>.001f?direction*(1/n):RE::NiPoint3{0,1,0};s.length=std::max(1.f,span);s.width=width;s.refresh=.2f;
}
void buff(Slot& s,unsigned i,float){
 if(i>=3)return;if(s.buff.left<=0){cancel(leases[30+i]);return;}auto t=s.turret.get();if(!t)return;
 request(30+i,s.turret,Mode::Aura,t->GetPosition(),{0,1,0},1,1.7f);
}
void charge(Slot& s,unsigned i,RE::NiPoint3 point,bool active,float){
 if(i>=3)return;if(!active||!s.charged||s.cooldown>.6f){cancel(leases[27+i]);return;}
 // This private slot owns its form. Select before submission, never while bound.
 if(!leases[27+i].active&&attackArts[27+i])attackArts[27+i]->SetModel(s.kind==tttd::TurretKind::Howitzer?"TTTD\\CP031\\Meteor.nif":"TTTD\\CP031\\Charge.nif");
 const float progress=std::clamp(1.f-s.cooldown/.6f,0.f,1.f);
 request(27+i,s.turret,Mode::Charge,point,{0,1,0},1,.15f+.6f*progress);
}
void flame(Slot& s,unsigned i,RE::NiPoint3 point,RE::NiPoint3 direction,float range,bool active,float){
 if(i>=3)return;if(!active){cancel(leases[24+i]);return;}
 request(24+i,s.turret,Mode::Flame,point,direction,range,1.f);
}
void shot(RE::TESObjectREFR* owner,RE::ProjectileHandle projectile,tttd::TurretKind kind,RE::NiPoint3 from,RE::NiPoint3 to){
 if(!owner||kind==tttd::TurretKind::Heavy)return;
 const unsigned begin=kind==tttd::TurretKind::Rapid?0:kind==tttd::TurretKind::LongRange?8:16;
 for(unsigned i=begin;i<begin+8;++i)if(!leases[i].active){
  request(i,owner->CreateRefHandle(),kind==tttd::TurretKind::Howitzer?Mode::Meteor:Mode::Pulse,from,to-from,length(to-from),kind==tttd::TurretKind::Rapid?.55f:1.3f);
  leases[i].projectile=projectile;return;
 }
}
void alpha(RE::NiAVObject* n,float value){if(!n)return;n->fadeAmount=value;n->SetAppCulled(value<=0);if(auto* node=n->AsNode())for(auto& c:node->GetChildren())if(c)alpha(c.get(),value);}
RE::NiMatrix3 frame(RE::NiPoint3 direction){
 RE::NiPoint3 x{direction.y,-direction.x,0};float n=length(x);x=n>.001f?x*(1/n):RE::NiPoint3{1,0,0};
 RE::NiPoint3 z{x.y*direction.z-x.z*direction.y,x.z*direction.x-x.x*direction.z,x.x*direction.y-x.y*direction.x};
 const std::array<float,3> side{x.x,x.y,x.z},forward{direction.x,direction.y,direction.z},up{z.x,z.y,z.z};
 RE::NiMatrix3 m;for(int r=0;r<3;r++){m.entry[r][0]=side[r];m.entry[r][1]=forward[r];m.entry[r][2]=up[r];}return m;
}
bool pose(Lease& s){
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;RE::NiUpdateData update{};root->Update(update);
 const bool beam=s.mode==Mode::Pulse||s.mode==Mode::Flame;
 auto* axis=root->GetObjectByName(beam?"AS_BeamAxis":"AS_CirclePose");if(!axis||!axis->parent)return false;
 const auto parent=axis->parent->world;if(!std::isfinite(parent.scale)||std::abs(parent.scale)<.001f)return false;
 auto rotation=frame(s.direction);
 if(beam){for(int r=0;r<3;r++){rotation.entry[r][0]*=s.width;rotation.entry[r][1]*=s.length/512.f;rotation.entry[r][2]*=s.width;}}
 RE::NiTransform desired;desired.translate=s.position;desired.rotate=rotation;desired.scale=beam?1.f:s.width;
 auto local=tttd::artLocalPose(parent,desired);if(!local)return false;axis->local=*local;
 root->Update(update);alpha(root,s.mode==Mode::Pulse?std::clamp(1.f-s.visibleAge/.14f,0.f,1.f):1.f);
 return true;
}
void resourceProof(){
 static bool done=false;if(done)return;done=true;
 for(const char* path:{"meshes\\TOAM\\VFX\\Beams\\Beam_Body_Unit_Static.nif","meshes\\TTTD\\CP030_ControlBeam.nif","meshes\\TOAM\\Arcana\\VFX\\Arcana_Beam.nif","meshes\\TTTD\\CP031\\Aura.nif","meshes\\TTTD\\CP031\\Beam.nif"}){
  RE::BSResourceNiBinaryStream stream(path);std::uint64_t hash=14695981039346656037ull;unsigned bytes=0;std::array<unsigned char,4096> buffer{};
  for(unsigned block=0;block<128;++block){const auto prior=stream.tell();const bool full=stream.read(buffer.data(),unsigned(buffer.size()));const auto count=std::min<unsigned>(stream.tell()-prior,unsigned(buffer.size()));for(unsigned k=0;k<count;++k){hash^=buffer[k];hash*=1099511628211ull;}bytes+=count;if(!full)break;}
  SKSE::log::info("ART_RESOURCE_BYTES path={} bytes={} fnv64={:016X} error={}",path,bytes,hash,int(stream.lastError));
 }
}
void tick(float dt,RE::NiCamera*){
 if(!std::isfinite(dt)||dt<=0)return;dt=std::min(dt,.1f);auto* p=RE::PlayerCharacter::GetSingleton();if(!p)return;
 bool pending=false;for(auto& s:leases)if(s.active){s.wait+=dt;s.refresh-=dt;if(!s.effect&&s.wait<2.2f)pending=true;}
 // One bounded request window and one ProcessLists pass, independent of tower count.
 if(pending)if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){
  if(!effect||effect->finished||effect->target.get().get()!=p)return RE::BSContainer::ForEachResult::kContinue;
  for(auto& s:leases)if(s.active&&!s.effect&&s.form==effect->artObject){s.effect.reset(effect);SKSE::log::info("ART_EFFECT slot={} cancelled={} has3D={}",&s-leases.data(),s.cancelled,effect->Get3D()!=nullptr);if(s.cancelled)effect->finished=true;break;}
  return RE::BSContainer::ForEachResult::kContinue;
 });
 for(auto& s:leases)if(s.active){
  const auto i=unsigned(&s-leases.data());if(s.cancelled){if(s.effect||s.wait>=2.2f)finish(s);continue;}
  if(!s.owner.get()||(s.effect&&s.effect->finished)){cancel(s);continue;}
  if((s.mode==Mode::Aura||s.mode==Mode::Charge||s.mode==Mode::Flame)&&s.refresh<=0){cancel(s);continue;}
  if(s.mode==Mode::Meteor){auto projectile=s.projectile.get();if(!projectile){cancel(s);continue;}
   auto* model=projectile->Get3D();s.position=model?model->world.translate:projectile->GetPosition();auto v=projectile->GetProjectileRuntimeData().linearVelocity;const float n=length(v);if(n>1)s.direction=v*(1/n);s.width=.8f;}
  if(!s.effect||!s.effect->Get3D()){
   if(s.wait>=1.8f){SKSE::log::warn("ART_TIMEOUT slot={} phase={} model={}",i,s.effect?"MODEL_3D":"EFFECT_ACQUIRE",s.form?s.form->GetModel():"null");resourceProof();cancel(s);}continue;
  }
  s.effect->lifetime=s.effect->age+2.f;
  if(!pose(s)){if(s.wait>=1.8f){SKSE::log::warn("ART_POSE_TIMEOUT slot={}",i);cancel(s);}continue;}
  if(!s.posed){s.posed=true;SKSE::log::info("ART_FIRST_POSE slot={} wait={} pixels=UNVERIFIED",i,s.wait);}
  s.visibleAge+=dt;if(s.mode==Mode::Pulse&&s.visibleAge>.14f)finish(s);
 }
}
void resolve(RE::TESDataHandler* data){for(unsigned i=0;i<attackArts.size();++i)attackArts[i]=data->LookupForm<RE::BGSArtObject>(0x832+i,plugin);SKSE::log::info("ART_FORMS_CP031 ready={}",std::all_of(attackArts.begin(),attackArts.end(),[](auto* f){return f!=nullptr;}));}
}
