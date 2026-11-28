from pathlib import Path
import json,hashlib,shutil,subprocess,zipfile,re,difflib
e=Path(__file__).parent;r=e.parents[1];mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0
assert (e/'ESP_SCOPE.json').exists() and (e/'VERIFICATION.json').exists()
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());profiles=json.loads((e/'PROFILE_PRE_HASHES.json').read_text())
assert sha(mod/'SKSE/Plugins/TTTDNative.dll')=='da210c6a130338c51fd5d729d6a0b9ee027a8157fb8385e491d790fd3aaf9936'
stage=e/'UPDATE_STAGE';shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True)
dst=stage/'SKSE/Plugins/TTTDNative.dll';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',dst)
shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP035_KO.md')
targets={p.relative_to(stage).as_posix():p for p in stage.rglob('*') if p.is_file()}
changes=[]
def replace(dst,raw):
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r)
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:q=e/'TRANSACTION_BEFORE'/key;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(old)
 changes.append((dst,key,old));dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);assert dst.read_bytes()==raw
try:
 for rel,p in targets.items():replace(mod/rel,p.read_bytes());replace(r/'assets/Data'/rel,p.read_bytes())
 meta=mod/'meta.ini';replace(meta,re.sub(r'(?m)^version=.*$','version=0.6.6-cp035',meta.read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 후보: **0.6.6-cp035 / 2026-11-27**. CP034 사용자 공격 VFX 재실패 보존. TOAM 실제 BSFadeNode 원본 기반 native CloneShape 제작, ESP 고정 모델 30개 경로 적용, 런타임 SetModel 제거와 TOAM 모델 준비 검사 복구. DEV/PUBLIC 빌드·각 CTest3개·기하/UV/스타일·ESP 변경 범위 검증. 정비 A/B/C는 승인용 시안만 작성하고 미설치. **게임 실행/화면 복구 여부는 evidence/CP035_TOAM_MODEL_REGRESSION/RUNTIME_RESULT.json 확인; 파일 없으면 미검증.** 기존 비행/피해·D색감·개인설정·경제·SE/AE 정책 보존.\n\n---\n\n'
 for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:replace(r/name,banner.encode('utf-8')+(r/name).read_bytes())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allowed=set(targets)|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed)
 assert all(sha(Path(k))==v for k,v in profiles.items())
 for rel in ['SKSE/Plugins/TTTDSettings.ini','textures/TTTD/DW_Atlas_d.dds','meshes/TTTD/CP031/Aura.nif']:assert pre[rel]==post[rel],rel
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
 diff=[]
 for p in (r/'Source/Native').iterdir():
  if p.is_file():
   old=e/'NATIVE_BEFORE'/p.name
   diff.extend(difflib.unified_diff((old.read_text(encoding='utf-8-sig') if old.exists() else '').splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8')
 packages=[]
 for flavor,folder in [('DEV','native'),('PUBLIC','native-public')]:
  path=r/f'releases/TULL Tamriel Tower Defense - 0.6.6-cp035 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
   for rel,p in targets.items():z.write(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p,rel)
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None
   for rel,p in targets.items():assert hashlib.sha256(z.read(rel)).hexdigest()==sha(r/f'build/{folder}/Release/TTTDNative.dll' if rel=='SKSE/Plugins/TTTDNative.dll' else p)
  packages.append(dict(flavor=flavor,path=str(path),sha256=sha(path)))
 result=dict(version='0.6.6-cp035',install=str(mod),DLL=post['SKSE/Plugins/TTTDNative.dll'],ESP=post['TULL Tamriel Tower Defense.esp'],build='DEV/PUBLIC PASS',tests='3/3 each',packages=packages,nonTargetPreserved=sum(k not in allowed for k in pre),maintenance='new concepts NOT_INSTALLED; awaiting approval',profile='hash-identical',runtime='NOT_YET_RUN')
 (e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
except Exception:
 for dst,key,old in reversed(changes):
  if old is None:
   if dst.exists():q=e/'FAILED_NEW_FILES'/key;q.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(dst),str(q))
  else:dst.write_bytes(old)
 (mod/'TULL Tamriel Tower Defense.esp').write_bytes((e/'ESP_BEFORE.esp').read_bytes())
 raise
