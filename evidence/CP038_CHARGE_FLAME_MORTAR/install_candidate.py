from pathlib import Path
import subprocess,hashlib,json,shutil,re,difflib,zipfile
e=Path(__file__).parent;r=e.parents[1];mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; do not close or control it'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text(encoding='utf-8'));profiles=json.loads((e/'PROFILE_PRE_HASHES.json').read_text(encoding='utf-8'))
esp='TULL Tamriel Tower Defense.esp';assert sha(e/'ESP_BEFORE.esp')==pre[esp]
assert all(sha(mod/k)==v for k,v in pre.items() if k not in (esp,'meta.ini')),'Installed file drift'
# houseCARL records its successful in-place ESP edit time in meta.ini.
(e/'HOUSECARL_META_CHANGE.json').write_text(json.dumps(dict(before=pre['meta.ini'],after=sha(mod/'meta.ini'),reason='houseCARL editedInPlace timestamp',current=(mod/'meta.ini').read_text(encoding='utf-8-sig')),indent=2),encoding='utf-8')
assert sha(mod/esp)==sha(e/'CANDIDATE/Data'/esp)
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
 log=(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig');assert 'TTTDNative.dll' in log and not re.search(r'error (C\d+|LNK\d+)',log)
allowed={'CMakeLists.txt','engine_art_vfx.inl','plugin.cpp','math_tests.cpp','transport_runtime.inl','ballistic_budget.hpp','shot_trace.hpp','placement_hook.hpp','placement_policy.hpp','range_overlay.hpp','range_overlay.inl','turret_profiles.hpp','progression.hpp'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
code=(r/'Source/Native/engine_art_vfx.inl').read_text(encoding='utf-8');assert 'CP035' not in code and 'BSModelDB::Demand' not in code and 'SetModel(' not in code
assert json.loads((e/'ESP_SCOPE.json').read_text(encoding='utf-8'))['status']=='PASS'
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP037_ART_MODEL_LOADING/UPDATE_STAGE',stage,dirs_exist_ok=True,ignore=shutil.ignore_patterns('RELEASE_NOTES*'));shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
# Bundle private non-vanilla texture dependencies of the restored models.
for model in (e/'CANDIDATE/Data/meshes/TTTD/CP031').glob('*.nif'):
 for raw in set(re.findall(rb'textures\\[^\x00-\x1f]+?\.dds',model.read_bytes())):
  rel=raw.decode().replace('\\','/');src=mod/rel
  if src.exists():dst=stage/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
dll=stage/'SKSE/Plugins/TTTDNative.dll';dll.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',dll);shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP038_KO.md')
targets={p.relative_to(stage).as_posix():p for p in stage.rglob('*') if p.is_file()};assert 'SKSE/Plugins/TTTDSettings.ini' not in targets and 'textures/TTTD/DW_Atlas_d.dds' not in targets
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r);old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,key,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp038-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel,p in targets.items():replace(mod/rel,p.read_bytes());replace(r/'assets/Data'/rel,p.read_bytes())
 meta=mod/'meta.ini';replace(meta,re.sub(r'(?m)^version=.*$','version=0.6.9-cp038',meta.read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 후보: **0.6.9-cp038 / 2026-11-27**. CP037 공격 출력 회복은 사용자 확인, 화염 농도·충전·곡사포·사거리 표시·지면 소환은 후속 수정. 전용 화염 텍스처/원본 shader raw patch, 정적 포구 충전, 실제 곡사포 투사체 소유 모델, 초기 거리 이상치 1회 교정, 지면을 반영한 사거리 표시, 세대 핸들 기반 소환 중복 검사. 사용자 추가 지시: **최대 사거리 네 기종 모두 강화 후 +200, 곡사포 최소250**. DEV/PUBLIC 빌드 및 각 CTest3개 통과. **정비 A안 소스·메시 보존. 게임 실행·조작·종료는 사용자만. 이번 후보 화면·명중·소환은 사용자 검증 전.** evidence/CP038_CHARGE_FLAME_MORTAR/RESULT.json 및 AUDIT_KO.md 참조.\n\n---\n\n'
 for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:replace(r/name,banner.encode('utf-8')+(r/name).read_bytes())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};changed=set(targets)|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in changed)
 maintenance=['meshes/TTTD/Towers/TTTD_'+x+'.nif' for x in ['Rapid','Heavy','LongRange','Howitzer']]+['meshes/TTTD/TTTD_HoverTurret.nif']
 for rel in maintenance+['SKSE/Plugins/TTTDSettings.ini','textures/TTTD/DW_Atlas_d.dds']:assert pre[rel]==post[rel],rel
 assert (e/'NATIVE_BEFORE/maintenance_a.inl').read_bytes()==(r/'Source/Native/maintenance_a.inl').read_bytes()
 assert all(sha(Path(k))==v for k,v in profiles.items())
 for rel in targets:assert sha(mod/rel)==sha(r/'assets/Data'/rel)==sha(stage/rel),rel
 for name in ['Beam','Meteor']:assert sha(mod/f'meshes/TTTD/CP031/{name}.nif')==pre[f'meshes/TTTD/CP031/{name}.nif']
 diff=[]
 for p in (r/'Source/Native').iterdir():
  if p.is_file():
   old=e/'NATIVE_BEFORE'/p.name;diff.extend(difflib.unified_diff((old.read_text(encoding='utf-8-sig') if old.exists() else '').splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8');(e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 packages=[]
 for flavor,folder in [('DEV','native'),('PUBLIC','native-public')]:
  path=r/f'releases/TULL Tamriel Tower Defense - 0.6.9-cp038 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
   for rel,p in targets.items():z.write(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p,rel)
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None
   for rel,p in targets.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p)
  packages.append(dict(flavor=flavor,path=str(path),sha256=sha(path)))
 result=dict(version='0.6.9-cp038',install=str(mod),DLL=post['SKSE/Plugins/TTTDNative.dll'],ESP=post[esp],build='DEV/PUBLIC PASS',tests='3/3 each; startup travel, recycled handle, ground range and uniform +200 boundaries',ESPscope='only Model.File on 3 ARTO and 1 PROJ',maintenance='source and 5 meshes SHA-identical',ranges=dict(noUpgrade=[900,900,1738.4615,1250],maximumUpgrade=[1110,1110,2200,1565],mortarMinimum=250,bonus='fixed +200 after upgrades'),profiles='MO2 profile SHA-identical',runtime='USER_TEST_PENDING; NO_GAME_LAUNCH',damage='amount/credit unchanged; mortar initialization changed; actual result UNVERIFIED',packages=packages)
 (e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
except Exception:
 for dst,key,old in reversed(changes):
  if old is None:
   if dst.exists():q=e/'FAILED_NEW_FILES'/key;q.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(dst),str(q))
  else:dst.write_bytes(old)
 (mod/esp).write_bytes((e/'ESP_BEFORE.esp').read_bytes())
 raise
