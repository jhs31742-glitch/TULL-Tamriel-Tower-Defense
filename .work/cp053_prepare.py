from pathlib import Path
import shutil,json,hashlib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP053_FLAME_CP038_RESTORE';e.mkdir(exist_ok=True);m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not (e/'INSTALLED_PRE_HASHES.json').exists()
(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2));pr=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(pr/n):sha(pr/n) for n in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2));shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),e/'CP052_FAILED_RUNTIME.log')
old=r/'evidence/CP040_RING_AND_REVIEW/NATIVE_BEFORE/engine_art_vfx.inl';baseline=old.read_text(encoding='utf-8');shutil.copy2(old,e/'CP038_engine_art_vfx.inl')
source=r/'evidence/CP038_CHARGE_FLAME_MORTAR/CANDIDATE/Data';post=json.loads((r/'evidence/CP038_CHARGE_FLAME_MORTAR/INSTALLED_POST_HASHES.json').read_text())
for p in [source/'meshes/TTTD/CP031/Flame.nif',*(source/'textures/TTTD/CP038').glob('*.dds')]:
 rel=p.relative_to(source).as_posix();assert sha(p)==post[rel],rel;dst=e/'CANDIDATE/Data'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8');s=s.replace('float particleSampleAt{.15f},wait{}','float wait{}')
start=s.index('void flame(Slot&');end=s.index('\nvoid shot(',start);bs=baseline.index('void flame(Slot&');be=baseline.index('\nvoid shot(',bs);s=s[:start]+baseline[bs:be]+s[end:]
a=s.index('// A pose refresh must not');b=s.index('bool pose(Lease&',a)
helper='''// CP053: restore the complete CP038 flame pose contract together with its NIF.
// Includes external ADDN5/34 and Cylinder09; do not suppress either branch.
bool poseFlameCP038(Lease& s){
 auto* root=s.effect?s.effect->Get3D():nullptr;if(!root)return false;
 RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);
 auto* axis=node(s,"AS_BeamAxis");if(!axis||!axis->parent)return false;
 RE::NiTransform desired;desired.translate=s.position;desired.rotate=frame(s.direction);desired.scale=1.f;
 for(int r=0;r<3;r++){desired.rotate.entry[r][0]*=1.15f;desired.rotate.entry[r][1]*=s.span/512.f;desired.rotate.entry[r][2]*=1.15f;}
 auto local=tttd::artLocalPose(axis->parent->world,desired);if(!local)return false;axis->local=*local;
 alpha(root,1.f);root->Update(update);root->UpdateWorldBound();return true;
}
'''
s=s[:a]+helper+s[b:];s=s.replace('bool pose(Lease& s,RE::NiCamera* cam){','bool pose(Lease& s,RE::NiCamera* cam){\n if(s.mode==Mode::Flame)return poseFlameCP038(s);')
s=s.replace('RE::NiUpdateData update{};if(s.mode==Mode::Flame)flameWorldPose(root,update);else{update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);}','RE::NiUpdateData update{};update.flags.set(RE::NiUpdateData::Flag::kDirty);root->Update(update);')
a=s.index(' else if(s.mode==Mode::Flame){');b=s.index(' else if(s.mode==Mode::Meteor)',a);s=s[:a]+s[b:]
s=s.replace('(s.mode==Mode::Charge||s.mode==Mode::Flame)&&s.suspended','s.mode==Mode::Charge&&s.suspended')
a=s.index(' // The approved flame has');b=s.index(' // Suppress the original fireball',a);s=s[:a]+s[b:]
s=s.replace('if(s.mode==Mode::Flame){flameWorldPose(root,update);flameParticleSample(s);}else{root->Update(update);root->UpdateWorldBound();}','root->Update(update);root->UpdateWorldBound();')
a=s.index('else if(s.mode==Mode::Flame){if(s.refresh<=0');b=s.index('else if(s.mode==Mode::Aura',a);s=s[:a]+'else if(s.mode==Mode::Flame&&s.refresh<=0){cancel(s);continue;}'+s[b:]
s=s.replace('FLAME_EMBEDDED_CLOCK_PRESERVED_POSE','FLAME_CP038_RESTORED_POSE').replace('persistentLease=true','baseline=CP038 externalADDN=5,34 cylinder09=VISIBLE')
assert 'flameWorldPose' not in s and 'flameParticleSample' not in s and 'Cylinder09' not in s.split('bool pose(Lease&')[1]
p.write_text(s,encoding='utf-8')
for p in [r/'Source/Native/CMakeLists.txt',r/'Source/Native/plugin.cpp',r/'Source/Native/progression_panel.inl']:
 s=p.read_text(encoding='utf-8').replace('0.6.18','0.6.19').replace('cp052','cp053').replace('{0,6,18,0}','{0,6,19,0}');p.write_text(s,encoding='utf-8')
print('CP038 Flame/5DDS restored in candidate; flame activation exact original; non-flame presentation preserved')
