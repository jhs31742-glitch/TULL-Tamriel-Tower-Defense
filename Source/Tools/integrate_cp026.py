from pathlib import Path
r=Path('G:/SkyrimDev/TTTD');p=r/'Source/Native/plugin.cpp';s=p.read_text(encoding='utf-8-sig')
def replace(a,b):
 global s
 assert a in s,a[:100]
 s=s.replace(a,b)
replace('void publish() {','#include "approved_vfx.inl"\nvoid publish() {')
replace('void retire(Slot& slot){','void retire(Slot& slot){\n approvedVfx::retireOwner(slot.turret);')
replace('tttd::placement::clear();projectileProbes.clear();frostChargeProbes.clear();','tttd::placement::clear();approvedVfx::clear();projectileProbes.clear();')
replace('tickProjectileProbes(elapsed);tickFrostChargeProbes(elapsed);','tickProjectileProbes(elapsed);')
replace('auto* cam=pc?camera(pc->cameraRoot.get()):nullptr;','auto* cam=pc?camera(pc->cameraRoot.get()):nullptr;approvedVfx::tick(dt,cam);')
replace('if(auto* aura=root->GetObjectByName("HTBuffAura")){aura->local.scale=s.buff.left>0?1.f+.025f*std::sin(s.left*4):.001f;world(aura);}','if(auto* aura=root->GetObjectByName("HTBuffAura")){aura->local.scale=.001f;world(aura);}approvedVfx::buff(s,static_cast<unsigned>(idx),dt);')
replace('if(s.kind!=tttd::TurretKind::Rapid)prewarmMagicModels();','// Approved direct presentation no longer depends on the failed magic model cache.')
start=s.index('   if(s.kind==tttd::TurretKind::LongRange){\n    if(!aligned||!a)');end=s.index('   if(aligned&&muzzle&&bullet',start)
s=s[:start]+'''   if(s.kind==tttd::TurretKind::LongRange||s.kind==tttd::TurretKind::Howitzer){
    if(!aligned)s.charged=false;
    else{if(!s.charged&&s.cooldown<=.6f){s.charged=true;if(s.cooldown<=0)s.cooldown=.6f;}approvedVfx::charge(s,static_cast<unsigned>(idx),firePoint,true,dt);}
   }
'''+s[end:]
replace('firing=s.kind!=tttd::TurretKind::Heavy||tttd::growth::flameActive(s.flamePhase);','firing=s.kind!=tttd::TurretKind::Heavy||tttd::growth::flameActive(s.flamePhase);\n    if(s.kind==tttd::TurretKind::Heavy)approvedVfx::flame(s,static_cast<unsigned>(idx),firePoint,predicted-firePoint,profile.range,firing,dt);')
replace('RE::ProjectileHandle result; RE::Projectile::Launch(&result,launch);','RE::ProjectileHandle result;const bool coneShot=s.kind==tttd::TurretKind::Heavy;if(!coneShot)RE::Projectile::Launch(&result,launch);')
start=s.index('     if(result&&s.kind==tttd::TurretKind::Heavy){for(float spread:');end=s.index('     if(result&&s.kind==tttd::TurretKind::Rapid)',start)
s=s[:start]+'''     if(result&&(s.kind==tttd::TurretKind::LongRange||s.kind==tttd::TurretKind::Howitzer)){s.charged=false;s.chargeTime=0;}
     if(result){result.get()->GetProjectileRuntimeData().range=profile.range;approvedVfx::shot(t.get(),result,s.kind,origin,origin+d);}
'''+s[end:]
replace('     if(result) {\n      result.get()->GetProjectileRuntimeData().transparency=1.f;','     if(result||coneShot) {\n      if(result){result.get()->GetProjectileRuntimeData().transparency=1.f;')
replace('      if(s.kind==tttd::TurretKind::Heavy)flamePulse','      }\n      if(s.kind==tttd::TurretKind::Heavy)flamePulse')
replace('  if(!firing&&s.flameAudio){','  if(s.kind==tttd::TurretKind::Heavy&&!firing)approvedVfx::flame(s,static_cast<unsigned>(idx),{}, {},0,false,dt);\n  if(!firing&&s.flameAudio){')
replace('frostChargeArt=data->LookupForm<RE::BGSArtObject>(0x82B,plugin);','approvedVfx::buffShader=data->LookupForm<RE::TESEffectShader>(0x82E,plugin);frostChargeArt=data->LookupForm<RE::BGSArtObject>(0x82B,plugin);')
replace('PluginVersion({0,6,0,0})','PluginVersion({0,6,1,0})') if 'PluginVersion({0,6,0,0})' in s else None
s=s.replace('0,6,0,0','0,6,1,0')
p.write_text(s,encoding='utf-8')
p=r/'Source/Native/turret_profiles.hpp';s=p.read_text();assert 'Trajectory::Direct,1230,90' in s;s=s.replace('Trajectory::Direct,1230,90','Trajectory::Direct,(2000.f/1.3f),90');p.write_text(s)
p=r/'Source/Native/CMakeLists.txt';s=p.read_text();s=s.replace('VERSION 0.6.0','VERSION 0.6.1');p.write_text(s)
print('CP026_SOURCE_INTEGRATED')
