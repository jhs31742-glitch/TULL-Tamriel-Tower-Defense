// SF12
// CP037: use the exact CP031 TOAM/vanilla models proven ready in the user's log.
// Presentation never applies damage or changes native projectile timing.
namespace approvedVfx {
RE::TESEffectShader* buffShader{};RE::TESObjectLIGH *warmLight{},*coldLight{};
std::array<RE::BGSArtObject*,3> auraArts{};std::array<RE::BGSArtObject*,6> blastArts{};std::array<RE::BGSArtObject*,30> attackArts{};
enum class Mode {Round,Meteor,Flame,Charge,Aura,Blast,Arc};
struct Lease {
 RE::NiPointer<RE::ModelReferenceEffect> effect;RE::ObjectRefHandle owner,blastLight;RE::ProjectileHandle projectile;
 RE::BGSArtObject* form{};Mode mode{};RE::NiPoint3 position{},direction{0,1,0},from{},to{};
 float wait{},visibleAge{},refresh{},span{1},progress{},tailAge{},duration{.12f};
 unsigned blastSamples{};
 bool hiddenOnce{},impactInit{},impactDone{},impactGround{};
 RE::NiPoint3 dustOrigin{},dustNormal{};
 Clock::time_point blastVisibleAt{};bool arcRetried{},impact{},blastFeedback{},blastLightAttempted{};bool blastStarted{},blast{},active{},cancelled{},posed{},cold{},released{},ended{},suspended{};
 std::unordered_map<std::string,RE::NiAVObject*> nodes;tttd::VisualTrail trail;artMaterials::State materials;chargeSurface::State chargeSurface;flameSurface::State flameSurface;blastSurface::State blastSurface;
};
std::array<RE::BGSArtObject*,8> starArts{};
std::array<Lease,63> leases{};
tttd::blastCamera::Mixer blastCamera;
double cameraTime(Clock::time_point now){return std::chrono::duration<double>(now.time_since_epoch()).count();}
struct LightLease {RE::ObjectRefHandle owner,reference;float left{},retry{};bool cold{};};std::array<LightLease,3> lights{};
void stopLight(LightLease& s){if(auto p=s.reference.get()){p->Disable();p->SetDelete(true);}s={};}
void shine(unsigned i,RE::ObjectRefHandle owner,RE::NiPoint3 point,bool cold){
 if(i>=3)return;auto& s=lights[i];if(s.owner!=owner||s.cold!=cold)stopLight(s);s.owner=owner;s.cold=cold;s.left=.18f;
 auto p=s.reference.get();if(!p&&s.retry<=0){s.retry=.5f;auto t=owner.get();auto* base=cold?coldLight:warmLight;if(!t||!base)return;
  auto placed=t->PlaceObjectAtMe(base,false);if(placed){placed->SetActivationBlocked(true);s.reference=placed->CreateRefHandle();p=s.reference.get();}}
 if(p){p->SetPosition(point);p->Update3DPosition(true);}
}
void stopBlastLight(Lease& s){if(auto p=s.blastLight.get()){p->Disable();p->SetDelete(true);}s.blastLight={};}
void updateBlastLight(Lease& s){
 const float intensity=tttd::blastVisual::lightIntensity(s.visibleAge,s.blast);
 if(intensity<=0){stopBlastLight(s);return;}
 if(!s.blastLightAttempted){
  s.blastLightAttempted=true;auto* player=RE::PlayerCharacter::GetSingleton();
  if(player&&warmLight)if(auto placed=player->PlaceObjectAtMe(warmLight,false)){
   placed->SetActivationBlocked(true);placed->SetPosition(s.position);placed->Update3DPosition(true);s.blastLight=placed->CreateRefHandle();
  }
  SKSE::log::info("CP179_BLAST_LIGHT_REQUEST slot={} referenceAccepted={} radius=240 lighting=UNVERIFIED",unsigned(&s-leases.data()),bool(s.blastLight));
 }
 if(auto p=s.blastLight.get()){
  auto* extra=p->extraList.GetByType<RE::ExtraLightData>();
  if(!extra){extra=new RE::ExtraLightData();p->extraList.Add(extra);}
  // Only this placed reference is changed; never mutate the shared flight-light form.
  extra->data.fade=intensity;p->UpdateRefLight();
 }
}
void finish(Lease& s){stopBlastLight(s);if(s.effect)s.effect->finished=true;s={};}
void cancel(Lease& s){if(s.effect)finish(s);else if(s.active)s.cancelled=true;}
void clear(){blastCamera={};for(auto& s:leases)cancel(s);for(auto& s:lights)stopLight(s);maintenanceA::clear();}
void retireOwner(RE::ObjectRefHandle owner){for(auto& s:leases)if(s.owner==owner)cancel(s);for(auto& s:lights)if(s.owner==owner)stopLight(s);maintenanceA::retire(owner);}
void submit(RE::PlayerCharacter* p,RE::BGSArtObject* art){
 using Fn=void(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool);
 static REL::Relocation<Fn> apply{REL::RelocationID(22289,22769)};apply(p,art,2.f,nullptr,false,false,p->Get3D(false),false);
}
void request(unsigned i,RE::ObjectRefHandle owner,Mode mode,RE::NiPoint3 point,RE::NiPoint3 direction,float span){
 if(i>=leases.size())return;auto& s=leases[i];auto* form=i<30?attackArts[i]:i<33?auraArts[i-30]:i>=39?starArts[(i-39)%8]:blastArts[i-33];auto* player=RE::PlayerCharacter::GetSingleton();
 if(!form||!player||!player->Get3D(false))return;if(s.active&&(s.owner!=owner||s.mode!=mode)){cancel(s);return;}if(s.cancelled)return;
 if(!s.active){s={};s.active=true;s.owner=owner;s.mode=mode;s.form=form;submit(player,form);
  SKSE::log::info("ART_REQUEST slot={} form={:08X} mode={} owner={:08X} returnStatus=DISCARDED",i,form->GetFormID(),unsigned(mode),owner.get()?owner.get()->GetFormID():0);}
 const float n=length(direction);s.position=point;s.direction=n>.001f?direction*(1/n):RE::NiPoint3{0,1,0};s.span=std::max(1.f,span);s.refresh=.2f;
}
// A burst is a private model effect on a persistent owner, independent of tower retirement.
// Uses the existing SE+AE art submission path; never places an inert EXPL reference.
void blast(RE::TESObjectREFR* owner,RE::NiPoint3 point,bool fleet){
 auto* player=RE::PlayerCharacter::GetSingleton();if(!owner||!player)return;
 const auto base=owner->GetPosition();point=base+RE::NiPoint3{0,0,55};
 if(auto* root=owner->Get3D())if(auto* core=root->GetObjectByName("HTPitch")){
  const auto q=core->world.translate;if(std::isfinite(q.x)&&std::isfinite(q.y)&&std::isfinite(q.z)&&length(q-base)<256&&q.z-base.z>15&&q.z-base.z<180)point=q;
 }
 const unsigned first=fleet?36u:33u;
 for(unsigned i=first;i<first+3;++i)if(!leases[i].active){
  if(!blastArts[i-33]||!player->Get3D(false)){SKSE::log::error("BLAST_ART_REJECT formOrPlayer3DMissing slot={}",i);return;}
  request(i,player->CreateRefHandle(),Mode::Blast,point,{0,1,0},1);
  auto& lease=leases[i];lease.blast=fleet;lease.duration=tttd::blastVisual::duration(fleet);
  SKSE::log::info("BLAST_ART_REQUEST slot={} fleet={} point=({},{},{}) load=PENDING pixels=UNVERIFIED",i,fleet,point.x,point.y,point.z);return;
 }
 SKSE::log::warn("BLAST_ART_REJECT pool_full fleet={}",fleet);
}
void buff(Slot& slot,unsigned i,float dt){maintenanceA::buff(slot,i,dt);}
void charge(Slot& slot,unsigned i,RE::NiPoint3 point,RE::NiPoint3 direction,bool active,float){
 if(i>=3)return;auto& s=leases[27+i];if(!active||!slot.charged||slot.cooldown>.6f){if(!s.released)s.suspended=true;return;}if(s.released&&!s.suspended)return;
 const bool cold=slot.kind==tttd::TurretKind::LongRange;
 request(27+i,slot.turret,Mode::Charge,point,direction,1);if(s.active){s.suspended=false;s.released=false;s.cold=cold;s.progress=std::clamp(1.f-slot.chargeTime/.6f,0.f,1.f);shine(i,slot.turret,point,cold);}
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
  if(i<tttd::flameVisual::fireCount&&!flameSurface::selectFrame(s.flameSurface,card,sample.frame))alpha(mesh,0);
 }
 root->Update(update);root->UpdateWorldBound();
 if(s.visibleAge>=.15f&&!s.flameSurface.sampled){s.flameSurface.sampled=true;unsigned nonzero=0;for(auto& card:s.flameSurface.cards)if(static_cast<RE::BSEffectShaderProperty*>(card.property.get())->GetMaterial()->baseColor.alpha>0)++nonzero;SKSE::log::info("FG_DRAW_STATE owner={:08X} age={} cards={} nonzeroOpacity={} holderAttached={} pixels=UNVERIFIED",s.owner.get()?s.owner.get()->GetFormID():0,s.visibleAge,s.flameSurface.cards.size(),nonzero,s.flameSurface.holder->parent==axis);}
 if(!s.posed)SKSE::log::info("FG_INSTANCE_COMMITTED cards={} attached={} sourceHiddenRequested={} elapsed={} pixels=UNVERIFIED",s.flameSurface.cards.size(),s.flameSurface.holder->parent==axis,true,s.visibleAge);
 return true;
}
// CP179: approved expanded fade sequence; cut at 900ms; feedback at the first bound frame.
// The persistent owner and Get3D-ready submission path are unchanged.
bool poseBlast(Lease& s,RE::NiCamera* cam){
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root||!blastSurface::prepare(s.blastSurface,s.effect.get()))return false;
 auto* axis=node(s,"TTTD_BlastAxis");if(!axis||!axis->parent)return false;
 const auto now=Clock::now();
 if(!s.blastStarted){s.blastStarted=true;s.blastVisibleAt=now;s.visibleAge=0;}
 else s.visibleAge=std::chrono::duration<float>(now-s.blastVisibleAt).count();
 if(s.visibleAge>=s.duration){alpha(root,0);return true;}
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);
 RE::NiTransform desired;desired.translate=s.position;desired.scale=1;for(int r=0;r<3;++r)for(int c=0;c<3;++c)desired.rotate.entry[r][c]=r==c?1.f:0.f;
 auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;
 alpha(root,1);alpha(node(s,"TTTD_BlastSeed:0"),0);root->Update(update);
 unsigned fire{},smoke{};
 for(unsigned i=0;i<s.blastSurface.cards.size();++i){auto sample=tttd::blastVisual::sample(i,s.visibleAge,s.blast);auto& card=s.blastSurface.cards[i];auto* mesh=card.geometry.get();
  const auto center=s.position+RE::NiPoint3{sample.x,sample.y,sample.z};const auto normal=unit(cam?cam->world.translate-center:RE::NiPoint3{0,-1,0});
  const auto right=unit(cross(RE::NiPoint3{0,0,1},normal),{1,0,0}),up=unit(cross(normal,right),{0,0,1});const float c=std::cos(sample.roll),sn=std::sin(sample.roll);
  const auto x=(right*c+up*sn)*(sample.width/52.746422f),y=(up*c-right*sn)*(sample.height/45.135578f);
  RE::NiTransform sprite;sprite.scale=std::max({sample.width/52.746422f,sample.height/45.135578f,.001f});for(unsigned row=0;row<3;++row){sprite.rotate.entry[row][0]=std::array{x.x,x.y,x.z}[row]/sprite.scale;sprite.rotate.entry[row][1]=std::array{y.x,y.y,y.z}[row]/sprite.scale;sprite.rotate.entry[row][2]=std::array{normal.x,normal.y,normal.z}[row]*.01f/sprite.scale;}
  sprite.translate=center-(sprite.rotate*RE::NiPoint3{0,0,-.7872294f})*sprite.scale;auto pose=tttd::artLocalPose(s.blastSurface.holder->world,sprite);if(!pose){alpha(mesh,0);continue;}mesh->local=*pose;alpha(mesh,sample.opacity>0?1.f:0.f);
  auto* material=static_cast<RE::BSEffectShaderProperty*>(card.property.get())->GetMaterial();material->baseColor.alpha=sample.opacity;material->baseColorScale=tttd::blastVisual::glowStrength(s.visibleAge);
  if(!blastSurface::selectFrame(s.blastSurface,card,sample.frame)){alpha(mesh,0);return false;}else if(sample.opacity>0)++fire;
 }
 root->Update(update);root->UpdateWorldBound();
 s.effect->lifetime=s.effect->age+std::max(0.f,s.duration-s.visibleAge);
 updateBlastLight(s);
 if(!s.blastFeedback&&fire){
  s.blastFeedback=true;unsigned sounds=0;
  if(auto* data=RE::TESDataHandler::GetSingleton())if(auto* explosion=data->LookupForm<RE::BGSExplosion>(s.blast?0x885:0x883,plugin))
   if(auto* audio=RE::BSAudioManager::GetSingleton())for(auto* descriptor:{explosion->data.sound1,explosion->data.sound2})
    if(descriptor&&descriptor->soundDescriptor){RE::BSSoundHandle voice;if(audio->GetSoundHandle(voice,descriptor->soundDescriptor)&&positionSound(voice,s.position)&&voice.Play())++sounds;}
  float strength=0;const auto cameraPos=cam?cam->world.translate:s.position+RE::NiPoint3{0,0,2000};
  if(cam)strength=tttd::blastVisual::shakeStrength(length(cameraPos-s.position),s.blast);
  // Resolve all simultaneous blasts together after posing; tails outlive the art lease.
  blastCamera.push(cameraTime(now),strength,s.blast);
  SKSE::log::info("CP180_BLAST_VISIBLE_START slot={} duration={} frame={} soundsAccepted={} shakeQueued={} mainDuration={} radius={} glow={} renderedBillboard=true pixelsAndAudio=UNVERIFIED",unsigned(&s-leases.data()),s.duration,s.blastSurface.cards[0].frame,sounds,strength,tttd::blastVisual::shakeDuration(s.blast),tttd::blastVisual::radius(s.blast),tttd::blastVisual::glowStrength(s.visibleAge));
 }
 if(!s.blastSurface.sampled&&s.visibleAge>=.1f){s.blastSurface.sampled=true;SKSE::log::info("BLAST_FIRE_DRAW slot={} age={} fire={} smoke={} center=({},{},{}) bound={} pixels=UNVERIFIED",unsigned(&s-leases.data()),s.visibleAge,fire,smoke,s.position.x,s.position.y,s.position.z,root->worldBound.radius);}
 return true;
}
// Each quad remains at a previously occupied world point. No stretched trail geometry.
// Probe once per visible impact. Never involve the visual contact in damage or targeting.
void findDustPlane(Lease& s){
 auto* p=RE::PlayerCharacter::GetSingleton();
 auto* cell=p?p->GetParentCell():nullptr;
 auto* b=cell?cell->GetbhkWorld():nullptr;
 auto* w=b?b->GetWorld1():nullptr;
 if(!w)return;
 RE::CFilter filter{};p->GetCollisionFilterInfo(filter);
 filter.SetCollisionLayer(RE::COL_LAYER::kCharController);
 const RE::NiPoint3 up{0,0,1};
 RE::BSReadLockGuard lock(b->worldLock);
 rayOne(w,filter,RE::bhkWorld::GetWorldScale(),s.position+up*16,s.position-up*135,nullptr,&s.dustOrigin,&s.dustNormal);
 s.impactGround=s.dustNormal.z>=.65f&&std::isfinite(s.dustOrigin.z)&&std::isfinite(s.dustNormal.x)&&std::isfinite(s.dustNormal.y);
}
void poseImpact(Lease& s,RE::NiCamera* cam){
 if(s.impactDone||(!s.impact&&s.hiddenOnce))return;
 if(s.impact&&!s.impactInit)findDustPlane(s);
 s.hiddenOnce=true;s.impactInit=s.impact;
 const float t=s.impact?s.tailAge:1.f;
 if(s.impact&&t>=.96f)s.impactDone=true;
 const RE::NiPoint3 up{0,0,1};
 const float seed=float(&s-leases.data())*2.399963f+s.wait-s.tailAge;
 auto draw=[&](const std::string& name,RE::NiPoint3 point,RE::NiPoint3 axis,float w,float h,float opacity){
  if(opacity<=0)alpha(node(s,name),0);
  else part(s,name,point,axis,w,h,opacity,cam);
 };
 draw("ArcFlash",s.position,up,195+300*t,176+265*t,.77f*(1-t/.155f));
 draw("ArcSmoke",s.position+up*(95*t),up,140+t*225,130+t*242,.62f*(1-t/.82f));
 for(unsigned i=0;i<5;i++){
  float a=seed+i*2.4f,b=.5f+.5f*std::sin(3.51f*a);
  float q=std::max(0.f,t-.018f*i)/(.28f+.105f*b);
  float r=std::min(1.f,q*2.8f);
  RE::NiPoint3 axis{std::cos(a),std::sin(a),.38f*(float(i)-2)};
  auto pos=s.position+axis*((24+55*b)*r)+up*(t*112);
  draw(label("Flare",i),pos,up+axis*.62f,73+101*r,78+128*r,(t<.018f*i?0.f:.89f)*(1-q));
 }
 const auto normal=s.impactGround?s.dustNormal:up;
 const auto tangent=unit(cross(normal,{0,1,0})),other=cross(normal,tangent);
 for(unsigned i=0;i<8;i++){
  float a=seed+i*.785398f+.17f*std::sin(i*4.3f+seed),b=.5f+.5f*std::sin(a*5.4f);
  float q=std::min(1.f,t/(.71f+.24f*b));
  float r=26+(166+67*b)*(1-(1-q)*(1-q)*(1-q));
  auto pos=s.dustOrigin+(tangent*std::cos(a)+other*std::sin(a))*r+normal*(8+25*q);
  draw(label("Dust",i),pos,normal,95+144*q+32*b,38+87*q,s.impactGround?.79f*std::min(1.f,t*13)*(1-q):0.f);
 }
 for(unsigned i=0;i<10;i++){
  float a=seed*2+i*2.4f,b=.5f+.5f*std::sin(a*1.67f);
  auto v=(tangent*std::cos(a)+other*std::sin(a))*(210+315*b)+normal*((s.impactGround?281.f:63.f)+224*std::cos(2.82f*a));
  auto pos=s.position+v*t-up*(383*t*t);
  const bool below=s.impactGround&&(pos-s.dustOrigin).Dot(normal)<0;
  draw(label("Fleck",i),pos,v-up*(766*t),5+6*b,15+33*b,below?0.f:1-t/(.42f+.32f*b));
 }
}
bool poseArc(Lease& s,RE::NiCamera* cam){
 auto* root=s.effect?s.effect->Get3D():nullptr;
 if(!root||!node(s,"ArcHeart"))return false;
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);
 const RE::NiPoint3 up{0,0,1};
 float t=s.wait;
 part(s,"ArcHeart",s.position,s.direction,91,155,s.ended?0.f:1.f,cam);
 part(s,"ArcBurst",s.from+up*28,up,190+300*t,230+300*t,std::max(0.f,1-t/.29f),cam);
 part(s,"ArcMist",s.from+up*(24+66*t),up,188+128*t,115+119*t,.85f*std::max(0.f,1-t/1.65f),cam);
 poseImpact(s,cam);
 constexpr float cadence=.064f;
 const int tick=int(t/cadence);
 for(unsigned i=0;i<26;++i){
  int k=tick-int(i);auto name=label("Wake",unsigned((k+26)%26));
  float stamp=k*cadence,age=t-stamp;
  auto sample=s.trail.at(stamp);
  if(!sample&&!s.ended&&s.trail.count&&stamp>s.trail.samples[s.trail.count-1].time){
   const auto& a=s.trail.samples[s.trail.count-1];
   if(t>a.time)sample=a.point+(s.position-a.point)*((stamp-a.time)/(t-a.time));
  }
  if(!sample){alpha(node(s,name),0);continue;}
  float phase=k*2.39f+float(&s-leases.data())*4.7f;
  float life=1.22f+.29f*std::sin(phase*.53f);
  float fade=std::max(0.f,1-age/life);
  float size=(stamp<.9f?118.f:86.f)*(1+.22f*std::cos(phase))+age*(123+57*std::sin(phase));
  auto point=*sample+RE::NiPoint3{age*(61+49*std::sin(phase)),age*(21+52*std::cos(phase)),age*(36+23*std::sin(phase*.71f))};
  float opacity=(.5f+.15f*std::sin(phase*1.17f))*fade*fade;
  part(s,name,point,{std::sin(phase+age*.4f),std::cos(phase),1},size,size*(1+.26f*std::cos(phase)),opacity,cam);
 }
 root->Update(update);root->UpdateWorldBound();return true;
}
bool pose(Lease& s,RE::NiCamera* cam){
 if(s.mode==Mode::Blast)return poseBlast(s,cam);
 if(s.mode==Mode::Arc)return poseArc(s,cam);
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
 else if(s.mode==Mode::Meteor){desired.scale=s.blast?.32f:.9f;}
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
 // A delayed arc can join mid-flight. Keep the original clock and trail through one retry.
 constexpr float arcDeadline=4.25f;
 bool pending=false;for(auto& s:leases)if(s.active){s.wait+=dt;s.refresh-=dt;if(!s.effect&&s.wait<(s.mode==Mode::Charge?8.f:s.mode==Mode::Arc?arcDeadline:2.2f))pending=true;}
 if(pending)if(auto* lists=RE::ProcessLists::GetSingleton())lists->ForEachModelEffect([&](RE::ModelReferenceEffect* effect){if(!effect||effect->finished||effect->target.get().get()!=p)return RE::BSContainer::ForEachResult::kContinue;
  // Different waves share the form but never a live model instance.
  for(const auto& claimed:leases)if(claimed.effect.get()==effect)return RE::BSContainer::ForEachResult::kContinue;
  for(auto& s:leases)if(s.active&&!s.effect&&s.form==effect->artObject){s.effect.reset(effect);SKSE::log::info("ART_EFFECT slot={} cancelled={} has3D={}",&s-leases.data(),s.cancelled,effect->Get3D()!=nullptr);if(s.cancelled)effect->finished=true;break;}return RE::BSContainer::ForEachResult::kContinue;});
 for(auto& s:leases)if(s.active){const auto i=unsigned(&s-leases.data());if(s.cancelled){if(s.effect||s.wait>=2.2f)finish(s);continue;}if(!s.owner.get()||(s.effect&&s.effect->finished)){cancel(s);continue;}
  if(s.mode==Mode::Charge){if(s.released){s.tailAge+=dt;if(s.tailAge>.12f)s.suspended=true;}else if(s.refresh<=0)s.suspended=true;}else if(s.mode==Mode::Flame&&s.refresh<=0){cancel(s);continue;}else if(s.mode==Mode::Aura&&s.refresh<=0){cancel(s);continue;}
  // Keep the charge instance alive while hidden. Loading is independent of the
  // 0.6-second charge window; never repeatedly cancel a cold clone before ready.
  if(s.effect)s.effect->lifetime=s.effect->age+2.f;
  if(i>=39){if(s.ended||s.refresh<=0){s.ended=true;s.tailAge+=dt;if(s.tailAge>1.76f){cancel(s);continue;}}}
  else if(s.mode==Mode::Meteor){auto projectile=s.projectile.get();if(!projectile){s.ended=true;if(!s.blast||s.posed)s.tailAge+=dt;if(s.tailAge>.5f){cancel(s);continue;}}else{auto* model=projectile->Get3D();s.position=model?model->world.translate:projectile->GetPosition();s.direction=unit(projectile->GetProjectileRuntimeData().linearVelocity,s.direction);history(s,s.position);}}
  if(s.mode==Mode::Arc&&s.effect&&!s.posed&&!s.ended&&!s.arcRetried&&s.wait>=1.95f&&s.wait<arcDeadline&&!s.effect->Get3D()&&p->Get3D(false)){
   s.effect->finished=true;s.effect.reset();s.arcRetried=true;
   submit(p,s.form);
   SKSE::log::info("EX_ARC_RETRY slot={} wait={}",i,s.wait);
   continue;
  }
  if(!s.effect||!s.effect->Get3D()){if(s.wait>=(s.mode==Mode::Charge?8.f:s.mode==Mode::Arc?arcDeadline:1.8f)){SKSE::log::warn("ART_TIMEOUT slot={} model={}",i,s.form?s.form->GetModel():"null");cancel(s);}continue;}s.effect->lifetime=s.effect->age+2.f;
  if(s.mode==Mode::Blast&&s.blastStarted){s.visibleAge=std::chrono::duration<float>(Clock::now()-s.blastVisibleAt).count();if(s.visibleAge>=s.duration){SKSE::log::info("CP179_BLAST_CUT slot={} age={} cutoff={}",i,s.visibleAge,s.duration);if(auto* root=s.effect->Get3D())alpha(root,0);finish(s);continue;}}
  if(!pose(s,cam)){if(s.wait>=(s.mode==Mode::Charge?8.f:s.mode==Mode::Arc?arcDeadline:1.8f)){SKSE::log::warn("ART_POSE_TIMEOUT slot={}",i);cancel(s);}continue;}if(!s.posed){s.posed=true;SKSE::log::info("ART_FIRST_POSE slot={} wait={} model={} pixels=UNVERIFIED",i,s.wait,s.form->GetModel());if(s.mode==Mode::Flame)SKSE::log::info("FLAME_FG_SPRITES_POSE slot={} span={} owner={:08X} style=FG fire=40 haze=8 cylinder09=DETACHED",i,s.span,s.owner.get()?s.owner.get()->GetFormID():0);if(s.mode==Mode::Charge)SKSE::log::info("CHARGE_RING_POSE slot={} owner={:08X} progress={} axis={},{},{} muzzle={},{},{}",i,s.owner.get()?s.owner.get()->GetFormID():0,s.progress,s.direction.x,s.direction.y,s.direction.z,s.position.x,s.position.y,s.position.z);}if(s.mode!=Mode::Blast)s.visibleAge+=dt;if((s.mode==Mode::Round||s.mode==Mode::Blast)&&s.visibleAge>s.duration){if(s.mode==Mode::Blast)SKSE::log::info("BLAST_ART_FINISH slot={} visibleAge={} pixels=UNVERIFIED",i,s.visibleAge);finish(s);}
 }
 if(cam){const auto pulse=blastCamera.next(cameraTime(Clock::now()));if(pulse.strength>0){
  RE::ShakeCamera(pulse.strength,cam->world.translate,pulse.seconds);
  SKSE::log::info("CP180_CAMERA_PULSE strength={} seconds={} simultaneous=MAX_PRIORITY camera=UNVERIFIED",pulse.strength,pulse.seconds);
 }}
}
void resolve(RE::TESDataHandler* data){
 for(unsigned i=0;i<8;++i)starArts[i]=data->LookupForm<RE::BGSArtObject>(0x8BC+i,plugin);
 for(unsigned i=0;i<blastArts.size();++i)blastArts[i]=data->LookupForm<RE::BGSArtObject>(0x888+i,plugin);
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
