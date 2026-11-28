from pathlib import Path
import json,hashlib,shutil,re,zipfile,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP052_FLAME_AND_SETTINGS';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in pre.items()),'Installed drift'
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game is running; do not operate it'
assert json.loads((e/'VERIFICATION.json').read_text())['status']=='PASS'
(data/'SKSE/Plugins').mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
for name in ['panel.html','panel.js','panel-preview.js','panel-i18n.js']:
 p=data/'PrismaUI/views/TTTD'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data/PrismaUI/views/TTTD'/name,p)
shutil.copy2(e/'AUDIT_KO.md',data/'RELEASE_NOTES_CP052_KO.md')
targets={p.relative_to(data).as_posix() for p in data.rglob('*') if p.is_file()};changes=[]
def replace(p,raw):
 assert p.resolve().is_relative_to(m) or p.resolve().is_relative_to(r)
 old=p.read_bytes() if p.exists() else None
 if raw==old:return
 if old is not None:
  base=m if p.resolve().is_relative_to(m) else r;folder='MOD' if base==m else 'PROJECT';backup=e/'TRANSACTION_BEFORE'/folder/p.relative_to(base);backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old)
 changes.append((p,old));p.parent.mkdir(parents=True,exist_ok=True);temp=p.with_name(p.name+'.cp052-stage');temp.write_bytes(raw);temp.replace(p);assert p.read_bytes()==raw
try:
 for rel in sorted(targets):replace(m/rel,(data/rel).read_bytes());replace(r/'assets/Data'/rel,(data/rel).read_bytes())
 replace(m/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.18-cp052',(m/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> **DEV 0.6.18-cp052 / 2026-11-28:** 화염 위치 갱신의 0시간 제어기 호출 제거, 자체 원뿔 입자 재연결 및 활성 입자 진단 추가. 설정 중복 행 제거·사거리 요약·출시용 DEV 숨김. 충전/홀로그램/곡사포/ESP/전투 수치 유지. 빌드·정적·브라우저 검증 완료, 실제 화염 시각 복구는 미확인. evidence/CP052_FLAME_AND_SETTINGS/AUDIT_KO.md 참조.\n\n'
 for name in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:replace(r/name,(banner+(r/name).read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()};allowed=targets|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed);assert set(post)-set(pre)<=allowed
 for rel in targets:assert post[rel]==sha(data/rel)==sha(r/'assets/Data'/rel)
 stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP051_ATTACK_PRESENTATION/UPDATE_STAGE',stage,dirs_exist_ok=True);shutil.copytree(data,stage,dirs_exist_ok=True)
 packages=[];editable={'SKSE/Plugins/TTTDSettings.ini','SKSE/Plugins/TTTD_Hologram_Layout.json'}
 for flavor in ['DEV','PUBLIC']:
  dst=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.18-cp052 {flavor} Local Update Candidate.zip'
  with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(stage.rglob('*')):
    if p.is_file():
     rel=p.relative_to(stage).as_posix()
     if rel in editable:continue
     src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;z.write(src,rel)
  with zipfile.ZipFile(dst) as z:
   assert z.testzip() is None and not editable.intersection(z.namelist())
   for rel in z.namelist():
    src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else stage/rel;assert hashlib.sha256(z.read(rel)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(dst),sha256=sha(dst)))
 protected=['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDSettings.ini','SKSE/Plugins/TTTD_Hologram_Layout.json','meshes/TTTD/CP031/Beam.nif','meshes/TTTD/CP031/Meteor.nif']
 assert all(post[k]==pre[k] for k in protected)
 changed=[k for k in post if post[k]!=pre.get(k)]
 result=dict(status='CANDIDATE_INSTALLED',version='0.6.18-cp052',install=str(m),DLL=post['SKSE/Plugins/TTTDNative.dll'],changed=changed,installedFiles=len(post),build='DEV/PUBLIC Release PASS',tests='4/4 each',UI='1600x900/1280x720 PASS',protected=protected,runtime='NOT_LAUNCHED; FLAME_OUTPUT_UNVERIFIED',packages=packages)
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
except:
 for p,old in reversed(changes):
  if old is not None:p.write_bytes(old)
  elif p.exists():p.unlink()
 raise
