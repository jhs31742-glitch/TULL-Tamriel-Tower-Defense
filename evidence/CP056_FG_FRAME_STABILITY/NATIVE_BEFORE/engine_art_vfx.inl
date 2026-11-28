// CP037: use the exact CP031 TOAM/vanilla models proven ready in the user's log.
// Presentation never applies damage or changes native projectile timing.
namespace approvedVfx {
RE::TESEffectShader* buffShader{};RE::TESObjectLIGH *warmLight{},*coldLight{};
std::array<RE::BGSArtObject*,3> auraArts{};std::array<RE::BGSArtObject*,30> attackArts{};
enum class Mode {Round,Meteor,Flame,Charge,Aura};
struct Lease {
 RE::NiPointer<RE::ModelReferenceEffect> effect;RE::ObjectRefHandle owner;RE::ProjectileHandle projectile;
 RE::BGSArtObject* form{};Mode mode{};RE::NiPoint3 position{},direction{0,1,0},from{},to{};
 float wait{},visibleAge{},refresh{},span{1},progress{},tailAge{},duration{.12f};
 bool active{},cancelled{},posed{},cold{},released{},ended{},suspended{};
 std::unordered_map<std::string,RE::NiAVObject*> nodes;tttd::VisualTrail trail;artMaterials::State materials;chargeSurface::State chargeSurface;flameSurface::State flameSurface;
};
std::array<Lease,33> leases{};
struct LightLease {RE::ObjectRefHandle owner,reference;float left{},retry{};bool cold{};};std::array<LightLease,3> lights{};
void stopLight(LightLease& s){if(auto p=s.reference.get()){p->Disable();p->SetDelete(true);}s={};}
void shine(unsigned i,RE::ObjectRefHandle owner,RE::NiPoint3 point,bool cold){
 if(i>=3)return;auto& s=lights[i];if(s.owner!=owner||s.cold!=cold)stopLight(s);s.owner=owner;s.cold=cold;s.left=.18f;
 auto p=s.reference.get();if(!p&&s.retry<=0){s.retry=.5f;auto t=owner.get();auto* base=cold?coldLight:warmLight;if(!t||!base)return;
  auto placed=t->PlaceObjectAtMe(base,false);if(placed){placed->SetActivationBlocked(true);s.reference=placed->CreateRefHandle();p=s.reference.get();}}
 if(p){p->SetPosition(point);p->Update3DPosition(true);}
}
void finish(Lease& s){if(s.effect)s.effect->finished=true;s={};}
void cancel(Lease& s){if(s.effect)finish(s);else if(s.active)s.cancelled=true;}
void clear(){for(auto& s:leases)cancel(s);for(auto& s:lights)stopLight(s);maintenanceA::clear();}
void retireOwner(RE::ObjectRefHandle owner){for(auto& s:leases)if(s.owner==owner)cancel(s);for(auto& s:lights)if(s.owner==owner)stopLight(s);maintenanceA::retire(owner);}
void submit(RE::PlayerCharacter* p,RE::BGSArtObject* art){
 using Fn=void(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);
 static REL::Relocation<Fn> apply{REL::RelocationID(22289,22769)};apply(p,art,2.f,nullptr,false,false,p->Get3D(false),false);
}
void request(unsigned i,RE::ObjectRefHandle owner,Mode mode,RE::NiPoint3 point,RE::NiPoint3 direction,float span){
 if(i>=leases.size())return;auto& s=leases[i];auto* form=i<30?attackArts[i]:auraArts[i-30];auto* player=RE::PlayerCharacter::GetSingleton();
 if(!form||!player||!player->Get3D(false))return;if(s.active&&(s.owner!=owner||s.mode!=mode)){cancel(s);return;}if(s.cancelled)return;
 if(!s.active){s={};s.active=true;s.owner=owner;s.mode=mode;s.form=form;submit(player,form);
  SKSE::log::info("ART_REQUEST slot={} form={:08X} mode={} owner={:08X} returnStatus=DISCARDED",i,form->GetFormID(),unsigned(mode),owner.get()?owner.get()->GetFormID():0);}
 const float n=length(direction);s.position=point;s.direction=n>.001f?direction*(1/n):RE::NiPoint3{0,1,0};s.span=std::max(1.f,span);s.refresh=.2f;
}
void buff(Slot& slot,unsigned i,float dt){maintenanceA::buff(slot,i,dt);}
void charge(Slot& slot,unsigned i,RE::NiPoint3 point,RE::NiPoint3 direction,bool active,float){
 if(i>=3)return;auto& s=leases[27+i];if(!active||!slot.charged||slot.cooldown>.6f){if(!s.released)s.suspended=true;return;}if(s.released&&!s.suspended)return;
 const bool cold=slot.kind==tttd::TurretKind::LongRange;
 request(27+i,slot.turret,Mode::Charge,point,direction,1);if(s.active){s.suspended=false;s.released=false;s.cold=cold;s.progress=std::clamp(1.f-slot.cooldown/.6f,0.f,1.f);shine(i,slot.turret,point,cold);}
}
void flame(Slot& slot,unsigned i,RE::NiPoint3 point,RE::NiPoint3 direction,float range,bool active,float){if(i>=3)return;if(!active){cancel(leases[24+i]);return;}request(24+i,slot.turret,Mode::Flame,point,direction,range);shine(i,slot.turret,point+leases[24+i].direction*75.f,false);}
void shot(RE::TESObjectREFR* owner,RE::ProjectileHandle projectile,tttd::TurretKind kind,RE::NiPoint3 from,RE::NiPoint3 to){
 if(!owner||kind==tttd::TurretKind::Heavy)return;
 for(unsigned i=27;i<30;++i){auto& s=leases[i];if(s.active&&s.owner==owner->CreateRefHandle()&&!s.cancelled){s.released=true;s.tailAge=0;}}
 // The missile now owns its fireball model and all attached effects. An ARTO on
 // the player must never be a second, independently moving copy of this shot.
 if(kind==tttd::TurretKind::Howitzer)return;
 const unsigned begin=kind==tttd::TurretKind::Rapid?0:kind==tttd::TurretKind::LongRange?8:16;
 for(unsigned i=begin;i<begin+8;++i)if(!leases[i].active){request(i,owner->CreateRefHandle(),kind==tttd::TurretKind::Howitzer?Mode::Meteor:Mode::Round,from,to-from,length(to-from));
  auto& s=leases[i];s.projectile=projectile;s.from=from;s.to=to;s.cold=kind==tttd::TurretKind::LongRange;s.duration=std::clamp(length(to-from)/6500.f,.08f,.14f);return;}
 SKSE::log::warn("ART_SHOT_CAP kind={} limit=8",unsigned(kind));
}
void alpha(RE::NiAVObject* n,float value){if(!n)return;n->fadeAmount=value;n->SetAppCulled(value<=0);if(auto* node=n->AsNode())for(auto& c:node->GetChildren())if(c)alpha(c.get(),value);}
RE::NiPoint3 unit(RE::NiPoint3 v,RE::NiPoint3 fallback={0,1,0}){float n=length(v);return n>.001f?v*(1/n):fallback;}
RE::NiPoint3 cross(RE::NiPoint3 a,RE::NiPoint3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
RE::NiMatrix3 frame(RE::NiPoint3 y,RE::NiPoint3 up={0,0,1}){y=unit(y);auto x=unit(cross(y,up),{1,0,0});auto z=unit(cross(x,y),{0,0,1});RE::NiMatrix3 m;
 const float a[3]{x.x,x.y,x.z},b[3]{y.x,y.y,y.z},c[3]{z.x,z.y,z.z};for(int r=0;r<3;r++){m.entry[r][0]=a[r];m.entry[r][1]=b[r];m.entry[r][2]=c[r];}return m;}
RE::NiAVObject* node(Lease& s,const std::string& name){auto found=s.nodes.find(name);if(found!=s.nodes.end())return found->second;auto* root=s.effect?s.effect->Get3D():nullptr;auto* n=root?root->GetObjectByName(name.c_str()):nullptr;s.nodes[name]=n;return n;}
void part(Lease& s,const std::string& name,RE::NiPoint3 point,RE::NiPoint3 direction,float width,float height,float opacity,RE::NiCamera* cam,bool card=true){
 auto* n=node(s,name);if(!n||!n->parent)return;auto rotation=card?frame(cam?cam->world.translate-point:RE::NiPoint3{0,-1,0},direction):frame(direction);
 if(card)for(int r=0;r<3;r++){rotation.entry[r][0]*=width;rotation.entry[r][2]*=height;}
 RE::NiTransform desired;desired.translate=point;desired.rotate=rotation;desired.scale=card?1.f:width;auto local=tttd::artLocalPose(n->parent->world,desired);
 if(!local){alpha(n,0);return;}n->local=*local;alpha(n,std::clamp(opacity,0.f,1.f));
}
std::string label(const char* prefix,unsigned i){return std::format("{}{:02}",prefix,i);}
void history(Lease& s,RE::NiPoint3 point){s.trail.push(point,s.wait);}
std::optional<RE::NiPoint3> past(const Lease& s,float age){return s.trail.at(s.wait-age);}
// F-G: individually animated fire patches expand in a cone. The visible
// source mesh/GPU data is reused; no dependence on the non-emitting NiPSys.
bool poseFlameFG(Lease& s,RE::NiCamera* cam){
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root||!flameSurface::prepare(s.flameSurface,s.effect.get()))return false;
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);
 auto* axis=node(s,"AS_BeamAxis");if(!axis||!axis->parent)return false;
 RE::NiTransform desired;desired.translate=s.position;desired.rotate=frame(s.direction);desired.scale=1;
 auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;
 alpha(root,1);alpha(node(s,"BrightGlowMesh01"),0);root->Update(update);
 for(unsigned i=0;i<s.flameSurface.cards.size();++i){
  const auto sample=tttd::flameVisual::sample(i,s.visibleAge,s.span);auto& card=s.flameSurface.cards[i];auto* mesh=card.geometry.get();
  const auto center=s.position+desired.rotate*RE::NiPoint3{sample.x,sample.y,sample.z};
  const auto normal=unit(cam?cam->world.translate-center:RE::NiPoint3{0,-1,0});const auto right=unit(cross(s.direction,normal),{1,0,0}),up=unit(cross(normal,right),{0,0,1});
  const float c=std::cos(sample.roll),sn=std::sin(sample.roll);const auto x=(right*c+up*sn)*(sample.width/52.746422f),y=(up*c-right*sn)*(sample.height/45.135578f);
  RE::NiTransform sprite;sprite.scale=std::max({sample.width/52.746422f,sample.height/45.135578f,.001f});for(unsigned row=0;row<3;++row){sprite.rotate.entry[row][0]=std::array{x.x,x.y,x.z}[row]/sprite.scale;sprite.rotate.entry[row][1]=std::array{y.x,y.y,y.z}[row]/sprite.scale;sprite.rotate.entry[row][2]=std::array{normal.x,normal.y,normal.z}[row]*.01f/sprite.scale;}
  sprite.translate=center-(sprite.rotate*RE::NiPoint3{0,0,-.7872294f})*sprite.scale;auto pose=tttd::artLocalPose(s.flameSurface.holder->world,sprite);
  if(!pose){alpha(mesh,0);continue;}mesh->local=*pose;alpha(mesh,sample.opacity>0?1.f:0.f);
  auto* mat=static_cast<RE::BSEffectShaderProperty*>(card.property.get())->GetMaterial();mat->baseColor.alpha=sample.opacity;
  if(i<tttd::flameVisual::fireCount){mat->texCoordScale[0]={.125f-1.f/2048,.25f-1.f/1024};mat->texCoordOffset[0]={float(sample.frame%8)*.125f+.5f/2048,float(sample.frame/8)*.25f+.5f/1024};}
 }
 root->Update(update);root->UpdateWorldBound();
 if(s.visibleAge>=.15f&&!s.flameSurface.sampled){s.flameSurface.sampled=true;unsigned nonzero=0;for(auto& card:s.flameSurface.cards)if(static_cast<RE::BSEffectShaderProperty*>(card.property.get())->GetMaterial()->baseColor.alpha>0)++nonzero;SKSE::log::info("FG_DRAW_STATE owner={:08X} age={} cards={} nonzeroOpacity={} holderAttached={} pixels=UNVERIFIED",s.owner.get()?s.owner.get()->GetFormID():0,s.visibleAge,s.flameSurface.cards.size(),nonzero,s.flameSurface.holder->parent==axis);}
 if(!s.posed)SKSE::log::info("FG_INSTANCE_COMMITTED cards={} attached={} sourceHiddenRequested={} elapsed={} pixels=UNVERIFIED",s.flameSurface.cards.size(),s.flameSurface.holder->parent==axis,true,s.visibleAge);
 return true;
}
bool pose(Lease& s,RE::NiCamera* cam){
 if(s.mode==Mode::Flame)return poseFlameFG(s,cam);
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;if(s.mode==Mode::Charge&&!chargeSurface::prepare(s.chargeSurface,s.effect.get(),s.cold?1u:0u)){alpha(root,0);return false;}RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);auto* axis=node(s,s.mode==Mode::Meteor?"AS_CirclePose":"AS_BeamAxis");if(!axis||!axis->parent)return false;
 RE::NiTransform desired;desired.translate=s.position;desired.rotate=frame(s.direction);desired.scale=1.f;
 if(s.mode==Mode::Round){auto pulse=tttd::pulsePose(s.span,s.visibleAge,s.duration,s.cold);desired.translate=s.from+s.direction*pulse.travel;
  for(int r=0;r<3;r++){desired.rotate.entry[r][0]*=s.cold?1.f:.45f;desired.rotate.entry[r][1]*=pulse.length/512.f;desired.rotate.entry[r][2]*=s.cold?1.f:.45f;}
 }else if(s.mode==Mode::Charge){
  // Core, two independent guide planes, and a restrained glow. Keep the exact
  // successful Beam path and GPU buffers; only private instance transforms/materials change.
  desired.translate=s.position+s.direction*6.f;desired.scale=.8f+.2f*std::clamp(s.progress,0.f,1.f);
 }
 else if(s.mode==Mode::Meteor){desired.scale=.9f;}
 auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;
 if(s.mode==Mode::Charge){
  constexpr std::array radii{.416f,1.04f,1.6f,1.92f},diameters{14.f,22.f,32.f,40.f};
  const float progress=std::clamp(s.progress,0.f,1.f);
  for(unsigned k=0;k<4;++k)if(auto* mesh=node(s,chargeSurface::layers[k])){
   const float angle=k==1?progress*.6f:k==2?-progress*.4f:0.f,c=std::cos(angle),sn=std::sin(angle),diam=diameters[k];
   mesh->local.scale=1.f;mesh->local.translate={diam*.5f*sn,std::array{15.f,5.f+4.f*(1-progress),-2.f+4.f*(1-progress),7.f}[k],-diam*.5f*c};
   for(auto& row:mesh->local.rotate.entry)for(auto& v:row)v=0;
   mesh->local.rotate.entry[0][0]=diam/(2*radii[k])*c;mesh->local.rotate.entry[2][0]=diam/(2*radii[k])*sn;
   mesh->local.rotate.entry[0][1]=-diam/512.f*sn;mesh->local.rotate.entry[2][1]=diam/512.f*c;mesh->local.rotate.entry[1][2]=.0001f/radii[k];
   if(k==0&&cam){const auto center=s.position+s.direction*(6.f+15.f*desired.scale);mesh->local.rotate=(desired.rotate.Transpose()*frame(cam->world.translate-center))*mesh->local.rotate;mesh->local.translate=RE::NiPoint3{0,15.f,0}-mesh->local.rotate*RE::NiPoint3{0,256.f,0};}

  }
 }
 if(s.mode==Mode::Charge)for(auto& entry:s.chargeSurface.materials)if(entry.geometry->GetGeometryRuntimeData().shaderProperty.get()==entry.replacement.get()){
  auto* material=static_cast<RE::BSEffectShaderProperty*>(entry.replacement.get())->GetMaterial();const bool core=entry.geometry->name==chargeSurface::layers[0];material->baseColorScale=(core?3.4f:1.8f)*(.3f+.7f*std::clamp(s.progress,0.f,1.f));
 }
 float opacity=1.f;if(s.mode==Mode::Charge&&s.suspended)opacity=0;else if(s.mode==Mode::Charge&&s.released)opacity=std::max(0.f,1-s.tailAge/.12f);if(s.mode==Mode::Meteor&&s.ended)opacity=std::max(0.f,1-s.tailAge/.5f);
 alpha(root,opacity);
 // Suppress the original fireball's long authored strips, not its native particles.
 // ChargeRing has no travelling strip or fireball particle emitter.
 if(s.mode==Mode::Meteor){alpha(node(s,"FlameSide:0"),0);alpha(node(s,"Cylinder02:0"),0);}
 RE::NiColor color=s.cold?RE::NiColor{.24f,.72f,1.f}:RE::NiColor{1.f,.52f,.09f};
 if(s.mode!=Mode::Flame&&s.mode!=Mode::Charge)artMaterials::apply(s.materials,s.effect.get(),color,s.mode==Mode::Meteor?2.5f:1.5f,unsigned(&s-leases.data()));
 root->Update(update);root->UpdateWorldBound();return true;
}
void tick(float dt,RE::NiCamera* cam){
 if(!std::isfinite(dt)||dt<=0)return;dt=std::min(dt,.1f);auto* p=RE::PlayerCharacter::GetSingleton();if(!p)return;
 for(auto& s:lights){s.retry=std::max(0.f,s.retry-dt);s.left-=dt;if(s.owner&&(!s.owner.get()||s.left<=0))stopLight(s);}
 bool pending=false;for(auto& s:leases)if(s.active){s.wait+=dt;s.refresh-=dt;if(!s.effect&&s.wait<(s.mode==Mode::Charge?8.f:2.2f))pending=true;}
 if(pending)if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){if(!effect||effect->finished||effect->target.get().get()!=p)return RE::BSContainer::ForEachResult::kContinue;
  for(auto& s:leases)if(s.active&&!s.effect&&s.form==effect->artObject){s.effect.reset(effect);SKSE::log::info("ART_EFFECT slot={} cancelled={} has3D={}",&s-leases.data(),s.cancelled,effect->Get3D()!=nullptr);if(s.cancelled)effect->finished=true;break;}return RE::BSContainer::ForEachResult::kContinue;});
 for(auto& s:leases)if(s.active){const auto i=unsigned(&s-leases.data());if(s.cancelled){if(s.effect||s.wait>=2.2f)finish(s);continue;}if(!s.owner.get()||(s.effect&&s.effect->finished)){cancel(s);continue;}
  if(s.mode==Mode::Charge){if(s.released){s.tailAge+=dt;if(s.tailAge>.12f)s.suspended=true;}else if(s.refresh<=0)s.suspended=true;}else if(s.mode==Mode::Flame&&s.refresh<=0){cancel(s);continue;}else if(s.mode==Mode::Aura&&s.refresh<=0){cancel(s);continue;}
  // Keep the charge instance alive while hidden. Loading is independent of the
  // 0.6-second charge window; never repeatedly cancel a cold clone before ready.
  if(s.effect)s.effect->lifetime=s.effect->age+2.f;
  if(s.mode==Mode::Meteor){auto projectile=s.projectile.get();if(!projectile){s.ended=true;s.tailAge+=dt;if(s.tailAge>.5f){cancel(s);continue;}}else{auto* model=projectile->Get3D();s.position=model?model->world.translate:projectile->GetPosition();s.direction=unit(projectile->GetProjectileRuntimeData().linearVelocity,s.direction);history(s,s.position);}}
  if(!s.effect||!s.effect->Get3D()){if(s.wait>=(s.mode==Mode::Charge?8.f:1.8f)){SKSE::log::warn("ART_TIMEOUT slot={} model={}",i,s.form?s.form->GetModel():"null");cancel(s);}continue;}s.effect->lifetime=s.effect->age+2.f;
  if(!pose(s,cam)){if(s.wait>=(s.mode==Mode::Charge?8.f:1.8f)){SKSE::log::warn("ART_POSE_TIMEOUT slot={}",i);cancel(s);}continue;}if(!s.posed){s.posed=true;SKSE::log::info("ART_FIRST_POSE slot={} wait={} model={} pixels=UNVERIFIED",i,s.wait,s.form->GetModel());if(s.mode==Mode::Flame)SKSE::log::info("FLAME_FG_SPRITES_POSE slot={} span={} owner={:08X} style=FG fire=40 haze=8 cylinder09=DETACHED",i,s.span,s.owner.get()?s.owner.get()->GetFormID():0);if(s.mode==Mode::Charge)SKSE::log::info("CHARGE_RING_POSE slot={} owner={:08X} progress={} axis={},{},{} muzzle={},{},{}",i,s.owner.get()?s.owner.get()->GetFormID():0,s.progress,s.direction.x,s.direction.y,s.direction.z,s.position.x,s.position.y,s.position.z);}s.visibleAge+=dt;if(s.mode==Mode::Round&&s.visibleAge>s.duration)finish(s);
 }
}
void resolve(RE::TESDataHandler* data){
 std::unordered_map<std::string,bool> checked;
 for(unsigned i=0;i<attackArts.size();++i){auto* form=data->LookupForm<RE::BGSArtObject>(0x832+i,plugin);attackArts[i]=form;if(!form)continue;
  const std::string expected=i<16?"TTTD\\CP031\\Beam.nif":i<24?"TTTD\\CP031\\Meteor.nif":i<27?"TTTD\\CP031\\Flame.nif":"TTTD\\CP031\\Beam.nif";
  const char* model=form->GetModel();if(!model||expected!=model){SKSE::log::error("ART_MODEL_RECORD_MISMATCH slot={} expected={} actual={}",i,expected,model?model:"null");attackArts[i]=nullptr;continue;}
  const std::string path=std::string("meshes\\")+model;if(checked.contains(path))continue;checked.emplace(path,true);
  RE::BSResourceNiBinaryStream stream(path.c_str());std::uint64_t hash=14695981039346656037ull;unsigned bytes=0;std::array<unsigned char,4096> buffer{};
  for(unsigned block=0;block<128;++block){auto prior=stream.tell();bool full=stream.read(buffer.data(),unsigned(buffer.size()));unsigned count=std::min<unsigned>(stream.tell()-prior,unsigned(buffer.size()));for(unsigned k=0;k<count;++k){hash^=buffer[k];hash*=1099511628211ull;}bytes+=count;if(!full)break;}
  SKSE::log::info("ART_RESOURCE_BYTES path={} bytes={} fnv64={:016X} streamError={} modelDemand=NOT_CALLED blocking=false pixels=UNVERIFIED",path,bytes,hash,int(stream.lastError));
 }
 SKSE::log::info("ART_FORMS_CP046 forms={} charge=PROVEN_PATH_INSTANCE_RING meteor=NATIVE_PROJECTILE probeBlocking=false runtime=UNVERIFIED",std::all_of(attackArts.begin(),attackArts.end(),[](auto* f){return f!=nullptr;}));
}
}
