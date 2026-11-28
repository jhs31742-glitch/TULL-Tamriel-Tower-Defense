from pathlib import Path
import sys,subprocess,hashlib,json,shutil,re,difflib,zipfile,math
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();esp='TULL Tamriel Tower Defense.esp'
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; do not operate it'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(mod/k)==v for k,v in pre.items() if k not in [esp,'meta.ini']),'Installation drift'
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
 log=(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig');assert 'TTTDNative.dll' in log and not re.search(r'error (?:C\d+|LNK\d+)',log)
allowed={'engine_art_vfx.inl','art_materials.inl','plugin.cpp','CMakeLists.txt'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
scope={'__file__':str(e/'install_ring.py')};exec((r/'evidence/CP037_ART_MODEL_LOADING/verify_esp_scope.py').read_text().split('before=records')[0],scope);before=scope['records'](e/'ESP_BEFORE.esp');after=scope['records'](mod/esp);assert before.keys()==after.keys();changed=[]
for key in before:
 a,b=before[key],after[key];assert a[0]==b[0]
 if a[1]!=b[1]:
  assert key[0]=='ARTO' and (key[1]&0xffffff) in [0x84D,0x84E,0x84F];assert scope['strip_model'](a[1])==scope['strip_model'](b[1]);changed.append(key[1]&0xffffff)
assert set(changed)=={0x84D,0x84E,0x84F};(e/'ESP_SCOPE.json').write_text(json.dumps(dict(status='PASS',records=len(before),changed=changed,fields='3 Model.File only; other record payloads identical'),indent=2));shutil.copy2(mod/esp,e/'CANDIDATE/Data'/esp)
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
model=e/'CANDIDATE/Data/meshes/TTTD/CP040/ChargeRing.nif';n=NifFile(str(model));winding=[]
assert 'AS_BeamAxis' in n.nodes and len(n.shapes)==4
for sh in n.shapes:
 verts,normals=sh.verts,sh.normals;assert all(math.isfinite(v) for p in verts for v in p);dots=[]
 for a,b,c in sh.tris:
  A,B,C=[verts[i] for i in [a,b,c]];u=[B[k]-A[k] for k in range(3)];v=[C[k]-A[k] for k in range(3)];cr=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];normal=[sum(normals[i][k] for i in [a,b,c])/3 for k in range(3)];dots.append(sum(cr[k]*normal[k] for k in range(3)))
 assert min(dots)>0,(sh.name,min(dots));winding.append(dict(name=sh.name,outward=len(dots),degenerate=0))
 for path in sh.shader.textures.values():
  if path:assert (mod/path.replace('\\','/')).exists(),path
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP038_CHARGE_FLAME_MORTAR/UPDATE_STAGE',stage,dirs_exist_ok=True,ignore=shutil.ignore_patterns('RELEASE_NOTES*'));shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',stage/'SKSE/Plugins/TTTDNative.dll');shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP040_KO.md')
targets=[esp,'SKSE/Plugins/TTTDNative.dll','meshes/TTTD/CP040/ChargeRing.nif','RELEASE_NOTES_CP040_KO.md'];changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r);old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp040-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel in targets:
  raw=(stage/rel).read_bytes();replace(mod/rel,raw);replace(r/'assets/Data'/rel,raw)
 replace(mod/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.10-cp040',(mod/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 最新候補 **0.6.10-cp040 / 2026-11-27**: 사용자 승인 충전 C-B 유도 링형만 구현·DEV 반영. 포구 실제 축·균일 확대, 원본 TOAM 그래프 보존 및 기하4블록 교체. DEV/PUBLIC 빌드·각 CTest3개·파일 검사 통과. **화염 F-A/F-B 및 스패너 W-A/W-B 기각. 화염 재시안과 스패너 전체 라인 금빛 발광은 승인 대기·미적용.** 정비A·D청동·강화 후 최대+200/곡사포 최소250·개인 설정·프로필·SE/AE 정책 보존. 게임 실행/조작/종료 없음, 충전 실제 화면은 사용자 검증 전. evidence/CP040_RING_AND_REVIEW 참조.\n\n---\n\n'
 banner=banner.replace('最新候補','최신 후보')
 for rel in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:p=r/rel;replace(p,(banner+p.read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==h for p,h in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 allowed_installed=set(targets)|{'meta.ini'};post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};assert all(post.get(k)==h for k,h in pre.items() if k not in allowed_installed);assert set(post)-set(pre)<=allowed_installed
 for rel in targets:assert sha(mod/rel)==sha(stage/rel)==sha(r/'assets/Data'/rel)
 packages=[]
 for flavor in ['DEV','PUBLIC']:
  z=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.10-cp040 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as archive:
   for p in sorted(stage.rglob('*')):
    if p.is_file():rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;archive.write(src,rel)
  with zipfile.ZipFile(z) as archive:
   for item in archive.namelist():src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and item=='SKSE/Plugins/TTTDNative.dll' else stage/item;assert hashlib.sha256(archive.read(item)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(z),sha256=sha(z)))
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'INSTALL_VERIFICATION.json').write_text(json.dumps(dict(status='PASS',changedOld=[k for k,v in pre.items() if post[k]!=v],added=sorted(set(post)-set(pre)),winding=winding,protected='all non-target installed and native files unchanged; MO2 profile unchanged'),indent=2))
 (e/'RESULT.json').write_text(json.dumps(dict(version='0.6.10-cp040',install=str(mod),DLL=sha(mod/'SKSE/Plugins/TTTDNative.dll'),ESP=sha(mod/esp),chargeModel=sha(mod/'meshes/TTTD/CP040/ChargeRing.nif'),build='DEV/PUBLIC PASS',tests='3/3 each',game='NOT_LAUNCHED_OR_OPERATED',runtime='USER_TEST_PENDING',charge='C-B approved; installed',flame='rejected previous options; revised concept only',wrench='all linework gold revised concept only; NOT entire surfaces',packages=packages),indent=2))
 diff=[]
 for p in (e/'NATIVE_BEFORE').iterdir():
  if p.name in allowed:diff+=difflib.unified_diff(p.read_text(encoding='utf-8').splitlines(True),(r/'Source/Native'/p.name).read_text(encoding='utf-8').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name)
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8');print('CP040_INSTALL_AND_PACKAGE_PASS',json.loads((e/'RESULT.json').read_text()))
except:
 for dst,old in reversed(changes):
  if old is not None:dst.write_bytes(old)
  elif dst.exists():dst.unlink()
 shutil.copy2(e/'ESP_BEFORE.esp',mod/esp)
 raise
