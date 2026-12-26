// Positions only. The HUD renders the particles, never retaining retired references.
namespace tacticalFX {
struct Burst {
 std::array<RE::NiPoint3,3> points{};
 unsigned count{};
 std::uint64_t generation{};
 Clock::time_point started{};
};
std::array<Burst,2> bursts{};
void begin(bool recall,const std::array<RE::NiPoint3,3>& points,unsigned count){
 auto& b=bursts[recall?0:1];
 b={};b.generation=epoch.load();b.started=Clock::now();b.count=std::min(count,3u);
 for(unsigned i=0;i<b.count;++i)b.points[i]=points[i];
 SKSE::log::info("TACTICAL_FX {} count={}",recall?"recall":"redeploy",b.count);
}
void emit(std::string& out,RE::PlayerCharacter* player,RE::NiCamera* cam,RE::PlayerCamera* pc,bool show){
 for(unsigned k=0;k<bursts.size();++k){
  auto& b=bursts[k];if(!b.count)continue;
  float age=std::chrono::duration<float>(Clock::now()-b.started).count();
  if(age>1.55f||b.generation!=epoch.load()){b.count=0;continue;}
  if(!show||!cam||!pc||!player)continue;
  const auto base=player->GetPosition();
  const bool first=pc->IsInFirstPerson();
  auto project=[&](RE::NiPoint3 q){
   float x{},y{},z{};
   if(!cam->WorldPtToScreenPt3(q,x,y,z,1e-5f)||!(z>0&&x>-.35f&&x<1.35f&&y>-.5f&&y<1.5f))return std::string("null");
   return std::format("[{:.5f},{:.5f}]",x,1-y);
  };
  const auto body=base+RE::NiPoint3{0,0,76};
  auto sink=first?std::string("null"):project(body);
  for(unsigned i=0;i<b.count;++i){
   const auto q=b.points[i]+RE::NiPoint3{0,0,57};
   const float distance=length(q-body);
   if(!std::isfinite(distance))continue;
   auto center=distance>3500||distance<24?std::string("null"):project(q);
   if(center!="null"&&!clear(player,cam->world.translate,q))center="null";
   if(center=="null"&&k==1)continue;
   if(out.size()>1)out+=",";
   out+=std::format(R"({{"id":-3,"recall":{},"slot":{},"age":{:.4f},"fp":{},"pos":{},"top":{},"sink":{},"far":{},"dz":{:.1f}}})",
     k==0,i,age,first,center,center=="null"?std::string("null"):project(q+RE::NiPoint3{0,0,45}),sink,distance>500,q.z-body.z);
  }
 }
}
}
