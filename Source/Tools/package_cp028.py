from pathlib import Path
import json,hashlib,shutil,zipfile,difflib,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP028_VFX_REPAIR';data=r/'assets/Data';mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
running=subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True)
assert running.returncode==0,'Game must be closed for deployment'
pre={x['Path'].replace('\\','/'):x['SHA256'].lower() for x in json.loads((e/'PRE_DEPLOY_HASHES.json').read_text(encoding='utf-8-sig'))}
shutil.copy2(mod/'meta.ini',e/'META_BEFORE.ini')
release='RELEASE_NOTES_CP028_KO.md';shutil.copy2(e/'AUDIT_KO.md',data/release)
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
targets=['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDNative.dll','textures/TTTD/CP026/MaintenanceFlow.dds',release]+[f'meshes/TTTD/CP026_{n}.nif' for n in ['Fire','ColdCharge','WarmCharge','Muzzle','Smoke','Rapid','Ice','Meteor']]
backup=e/'INSTALLED_PRE_DEPLOY';backup.mkdir(exist_ok=True)
for rel in targets:
 dst=mod/rel
 if dst.exists():
  b=backup/rel;b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,b)
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,dst);assert sha(dst)==sha(data/rel)
meta=(mod/'meta.ini').read_text(encoding='utf-8-sig').replace('version=0.6.1-cp026','version=0.6.2-cp028')
(mod/'meta.ini').write_text(meta,encoding='utf-8')
allow=set(targets+['meta.ini']);post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()}
for rel,value in pre.items():
 if rel not in allow:assert post.get(rel)==value,('non-target changed',rel)
assert not (set(post)-set(pre)-allow)
package=r/'releases/TULL Tamriel Tower Defense - 0.6.2-cp028 DEV Candidate.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
 for p in data.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(data).as_posix())
 z.writestr('meta.ini','[General]\ngameName=skyrimse\nversion=0.6.2-cp028\nmodid=0\n')
with zipfile.ZipFile(package) as z:
 assert z.testzip() is None
 for rel in targets:assert hashlib.sha256(z.read(rel)).hexdigest()==sha(mod/rel)
diff=[]
for rel in ['plugin.cpp','placement_hook.hpp','approved_vfx.inl','CMakeLists.txt']:
 diff.extend(difflib.unified_diff((e/'NATIVE_BEFORE'/rel).read_text(encoding='utf-8-sig').splitlines(True),(r/'Source/Native'/rel).read_text(encoding='utf-8-sig').splitlines(True),fromfile='before/'+rel,tofile='after/'+rel))
(e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8')
(e/'POST_DEPLOY_HASHES.json').write_text(json.dumps(post,indent=2),encoding='utf-8')
result={'version':'0.6.2-cp028','source':'IMPLEMENTED','static':'PASS 8 NIF/DDS/actual TOAM and POT comparison','build':'DEV and PUBLIC PASS','tests':'3/3 each','deploy':'DEV installed; all targeted files match package/source','nonTargetFiles':'SHA identical including existing personal settings','ESP':'47 records; 43 identical; 4 changed / 6 fields','userPreviousRuntime':'CP026 no CTD/freeze in this run; attack VFX FAIL; maintenance appearance FAIL','runtime':'CP028 NOT_RUN; not a visual or gameplay PASS','package':str(package),'packageSHA256':sha(package),'installedDLLSHA256':sha(mod/'SKSE/Plugins/TTTDNative.dll'),'targets':targets}
(e/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
note='> 최신 후보: **0.6.2-cp028 / 2026-11-21**. 22시 사용자 시험의 공격 VFX/정비 외형 FAIL을 보존. 실제 설치 TOAM/POT NIF 비교, 8종 효과 셰이더 및 정비 회색조 마스크/가산 합성 수정, 장거리·곡사포의 기존 로드된 탄환 경로 복구, 바닐라 폭발 경로, 모든 TTTD 탄의 아군 접촉 필터 및 로딩·착탄·HP 관찰 로그 추가. DEV/PUBLIC 빌드·각 CTest3개·자산·설치/패키지 해시 검증 후 DEV 반영. **CP028 게임 실행 미실시, 효과 정상화·명중 개선·프리징 해소는 미확정.** evidence/CP028_VFX_REPAIR/{AUDIT_KO.md,RESULT.json}. 경제/밸런스/스패너/SE·AE 정책 보존.\n\n---\n'
for name in ['NEXT_STAGE.md','README_KO.md','RUNTIME_TARGETS.md']:
 p=r/name
 if not p.exists():continue
 if p.read_text(encoding='utf-8-sig').startswith('> 최신 후보: **0.6.2-cp028'):continue
 shutil.copy2(p,e/('DOC_BEFORE_'+name));p.write_text(note+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
