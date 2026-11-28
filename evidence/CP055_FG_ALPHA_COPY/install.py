from pathlib import Path
import json,hashlib,shutil,re,zipfile,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP055_FG_ALPHA_COPY';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in pre.items()),'Installed drift'
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game is running; do not operate it'
assert json.loads((e/'VERIFICATION.json').read_text())['status']=='PASS'
for build in ['native','native-public']:assert '100% tests passed' in (e/f'TEST_{build}.log').read_text(encoding='utf-8-sig')
(data/'SKSE/Plugins').mkdir(parents=True,exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
for name in []:
 p=data/'PrismaUI/views/TTTD'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data/PrismaUI/views/TTTD'/name,p)
shutil.copy2(e/'AUDIT_KO.md',data/'RELEASE_NOTES_CP055_KO.md')
targets={p.relative_to(data).as_posix() for p in data.rglob('*') if p.is_file()};changes=[]
def replace(p,raw):
 assert p.resolve().is_relative_to(m) or p.resolve().is_relative_to(r)
 old=p.read_bytes() if p.exists() else None
 if raw==old:return
 if old is not None:
  base=m if p.resolve().is_relative_to(m) else r;folder='MOD' if base==m else 'PROJECT';backup=e/'TRANSACTION_BEFORE'/folder/p.relative_to(base);backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old)
 changes.append((p,old));p.parent.mkdir(parents=True,exist_ok=True);temp=p.with_name(p.name+'.cp055-stage');temp.write_bytes(raw);temp.replace(p);assert p.read_bytes()==raw
try:
 for rel in sorted(targets):replace(m/rel,(data/rel).read_bytes());replace(r/'assets/Data'/rel,(data/rel).read_bytes())
 replace(m/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.21-cp055',(m/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> **DEV 0.6.21-cp055 / 2026-11-28:** F-G 외형 유지. 일반 Alpha Clone의 원본 반환을 잘못 거부하던 경로를 엔진 CreateDeepCopy 기반2개 독립 알파 속성으로 교체. 생성/분기/배치/양수 투명도 진단 구분. DEV/PUBLIC 빌드 및 각5검사 완료; 새 게임 알파 생성·화면 출력은 미확인. evidence/CP055_FG_ALPHA_COPY/AUDIT_KO.md 참조.\n\n'
 for name in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:replace(r/name,(banner+(r/name).read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()};allowed=targets|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed);assert set(post)-set(pre)<=allowed
 for rel in targets:assert post[rel]==sha(data/rel)==sha(r/'assets/Data'/rel)
 stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP054_FG_VISIBLE_FLAME/UPDATE_STAGE',stage,dirs_exist_ok=True);shutil.copytree(data,stage,dirs_exist_ok=True)
 packages=[];editable={'SKSE/Plugins/TTTDSettings.ini','SKSE/Plugins/TTTD_Hologram_Layout.json'}
 for flavor in ['DEV','PUBLIC']:
  dst=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.21-cp055 {flavor} Local Update Candidate.zip'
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
 result=dict(status='CANDIDATE_INSTALLED',version='0.6.21-cp055',install=str(m),DLL=post['SKSE/Plugins/TTTDNative.dll'],changed=changed,installedFiles=len(post),build='DEV/PUBLIC Release PASS',tests='5/5 each',UI='UNCHANGED from CP052; no new UI test claimed',protected=protected,runtime='NOT_LAUNCHED; FG_ALPHA_DEEPCOPY_IMPLEMENTED; NEW_RUNTIME_UNVERIFIED',packages=packages)
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
except:
 for p,old in reversed(changes):
  if old is not None:p.write_bytes(old)
  elif p.exists():p.unlink()
 raise
