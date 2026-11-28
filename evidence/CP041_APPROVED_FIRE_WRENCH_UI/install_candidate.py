from pathlib import Path
import subprocess,hashlib,json,shutil,re,difflib,zipfile
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'RESULT.json').exists()
assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}'],capture_output=True).returncode==0,'Game running; do not operate it'
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());assert all(sha(mod/k)==v for k,v in pre.items()),'Installed file drift before update'
for flavor in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig');log=(e/f'BUILD_{flavor}.log').read_text(encoding='utf-8-sig');assert 'TTTDNative.dll' in log and not re.search(r'error (?:C\d+|LNK\d+)',log)
assert json.loads((e/'UI_TEST.json').read_text())['status']=='PASS'
allowed_native={'engine_art_vfx.inl','CMakeLists.txt','plugin.cpp','progression_panel.inl'}
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.name not in allowed_native:assert p.read_bytes()==(r/'Source/Native'/p.name).read_bytes(),p.name
assert (e/'NATIVE_BEFORE/progression_panel.inl').read_text(encoding='utf-8').replace('0.6.1-cp026','0.6.11-cp041')==(r/'Source/Native/progression_panel.inl').read_text(encoding='utf-8')
assert (e/'BALANCE_EXPORT_BEFORE.cpp').read_text(encoding='utf-8').replace('0.6.10-cp040','0.6.11-cp041')==(r/'Source/Tools/export_balance.cpp').read_text(encoding='utf-8')
reports=json.loads((e/'ASSET_VERIFICATION.json').read_text());assert len(reports)==2
for report in reports:assert sha(e/'CANDIDATE/Data'/report['path'])==report['sha256']
stage=e/'UPDATE_STAGE';shutil.copytree(r/'evidence/CP040_RING_AND_REVIEW/UPDATE_STAGE',stage,dirs_exist_ok=True,ignore=shutil.ignore_patterns('RELEASE_NOTES*'));shutil.copytree(e/'CANDIDATE/Data',stage,dirs_exist_ok=True);shutil.copy2(r/'build/native/Release/TTTDNative.dll',stage/'SKSE/Plugins/TTTDNative.dll');shutil.copy2(e/'AUDIT_KO.md',stage/'RELEASE_NOTES_CP041_KO.md')
targets={p.relative_to(e/'CANDIDATE/Data').as_posix() for p in (e/'CANDIDATE/Data').rglob('*') if p.is_file()}|{'SKSE/Plugins/TTTDNative.dll','RELEASE_NOTES_CP041_KO.md'}
allowed_changed={'meshes/TTTD/CP031/Flame.nif','meshes/TTTD/Weapons/TTTD_Wrench.nif','SKSE/Plugins/TTTDNative.dll','PrismaUI/views/TTTD/panel.html','PrismaUI/views/TTTD/panel.js','PrismaUI/views/TTTD/panel-preview.js','PrismaUI/views/TTTD/wheel.html','textures/TTTD/CP041/WrenchLineGlow.dds','textures/TTTD/CP041/FG_FireHazeGradient.dds','RELEASE_NOTES_CP041_KO.md','meta.ini'}|{'PrismaUI/views/TTTD/images/'+kind+'.png' for kind in ['Rapid','Heavy','LongRange','Howitzer','Wrench']}
actual={rel for rel in targets if not (mod/rel).exists() or sha(mod/rel)!=sha(stage/rel)};assert actual<=allowed_changed,actual-allowed_changed
assert not any('TTTDSettings.ini' in rel or rel=='TULL Tamriel Tower Defense.esp' for rel in actual)
changes=[]
def replace(dst,raw):
 dst=dst.resolve();assert dst.is_relative_to(mod) or dst.is_relative_to(r);old=dst.read_bytes() if dst.exists() else None
 if old==raw:return
 key='MOD/'+dst.relative_to(mod).as_posix() if dst.is_relative_to(mod) else 'PROJECT/'+dst.relative_to(r).as_posix()
 if old is not None:p=e/'TRANSACTION_BEFORE'/key;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 changes.append((dst,old));dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.cp041-stage');tmp.write_bytes(raw);tmp.replace(dst);assert dst.read_bytes()==raw
try:
 for rel in sorted(targets):raw=(stage/rel).read_bytes();replace(mod/rel,raw);replace(r/'assets/Data'/rel,raw)
 replace(mod/'meta.ini',re.sub(r'(?m)^version=.*$','version=0.6.11-cp041',(mod/'meta.ini').read_text(encoding='utf-8-sig')).encode('utf-8'))
 banner='> 최신 후보 **0.6.11-cp041 / 2026-11-27**: 사용자 승인 **F-G 화염 / W-C 전체 라인 금빛 스패너** 및 현재 D청동 포탑·스패너 UI 이미지5종을 DEV에 반영. 원본 FireSpray116블록/컨트롤러 연결 보존, 리본 억제·입자 원뿔 확산·옅은 연무, 스패너 네 재질만 글로우. 작업대·정비·선택휠 이미지 캐시와 native/HTML 버전 표기 갱신. DEV/PUBLIC 빌드·각 CTest3개·UI7화면·자산/설치 검사 통과. **게임 미실행: 실제 화염·글로우·시안 일치·성능은 사용자 확인 전.** C-B 충전·정비A·D청동·강화 후 최대+200/곡사포 최소250·개인 설정·프로필·SE/AE 정책 보존. evidence/CP041_APPROVED_FIRE_WRENCH_UI 참조.\n\n---\n\n'
 for rel in ['README_KO.md','NEXT_STAGE.md','RUNTIME_TARGETS.md']:p=r/rel;replace(p,(banner+p.read_text(encoding='utf-8')).encode('utf-8'))
 assert all(sha(Path(p))==h for p,h in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
 post={p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()};assert all(post.get(k)==h for k,h in pre.items() if k not in allowed_changed);assert set(post)-set(pre)<=allowed_changed
 for rel in targets:assert sha(mod/rel)==sha(stage/rel)==sha(r/'assets/Data'/rel)
 assert sha(mod/'TULL Tamriel Tower Defense.esp')==pre['TULL Tamriel Tower Defense.esp'];assert sha(mod/'meshes/TTTD/CP040/ChargeRing.nif')==pre['meshes/TTTD/CP040/ChargeRing.nif']
 packages=[]
 for flavor in ['DEV','PUBLIC']:
  z=r/'releases'/f'TULL Tamriel Tower Defense - 0.6.11-cp041 {flavor} Update Candidate.zip'
  with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as archive:
   for p in sorted(stage.rglob('*')):
    if p.is_file():rel=p.relative_to(stage).as_posix();src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and rel=='SKSE/Plugins/TTTDNative.dll' else p;archive.write(src,rel)
  with zipfile.ZipFile(z) as archive:
   assert 'SKSE/Plugins/TTTDSettings.ini' not in archive.namelist()
   for item in archive.namelist():src=r/'build/native-public/Release/TTTDNative.dll' if flavor=='PUBLIC' and item=='SKSE/Plugins/TTTDNative.dll' else stage/item;assert hashlib.sha256(archive.read(item)).hexdigest()==sha(src)
  packages.append(dict(flavor=flavor,path=str(z),sha256=sha(z)))
 (e/'INSTALLED_POST_HASHES.json').write_text(json.dumps(post,indent=2));(e/'INSTALL_VERIFICATION.json').write_text(json.dumps(dict(status='PASS',changedOld=sorted(k for k,v in pre.items() if post[k]!=v),added=sorted(set(post)-set(pre)),ESP='SHA-identical',charge='SHA-identical',nonTargetNativeInstalledAndProfiles='SHA-identical'),indent=2))
 (e/'RESULT.json').write_text(json.dumps(dict(version='0.6.11-cp041',install=str(mod),DLL=sha(mod/'SKSE/Plugins/TTTDNative.dll'),ESP=sha(mod/'TULL Tamriel Tower Defense.esp'),build='DEV/PUBLIC PASS',tests='3/3 each',ui='7 preview views PASS; 5 images decoded and cache version verified',flame='F-G implemented using existing native particles; USER_GAME_TEST_PENDING',wrench='W-C entire linework gold glow; bronze/iron surface shaders unchanged',game='NOT_LAUNCHED_OR_OPERATED',UIImages='current D bronze assets; W-C glow; corrected wrench icon lighting',packages=packages),indent=2))
 diff=[]
 for p in (e/'NATIVE_BEFORE').iterdir():
  if p.name in allowed_native:diff+=difflib.unified_diff(p.read_text(encoding='utf-8').splitlines(True),(r/'Source/Native'/p.name).read_text(encoding='utf-8').splitlines(True),fromfile='before/'+p.name,tofile='after/'+p.name)
 (e/'SOURCE_DIFF.patch').write_text(''.join(diff),encoding='utf-8');print('CP041_DEV_INSTALL_PACKAGE_VERIFY_PASS',json.loads((e/'RESULT.json').read_text()))
except:
 for dst,old in reversed(changes):
  if old is not None:dst.write_bytes(old)
  elif dst.exists():dst.unlink()
 raise
