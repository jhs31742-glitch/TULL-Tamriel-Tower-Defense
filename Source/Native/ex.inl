// SF14
#include "ex_assembly.hpp"
namespace ex {
using V=RE::NiPoint3;using M=RE::NiMatrix3;
RE::NiPointer<RE::ModelReferenceEffect> effect;
RE::TESWorldSpace* summonedWorld{};
V anchor{},home{};M basis;float heading{},pending{},age{},active{},exitTime{},scan{},provocation{},hp{};
bool online{},departing{},request{},armed{};
constexpr float radius=4500.f,mainRange=5500.f,starRange=5000.f,arrival=6.f,departure=4.f;
struct Mount{RE::ActorHandle target;float az{},el{},delay{},heat{},trail{};V start{},end{};};
std::array<Mount,15> mounts{};
struct Light{RE::NiPointer<RE::BSGeometry> geo;RE::NiPointer<RE::BSLightingShaderProperty> prop;float base{},opacity{};int wave{-1},beam{-1},gate{-1},section{-1},dust{-1};bool core{},arc{},glass{},cutout{};};
std::vector<Light> lights;
auto form(){auto* db=RE::TESDataHandler::GetSingleton();return db?db->LookupForm<RE::BGSArtObject>(0x8B4,plugin):nullptr;}
RE::BSSoundHandle score,charging,horn,hornDepth;
void silence(RE::BSSoundHandle& h){if(h.soundID!=RE::BSSoundHandle::kInvalidID)h.Stop();h=RE::BSSoundHandle{};}
void startTrack(unsigned key,RE::BSSoundHandle& h){
 silence(h);auto* data=RE::TESDataHandler::GetSingleton();auto* m=RE::BSAudioManager::GetSingleton();
 auto* s=data?data->LookupForm<RE::BGSSoundDescriptorForm>(key,plugin):nullptr;
 if(m&&s&&s->soundDescriptor&&m->GetSoundHandle(h,s->soundDescriptor)){h.SetVolume(.88f*panelSettings.interfaceVolume/100.f);h.Play();SKSE::log::info("EX_AUDIO key={}",key);}
}
void cue(unsigned key){
 auto* data=RE::TESDataHandler::GetSingleton();auto* m=RE::BSAudioManager::GetSingleton();
 auto* s=data?data->LookupForm<RE::BGSSoundDescriptorForm>(key,plugin):nullptr;RE::BSSoundHandle h;
 if(m&&s&&s->soundDescriptor&&m->GetSoundHandle(h,s->soundDescriptor)){h.SetVolume((key==0x8B6?.94f:.78f)*panelSettings.interfaceVolume/100.f);h.Play();}
}
M frame(float az,float el){
 float c=std::cos(az),s=std::sin(az),h=std::cos(el),z=std::sin(el);
 return M(V{c*h,s*h,z},V{-s,c,0},V{-c*z,-s*z,h}).Transpose();
}
void materials(RE::NiAVObject* o,int depth=0){
 if(!o||depth>12)return;
 // Launch cells have independent visibility and are managed by the salvo loop.
 if(o->name.c_str()){
  const std::string_view cell(o->name.c_str());
  if(cell.starts_with("Seal")||cell.starts_with("Glyph"))return;
 }
 if(auto* n=o->AsNode())for(auto& c:n->GetChildren())if(c)materials(c.get(),depth+1);
 auto* g=o->AsGeometry();if(!g)return;auto& r=g->GetGeometryRuntimeData();auto old=r.shaderProperty;
 if(!old||!old->GetRTTI()||std::strcmp(old->GetRTTI()->GetName(),"BSLightingShaderProperty"))return;
 RE::NiPointer<RE::NiObject> clone(old->Clone());if(!clone||clone.get()==old.get()||clone->GetRTTI()!=old->GetRTTI())return;
 auto* p=static_cast<RE::BSLightingShaderProperty*>(clone.get());
 if(!old->GetBaseMaterial())return;p->SetMaterial(old->GetBaseMaterial(),true);
 if(!p->GetBaseMaterial()||p->GetBaseMaterial()==old->GetBaseMaterial())return;
 r.shaderProperty.reset(p);if(!p->SetupGeometry(g)){r.shaderProperty=old;return;}
 Light l;l.geo.reset(g);l.prop.reset(p);l.base=p->emissiveMult;l.opacity=p->QMaterialAlpha();
 std::string_view name(o->name.c_str());
 if(name.size()>4&&name[0]=='S'&&name[3]=='_'){
  l.section=std::atoi(name.data()+1);name.remove_prefix(4);
 }else if(name.starts_with("Dust"))l.dust=std::atoi(name.data()+4);
 else if(name.starts_with("G")&&!name.starts_with("Gate")){
  for(auto* n=o->parent;n&&n->name.c_str();n=n->parent){
   const std::string_view id(n->name.c_str());
   if(id=="EXShip")break;
   if(id=="EXSun"||id.ends_with("_YAW")){l.section=assembly24::sector(n->local.translate.x);break;}
  }
 }
 l.cutout=(name.starts_with("G")&&!name.starts_with("Gate")&&!name.starts_with("Glyph")&&!name.starts_with("G7_"))||name.starts_with("Wave");
 if(name.starts_with("Wave"))l.wave=std::atoi(name.data()+4);
 if(name.starts_with("Ray"))l.beam=std::atoi(name.data()+(name.starts_with("RayCore")?7:3));
 if(name.starts_with("Gate"))l.gate=std::atoi(name.data()+4);
 l.arc=name.starts_with("G9_MAIN");l.glass=name.starts_with("G7_MAIN");l.core=name.starts_with("G8_EXSun");
 lights.push_back(std::move(l));
}
// Absolute portal clocks, independent of framerate and ship displacement.
struct PortalState{float size,alpha,angle;};
float easeGate(float t){
 t=std::clamp(t,0.f,1.f);return t*t*(3.f-2.f*t);
}
PortalState portal(bool upper){
 const float t=departing?exitTime:age;
 const float open=departing?easeGate((t-(upper?.32f:0.f))/.5f):
  (upper?easeGate(t/.55f):easeGate((t-.45f)/.7f));
 const float close=departing?easeGate((t-(upper?3.48f:3.08f))/.52f):
  (upper?easeGate((t-4.3f)/.9f):easeGate((t-5.2f)/.8f));
 const float spin=(departing?-1.f:1.f)*(t*.44f+t*t*.21f);
 return {(upper?51.f/52.f:1.25f)*open*(departing?1.f-close:1.f),
          open*(1.f-close)*(upper?.70f:1.f),upper?-1.35f*spin:spin};
}
void illuminate(RE::NiAVObject* ship,float opacity,float pulse,float charge){
 const float moment=departing?3.08f-exitTime:age-1.45f;
 for(auto& l:lights){
  if(l.dust>=0){
   if(online)continue;
   const auto pose=assembly24::dust(l.dust,moment,1560*(1-opacity));
   l.geo->SetAppCulled(pose.alpha<=0);
   if(pose.alpha>0){
    l.geo->local.translate=V{pose.x,pose.y,pose.z};
    l.geo->local.rotate=frame(pose.angle,0);
    l.geo->local.scale=pose.scale;
    l.prop->SetMaterialAlpha(l.opacity*pose.alpha);
   }
   continue;
  }
  auto& r=l.geo->GetGeometryRuntimeData();if(r.shaderProperty.get()!=l.prop.get())continue;
  float a=opacity,m=l.base;
  if(l.gate>=0){a=portal(l.gate>=3).alpha;m=1.5f+.25f*std::sin(age*9);}
  if(l.core)m=1.5f+10*pulse;
  if(l.wave>=0){
   float t=std::fmod(age+2.4f-.125f*l.wave,2.4f);
   float v=std::exp(-t*t*12.f);m=.55f+12.f*v;
  }
  if(l.glass)m=.62f+.24f*charge;
  if(l.arc)m=(1.45f+.5f*std::sin(age*39)+.3f*std::cos(age*71))*(1+1.1f*charge);
  if(l.beam>=0&&l.beam<15){a=std::min(1.f,mounts[l.beam].trail/(l.beam?.045f:.75f));m*=a;}
  if(l.gate<0&&l.beam<0){
   a=1.f;
   l.geo->SetAppCulled(l.section>=0?moment<assembly24::reveal(l.section):opacity<=0);
  }
  l.prop->SetMaterialAlpha(l.opacity*a);l.prop->emissiveMult=m;
 }
}
bool aboard(V pos){
 auto q=basis.Transpose()*(pos-anchor);
 return std::abs(q.x)<2190&&std::abs(q.y)<707&&q.z>-125&&q.z<550;
}
void evacuate(RE::PlayerCharacter* player){
 if(!deck.get())return;
 for(auto& s:slots)if(auto t=s.turret.get();t&&s.owned&&aboard(t->GetPosition()))s.left=0;
 if(player&&!player->IsDead()&&aboard(player->GetPosition())){
  player->SetPosition(home+V{0,0,8},true);
  SKSE::log::info("EX_RETURN deck passenger");
 }
}
void release(){
 tttd::placement::shipHull=0;tttd::placement::hullLoss=0;
 auto a=defender.get();auto d=deck.get();if(a)tauntGate.invalidateProxy(a->GetFormID());
 if(a||d)quarantineProxy(a.get(),d.get());defender={};deck={};request=armed=online=false;
}
void dismissStars();
void stop(){dismissStars();silence(charging);silence(score);silence(horn);silence(hornDepth);
 release();lights.clear();if(effect)effect->finished=true;effect.reset();pending=age=active=exitTime=scan=provocation=0;mounts={};departing=false;
}
void withdraw(){if(!online||departing)return;dismissStars();silence(charging);departing=true;online=false;exitTime=0;tttd::placement::shipHull=0;
 if(auto a=defender.get()){tauntGate.invalidateProxy(a->GetFormID());quarantineProxy(a.get());defender={};}
}
bool accept(RE::ObjectRefHandle vh,RE::Actor* a){
 if(!request||vh!=deck||departing)return false;
 request=false;defender=a->GetHandle();a->SetActivationBlocked(true);a->SetScale(1.8f);return true;
}
void launch(){
 auto* p=RE::PlayerCharacter::GetSingleton();auto* cell=p?p->GetParentCell():nullptr;
 if(state.mask!=all||cooldown>0||departing)return;if(effect||pending>0){withdraw();return;}
 if(!p||!p->Get3D(false)||p->IsDead()||!cell||cell->IsInteriorCell())return;
 auto* art=form();if(!art)return;
 summonedWorld=p->GetWorldspace();home=p->GetPosition();heading=p->GetAngleZ();basis=frame(-heading,0);anchor=home+basis*V{0,2350,2050};pending=1.85f;
 approvedVfx::submit(p,art);SKSE::log::info("EX_REQUEST ahead=2350 height=2050");
}
void spawnDeck(RE::PlayerCharacter* p){
 auto* data=RE::TESDataHandler::GetSingleton();auto* base=data?data->LookupForm<RE::TESObjectSTAT>(0x8B5,plugin):nullptr;
 if(!base)return;
 auto d=p->PlaceObjectAtMe(base,false);if(!d)return;
 d->SetActivationBlocked(true);d->SetAngle({0,0,heading});d->SetPosition(anchor+V{0,0,-264});d->Update3DPosition(true);deck=d->CreateRefHandle();
 request=proxyBase&&controllerCall("SpawnCombatProxy",d.get(),proxyBase);
 SKSE::log::info("EX_DECK ref={:08X} actorRequested={}",d->GetFormID(),request);
}
void start(){
 online=true;active=0;hp=100000;tttd::placement::hullLoss=0;
 if(auto d=deck.get())tttd::placement::shipHull=d->GetFormID();
 SKSE::log::info("EX_ACTIVE hp=100000 duration=60");
}
bool enemy(RE::Actor* a,RE::PlayerCharacter* p){
 return a&&a!=p&&!proxyActor(a)&&!a->IsDead()&&a->AsActorValueOwner()&&a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth)>0&&!a->IsDisabled()&&a->Get3D()&&!a->IsChild()&&!a->IsGhost()&&!a->IsPlayerTeammate()&&a->GetWorldspace()==p->GetWorldspace()&&a->IsHostileToActor(p);
}
void provoke(RE::Actor* a){
 auto d=defender.get();if(!d||!armed||a->GetActorRuntimeData().currentCombatTarget==defender||!a->HasKeywordString("ActorTypeDragon"))return;
 auto ticket=tauntGate.reserve(a->GetFormID(),d->GetFormID(),epoch.load(),tauntNow());if(!ticket)return;
 RE::BSTSmartPointer<RE::BSScript::IStackCallbackFunctor> cb(new TauntCompletion(*ticket));
 if(controllerDispatch(cb,"TauntCombatProxy",a,d.get(),*ticket))tauntRequests[a->GetFormID()]={a->GetHandle(),defender};
}

struct Star {float time{};V point{};RE::ActorHandle focus;bool live{},around{};float side{},bend{};};
std::array<Star,24> stars{};
float nextWave{},waveStart{-20};
unsigned cursor{8},waveBase{16};
std::vector<RE::FormID> beamVictims;
float beamCheck{};
V previousAim{},leadVelocity{};
RE::FormID trackedMain{};
void dismissStars(){
 for(unsigned j=0;j<stars.size();++j){auto& s=approvedVfx::leases[39+j];if(s.active)approvedVfx::cancel(s);}
 waveBase=16;beamVictims.clear();trackedMain=0;leadVelocity={};beamCheck=0;
 stars={};nextWave=0;waveStart=-20;cursor=8;
}
V sealPos(unsigned j){return {-365.f-92.f*(j/2),j%2?145.f:245.f,24.f};}
void strike(RE::PlayerCharacter* p,RE::Actor* c,float amount,const char* label){
 if(!enemy(c,p))return;
 auto* av=c->AsActorValueOwner();if(!av)return;
 auto health=[&]{return av->GetActorValue(RE::ActorValue::kHealth);};
 const auto before=health();
 if(before<=0){SKSE::log::debug("EX_ZERO_HP target={:08X}",c->GetFormID());return;}
 // Register before DoDamage because the death event may be synchronous.
 victims[c->GetFormID()]={Clock::now(),xp(),true};
 const auto accepted=c->DoDamage(amount,p,true);
 SKSE::log::info("EX_HIT {} target={:08X} base={} hp={} -> {} accepted={} dead={} protected={} essential={}",
  label,c->GetFormID(),amount,before,health(),accepted,c->IsDead(),c->IsProtected(),c->IsEssential());
}
void constellation(RE::PlayerCharacter* p,float dt,const std::vector<RE::ActorHandle>& pool){
 if(cursor==8&&active>=nextWave){
  for(auto h:pool)if(auto a=h.get();a&&length(aimpoint(a.get())-anchor)<=starRange){
   waveStart=active;waveBase=(waveBase+8)%24;nextWave=active+3.f;cursor=0;break;
  }
 }
 while(cursor<8&&active>=waveStart+.19f*cursor){
  auto cell=cursor++;auto j=waveBase+cell;auto& star=stars[j];star={};star.live=true;star.point=anchor+basis*sealPos(cell);
  approvedVfx::request(39+j,p->CreateRefHandle(),approvedVfx::Mode::Arc,star.point,{0,0,1},1);
  auto& fx=approvedVfx::leases[39+j];if(fx.active&&!fx.cancelled){fx.from=star.point;approvedVfx::history(fx,star.point);}
  SKSE::log::info("EX_STAR index={} time={}",cell+1,active);
 }
 for(unsigned j=0;j<stars.size();++j){
  auto& star=stars[j];if(!star.live)continue;
  auto& art=approvedVfx::leases[39+j];
  auto end=[&]{star.live=false;star.focus={};if(art.active){art.ended=true;art.refresh=0;}};
  // The spell owns flight and contact. An unavailable model can only suppress visuals.
  const bool visual=art.active&&!art.cancelled&&!art.ended;
  if(star.time>6){end();continue;}
  auto explode=[&](V at,RE::Actor* direct){
   if(visual)art.position=at;
   unsigned nearby=0;
   for(const auto& fx:approvedVfx::leases)
    if(fx.active&&fx.impact&&fx.tailAge<.22f&&length(fx.position-at)<180)++nearby;
   const bool show=visual&&nearby<2;
   if(visual)art.impact=show;
   if(direct)strike(p,direct,100,"METEOR");
   for(auto h:pool)if(auto target=h.get();target&&target.get()!=direct&&enemy(target.get(),p)){
    auto point=aimpoint(target.get());float dist=length(point-at);
    if(dist<280.f&&clear(p,at,point,target.get()))strike(p,target.get(),50.f*(1-dist/280.f),"METEOR_SPLASH");
   }
   SKSE::log::info("EX_IMPACT direct={} fx={} radius=280",direct!=nullptr,show);
  };
  auto prev=star.point;
  auto travel=[&](V dest,RE::Actor* intended){
   V hit{0,0,std::numeric_limits<float>::quiet_NaN()};
   if(clear(p,prev,dest,intended,&hit))return true;
   if(std::isfinite(hit.z))explode(hit+approvedVfx::unit(prev-hit,{0,0,1})*2.f,nullptr);
   return false;
  };
  star.time+=dt;auto a=star.focus.get();
  if(star.time<=.9f||(!star.side&&!star.around&&prev.z<anchor.z+1170.f)){
   star.point.z=anchor.z+24+1150*std::min(1.f,star.time/.9f);
  }else{
   if(!a||!enemy(a.get(),p)||length(aimpoint(a.get())-anchor)>starRange){
    star.focus={};a.reset();float best=1e9f;
    for(auto h:pool)if(auto q=h.get();q&&enemy(q.get(),p)){
     auto goal=aimpoint(q.get());if(length(goal-anchor)>starRange)continue;
     float cost=length(goal-prev);
     for(auto& other:stars)if(other.focus==h)cost+=800;
     if(cost<best){best=cost;a=q;star.focus=h;}
    }
   }
   if(!a){if(visual)art.refresh=.3f;if(star.time>1.8f)end();continue;}
   auto goal=aimpoint(a.get());auto diff=goal-prev;float dist=length(diff);
   // Scripted spell arch. Hold its side through the entire descent past the deck.
   if(!star.side&&!star.around){
    if(goal.z>=anchor.z)star.around=true;
    else star.side=(basis.Transpose()*(goal-anchor)).y<0?-1.f:1.f;
    SKSE::log::info("EX_ARC id={} actor={:08X} below={} arcSide={}",j%8+1,a->GetFormID(),goal.z<anchor.z,star.side);
   }
   if(star.side&&!star.around){
    const auto start=sealPos(j%8);
    star.bend=std::min(1.f,star.bend+dt/1.18f);
    float u=star.bend;
    V top{start.x,start.y,1174},crown{start.x,start.y,1860};
    V edge{start.x,star.side*1050,1080},lip{start.x,star.side*1050,0};
    if(u<.68f){
     float w=u/.68f,b=1-w;
     star.point=anchor+basis*(top*(b*b*b)+crown*(3*w*b*b)+edge*(3*w*w*b)+lip*(w*w*w));
    }else{
     star.point=anchor+basis*(lip+V{0,0,-900*((u-.68f)/.32f)});
    }
    star.around=u>=1;
   }else{
    float step=std::min(1.f,dt*2320/std::max(1.f,length(diff)));
    star.point=prev+diff*step;
   }
   if((!star.side||star.around)&&(dist<55||length(goal-star.point)<55)){
    if(travel(goal,a.get()))explode(goal,a.get());
    end();continue;
   }
  }
  if(!travel(star.point,a.get())){end();continue;}
  if(!visual)continue;
  art.position=star.point;art.direction=approvedVfx::unit(star.point-prev,art.direction);art.refresh=.3f;
  if(!art.trail.count||art.wait-art.trail.samples[art.trail.count-1].time>=.03f)approvedVfx::history(art,art.position);
 }
}
void intersectMain(RE::PlayerCharacter* p,V tip,V dir){
 auto from=anchor+basis*tip;auto forward=basis*dir;
 std::vector<RE::ActorHandle> hits;
 if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* a){
  if(a&&std::find(beamVictims.begin(),beamVictims.end(),a->GetFormID())==beamVictims.end()&&enemy(a,p))for(auto point:bodyPoints(a)){
   auto d=point-from;float t=d.Dot(forward);
   if(t>=0&&t<=mainRange&&length(d-forward*t)<(a->HasKeywordString("ActorTypeDragon")?240.f:130.f)&&clear(p,from,point,a)){
    hits.push_back(a->GetHandle());break;
   }
  }
  return RE::BSContainer::ForEachResult::kContinue;
 });
 for(auto h:hits)if(auto a=h.get()){
  beamVictims.push_back(a->GetFormID());strike(p,a.get(),3000,"MAIN");
 }
}
void flash(RE::PlayerCharacter* p,Mount& m,V tip,V dir){
 silence(charging);cue(0x8BB);
 approvedVfx::blastCamera.push(approvedVfx::cameraTime(Clock::now()),1.f,true,true);
 m.delay=4.5f;m.heat=0;m.trail=1.4f;m.start=tip;m.end=tip+dir*mainRange;
 beamVictims.clear();beamCheck=.035f;
 intersectMain(p,tip,dir);
 SKSE::log::info("EX_MAIN_FLASH time={} initialHits={}",active,beamVictims.size());
}
// In ship coordinates the bridge is aft, the unobstructed opening faces starboard.
constexpr float degree=pi/180.f;
float lowerLimit(float yaw){
 const float shoulder=std::clamp((std::abs(yaw/degree-6.f)-19.f)/16.f,0.f,1.f);
 return (-6.f+11.f*shoulder)*degree;
}
void combat(RE::PlayerCharacter* p,RE::NiAVObject* ship,float dt){
 auto a=defender.get();auto d=deck.get();
 float loss=tttd::placement::hullLoss.exchange(0);
 if(armed&&(!a||a->IsDead())){withdraw();return;}
 if(a&&a->Get3D()&&!a->IsDisabled()){
  auto* av=a->AsActorValueOwner();
  if(av&&!armed){av->SetActorValue(RE::ActorValue::kHealth,hp);av->RestoreActorValue(RE::ActorValue::kHealth,hp);armed=true;}
  if(av&&armed){
   if(loss>0)av->ModActorValue(RE::ACTOR_VALUE_MODIFIER::kDamage,RE::ActorValue::kHealth,-loss);
   hp=std::min(hp,av->GetActorValue(RE::ActorValue::kHealth));
  }
  if(a->IsDead())hp=0;
  else a->SetPosition(anchor+V{0,0,14},true);
 }else hp-=loss;
 if(loss>0)SKSE::log::info("EX_HULL loss={} hp={}",loss,hp);
 if(hp<=0){withdraw();return;}
 if(mounts[0].trail>0 && (beamCheck-=dt)<=0){
  auto& beam=mounts[0];beamCheck=.035f;
  intersectMain(p,beam.start,(beam.end-beam.start)*(1.f/mainRange));
 }
 scan-=dt;provocation-=dt;bool check=scan<=0;
 static std::vector<RE::ActorHandle> pool;
 if(check){
  pool.clear();
  scan=.11f;
  if(auto* list=RE::ProcessLists::GetSingleton())list->ForEachHighActor([&](RE::Actor* candidate){
   if(candidate&&length(candidate->GetPosition()-anchor)<8000&&enemy(candidate,p))pool.push_back(candidate->GetHandle());
   return RE::BSContainer::ForEachResult::kContinue;
  });
  if(provocation<=0){provocation=2;for(auto h:pool)if(auto c=h.get();c&&length(aimpoint(c.get())-anchor)<=radius)provoke(c.get());}
 }
 constellation(p,dt,pool);
 for(unsigned i=0;i<15;++i){
  auto& m=mounts[i];m.delay=std::max(0.f,m.delay-dt);
  auto id=i?std::format("{}{}",i<9?"U":"D",i<9?i:i-8):std::string("MAIN");
  auto* y=ship->GetObjectByName((id+"_YAW").c_str());auto* b=ship->GetObjectByName((id+"_PITCH").c_str());if(!y||!b)continue;
  float rest=(!i?-103.f:i<6?45.f:i<9?-50.f:i<12?-75.f:75.f)*pi/180.f;
  float tilt=(!i?5.f:i<9?8.f:-8.f)*pi/180.f;
  V center=y->local.translate+frame(m.az,0)*b->local.translate;
  auto resolve=[&](RE::Actor* c,float& az,float& el,V& pt){
   pt=basis.Transpose()*(aimpoint(c)-anchor);auto dir=pt-center;
   az=std::remainder(std::atan2(dir.y,dir.x)-rest,2*pi);
   el=std::atan2(dir.z,std::hypot(dir.x,dir.y));
   if(!i){
    az=std::clamp(az,-61.f*degree,78.f*degree);el=std::clamp(el,lowerLimit(az),28.f*degree);
    return length(dir)<=mainRange;
   }
   return length(dir)<=radius&&length(dir)>196.f&&std::abs(az)<1.95f&&el>=(i>=9?-1.55f:-.42f)&&el<=(i>=9?.045f:1.38f);
  };
  float az=0,el=0;V pt{};auto c=m.target.get();
  if(!c||!enemy(c.get(),p)||!resolve(c.get(),az,el,pt)){c.reset();m.target={};}
  auto limited=[&](float yaw,float pitch){
   return yaw<=-61.f*degree||yaw>=78.f*degree||pitch<=lowerLimit(yaw)||pitch>=28.f*degree;
  };
  // Re-evaluate a clipped aim at scan time, retaining the fallback if no alternative exists.
  if(check&&(!c||(!i&&limited(az,el)))){
   float best=1e9f;
   for(auto h:pool)if(auto q=h.get()){
    V v;float u,e;if(!resolve(q.get(),u,e,v))continue;
    float r=length(v-center)-(q->HasKeywordString("ActorTypeDragon")?3500.f:0.f);
    if(!i&&limited(u,e))r+=16000.f;
    if(i)for(const auto& other:mounts)if(other.target==h)r+=750.f;
    if(r>=best)continue;
    auto test=center+frame(rest+u,e)*V{i?169.f:614.f,0,0};
    if(i&&(!clear(p,anchor+basis*center,anchor+basis*test)||!clear(p,anchor+basis*test,anchor+basis*v,q.get())))continue;
    best=r;m.target=h;c=q;az=u;el=e;pt=v;
   }
  }
  if(!i){
   if(!c){trackedMain=0;leadVelocity={};}
   else{
    const auto idNow=c->GetFormID();
    if(trackedMain!=idNow||dt<=0.f)leadVelocity={};
    else{
     auto velocity=(pt-previousAim)*(1.f/dt);
     if(length(velocity)>3500.f)velocity={};
     leadVelocity=leadVelocity+(velocity-leadVelocity)*std::min(1.f,dt*9.f);
    }
    trackedMain=idNow;previousAim=pt;
    if(m.heat>0){
     auto lead=leadVelocity*std::min(.18f,std::max(0.f,5.f-m.heat-dt));
     auto aim=pt+lead-center;
     az=std::clamp(std::remainder(std::atan2(aim.y,aim.x)-rest,2*pi),-61.f*degree,78.f*degree);
     el=std::clamp(std::atan2(aim.z,std::hypot(aim.x,aim.y)),lowerLimit(az),28.f*degree);
    }
   }
  }
  float rate=dt*(i?3.9f:1.3f);
  auto follow=[rate](float& f,float t){f+=std::clamp(t-f,-rate,rate);};
  if(m.trail<=0 && (c||!m.heat)){
   follow(m.az,c?az:.14f*std::sin(age*.54f+i));
   follow(m.el,c?el:tilt+.045f*std::sin(age*.9f+i));
  }
  if(!i)m.el=std::clamp(m.el,lowerLimit(m.az),28.f*degree);
  y->local.rotate=frame(m.az,0);
  b->local.rotate=frame(rest,m.el)*frame(rest,tilt).Transpose();
  auto dir=frame(rest+m.az,m.el)*V{1,0,0};
  auto tip=y->local.translate+y->local.rotate*b->local.translate+dir*(i?169.f:614.f);
  if(m.delay>0)continue;
  if(!i){
   if(!m.heat){
    if(!c)continue;
    startTrack(0x8BA,charging);
    SKSE::log::info("EX_MAIN_CHARGE time={}",active);
   }
   m.heat+=dt;
   if(m.heat>=5.f)flash(p,m,tip,dir);
   continue;
  }
  if(!c||std::abs(az-m.az)>.001f||std::abs(el-m.el)>.001f)continue;
  if(!clear(p,anchor+basis*center,anchor+basis*tip)||!clear(p,anchor+basis*tip,anchor+basis*pt,c.get())){m.target={};continue;}
  m.delay=.16f;m.start=tip;m.end=tip+dir*length(pt-tip);m.trail=.085f;
  strike(p,c.get(),100,id.c_str());
 }
}
void tick(RE::PlayerCharacter* p,float dt){
 cooldown=std::max(0.f,cooldown-dt);
 if(cleanup.deck||cleanup.actor){
  auto* d=RE::TESForm::LookupByID<RE::TESObjectREFR>(cleanup.deck);
  auto* a=RE::TESForm::LookupByID<RE::Actor>(cleanup.actor);
  auto* data=RE::TESDataHandler::GetSingleton();
  if(a&&proxyActor(a))quarantineProxy(a);
  if(d&&data&&d->GetBaseObject()==data->LookupForm<RE::TESObjectSTAT>(0x8B5,plugin)){d->Disable();d->SetDelete(true);}
  cleanup={};
 }
 if(!effect&&pending<=0)return;
 if(p->GetWorldspace()!=summonedWorld||!p->GetParentCell()||p->GetParentCell()->IsInteriorCell()||p->IsDead()||!p->Get3D(false)||length(p->GetPosition()-anchor)>9000){
  if(online||departing)cooldown=600;stop();return;}
 if(!effect){
  auto* art=form();
  if(auto* lists=RE::ProcessLists::GetSingleton();lists&&art)lists->ForEachModelEffect([&](RE::ModelReferenceEffect* e){
   if(e&&!e->finished&&e->artObject==art&&e->target.get().get()==p){effect.reset(e);return RE::BSContainer::ForEachResult::kStop;}return RE::BSContainer::ForEachResult::kContinue;});
 }
 pending=std::max(0.f,pending-dt);
 if(effect&&effect->finished){evacuate(p);if(online||departing)cooldown=600;stop();return;}
 auto* root=effect?effect->Get3D():nullptr;auto* ship=root?root->GetObjectByName("EXShip"):nullptr;
 if(!ship||!ship->parent){if(!pending){evacuate(p);if(online||departing)cooldown=600;stop();}return;}
 RE::NiUpdateData u{};u.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(u);
 effect->lifetime=effect->age+3.f;root->SetAppCulled(false);
 if(age==0){materials(ship);SKSE::log::info("EX_ENTER privateLights={}",lights.size());}
 if(age==0||(departing&&exitTime==0)){
  silence(horn);silence(hornDepth);
  auto* data=RE::TESDataHandler::GetSingleton();auto* audio=RE::BSAudioManager::GetSingleton();
  auto* desc=data?data->LookupForm<RE::BGSSoundDescriptorForm>(departing?0x8C5:0x8B6,plugin):nullptr;
  if(audio&&desc&&desc->soundDescriptor&&audio->GetSoundHandle(horn,desc->soundDescriptor)){
   horn.SetVolume(panelSettings.interfaceVolume/100.f);
   bool positioned=positionSound(horn,departing?anchor:anchor+V{0,0,1560});
   bool played=horn.Play();
   // A quiet, non-positional bass and presence layer compensates for the high spawn altitude.
   bool depth=false;
   if(!departing&&played&&panelSettings.interfaceVolume>0){
    auto* layer=data->LookupForm<RE::BGSSoundDescriptorForm>(0x8C6,plugin);
    if(layer&&layer->soundDescriptor&&audio->GetSoundHandle(hornDepth,layer->soundDescriptor)){
     hornDepth.SetVolume(.32f*panelSettings.interfaceVolume/100.f);
     depth=hornDepth.Play();
    }
   }
   SKSE::log::info("EX_HORN positioned={} played={} depth={} return={}",positioned,played,depth,departing);
  }
 }
 age+=dt;
 if(departing){
  exitTime+=dt;
  if(exitTime>=departure){evacuate(p);cooldown=600;stop();SKSE::log::info("EX_END cooldown=600");return;}
 }else if(!online&&age>=arrival){
  spawnDeck(p);start();
 }else if(online){active+=dt;if(active>=60)withdraw();}
 float k=departing?1-exitTime/departure:std::min(1.f,age/arrival);
 float opacity=departing?1.f-easeGate((exitTime-.82f)/2.26f):easeGate((age-1.45f)/4.55f);
 RE::NiTransform pose;pose.rotate=basis;pose.scale=1;pose.translate=anchor+V{0,0,1560*(1-opacity)};
 if((departing||age<=arrival)&&horn.soundID!=RE::BSSoundHandle::kInvalidID)positionSound(horn,pose.translate);
 auto local=tttd::artLocalPose(ship->parent->world,pose);if(!local){evacuate(p);if(online||departing)cooldown=600;stop();return;}ship->local=*local;
 constexpr const char* rings[]={"Gate0","Gate1","Gate2","Gate3","Gate4","Gate5"};
 for(unsigned j=0;j<6;j++)if(auto* o=ship->GetObjectByName(rings[j])){
  const bool upper=j>=3;
  const auto state=portal(upper);
  o->SetAppCulled(state.alpha<=0.f);
  o->local.translate.z=(upper?1980.f:1560.f)-1560.f*(1.f-opacity);
  o->local.rotate=frame(state.angle*(j%3?1.22f:1.f),0);
  o->local.scale=std::max(.001f,state.size);
 }
 for(auto& m:mounts)m.trail=std::max(0.f,m.trail-dt);
 if(online)combat(p,ship,dt);
 else if(!departing){
  for(int i=0;i<15;++i){
   auto id=i?std::format("{}{}",i<9?"U":"D",i<9?i:i-8):std::string("MAIN");
   if(auto* o=ship->GetObjectByName((id+"_YAW").c_str()))o->local.rotate=frame(.1f*std::sin(k*pi+i)*std::sin(k*pi),0);
  }
 }
 for(unsigned i=0;i<15;++i){
  auto& m=mounts[i];
  // Each visual pair follows the two measured muzzle centres. One damage event per volley.
  auto v=m.end-m.start;
  float az=std::atan2(v.y,v.x);
  auto pose=frame(az,std::atan2(v.z,std::hypot(v.x,v.y)));
  for(unsigned side=0;side<(i?2u:1u);++side){
   auto offset=pose*V{0,i?(side?19.5f:-19.5f):0.f,0};
   for(auto* prefix:{"Ray","RayCore"}){
    auto* o=ship->GetObjectByName(std::format("{}{}{}",prefix,i,side?"B":"").c_str());
    if(!o)continue;
    o->SetAppCulled(m.trail<=0);if(m.trail<=0)continue;
    o->local.translate=m.start+offset;o->local.scale=length(v);o->local.rotate=pose;
   }
  }
 }

 for(unsigned j=0;j<8;++j)for(auto prefix:{"Seal","Glyph"}){
  if(auto* o=ship->GetObjectByName(std::format("{}{}",prefix,j).c_str())){
   o->SetAppCulled(!online);o->local.translate=sealPos(j);
   o->local.rotate=frame((prefix[0]=='S'?1.f:-1.f)*age,0);
   float t=active-waveStart-.19f*j;
   o->local.scale=.76f+.14f*std::exp(-t*t*16);
  }
 }
 float t=std::fmod(age,2.4f),pulse=std::exp(-t*t*10.f);
 if(auto* s=ship->GetObjectByName("EXSun")){
  float awake=opacity>0?1.f:0.f;
  s->SetAppCulled(awake<=0);s->local.scale=std::max(.001f,awake*(.95f+.18f*pulse));
 }
 illuminate(ship,opacity,pulse,mounts[0].heat/5);
 root->Update(u);root->UpdateWorldBound();
}
}
