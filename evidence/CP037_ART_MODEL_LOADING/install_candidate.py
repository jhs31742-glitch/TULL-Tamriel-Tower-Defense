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
allowed={'CMakeLists.txt','engine_art_vfx.inl','plugin.cpp','math_tests.cpp'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
code=(r/'Source/Native/engine_art_vfx.inl').read_text(encoding='utf-8');assert 'CP035' not in code and 'BSModelDB::Demand' not in code and 'SetModel(' not in code
assert json.loads((e/'ESP_SCOPE.json').read_text(encoding='utf-8'))['status']=='PASS'
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP036_ATTACK_GATE_AND_A_BUFF/UPDATE_STAGE',stage,dirs_exist_ok=True,ignore=shutil.ignore_patterns('RELEASE_NOTES*'));shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
# Bundle private non-vanilla texture dependencies of the restored models.
for model in (e/'CANDIDATE/Data/meshes/TTTD/CP031').glob('*.nif'):
 for raw in set(re.findall(rb'textures\\[^\x00-\x1f]+?\.dds',model.read_bytes())):
  rel=raw.decode().replace('\\','/');src=mod/rel
  if src.exists():dst=stage/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
dll=stage/'SKSE/Plugins/TTTDNative.dll';dll.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',dll);shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP037_KO.md')
targets={p.relative_to(stage).as_posix():p for p in stage.rglob('*') if p.is_file()};assert 'SKSE/Plugins/TTTDSettings.ini' not in targets and 'textures/TTTD/DW_Atlas_d.dds' not in targets
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r);old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,key,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp037-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel,p in targets.items():replace(mod/rel,p.read_bytes());replace(r/'assets/Data'/rel,p.read_bytes())
 meta=mod/'meta.ini';replace(meta,re.sub(r'(?m)^version=.*$','version=0.6.8-cp037',meta.read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 후보: **0.6.8-cp037 / 2026-11-27**. CP036 공격 실패(효과171회 획득·최초3D 없음·배치0회), 정비 A안 정상 변경 사용자 확인. 실패한 새 공격 NIF 연결을 제외하고 실제 로딩됐던 CP031 TOAM/바닐라 원본 및 경로 복구. 원본 바이트 보존, 짧은 이동 탄체 배치, 꼬리 없는 충전과 조건부 전용 재질 보정. DEV/PUBLIC 빌드 및 각 CTest3개 통과. **정비 A안 소스·메시 보존. 게임 실행·조작·종료는 사용자만. 이번 후보의 화면·피해 정상화는 미검증.** evidence/CP037_ART_MODEL_LOADING/RESULT.json 및 AUDIT_KO.md 참조.\n\n---\n\n'
 for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:replace(r/name,banner.encode('utf-8')+(r/name).read_bytes())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};changed=set(targets)|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in changed)
 maintenance=['meshes/TTTD/Towers/TTTD_'+x+'.nif' for x in ['Rapid','Heavy','LongRange','Howitzer']]+['meshes/TTTD/TTTD_HoverTurret.nif']
 for rel in maintenance+['SKSE/Plugins/TTTDSettings.ini','textures/TTTD/DW_Atlas_d.dds']:assert pre[rel]==post[rel],rel
 assert (e/'NATIVE_BEFORE/maintenance_a.inl').read_bytes()==(r/'Source/Native/maintenance_a.inl').read_bytes()
 assert all(sha(Path(k))==v for k,v in profiles.items())
 for rel in targets:assert sha(mod/rel)==sha(r/'assets/Data'/rel)==sha(stage/rel),rel
 for row in json.loads((e/'CARRIER_VERIFICATION.json').read_text(encoding='utf-8')):assert sha(mod/f'meshes/TTTD/CP031/{row["model"]}.nif')==row['sha256']
 diff=[]
 for p in (r/'Source/Native').iterdir():
  if p.is_file():
   old=e/'NATIVE_BEFORE'/p.name;diff.extend(difflib.unified_diff((old.read_text(encoding='utf-8-sig') if old.exists() else '').splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8');(e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 packages=[]
 for flavor,folder in [('DEV','native'),('PUBLIC','native-public')]:
  path=r/f'releases/TULL Tamriel Tower Defense - 0.6.8-cp037 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
   for rel,p in targets.items():z.write(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p,rel)
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None
   for rel,p in targets.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p)
  packages.append(dict(flavor=flavor,path=str(path),sha256=sha(path)))
 result=dict(version='0.6.8-cp037',install=str(mod),DLL=post['SKSE/Plugins/TTTDNative.dll'],ESP=post[esp],build='DEV/PUBLIC PASS',tests='3/3 each; short-pulse regression included',ESPscope='only Model.File on 30 ARTO',maintenance='USER_CONFIRMED_CHANGED; source and 5 meshes SHA-identical',carriers='4 files byte-identical to CP031',profiles='SHA-identical',runtime='USER_TEST_PENDING; NO_GAME_LAUNCH',damage='NOT_VERIFIED; gameplay source unchanged',packages=packages)
 (e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
except Exception:
 for dst,key,old in reversed(changes):
  if old is None:
   if dst.exists():q=e/'FAILED_NEW_FILES'/key;q.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(dst),str(q))
  else:dst.write_bytes(old)
 (mod/esp).write_bytes((e/'ESP_BEFORE.esp').read_bytes())
 raise
