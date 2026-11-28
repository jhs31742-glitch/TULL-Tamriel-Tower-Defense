from pathlib import Path
import json,hashlib,subprocess,shutil,re,zipfile,difflib
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; do not operate it'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(mod/k)==v for k,v in pre.items() if k not in {'TULL Tamriel Tower Defense.esp','meta.ini'}),'Installed file drift'
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
 assert not re.search(r'error (?:C\d+|LNK\d+)',(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig'))
assert json.loads((e/'UI_LAYOUT/UI_TEST.json').read_text())['status']=='PASS'
assert json.loads((e/'UI_REPAIR/UI_TEST.json').read_text())['status']=='PASS'
assert json.loads((e/'ESP_SCOPE.json').read_text())['status']=='PASS'
report=json.loads((e/'ASSET_VERIFICATION.json').read_text());assert report['status']=='PASS'
for row in report['reports']:assert sha(e/'CANDIDATE/Data'/row['path'])==row['sha256']
assert sha(mod/'meshes/TTTD/CP031/Beam.nif')==pre['meshes/TTTD/CP031/Beam.nif']
allowed_native={'plugin.cpp','CMakeLists.txt','progression_panel.inl','engine_art_vfx.inl','hologram_runtime.inl','combat_runtime.inl','selection_wheel.inl','transport_runtime.inl','art_pose.hpp','math_tests.cpp'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed_native:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP045_VFX_RUNTIME_RECOVERY/UPDATE_STAGE',stage,dirs_exist_ok=True);shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
shutil.copy2(r/'build/native/Release/TTTDNative.dll',stage/'SKSE/Plugins/TTTDNative.dll')
uiFiles=['panel.html','panel.js','panel-preview.js','panel.css','wheel.html']
for name in uiFiles:shutil.copy2(r/'assets/Data/PrismaUI/views/TTTD'/name,stage/'PrismaUI/views/TTTD'/name)
audit=(e/'AUDIT_KO.md').read_text(encoding='utf-8')
(e/'AUDIT_KO.md').write_text(audit,encoding='utf-8');(stage/'RELEASE_NOTES_CP046_KO.md').write_text(audit,encoding='utf-8')
shutil.copy2(mod/'TULL Tamriel Tower Defense.esp',stage/'TULL Tamriel Tower Defense.esp')
targets={x['path'] for x in report['reports']}|{'TULL Tamriel Tower Defense.esp'}|{'SKSE/Plugins/TTTDNative.dll','RELEASE_NOTES_CP046_KO.md'}|{'PrismaUI/views/TTTD/'+name for name in uiFiles}
scriptFiles={f'Source/Scripts/{p.name}':p for p in (r/'Source/Scripts').glob('*.psc')}
for rel,p in scriptFiles.items():
 dst=stage/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
targets|=set(scriptFiles)
shutil.copy2(e/'FULL_AUDIT/AUDIT_KO.md',stage/'AUDIT_CP046_KO.md');targets.add('AUDIT_CP046_KO.md')
removed={'textures/TOAM/VFX/Arcana_Beam_SoftStrip_Neutral.dds'}
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r)
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp046-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel in removed:
  for owner in [mod,r/'assets/Data',stage]:
   dst=owner/rel
   if dst.exists():
    old=dst.read_bytes();assert hashlib.sha256(old).hexdigest()=='bc7dd6a1bbca6e5a58700eb7e81feff240f677cfabf2d832079462d197354d81';backup=e/'REMOVED_NAMESPACE_BACKUP'/rel;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old);changes.append((dst,old));dst.unlink()
 for rel in sorted(targets):replace(mod/rel,(stage/rel).read_bytes());replace(r/'assets/Data'/rel,(stage/rel).read_bytes())
 replace(mod/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.14-cp046',(mod/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 DEV **0.6.14-cp046 / 2026-11-28**: CP038 성공 경로와 CP040~045 실패 비교. 충전·홀로그램 ARTO7개를 실제 성공 CP031/Beam 경로로 복원. 홀로그램 전용 branch/material 및 UV 사전왜곡 텍스처, 화염 주 입자 뜨거운 gradient 복원/외부 ADDN 분리, 곡사포 현재 MPS 합성 방출축을 뒤쪽으로 교정. UI/정비/사거리/개인 설정 보존. 게임 미실행, 실제 복구 미판정. evidence/CP046_ART_BINDING_AND_PARTICLES/RESULT.json 및 AUDIT_KO.md 참조.\n\n---\n\n'
 for rel in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:
  p=r/rel;replace(p,(banner+p.read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allowed=targets|removed|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed);assert set(post)-set(pre)<=allowed
 for rel in targets:assert sha(mod/rel)==sha(stage/rel)==sha(r/'assets/Data'/rel),rel
 assert sha(mod/'TULL Tamriel Tower Defense.esp')==sha(stage/'TULL Tamriel Tower Defense.esp')
 packages=[]
 for flavor in ['DEV','PUBLIC']:
  archive=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.14-cp046 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():
     rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;z.write(src,rel)
  with zipfile.ZipFile(archive) as z:
   assert z.testzip() is None;assert 'SKSE/Plugins/TTTDSettings.ini' not in z.namelist()
   for rel in z.namelist():
    src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else stage/rel;assert hashlib.sha256(z.read(rel)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(archive),sha256=sha(archive)))
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 result=dict(version='0.6.14-cp046',install=str(mod),DLL=sha(mod/'SKSE/Plugins/TTTDNative.dll'),ESP=sha(mod/'TULL Tamriel Tower Defense.esp'),build='DEV/PUBLIC PASS',tests='4/4 each',ui='PASS',assetCount=14,chargeResource='same CP031 Beam path and original geometry; private DDS strings only',hologram='same CP031 Beam path; private branches+materials and folded textures',preserved='ESP only7 Model.File; settings/layout/wrench/maintenance/balance/PEX/non-target files SHA-identical; bundled sources synced; identical shared namespace alias removed',game='NOT_LAUNCHED_OR_OPERATED; VISUAL_RECOVERY_UNVERIFIED',packages=packages)
 (e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
except:
 for dst,old in reversed(changes):
  if old is not None:dst.write_bytes(old)
  elif dst.exists():dst.unlink()
 raise
