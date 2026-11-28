from pathlib import Path
import json,shutil,hashlib,zipfile,subprocess,difflib
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');candidate=e/'CANDIDATE';mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game must be closed'
for backup in (e/'NATIVE_BEFORE').iterdir():
 if backup.is_file():assert sha(r/'Source/Native'/backup.name)==sha(backup),('concurrent source change',backup.name)
pre={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps(pre,indent=2))
stage=e/'PACKAGE_STAGE';shutil.copytree(r/'assets/Data',stage,dirs_exist_ok=True)
for p in (candidate/'Data').rglob('*'):
 if p.is_file():dst=stage/p.relative_to(candidate/'Data');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
shutil.copy2(e/'BUILD/Release/TTTDNative.dll',stage/'SKSE/Plugins/TTTDNative.dll')
note='RELEASE_NOTES_CP030_KO.md';shutil.copy2(e/'AUDIT_KO.md',stage/note)
targets=[p.relative_to(candidate/'Data').as_posix() for p in (candidate/'Data').rglob('*') if p.is_file()]+['SKSE/Plugins/TTTDNative.dll',note]
backup=e/'INSTALLED_BEFORE';backup.mkdir(exist_ok=True)
for rel in [*targets,'meta.ini']:
 if (mod/rel).exists():dst=backup/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(mod/rel,dst)
# Materialize only the changed/added native source files after the concurrent-work check.
sourceChanges=[];diff=[]
for p in (candidate/'Native').iterdir():
 if not p.is_file():continue
 dst=r/'Source/Native'/p.name
 if dst.exists() and sha(dst)==sha(p):continue
 old=dst.read_text(encoding='utf-8-sig') if dst.exists() else ''
 diff.extend(difflib.unified_diff(old.splitlines(True),p.read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name))
 shutil.copy2(p,dst);sourceChanges.append(p.name)
(e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8')
for rel in targets:
 dst=mod/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(stage/rel,dst);assert sha(dst)==sha(stage/rel)
 dst=r/'assets/Data'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(stage/rel,dst)
meta=(mod/'meta.ini').read_text(encoding='utf-8-sig').replace('version=0.6.2-cp028','version=0.6.3-cp030');(mod/'meta.ini').write_text(meta,encoding='utf-8')
post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};allow=set(targets+['meta.ini'])
for rel,value in pre.items():
 if rel not in allow:assert post.get(rel)==value,('non-target changed',rel)
assert not(set(post)-set(pre)-allow)
(e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2))
package=r/'releases/TULL Tamriel Tower Defense - 0.6.3-cp030 DEV Baseline Candidate.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
 for p in stage.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(stage).as_posix())
 z.writestr('meta.ini','[General]\ngameName=skyrimse\nversion=0.6.3-cp030\nmodid=0\n')
with zipfile.ZipFile(package) as z:
 assert z.testzip() is None
 for rel in targets:assert hashlib.sha256(z.read(rel)).hexdigest()==post[rel]
result={'version':'0.6.3-cp030','date':'2026-11-22','scope':'FIRST CONTROLLED BASELINE + ballistic travel budget + shot trace + enlarged custom maintenance aura','source':'IMPLEMENTED','build':'DEV and PUBLIC PASS','tests':'3/3 each; includes independent numerical arc travel check','assets':'PASS byte-preserved controls/controllers, custom 4-lane SVG/DDS, full mips','ESP':'46 existing identical; 1 existing ARTO / 2 fields; 3 new ARTOs','deploy':'existing DEV updated; targeted source/package/installed hashes match','nonTargetInstalledFiles':sum(rel not in allow for rel in pre),'runtime':'NOT_RUN; four-attack VFX normalization is NOT complete','art':'old copied POT glyph preview rejected; new original engineering marks enlarged/upward as directed; game appearance unverified','sourceChanges':sourceChanges,'targets':targets,'installedDLL':sha(mod/'SKSE/Plugins/TTTDNative.dll'),'package':str(package),'packageSHA256':sha(package),'preview':str(e/'AURA_REVIEW/PREVIEW/MAINTENANCE_AURA_CP030_LARGE_ENGINEERING.gif')}
(e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
banner='> 최신 후보: **0.6.3-cp030 / 2026-11-22**. 실패한 CP026 입자 풀 제외, 실제 TOAM 원본 ARTO 단일 대조군, 곡사포 비행 한도 분리, shot ID 기반 이동/접촉/피해 요청 추적, 전용 기계 문양의 1.7배 주변 상승 오라를 DEV에 반영. DEV/PUBLIC 빌드·각 CTest3개·자산/ESP/설치/패키지 해시 검증 완료. **1차 원인 분리 후보이며 4종 공격 VFX 해결판이 아님. 게임 실행 미실시, 가시성/피해 개선 미확정.** evidence/CP030_ENGINE_BASELINE/{AUDIT_KO.md,RESULT.json}. 경제·밸런스·SE/AE 및 개인 설정 보존.\n\n---\n'
for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:
 p=r/name;shutil.copy2(p,e/('DOC_BEFORE_'+name));p.write_text(banner+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
