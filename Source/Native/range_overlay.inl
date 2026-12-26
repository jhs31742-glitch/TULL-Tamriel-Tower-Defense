// Cache the ground footprint of the same 3D range used by target acquisition.
// Never draw a guessed horizontal plane through raised ground or a lower floor.
struct RangeGroundCache {RE::ObjectRefHandle owner;std::uint64_t generation{};RE::NiPoint3 center{};float radius{};bool minimum{};unsigned completed{};std::array<std::optional<RE::NiPoint3>,65> points;};
std::array<RangeGroundCache,6> rangeGroundCache;
std::optional<RE::NiPoint3> rangeGround(RE::TESObjectREFR* reference,RE::NiPoint3 point){
 auto* cell=reference->GetParentCell();auto* physics=cell?cell->GetbhkWorld():nullptr;auto* world=physics?physics->GetWorld1():nullptr;auto* player=RE::PlayerCharacter::GetSingleton();if(!world||!player)return {};
 RE::CFilter filter{};player->GetCollisionFilterInfo(filter);filter.SetCollisionLayer(RE::COL_LAYER::kCharController);const float scale=RE::bhkWorld::GetWorldScale();
 auto from=point+RE::NiPoint3{0,0,96},to=point-RE::NiPoint3{0,0,160};RE::BSReadLockGuard lock(physics->worldLock);
 for(unsigned i=0;i<8;++i){auto delta=to-from;float distance=length(delta);if(distance<1)return {};
  RE::hkpWorldRayCastInput input{};input.from=RE::hkVector4(from.x*scale,from.y*scale,from.z*scale,0);input.to=RE::hkVector4(to.x*scale,to.y*scale,to.z*scale,0);input.enableShapeCollectionFilter=true;input.filterInfo=filter;
  RE::hkpWorldRayCastOutput out{};world->CastRay(input,out);if(!out.HasHit()||!out.rootCollidable||!std::isfinite(out.hitFraction))return {};
  auto hit=from+delta*out.hitFraction;if(ignored(out.rootCollidable->GetCollisionLayer())){from=hit+delta*(2.f/distance);continue;}
  alignas(16)float normal[4];_mm_storeu_ps(normal,out.normal.quad);if(!std::isfinite(normal[2])||normal[2]<.5f)return {};return hit;
 }return {};
}
void cacheRangeGround(RangeGroundCache& cache,RE::TESObjectREFR* ref,float radius,bool minimum,tttd::budget::RayBudget& budget){
 auto center=ref->GetPosition();auto handle=ref->CreateRefHandle();const auto generation=epoch.load();
 const bool same=cache.owner==handle&&cache.generation==generation&&cache.radius==radius&&cache.minimum==minimum&&length(cache.center-center)<.01f;
 if(!same){cache={};cache.owner=handle;cache.generation=generation;cache.center=center;cache.radius=radius;cache.minimum=minimum;}
 // Reserve the worst-case CastRay count for one complete sample. Never carry
 // a guessed height into the next tick or draw untested portions of the ring.
 tttd::budget::buildSamples(cache.completed,minimum,budget,[&](unsigned j){const float angle=j*2*pi/64;const RE::NiPoint3 direction{std::cos(angle),std::sin(angle),0};float horizontal=radius;std::optional<RE::NiPoint3> ground;
  for(unsigned k=0;k<4;++k){ground=rangeGround(ref,center+direction*horizontal);if(!ground||minimum)break;auto next=tttd::groundRangeRadius(radius,ground->z-center.z);if(!next){ground.reset();break;}if(std::abs(*next-horizontal)<.1f)break;horizontal=*next;}
  if(ground&&!minimum&&std::abs(length(*ground-center)-radius)>1.f)ground.reset();
  if(ground)ground->z+=3.f;cache.points[j]=ground;
 });
}
std::string rangeOverlay(RE::NiCamera* cam,const tttd::growth::State& progress){
 if(!panelSettings.rangeDisplay||!cam||wheelBlockedContext())return {};
 tttd::budget::RayBudget budget;
 std::string rings;auto ring=[&](RE::TESObjectREFR* ref,float radius,bool minimum,unsigned cacheIndex){
  auto& cache=rangeGroundCache[cacheIndex];cacheRangeGround(cache,ref,radius,minimum,budget);
  std::string lines;std::optional<std::array<float,2>> previous;
  for(const auto& point:cache.points){if(!point){previous.reset();continue;}float x{},y{},z{};
   const bool projected=cam->WorldPtToScreenPt3(*point,x,y,z,1e-5f);
   if(!projected||z<=0||!std::isfinite(x)||!std::isfinite(y)||std::abs(x)>10000||std::abs(y)>10000){previous.reset();continue;}
   const std::array<float,2> current{x,1-y};
   if(previous){auto a=*previous,b=current;if(tttd::clipRangeLine(a,b)){if(!lines.empty())lines+=",";lines+=std::format("[{},{},{},{}]",a[0],a[1],b[0],b[1]);}}
   previous=current;
  }
  if(lines.empty())return;if(!rings.empty())rings+=",";rings+=std::format("{{\"minimum\":{},\"lines\":[{}]}}",minimum,lines);
 };
 static unsigned nextSlot{};const unsigned start=nextSlot++%unsigned(slots.size());
 for(unsigned offset=0;offset<slots.size();++offset){const unsigned i=(start+offset)%unsigned(slots.size());const auto& slot=slots[i];auto ref=slot.turret.get();if(!ref||slot.left<=0||ref->IsDisabled()||!ref->Get3D())continue;
  auto profile=tttd::growth::profile(progress,slot.kind);ring(ref.get(),profile.range,false,2*i);
  if(slot.kind==tttd::TurretKind::Howitzer)ring(ref.get(),tttd::mortarMinimumRange,true,2*i+1);
 }
 return rings.empty()?std::string{}:std::format("{{\"id\":-2,\"rings\":[{}]}}",rings);
}
