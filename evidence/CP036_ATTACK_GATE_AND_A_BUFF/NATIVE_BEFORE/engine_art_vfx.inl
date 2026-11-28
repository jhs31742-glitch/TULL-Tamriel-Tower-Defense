// CP034: game-proven ARTO ownership; approved geometry animated inside each scene.
// Presentation never applies damage or changes native projectile timing.
namespace approvedVfx {
RE::TESEffectShader* buffShader{};RE::TESObjectLIGH *warmLight{},*coldLight{};
std::array<RE::BGSArtObject*,3> auraArts{};std::array<RE::BGSArtObject*,30> attackArts{};
std::array<bool,30> artResources{};
enum class Mode {Round,Meteor,Flame,Charge,Aura};
struct Lease {
 RE::NiPointer<RE::ModelReferenceEffect> effect;RE::ObjectRefHandle owner;RE::ProjectileHandle projectile;
 RE::BGSArtObject* form{};Mode mode{};RE::NiPoint3 position{},direction{0,1,0},from{},to{};
 float wait{},visibleAge{},refresh{},span{1},progress{},tailAge{},duration{.12f};
 bool active{},cancelled{},posed{},cold{},released{},ended{};
 std::unordered_map<std::string,RE::NiAVObject*> nodes;tttd::VisualTrail trail;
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
void clear(){for(auto& s:leases)cancel(s);for(auto& s:lights)stopLight(s);}
void retireOwner(RE::ObjectRefHandle owner){for(auto& s:leases)if(s.owner==owner)cancel(s);for(auto& s:lights)if(s.owner==owner)stopLight(s);}
void submit(RE::PlayerCharacter* p,RE::BGSArtObject* art){
 using Fn=void(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);
 static REL::Relocation<Fn> apply{REL::RelocationID(22289,22769)};apply(p,art,2.f,nullptr,false,false,p->Get3D(false),false);
}
void request(unsigned i,RE::ObjectRefHandle owner,Mode mode,RE::NiPoint3 point,RE::NiPoint3 direction,float span){
 if(i>=leases.size())return;auto& s=leases[i];auto* form=i<30?attackArts[i]:auraArts[i-30];auto* player=RE::PlayerCharacter::GetSingleton();
 if(!form||!player||!player->Get3D(false)||(i<30&&!artResources[i]))return;if(s.active&&(s.owner!=owner||s.mode!=mode)){cancel(s);return;}if(s.cancelled)return;
 if(!s.active){s={};s.active=true;s.owner=owner;s.mode=mode;s.form=form;submit(player,form);
  SKSE::log::info("ART_REQUEST slot={} form={:08X} mode={} owner={:08X} returnStatus=DISCARDED",i,form->GetFormID(),unsigned(mode),owner.get()?owner.get()->GetFormID():0);}
 const float n=length(direction);s.position=point;s.direction=n>.001f?direction*(1/n):RE::NiPoint3{0,1,0};s.span=std::max(1.f,span);s.refresh=.2f;
}
void buff(Slot& slot,unsigned i,float){if(i>=3)return;if(slot.buff.left<=0){cancel(leases[30+i]);return;}auto t=slot.turret.get();if(t)request(30+i,slot.turret,Mode::Aura,t->GetPosition(),{0,1,0},1);}
void charge(Slot& slot,unsigned i,RE::NiPoint3 point,bool active,float){
 if(i>=3)return;auto& s=leases[27+i];if(s.released)return;if(!active||!slot.charged||slot.cooldown>.6f){cancel(s);return;}
 const bool cold=slot.kind==tttd::TurretKind::LongRange;
 request(27+i,slot.turret,Mode::Charge,point,{0,1,0},1);if(s.active){s.cold=cold;s.progress=std::clamp(1.f-slot.cooldown/.6f,0.f,1.f);shine(i,slot.turret,point,cold);}
}
void flame(Slot& slot,unsigned i,RE::NiPoint3 point,RE::NiPoint3 direction,float range,bool active,float){if(i>=3)return;if(!active){cancel(leases[24+i]);return;}request(24+i,slot.turret,Mode::Flame,point,direction,range);shine(i,slot.turret,point+leases[24+i].direction*75.f,false);}
void shot(RE::TESObjectREFR* owner,RE::ProjectileHandle projectile,tttd::TurretKind kind,RE::NiPoint3 from,RE::NiPoint3 to){
 if(!owner||kind==tttd::TurretKind::Heavy)return;
 for(unsigned i=27;i<30;++i){auto& s=leases[i];if(s.active&&s.owner==owner->CreateRefHandle()&&!s.cancelled){s.released=true;s.tailAge=0;}}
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
bool pose(Lease& s,RE::NiCamera* cam){
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);auto* axis=node(s,"AS_CirclePose");if(!axis||!axis->parent)return false;
 RE::NiTransform desired;desired.translate=s.position;desired.rotate.MakeZRotation(0.f);desired.scale=s.mode==Mode::Aura?1.7f:1.f;auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;root->Update(update);
 if(s.mode==Mode::Round){float f=std::clamp(s.visibleAge/s.duration,0.f,1.f);part(s,"Core",s.from+(s.to-s.from)*f,s.direction,s.cold?1.05f:.8f,1,1,cam,false);
  if(s.cold)part(s,"Release",s.from,{0,0,1},70,70,std::max(0.f,1-s.visibleAge/.06f),cam);
 }else if(s.mode==Mode::Charge){float p=s.progress,release=s.released?std::max(0.f,1-s.tailAge/.12f):0;
  const std::string prefix=s.cold?"":"Warm",other=s.cold?"Warm":"";
  alpha(node(s,other+"Core"),0);alpha(node(s,other+"Release"),0);
  part(s,prefix+"Core",s.position,{0,0,1},10+48*p*p,10+48*p*p,s.released?release:.45f+.55f*p,cam);part(s,prefix+"Release",s.position,{0,0,1},70+100*(1-release),70+100*(1-release),release,cam);
  for(unsigned i=0;i<18;++i){alpha(node(s,other+label("Gather",i)),0);float f=std::fmod(i/18.f+s.wait*1.7f,1.f),a=i*2.399963f+s.wait*5,r=55*(1-f)+3;auto point=s.position+RE::NiPoint3{std::cos(a)*r,std::sin(a)*r*.3f,std::sin(a+.5f)*r};part(s,prefix+label("Gather",i),point,{0,0,1},7+9*p,7+9*p,s.released?0:.85f,cam);}
 }else if(s.mode==Mode::Flame){auto right=unit(cross(s.direction,{0,0,1}),{1,0,0});part(s,"Core",s.position+s.direction*18,{0,0,1},65,65,1,cam);
  for(unsigned i=0;i<40;++i){float f=std::fmod(i/40.f+s.visibleAge/.34f,1.f),a=i*2.399963f+s.visibleAge*9;auto point=s.position+s.direction*(s.span*f)+right*(std::sin(a)*(5+42*f))+RE::NiPoint3{0,0,24*f+std::cos(a)*23*f};float fade=s.visibleAge>=f*.34f?std::min(1.f,f*12)*std::min(1.f,(1-f)*6):0,size=22+38*f;part(s,label("Fire",i),point,unit(s.direction+RE::NiPoint3{0,0,.3f}),size,size*2.1f,fade,cam);}
  for(unsigned i=0;i<12;++i){float f=std::fmod(i/12.f+s.visibleAge/.45f,1.f),a=i*2.399963f;part(s,label("Spark",i),s.position+s.direction*(s.span*f)+right*(std::sin(a)*f*50)+RE::NiPoint3{0,0,50*f},unit(s.direction+RE::NiPoint3{0,0,.4f}),3,12,1-f,cam);}
 }else if(s.mode==Mode::Meteor){part(s,"Core",s.position,s.direction,85,1,s.ended?0:1,cam,false);
  for(unsigned i=0;i<14;++i){float a=i*2.399963f+s.visibleAge*9;part(s,label("Head",i),s.position+RE::NiPoint3{std::cos(a)*12,0,std::sin(a)*12},s.direction*(-1),24,44,s.ended?0:.95f,cam);}
  for(unsigned i=0;i<32;++i){float age=.025f+i/31.f*.35f;auto p=past(s,age);float a=i*2.399963f+s.visibleAge*4;part(s,label("Wake",i),p.value_or(s.position)+RE::NiPoint3{std::cos(a)*age*28,0,std::sin(a)*age*28},s.direction*(-1),30-age*32,50-age*50,p?(1-age/.43f)*std::max(0.f,1-s.tailAge/.43f):0,cam);}
  for(unsigned i=0;i<12;++i){float age=.1f+i/11.f*.4f;auto p=past(s,age);part(s,label("Smoke",i),p.value_or(s.position)+RE::NiPoint3{std::sin(i*2.4f)*age*60,0,age*60},{0,0,1},35+age*100,40+age*90,p?.5f*(1-age/.6f)*std::max(0.f,1-s.tailAge/.5f):0,cam);}
  for(unsigned i=0;i<14;++i){float age=.02f+i/13.f*.38f;auto p=past(s,age);part(s,label("Spark",i),p.value_or(s.position)+RE::NiPoint3{std::sin(i*2.4f)*age*90,0,std::cos(i*2.4f)*age*90},s.direction*(-1),3,10,p?(1-age/.45f)*std::max(0.f,1-s.tailAge/.45f):0,cam);}
 }
 root->Update(update);root->UpdateWorldBound();return true;
}
void tick(float dt,RE::NiCamera* cam){
 if(!std::isfinite(dt)||dt<=0)return;dt=std::min(dt,.1f);auto* p=RE::PlayerCharacter::GetSingleton();if(!p)return;
 for(auto& s:lights){s.retry=std::max(0.f,s.retry-dt);s.left-=dt;if(s.owner&&(!s.owner.get()||s.left<=0))stopLight(s);}
 bool pending=false;for(auto& s:leases)if(s.active){s.wait+=dt;s.refresh-=dt;if(!s.effect&&s.wait<2.2f)pending=true;}
 if(pending)if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){if(!effect||effect->finished||effect->target.get().get()!=p)return RE::BSContainer::ForEachResult::kContinue;
  for(auto& s:leases)if(s.active&&!s.effect&&s.form==effect->artObject){s.effect.reset(effect);SKSE::log::info("ART_EFFECT slot={} cancelled={} has3D={}",&s-leases.data(),s.cancelled,effect->Get3D()!=nullptr);if(s.cancelled)effect->finished=true;break;}return RE::BSContainer::ForEachResult::kContinue;});
 for(auto& s:leases)if(s.active){const auto i=unsigned(&s-leases.data());if(s.cancelled){if(s.effect||s.wait>=2.2f)finish(s);continue;}if(!s.owner.get()||(s.effect&&s.effect->finished)){cancel(s);continue;}
  if(s.mode==Mode::Charge&&s.released){s.tailAge+=dt;if(s.tailAge>.12f){cancel(s);continue;}}else if((s.mode==Mode::Aura||s.mode==Mode::Charge||s.mode==Mode::Flame)&&s.refresh<=0){cancel(s);continue;}
  if(s.mode==Mode::Meteor){auto projectile=s.projectile.get();if(!projectile){s.ended=true;s.tailAge+=dt;if(s.tailAge>.5f){cancel(s);continue;}}else{auto* model=projectile->Get3D();s.position=model?model->world.translate:projectile->GetPosition();s.direction=unit(projectile->GetProjectileRuntimeData().linearVelocity,s.direction);history(s,s.position);}}
  if(!s.effect||!s.effect->Get3D()){if(s.wait>=1.8f){SKSE::log::warn("ART_TIMEOUT slot={} model={}",i,s.form?s.form->GetModel():"null");cancel(s);}continue;}s.effect->lifetime=s.effect->age+2.f;
  if(!pose(s,cam)){if(s.wait>=1.8f){SKSE::log::warn("ART_POSE_TIMEOUT slot={}",i);cancel(s);}continue;}if(!s.posed){s.posed=true;SKSE::log::info("ART_FIRST_POSE slot={} wait={} model={} pixels=UNVERIFIED",i,s.wait,s.form->GetModel());}s.visibleAge+=dt;if(s.mode==Mode::Round&&s.visibleAge>s.duration)finish(s);
 }
}
void resolve(RE::TESDataHandler* data){
 std::unordered_map<std::string,bool> checked;
 for(unsigned i=0;i<attackArts.size();++i){auto* form=data->LookupForm<RE::BGSArtObject>(0x832+i,plugin);attackArts[i]=form;if(!form)continue;
  const std::string expected=i<8?"TTTD\\CP035\\Rapid.nif":i<16?"TTTD\\CP035\\Ice.nif":i<24?"TTTD\\CP035\\Meteor.nif":i<27?"TTTD\\CP035\\Flame.nif":"TTTD\\CP035\\Charge.nif";
  const char* model=form->GetModel();if(!model||expected!=model){SKSE::log::error("ART_MODEL_RECORD_MISMATCH slot={} expected={} actual={}",i,expected,model?model:"null");continue;}
  const std::string path=std::string("meshes\\")+model;auto found=checked.find(path);if(found!=checked.end()){artResources[i]=found->second;continue;}
  RE::NiPointer<RE::NiNode> prototype;RE::BSModelDB::DBTraits::ArgsType args{};auto result=RE::BSModelDB::Demand(path.c_str(),prototype,args);
  const bool ready=result==RE::BSResource::ErrorCode::kNone&&prototype&&prototype->GetObjectByName("AS_CirclePose");checked.emplace(path,ready);artResources[i]=ready;
  RE::BSResourceNiBinaryStream stream(path.c_str());std::uint64_t hash=14695981039346656037ull;unsigned bytes=0;std::array<unsigned char,4096> buffer{};
  for(unsigned block=0;block<128;++block){auto prior=stream.tell();bool full=stream.read(buffer.data(),unsigned(buffer.size()));unsigned count=std::min<unsigned>(stream.tell()-prior,unsigned(buffer.size()));for(unsigned k=0;k<count;++k){hash^=buffer[k];hash*=1099511628211ull;}bytes+=count;if(!full)break;}
  SKSE::log::info("ART_MODEL_PROBE_TOAM path={} error={} root={} pose={} bytes={} fnv64={:016X} streamError={} pixels=UNVERIFIED",path,int(result),bool(prototype),ready,bytes,hash,int(stream.lastError));
 }
 SKSE::log::info("ART_FORMS_CP035 forms={} resources={} runtime=UNVERIFIED",std::all_of(attackArts.begin(),attackArts.end(),[](auto* f){return f!=nullptr;}),std::all_of(artResources.begin(),artResources.end(),[](bool v){return v;}));
}
}
