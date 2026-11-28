// CP026 approved presentation. All entry points execute from the existing main-thread tick.
// Native projectiles/spells retain damage ownership; particles never apply damage.
namespace approvedVfx {
enum Asset:unsigned {Fire,Cold,Warm,Muzzle,Smoke,Rapid,Ice,Meteor,Count};
constexpr std::array<const char*,Count> paths{"TTTD\\CP026_Fire.nif","TTTD\\CP026_ColdCharge.nif","TTTD\\CP026_WarmCharge.nif","TTTD\\CP026_Muzzle.nif","TTTD\\CP026_Smoke.nif","TTTD\\CP026_Rapid.nif","TTTD\\CP026_Ice.nif","TTTD\\CP026_Meteor.nif"};
std::array<RE::NiPointer<RE::NiNode>,Count> prototypes;
std::array<unsigned,Count> attempts{};
std::array<Clock::time_point,Count> retryAt{};
struct Particle {
 RE::NiPointer<RE::NiNode> node,parent;RE::ObjectRefHandle owner;
 RE::NiPoint3 position{},velocity{},up{0,0,1};float age{},life{},size{},opacity=1;unsigned asset=Count;
};
std::array<Particle,256> particles;
struct Flight {RE::ProjectileHandle projectile;RE::ObjectRefHandle owner;tttd::TurretKind kind;RE::NiPoint3 from{},to{},last{};float age{},emit{};};
std::vector<Flight> flights;
std::array<float,3> flameEmit{},chargeEmit{};
struct BuffLease {RE::ObjectRefHandle owner;RE::NiPointer<RE::ShaderReferenceEffect> effect;float waiting{};bool submitted{};};
std::array<BuffLease,3> buffs;
RE::TESEffectShader* buffShader{};
struct LightLease {RE::ObjectRefHandle owner,reference;float left{},retry{};};
std::array<LightLease,3> lights;
RE::TESObjectLIGH* warmLight{};RE::TESObjectLIGH* coldLight{};
void stopLight(LightLease& lease){if(auto ref=lease.reference.get()){ref->Disable();ref->SetDelete(true);}lease={};}
void shine(unsigned index,RE::TESObjectREFR* owner,RE::NiPoint3 point,bool cold){
 if(index>=lights.size()||!owner)return;auto& lease=lights[index];if(lease.owner!=owner->CreateRefHandle())stopLight(lease);lease.owner=owner->CreateRefHandle();lease.left=.13f;
 auto ref=lease.reference.get();if(!ref&&lease.retry<=0){lease.retry=.5f;auto* base=cold?coldLight:warmLight;if(!base)return;auto placed=owner->PlaceObjectAtMe(base,false);if(!placed)return;placed->SetActivationBlocked(true);lease.reference=placed->CreateRefHandle();ref=lease.reference.get();}
 if(ref){ref->SetPosition(point);ref->Update3DPosition(true);}
}
unsigned dropped{},sequence{};float reportTime{};
RE::NiPoint3 unit(RE::NiPoint3 v,RE::NiPoint3 fallback={0,0,1}){const float n=length(v);return n>.001f?v*(1/n):fallback;}
RE::NiPoint3 cross(RE::NiPoint3 a,RE::NiPoint3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float noise(unsigned i){return std::sin(float(i)*2.399963f);}
void hide(Particle& p){if(p.node){p.node->SetAppCulled(true);if(p.node->parent)p.node->parent->DetachChild(p.node.get());}p.parent.reset();p.owner={};p.life=0;}
void clear(){for(auto& p:particles)hide(p);flights.clear();for(auto& b:buffs){if(b.effect)b.effect->finished=true;b={};}for(auto& l:lights)stopLight(l);flameEmit={};chargeEmit={};}
void retireOwner(RE::ObjectRefHandle owner){for(auto& p:particles)if(p.life>0&&p.owner==owner)hide(p);std::erase_if(flights,[&](const auto& f){return f.owner==owner;});for(auto& b:buffs)if(b.owner==owner){if(b.effect)b.effect->finished=true;b={};}for(auto& l:lights)if(l.owner==owner)stopLight(l);}
RE::NiNode* prototype(unsigned asset){
 if(asset>=Count)return nullptr;
 if(!prototypes[asset]&&attempts[asset]<3&&Clock::now()>=retryAt[asset]){
  ++attempts[asset];retryAt[asset]=Clock::now()+std::chrono::seconds(2);
  // Use TOAM's full Data-relative naming contract. Record both OS/VFS and engine
  // stream visibility; neither file existence nor a successful Demand proves pixels.
  const auto full=std::string("meshes\\")+paths[asset];
  static bool controlsLogged=false;if(!controlsLogged){controlsLogged=true;for(const char* control:{"meshes\\TTTD\\TTTD_Bullet.nif","meshes\\TOAM\\VFX\\Beams\\Beam_Body_Unit_Static.nif"}){RE::BSResourceNiBinaryStream input(control);RE::NiPointer<RE::NiNode> model;RE::BSModelDB::DBTraits::ArgsType checkArgs{};auto status=RE::BSModelDB::Demand(control,model,checkArgs);SKSE::log::info("VFX_LOAD_CONTROL path={} resourceReadable={} streamError={} demandError={} root={}",control,input.good(),static_cast<int>(input.lastError),static_cast<int>(status),bool(model));}}
  RE::BSResourceNiBinaryStream stream(full);std::ifstream disk(std::string("Data\\")+full,std::ios::binary);
  RE::BSModelDB::DBTraits::ArgsType args{};auto result=RE::BSModelDB::Demand(full.c_str(),prototypes[asset],args);
  SKSE::log::info("VFX_RESOURCE asset={} attempt={} path={} osReadable={} resourceReadable={} streamError={} demandError={} root={} pixels=UNVERIFIED",asset,attempts[asset],full,disk.good(),stream.good(),static_cast<int>(stream.lastError),static_cast<int>(result),bool(prototypes[asset]));
  if(!prototypes[asset]){auto relativeResult=RE::BSModelDB::Demand(paths[asset],prototypes[asset],args);SKSE::log::warn("VFX_RELATIVE_CONTROL asset={} error={} root={}",asset,static_cast<int>(relativeResult),bool(prototypes[asset]));}
 }
 return prototypes[asset].get();
}
void pose(Particle& p,RE::NiCamera* cam){
 if(!p.node||!p.parent)return;
 RE::NiPoint3 x,y,z;
 if(p.asset>=Rapid){y=unit(p.up);x=unit(cross(y,{0,0,1}),{1,0,0});z=unit(cross(x,y));}
 else{y=cam?unit(cam->world.translate-p.position,{0,-1,0}):RE::NiPoint3{0,-1,0};x=unit(cross(unit(p.up),y),{1,0,0});z=unit(cross(y,x));}
 RE::NiMatrix3 rotation;rotation.entry[0][0]=x.x;rotation.entry[1][0]=x.y;rotation.entry[2][0]=x.z;rotation.entry[0][1]=y.x;rotation.entry[1][1]=y.y;rotation.entry[2][1]=y.z;rotation.entry[0][2]=z.x;rotation.entry[1][2]=z.y;rotation.entry[2][2]=z.z;
 const auto inverse=p.parent->world.rotate.Transpose();const float scale=std::max(.001f,p.parent->world.scale);
 p.node->local.translate=inverse*(p.position-p.parent->world.translate)*(1/scale);p.node->local.rotate=inverse*rotation;p.node->local.scale=p.size/scale;p.node->SetAppCulled(false);
 const float fade=p.opacity*std::clamp((p.life-p.age)/std::min(.16f,p.life),0.f,1.f);
 RE::BSVisit::TraverseScenegraphGeometries(p.node.get(),[&](RE::BSGeometry* g){g->fadeAmount=fade;g->SetAppCulled(false);return RE::BSVisit::BSVisitControl::kContinue;});
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);p.node->Update(update);p.node->UpdateWorldBound();
}
void emit(RE::TESObjectREFR* owner,unsigned asset,RE::NiPoint3 position,RE::NiPoint3 velocity,float size,float life,RE::NiPoint3 up={0,0,1},float opacity=1){
 auto* root=owner?owner->Get3D():nullptr;auto* parent=root?root->parent:nullptr;if(!parent||life<=0||!std::isfinite(size))return;
 Particle* slot=nullptr;for(auto& p:particles)if(p.life<=0&&p.node&&p.asset==asset){slot=&p;break;}if(!slot)for(auto& p:particles)if(p.life<=0){slot=&p;break;}
 if(!slot){++dropped;return;}
 if(!slot->node||slot->asset!=asset){auto* model=prototype(asset);if(!model)return;RE::NiPointer<RE::NiObject> object(model->Clone());auto* node=object?object->AsNode():nullptr;if(!node){SKSE::log::error("APPROVED_VFX_CLONE_FAILED asset={}",asset);return;}slot->node.reset(node);slot->asset=asset;}
 slot->owner=owner->CreateRefHandle();slot->parent.reset(parent);slot->position=position;slot->velocity=velocity;slot->up=up;slot->size=size;slot->life=life;slot->age=0;slot->opacity=opacity;parent->AttachChild(slot->node.get(),true);
 auto* pc=RE::PlayerCamera::GetSingleton();pose(*slot,pc?camera(pc->cameraRoot.get()):nullptr);
}
void burst(RE::TESObjectREFR* owner,RE::NiPoint3 origin,bool cold){emit(owner,cold?Cold:Muzzle,origin,{},cold?52.f:66.f,.13f);}
void shot(RE::TESObjectREFR* owner,RE::ProjectileHandle projectile,tttd::TurretKind kind,RE::NiPoint3 origin,RE::NiPoint3 target){
 if(!owner||flights.size()>=24)return;flights.push_back({projectile,owner->CreateRefHandle(),kind,origin,target,origin});if(kind==tttd::TurretKind::LongRange||kind==tttd::TurretKind::Howitzer)burst(owner,origin,kind==tttd::TurretKind::LongRange);
}
void charge(Slot& slot,unsigned index,RE::NiPoint3 origin,bool aligned,float dt){
 if(index>=3||!(slot.kind==tttd::TurretKind::LongRange||slot.kind==tttd::TurretKind::Howitzer))return;
 if(!aligned||slot.cooldown>.6f){chargeEmit[index]=0;return;}auto owner=slot.turret.get();if(!owner)return;
 const float phase=1-std::clamp(slot.cooldown/.6f,0.f,1.f);chargeEmit[index]+=dt;shine(index,owner.get(),origin,slot.kind==tttd::TurretKind::LongRange);
 while(chargeEmit[index]>=.05f){chargeEmit[index]-=.05f;const unsigned n=++sequence;float a=float(n)*2.399963f;RE::NiPoint3 offset{std::cos(a)*38.f,noise(n*7)*12.f,std::sin(a)*38.f};const auto asset=slot.kind==tttd::TurretKind::LongRange?Cold:Warm;emit(owner.get(),asset,origin+offset,offset*(-3.f),7+phase*6,.28f);emit(owner.get(),asset,origin,{},8+phase*22,.08f);}
}
void flame(Slot& slot,unsigned index,RE::NiPoint3 origin,RE::NiPoint3 direction,float range,bool active,float dt){
 if(index>=3||!active){if(index<3)flameEmit[index]=0;return;}auto owner=slot.turret.get();if(!owner)return;direction=unit(direction);flameEmit[index]+=dt;shine(index,owner.get(),origin+direction*(range*.25f),false);
 unsigned count=0;while(flameEmit[index]>=1.f/60&&count++<6){flameEmit[index]-=1.f/60;unsigned n=++sequence;RE::NiPoint3 spread{noise(n)*.12f,noise(n*3)*.12f,noise(n*7)*.12f+.035f};auto velocity=(direction+spread)*(range/.32f);emit(owner.get(),Fire,origin,velocity,22+std::abs(noise(n*5))*14,.28f+std::abs(noise(n*9))*.09f,unit(direction+RE::NiPoint3{0,0,.35f}));if(n%4==0)emit(owner.get(),Warm,origin,velocity+RE::NiPoint3{noise(n)*80,0,70},3,.35f);}
}
void buff(Slot& slot,unsigned index,float dt){
 if(index>=3||!buffShader)return;auto owner=slot.turret.get();auto& lease=buffs[index];const bool active=owner&&slot.buff.left>0;
 if(!active||lease.owner!=slot.turret){if(lease.effect)lease.effect->finished=true;lease={};if(!active)return;}
 if(!lease.submitted){lease.owner=slot.turret;lease.submitted=true;owner->ApplyEffectShader(buffShader,-1.f,nullptr,false,false,owner->Get3D(),false);SKSE::log::info("MAINTENANCE_SURFACE_SUBMITTED owner={:08X} pixels=UNVERIFIED",owner->GetFormID());}
 if(!lease.effect&&lease.waiting<=1.5f){lease.waiting+=dt;if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachShaderEffect([&](RE::ShaderReferenceEffect* effect){if(effect&&!effect->finished&&effect->effectData==buffShader&&effect->target==lease.owner){lease.effect.reset(effect);SKSE::log::info("MAINTENANCE_SURFACE_ACQUIRED owner={:08X} pixels=UNVERIFIED",owner->GetFormID());return RE::BSContainer::ForEachResult::kStop;}return RE::BSContainer::ForEachResult::kContinue;});if(!lease.effect&&lease.waiting>1.5f)SKSE::log::warn("MAINTENANCE_SURFACE_TIMEOUT owner={:08X} pixels=UNVERIFIED",owner->GetFormID());}
}
void tick(float dt,RE::NiCamera* cam){
 for(auto& l:lights){l.retry=std::max(0.f,l.retry-dt);if(l.left>0){l.left-=dt;if(l.left<=0||!l.owner.get())stopLight(l);}}
 dt=std::min(dt,.1f);for(auto& p:particles)if(p.life>0){auto owner=p.owner.get();p.age+=dt;if(!owner||owner->IsDisabled()||!owner->Get3D()||p.age>=p.life){hide(p);continue;}p.position+=p.velocity*dt;pose(p,cam);}
 for(auto& f:flights){f.age+=dt;auto owner=f.owner.get();if(!owner){f.age=20;continue;}auto projectile=f.projectile.get();
  // Never suppress the native visible transport while its replacement failed to load.
  const auto displayAsset=f.kind==tttd::TurretKind::Howitzer?Meteor:f.kind==tttd::TurretKind::Rapid?Rapid:Ice;
  const bool displayReady=prototype(displayAsset)!=nullptr;
  if(projectile)if(auto* root=projectile->Get3D())root->SetAppCulled(displayReady);
  if(f.kind==tttd::TurretKind::Howitzer){
   if(!projectile){f.age=20;continue;}const auto position=projectile->GetPosition();const auto delta=position-f.last;const auto forward=unit(delta,unit(f.to-f.from));f.emit+=dt;
   f.emit=std::min(f.emit,.15f);if(length(delta)>1){emit(owner.get(),Meteor,position,{},83.f,.05f,forward);while(f.emit>=.025f){f.emit-=.025f;unsigned n=++sequence;auto point=position+RE::NiPoint3{noise(n)*8,noise(n*3)*8,noise(n*7)*8};emit(owner.get(),Fire,point,forward*(-60.f),24+std::abs(noise(n))*8,.33f,forward*(-1.f));if(n%2==0)emit(owner.get(),Smoke,point,RE::NiPoint3{noise(n)*15,0,25},28,.48f);if(n%3==0)emit(owner.get(),Warm,point,RE::NiPoint3{noise(n)*60,noise(n*7)*60,20},3,.4f);}f.last=position;}
  }else if(f.age<=.12f){const float duration=.10f;const auto pos=f.from+(f.to-f.from)*std::clamp(f.age/duration,0.f,1.f);emit(owner.get(),f.kind==tttd::TurretKind::Rapid?Rapid:Ice,pos,{},1.f,.055f,unit(f.to-f.from));}else f.age=20;
 }
 std::erase_if(flights,[](const auto& f){return f.age>10;});
 reportTime+=dt;if(reportTime>=5){reportTime=0;unsigned live=0;for(const auto& p:particles)live+=p.life>0;SKSE::log::info("APPROVED_VFX_STATE particles={} cap={} flights={} dropped={} pixels=UNVERIFIED",live,particles.size(),flights.size(),dropped);dropped=0;}
}
}
