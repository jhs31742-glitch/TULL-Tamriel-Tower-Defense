from pathlib import Path
import subprocess,hashlib,json,shutil,re,difflib,zipfile
e=Path(__file__).parent;r=e.parents[1];mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running: no files changed, do not terminate it'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());profiles=json.loads((e/'PROFILE_PRE_HASHES.json').read_text())
assert all((mod/k).exists() and sha(mod/k)==v for k,v in pre.items()),'Installed files drifted'
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
 log=(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig');assert 'TTTDNative.dll' in log and not re.search(r'error (C\d+|LNK\d+)',log)
allowed={'CMakeLists.txt','engine_art_vfx.inl','plugin.cpp'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
code=(r/'Source/Native/engine_art_vfx.inl').read_text();assert 'BSModelDB::Demand' not in code and 'artResources' not in code and 'SetModel(' not in code
assert 'void(*)(RE::TESObjectREFR*,RE::BGSArtObject*,float,RE::TESObjectREFR*,bool,bool,RE::NiAVObject*,bool)' in code
assert len(json.loads((e/'ATTACK_VERIFICATION.json').read_text()))==5 and len(json.loads((e/'ASSET_VERIFICATION.json').read_text()))==4
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP035_TOAM_MODEL_REGRESSION/CANDIDATE/Data',stage,dirs_exist_ok=True);shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
white=stage/'textures/TTTD/CP026/White.dds';white.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data/textures/TTTD/CP026/White.dds',white)
dll=stage/'SKSE/Plugins/TTTDNative.dll';dll.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',dll);shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP036_KO.md')
targets={p.relative_to(stage).as_posix():p for p in stage.rglob('*') if p.is_file()};assert 'SKSE/Plugins/TTTDSettings.ini' not in targets and 'textures/TTTD/DW_Atlas_d.dds' not in targets
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r)
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key=('MOD/'+dst.relative_to(mod).as_posix()) if dst.is_relative_to(mod) else ('PROJECT/'+dst.relative_to(r).as_posix())
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,key,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp036-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel,p in targets.items():replace(mod/rel,p.read_bytes());replace(r/'assets/Data'/rel,p.read_bytes())
 meta=mod/'meta.ini';replace(meta,re.sub(r'(?m)^version=.*$','version=0.6.7-cp036',meta.read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 후보: **0.6.7-cp036 / 2026-11-27**. CP035 사용자 재실패 확인. 공격 NIF 5종의 중복 부모 연결 및 사전 모델 검사에 의한 전체 요청 차단 수정. 승인된 정비 A안(기체 표면 통전) 적용. DEV/PUBLIC 빌드·각 CTest3개 및 실패 원본→수정 후보 트리 회귀 검사 통과. **게임 실행·조작·종료는 사용자만 수행. 화면·피해·SE/AE 런타임은 사용자 확인 전 미검증.** 증거: evidence/CP036_ATTACK_GATE_AND_A_BUFF/RESULT.json 및 AUDIT_KO.md.\n\n---\n\n'
 for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:replace(r/name,banner.encode('utf-8')+(r/name).read_bytes())
 statepath=r/'evidence/CP035_MAINTENANCE_REVIEW/REVIEW_STATE.json';state=json.loads(statepath.read_text(encoding='utf-8'));state.update(status='USER_APPROVED_A_IMPLEMENTED_CANDIDATE',selected='A',installed=True,gameRuntime=False,version='0.6.7-cp036');replace(statepath,json.dumps(state,ensure_ascii=False,indent=2).encode('utf-8'))
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allowed=set(targets)|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed)
 for rel in ['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDSettings.ini','textures/TTTD/DW_Atlas_d.dds']:assert pre[rel]==post[rel],rel
 assert all(sha(Path(k))==v for k,v in profiles.items())
 for rel in targets:assert sha(mod/rel)==sha(r/'assets/Data'/rel)==sha(stage/rel),rel
 diff=[]
 for p in (r/'Source/Native').iterdir():
  if p.is_file():
   old=e/'NATIVE_BEFORE'/p.name;diff.extend(difflib.unified_diff((old.read_text(encoding='utf-8-sig') if old.exists() else '').splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8');(e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 packages=[]
 for flavor,folder in [('DEV','native'),('PUBLIC','native-public')]:
  path=r/f'releases/TULL Tamriel Tower Defense - 0.6.7-cp036 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
   for rel,p in targets.items():z.write(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p,rel)
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None
   for rel,p in targets.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p)
  packages.append(dict(flavor=flavor,path=str(path),sha256=sha(path)))
 result=dict(version='0.6.7-cp036',install=str(mod),DLL=post['SKSE/Plugins/TTTDNative.dll'],ESP=post['TULL Tamriel Tower Defense.esp'],attackTree='5 FAIL before -> 5 PASS after',build='DEV/PUBLIC PASS',tests='3/3 each',maintenance='A approved, implemented and installed; game pixels UNVERIFIED',profiles='unchanged',nonTargetPreserved=sum(k not in allowed for k in pre),runtime='USER_TEST_PENDING; NO_GAME_LAUNCH',damage='NOT_VERIFIED; gameplay source unchanged',packages=packages)
 (e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
except Exception:
 for dst,key,old in reversed(changes):
  if old is None:
   if dst.exists():q=e/'FAILED_NEW_FILES'/key;q.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(dst),str(q))
  else:dst.write_bytes(old)
 raise
