from pathlib import Path
import struct,json,shutil
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP052_FLAME_AND_SETTINGS';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
p=r/'assets/Data/meshes/TTTD/CP031/Flame.nif';dst=e/'CANDIDATE/Data/meshes/TTTD/CP031/Flame.nif';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,e/'Flame_CP051.nif');src=r/'evidence/CP051_ATTACK_PRESENTATION/MESHES_BEFORE/Flame.nif';dst.write_bytes(src.read_bytes())
# CP048 graph has the autonomous embedded emitter; the native clock-reset bug is corrected below.
a=scope['parse'](dst.read_bytes());assert a[2][95]!=scope['parse'](p.read_bytes())[2][95];assert struct.unpack_from('<I',a[2][95],72)[0]==1
p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8');s=s.replace('float wait{},visibleAge{}','float particleSampleAt{.15f},wait{},visibleAge{}')
needle='bool pose(Lease& s,RE::NiCamera* cam){'
helper='''// A pose refresh must not run animation controllers at time zero. Engine owns
// the particle clock. Recompute world transforms/bounds only, in parent order.
void flameWorldPose(RE::NiAVObject* n,RE::NiUpdateData& update,unsigned depth=0){
 if(!n||depth>32)return;n->UpdateWorldData(&update);
 if(auto* branch=n->AsNode())for(auto& c:branch->GetChildren())if(c)flameWorldPose(c.get(),update,depth+1);
 n->UpdateWorldBound();
}
void flameParticleSample(Lease& s){
 static unsigned budget=48;if(!budget||s.visibleAge<s.particleSampleAt)return;
 s.particleSampleAt+=.5f;--budget;auto* n=node(s,"pFlameSpellBase04");
 if(!n||!n->GetRTTI()||std::strcmp(n->GetRTTI()->GetName(),"NiParticleSystem")){SKSE::log::warn("FLAME_PARTICLE_SAMPLE missing=true age={}",s.visibleAge);return;}
 auto* particles=static_cast<RE::NiParticleSystem*>(n);const auto& system=particles->GetParticleSystemRuntimeData();auto data=particles->GetParticlesRuntimeData().particleData;
 SKSE::log::info("FLAME_PARTICLE_SAMPLE age={} active={} lastUpdate={} suspended={} world={},{},{} pixels=UNVERIFIED",s.visibleAge,data?data->GetActiveVertexCount():0,system.lastUpdate,s.suspended,n->world.translate.x,n->world.translate.y,n->world.translate.z);
}
'''
assert needle in s;s=s.replace(needle,helper+needle)
old='RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);auto* axis='
new='RE::NiUpdateData update{};if(s.mode==Mode::Flame)flameWorldPose(root,update);else{update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);}auto* axis='
assert old in s;s=s.replace(old,new)
s=s.replace('if(s.mode==Mode::Flame)alpha(node(s,"Cylinder09"),0);','if(s.mode==Mode::Flame){alpha(node(s,"Cylinder09"),0);if(auto* glow=node(s,"BrightGlowMesh01"))glow->local.scale=.18f;}')
old='root->Update(update);root->UpdateWorldBound();return true;';new='if(s.mode==Mode::Flame){flameWorldPose(root,update);flameParticleSample(s);}else{root->Update(update);root->UpdateWorldBound();}return true;';assert old in s;s=s.replace(old,new)
s=s.replace('FLAME_MASTER_ATTACHMENT_POSE','FLAME_EMBEDDED_CLOCK_PRESERVED_POSE');p.write_text(s,encoding='utf-8')
for p in [r/'Source/Native/CMakeLists.txt',r/'Source/Native/plugin.cpp',r/'Source/Native/progression_panel.inl',r/'assets/Data/PrismaUI/views/TTTD/panel.js',r/'assets/Data/PrismaUI/views/TTTD/panel-preview.js',r/'assets/Data/PrismaUI/views/TTTD/panel.html']:
 s=p.read_text(encoding='utf-8').replace('0.6.17','0.6.18').replace('cp051','cp052').replace('{0,6,17,0}','{0,6,18,0}');p.write_text(s,encoding='utf-8')
print('CP052 source and flame candidate prepared; charge/hologram/mortar unchanged')
