from pathlib import Path
e=Path(__file__).parent;native=e/'CANDIDATE/Native'
def edit(name,changes):
 p=native/name;s=p.read_text(encoding='utf-8-sig')
 for old,new in changes:
  assert old in s,(name,old[:90]);s=s.replace(old,new)
 p.write_text(s,encoding='utf-8')
edit('plugin.cpp',[
 ('#include "placement_hook.hpp"','#include "placement_hook.hpp"\n#include "ballistic_budget.hpp"'),
 ('#include "approved_vfx.inl"','#include "engine_baseline_vfx.inl"'),
 ('tickShotAudits(elapsed);','tttd::trace::tick(elapsed);'),
 ('shotAudits.clear();','tttd::trace::clear();'),
 ('std::optional<RE::NiPoint3> lobVelocity;','std::optional<RE::NiPoint3> lobVelocity;float plannedFlight=length(d)/std::max(1.f,profile.projectileSpeed),travelBudget=profile.range;'),
 ('lobVelocity=velocity;','lobVelocity=velocity;plannedFlight=arc->time;travelBudget=tttd::lobTravelBudget(profile.range,*arc,g);'),
 ('result.get()->GetProjectileRuntimeData().range=profile.range;approvedVfx::shot','result.get()->GetProjectileRuntimeData().range=travelBudget;tttd::trace::begin(result,a.get(),static_cast<unsigned>(s.kind),origin,plannedFlight,travelBudget);approvedVfx::shot'),
 ('if(s.shot%12==0&&shotAudits.size()<12)shotAudits.push_back({result,a->GetHandle(),origin,auditHealth,0,static_cast<unsigned>(s.kind),coneShot});','// Physical shots are followed through their actual lifetime, not one fixed HP sample.'),
 ('const float auditHealth=a->AsActorValueOwner()?a->AsActorValueOwner()->GetActorValue(RE::ActorValue::kHealth):-1.f;',''),
 ('0.6.2-cp028','0.6.3-cp030'),('{0,6,2,0}','{0,6,3,0}')])
p=native/'plugin.cpp';s=p.read_text();start=s.index('struct ShotAudit ');end=s.index('void tickProjectileProbes',start);s=s[:start]+s[end:];p.write_text(s,encoding='utf-8')
edit('placement_hook.hpp',[
 ('#include "turret_profiles.hpp"','#include "turret_profiles.hpp"\n#include "shot_trace.hpp"'),
 ('return originalArrow?originalArrow(arrow,ref,point,velocity,contact,a,b):nullptr;','if(arrow&&filterContactsFor&&filterContactsFor(arrow))tttd::trace::enqueue({0,arrow->GetFormID(),ref?ref->GetFormID():0,point,0});\n return originalArrow?originalArrow(arrow,ref,point,velocity,contact,a,b):nullptr;'),
 ('return prior?prior(projectile,contacts):true;','const bool owned=projectile&&filterContactsFor&&filterContactsFor(projectile);tttd::trace::ContactScope scope(owned?projectile->GetFormID():tttd::trace::processingProjectile);\n return prior?prior(projectile,contacts):true;'),
 ('if(missile&&filterContactsFor&&filterContactsFor(missile)){','if(missile&&filterContactsFor&&filterContactsFor(missile)){\n  tttd::trace::enqueue({0,missile->GetFormID(),ref?ref->GetFormID():0,point,0});')])
# The arrow observer needs only the immutable callback declaration before its body.
p=native/'placement_hook.hpp';s=p.read_text().replace('if(arrow&&filterContactsFor&&filterContactsFor(arrow))','if(arrow&&filterContactsFor&&filterContactsFor(arrow))');p.write_text(s,encoding='utf-8')
edit('wrench_runtime.inl',[
 ('// Legitimate enemy damage retains the original chain even during a player swing.','if(tttd::trace::processingProjectile&&target)tttd::trace::enqueue({1,tttd::trace::processingProjectile,target->GetFormID(),{},maintenance?0.f:damage});\n // Legitimate enemy damage retains the original chain even during a player swing.')])
edit('CMakeLists.txt',[('VERSION 0.6.2','VERSION 0.6.3')])
edit('math_tests.cpp',[('#include "turret_math.hpp"','#include "turret_math.hpp"\n#include "ballistic_budget.hpp"')])
p=native/'math_tests.cpp';s=p.read_text();at=s.index('int main(');brace=s.index('{',at)+1;s=s[:brace]+'''
 // Independently integrate ascending/descending trajectories. A horizontal range
 // alone clips the 1050-unit shot before its full arc completes.
 for(float distance:{350.f,700.f,1050.f,1365.f})for(float height:{-100.f,0.f,300.f}){
  auto arc=tttd::limitedLob(distance,height,980.f);if(!arc)continue;
  double travel=0;for(int k=0;k<1000;++k){double t=arc->time*(k+.5)/1000;travel+=std::hypot(arc->speed*std::cos(arc->elevation),arc->speed*std::sin(arc->elevation)-980*t)*arc->time/1000;}
  if(tttd::lobTravelBudget(distance,*arc,980.f)<travel+64)return 110;
  if(distance==1050&&height==0&&travel<=1050)return 111;
 }
''' +s[brace:];p.write_text(s,encoding='utf-8')
print('Prepared isolated CP030 native candidate')
