from pathlib import Path
import json,hashlib,shutil,re,zipfile,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP051_ATTACK_PRESENTATION';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists();pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in pre.items() if k not in {'TULL Tamriel Tower Defense.esp','meta.ini'}),'Installed drift'
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; no game operation permitted'
assert json.loads((e/'VERIFICATION.json').read_text())['status']=='PASS'
for f in ['native','native-public']:assert '100% tests passed' in (e/f'TEST_{f}.log').read_text(encoding='utf-8-sig')
for f in ['EDITOR_TEST.json','UI_LAYOUT/UI_TEST.json','UI_REPAIR/UI_TEST.json']:assert json.loads((e/f).read_text())['status']=='PASS'
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'TTTDNative.dll')
(data/'SKSE/Plugins').mkdir(parents=True,exist_ok=True);(data/'TTTDNative.dll').replace(data/'SKSE/Plugins/TTTDNative.dll')
for name in ['panel.html','panel.js','panel-preview.js','wheel.html','panel.css','panel-i18n.js']:
 p=data/'PrismaUI/views/TTTD'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data/PrismaUI/views/TTTD'/name,p)
shutil.copytree(r/'Source/Tools/HologramEditor',data/'Tools/TTTD_HologramEditor',dirs_exist_ok=True)
shutil.copy2(e/'AUDIT_KO.md',data/'RELEASE_NOTES_CP051_KO.md');shutil.copy2(m/'TULL Tamriel Tower Defense.esp',data/'TULL Tamriel Tower Defense.esp')
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(m) or dst.is_relative_to(r)
 old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 if old is not None:
  owner='MOD' if dst.is_relative_to(m) else 'PROJECT';base=m if owner=='MOD' else r;backup=e/'TRANSACTION_BEFORE'/owner/dst.relative_to(base);backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp051-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 targets={p.relative_to(data).as_posix() for p in data.rglob('*') if p.is_file()}
 protected={'SKSE/Plugins/TTTDSettings.ini','SKSE/Plugins/TTTD_Hologram_Layout.json','meshes/TTTD/CP031/Beam.nif'}
 assert not targets&protected
 for rel in sorted(targets):replace(m/rel,(data/rel).read_bytes());replace(r/'assets/Data'/rel,(data/rel).read_bytes())
 replace(m/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.17-cp051',(m/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> **DEV 0.6.17-cp051 / 2026-11-28:** CP050 설정·왼쪽 메뉴와 확정 홀로그램 배치 유지. 화염은 전용 ADDN1004/MPS 주 분사로 교정, 곡사포 별도 입자 속도 제거·짧은 근접 꼬리, 충전 중심핵 가시성·진행도 발광 보강. 기존87 레코드·전투 판정 보존. 게임 미실행·실제 시각 정상화 미확인. evidence/CP051_ATTACK_PRESENTATION/RESULT.json 및 AUDIT_KO.md 참조.\n\n'
 for name in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:replace(r/name,(banner+(r/name).read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()};allowed=targets|{'meta.ini'}
 assert all(post.get(k)==v for k,v in pre.items() if k not in allowed);assert set(post)-set(pre)<=allowed
 for rel in protected:assert post[rel]==pre[rel],rel
 for rel in targets:assert post[rel]==sha(data/rel)==sha(r/'assets/Data'/rel),rel
 stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP050_SETTINGS_NAV/UPDATE_STAGE',stage,dirs_exist_ok=True);shutil.copytree(data,stage,dirs_exist_ok=True)
 packages=[];editable={'SKSE/Plugins/TTTDSettings.ini','SKSE/Plugins/TTTD_Hologram_Layout.json'}
 for flavor in ['DEV','PUBLIC']:
  dst=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.17-cp051 {flavor} Local Update Candidate.zip'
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
 dst=r/'releases/TTTD Hologram Editor - CP051.zip';editor=data/'Tools/TTTD_HologramEditor'
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(editor.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(editor).as_posix())
 with zipfile.ZipFile(dst) as z:assert z.testzip() is None
 result=dict(status='PASS',version='0.6.17-cp051',install=str(m),DLL=sha(m/'SKSE/Plugins/TTTDNative.dll'),ESP=sha(m/'TULL Tamriel Tower Defense.esp'),installedFiles=len(post),changedOrAdded=len(targets),build='DEV/PUBLIC Release PASS',tests='4/4 each',attackCandidate='Flame private ADDN1004/MPS, mortar zero relative emission velocity and short tail, charge billboard core and progress gain; runtime unverified',installedEditor=str(m/'Tools/TTTD_HologramEditor/index.html'),portableEditor=str(dst),preserved='all non-target installed hashes;87 existing records;Beam model;CP050 settings and navigation;user INI/accepted hologram layout;MO2 profile',layout='CP049 accepted user layout preserved',runtime='NOT_LAUNCHED; VISUAL_RECOVERY_UNVERIFIED',packages=packages)
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
except:
 for p,old in reversed(changes):
  if old is not None:p.write_bytes(old)
  elif p.exists():p.unlink()
 raise
