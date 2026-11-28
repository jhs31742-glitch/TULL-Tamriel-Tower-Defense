from pathlib import Path
import json,hashlib,shutil,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP055_FG_ALPHA_COPY';e.mkdir(exist_ok=True);m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not (e/'INSTALLED_PRE_HASHES.json').exists();(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2));pr=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(pr/n):sha(pr/n) for n in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2));shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),e/'CP054_FAILED_RUNTIME.log')
proc=subprocess.run(['C:/Users/jhs31/AppData/Local/Programs/Python/Python313/python.exe','-X','utf8',str(r/'.work/alpha_clone_dump.py')],capture_output=True);assert proc.returncode==0;(e/'SE_ALPHA_CLONE_CODE.txt').write_bytes(proc.stdout)
p=r/'Source/Native/flame_surface.inl';s=p.read_text(encoding='utf-8');needle=' std::vector<Card> cards;';assert needle in s
s=s.replace(needle,''' // NiAlphaProperty::Clone may deliberately return the original. Use the engine
 // deep-copy operation, then keep two immutable blend states per effect instance.
 auto* originalAlpha=g->GetGeometryRuntimeData().alphaProperty.get();if(!originalAlpha)return reject("alpha_source");
 RE::NiPointer<RE::NiAlphaProperty> blend[2];
 for(unsigned k=0;k<2;++k){
  RE::NiPointer<RE::NiObject> raw;originalAlpha->CreateDeepCopy(raw);
  if(!raw)return reject(k?"haze_alpha_deepcopy_null":"fire_alpha_deepcopy_null");
  if(raw.get()==originalAlpha)return reject(k?"haze_alpha_deepcopy_shared":"fire_alpha_deepcopy_shared");
  if(!raw->GetRTTI()||std::strcmp(raw->GetRTTI()->GetName(),"NiAlphaProperty"))return reject("alpha_deepcopy_type");
  auto* alpha=static_cast<RE::NiAlphaProperty*>(raw.get());if(alpha->controllers||alpha->extraDataSize)return reject("alpha_deepcopy_extra_state");
  alpha->SetAlphaTesting(false);alpha->SetAlphaBlending(true);alpha->SetSrcBlendMode(RE::NiAlphaProperty::AlphaFunction::kSrcAlpha);alpha->SetDestBlendMode(k?RE::NiAlphaProperty::AlphaFunction::kInvSrcAlpha:RE::NiAlphaProperty::AlphaFunction::kOne);blend[k].reset(alpha);
 }
 if(blend[0].get()==blend[1].get())return reject("alpha_deepcopy_cross_shared");
 SKSE::log::info("FG_ALPHA_READY strategy=ENGINE_DEEP_COPY distinctFromSource=true fire=SRC_ALPHA_ONE haze=SRC_ALPHA_INV_SRC_ALPHA immutablePerEffect=true");
 std::vector<Card> cards;''')
a=s.index('  auto* originalAlpha=g->GetGeometryRuntimeData()');b=s.index('  copy->name=',a);s=s[:a]+s[b:];s=s.replace('copy->GetGeometryRuntimeData().alphaProperty.reset(alpha);','copy->GetGeometryRuntimeData().alphaProperty=blend[smoke?1:0];');p.write_text(s,encoding='utf-8')
p=r/'Source/Native/engine_art_vfx.inl';s=p.read_text(encoding='utf-8');old=' root->Update(update);root->UpdateWorldBound();return true;\n}\nbool pose(Lease&';new=''' root->Update(update);root->UpdateWorldBound();
 if(!s.posed)SKSE::log::info("FG_INSTANCE_COMMITTED cards={} attached={} sourceHidden={} elapsed={} pixels=UNVERIFIED",s.flameSurface.cards.size(),s.flameSurface.holder->parent==axis,true,s.visibleAge);
 return true;
}
bool pose(Lease&''';assert old in s;s=s.replace(old,new);p.write_text(s,encoding='utf-8')
for p in [r/'Source/Native/CMakeLists.txt',r/'Source/Native/plugin.cpp',r/'Source/Native/progression_panel.inl']:
 s=p.read_text(encoding='utf-8').replace('0.6.20','0.6.21').replace('cp054','cp055').replace('{0,6,20,0}','{0,6,21,0}');p.write_text(s,encoding='utf-8')
print('CP055: two engine deep-copied alpha properties; FG math/texture/geometry unchanged')
