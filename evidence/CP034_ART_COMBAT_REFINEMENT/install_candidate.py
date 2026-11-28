from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile,re,difflib,sys
e=Path(__file__).parent;r=e.parents[1];mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists(),'Completed transaction cannot be rerun'
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game is running'
assert sha(mod/'SKSE/Plugins/TTTDNative.dll')=='81fb8adb04889aa05be2f096772b510b35713af0e4740b33e946ae72c127d24c','Unexpected installed baseline'
for name in ['DEV','PUBLIC']:
 text=(e/f'TEST_{name}.log').read_text(encoding='utf-8-sig');assert '100% tests passed' in text
assert (e/'VERIFICATION.json').exists()
stage=e/'UPDATE_STAGE';shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
dst=stage/'SKSE/Plugins/TTTDNative.dll';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',dst)
shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP034_KO.md')
targets={p.relative_to(stage).as_posix():p for p in stage.rglob('*') if p.is_file()}
pre={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()}
(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps(pre,indent=2))
profile=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)')
profile_files={n:sha(profile/n) for n in ['modlist.txt','plugins.txt','loadorder.txt']}
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod.resolve()) or dst.is_relative_to(r.resolve())
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:
  backup=e/'TRANSACTION_BEFORE'/key;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old)
 changes.append((dst,key,old));dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);assert dst.read_bytes()==raw
try:
 for rel,p in targets.items():replace(mod/rel,p.read_bytes());replace(r/'assets/Data'/rel,p.read_bytes())
 meta=mod/'meta.ini';replace(meta,re.sub(r'(?m)^version=.*$','version=0.6.5-cp034',meta.read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 수정 후보: **0.6.5-cp034 / 2026-11-27**. CP031의 실제 표시 경로를 유지하고, 연사/냉기 독립 탄체·응축/방출·다중 화염·과거 궤적 메테오를 연결했다. 포구 충전의 비행 꼬리 제거, 모델 준비 뒤 비행 상태 1회 복원과 실제/조준 접촉 구분 로그 추가. DEV/PUBLIC 빌드·각 CTest3개·NIF6종 구조/의존성·설치/패키지 해시 검증. **새 게임 실행 미실시: 외형 수용·곡사포 착탄/피해 정상화 미확정.** 개인 INI·ESP/PEX·D 색감·경제·SE/AE 정책과 프로필 유지. 근거 evidence/CP034_ART_COMBAT_REFINEMENT/{AUDIT_KO.md,RESULT.json}.\n\n---\n\n'
 for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:replace(r/name,banner.encode('utf-8')+(r/name).read_bytes())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allowed=set(targets)|{'meta.ini'}
 assert all(post.get(rel)==value for rel,value in pre.items() if rel not in allowed),'Unrelated installed file changed'
 assert all(post[rel]==sha(p) for rel,p in targets.items())
 for rel in ['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDSettings.ini','textures/TTTD/DW_Atlas_d.dds']:assert pre[rel]==post[rel],rel
 assert all(sha(profile/n)==value for n,value in profile_files.items()),'Profile state changed'
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 diff=[]
 for p in sorted((r/'Source/Native').iterdir()):
  if p.is_file():
   old=e/'NATIVE_BEFORE'/p.name;before=old.read_text(encoding='utf-8-sig') if old.exists() else ''
   diff.extend(difflib.unified_diff(before.splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8')
 packages=[]
 for name,folder in [('DEV','native'),('PUBLIC','native-public')]:
  package=r/f'releases/TULL Tamriel Tower Defense - 0.6.5-cp034 {name} Update Candidate.zip'
  with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
   for rel,p in targets.items():z.write(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p,rel)
  with zipfile.ZipFile(package) as z:
   assert z.testzip() is None
   for rel,p in targets.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p)
  packages.append(dict(flavor=name,path=str(package),sha256=sha(package)))
 result=dict(version='0.6.5-cp034',date='2026-11-27',build='DEV/PUBLIC PASS',tests='3/3 each',install=str(mod),DLL=post['SKSE/Plugins/TTTDNative.dll'],packages=packages,nonTargetInstalledPreserved=sum(rel not in allowed for rel in pre),profileHashesPreserved=profile_files,ESP='unchanged',personalSettings='unchanged',defaultDTextures='unchanged',runtime='NOT_RUN; visibility/art acceptance and damage normalization UNVERIFIED',report=str(e/'AUDIT_KO.md'))
 (e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
except Exception:
 for dst,key,old in reversed(changes):
  if old is None:
   if dst.exists():q=e/'FAILED_TRANSACTION_NEW_FILES'/key;q.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(dst),str(q))
  else:dst.write_bytes(old)
 (e/'ROLLBACK.json').write_text(json.dumps(dict(restored=len(changes)),indent=2));raise
