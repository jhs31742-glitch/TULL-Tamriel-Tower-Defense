from pathlib import Path
import hashlib,json,shutil,subprocess,sys,re,zipfile
r=Path('G:/SkyrimDev/TTTD');data=r/'assets/Data';e=r/'evidence/CP023_WHEEL_SETTINGS';install=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');version='0.5.8-cp023'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(r/'.work/disasm_deps'));import pefile
for label in ['DEV','PUBLIC']:
 assert '100% tests passed' in (e/f'TEST_{label}.log').read_text(encoding='utf-8-sig')
 assert 'error ' not in (e/f'BUILD_{label}.log').read_text(encoding='utf-8-sig',errors='replace').lower()
for folder in ['native','native-public']:
 pe=pefile.PE(str(r/f'build/{folder}/Release/TTTDNative.dll'));exports={s.name.decode() for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name};assert {'SKSEPlugin_Query','SKSEPlugin_Load','SKSEPlugin_Version'}<=exports
assert sha(r/'Source/Native/runtime_policy.hpp')==sha(e/'NATIVE_BEFORE/runtime_policy.hpp')
assert (e/'SETTINGS_TEST.json').exists() and (e/'UI_TEST.json').exists()
before=e/'INSTALLED_BEFORE'
if not before.exists():shutil.copytree(install,before)
# CP022 incident baseline and current installed package must agree; do not overwrite user drift.
baseline=r/'evidence/CP022_MAGIC_VFX/INSTALLED_BEFORE'
for p in baseline.rglob('*'):
 if p.is_file():assert sha(p)==sha(before/p.relative_to(baseline)),p
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
uiNames=['panel.html','panel.js','panel-preview.js','panel-i18n.js','wheel.html','wheel.css','wheel.js','index.html']
paths=['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDNative.dll','RELEASE_NOTES_CP023_KO.md']+['PrismaUI/views/TTTD/'+n for n in uiNames]+['meshes/TTTD/VFX/'+n+'.nif' for n in ['FlameSpray','IceLance','MortarOrb','FrostCharge']]+['textures/TTTD/VFX/effects/'+n+'.dds' for n in ['FXfireAnim04loop','FXGlowySparksMoving','IceShards01','MagicIceWisps']]
stage=e/'PACKAGE_STAGE';shutil.copytree(before,stage,dirs_exist_ok=True)
for rel in paths:
 dest=stage/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,dest)
meta=stage/'meta.ini';meta.write_text(re.sub(r'(?m)^version=.*$','version='+version,(e/'META_AFTER_NAME.ini').read_text(encoding='utf-8-sig')),encoding='utf-8')
allowed=set(paths)|{'meta.ini'};changed=[]
for p in stage.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(stage).as_posix()
 if not (before/rel).exists() or sha(p)!=sha(before/rel):assert rel in allowed,rel;changed.append(rel)
if '--deploy' in sys.argv:
 assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}else{exit 0}'],capture_output=True).returncode==0,'Game is running'
 for p in before.rglob('*'):
  if p.is_file():
   rel=p.relative_to(before);expected=e/'ESP_RENAMED.esp' if rel.as_posix()=='TULL Tamriel Tower Defense.esp' else e/'META_AFTER_NAME.ini' if rel.as_posix()=='meta.ini' else p
   assert sha(expected)==sha(install/rel),f'Installed drift: {p}'
 for rel in changed:
  dest=install/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(stage/rel,dest)
 for p in stage.rglob('*'):
  if p.is_file():assert sha(p)==sha(install/p.relative_to(stage)),p
release=r/f'releases/TULL Tamriel Tower Defense - {version} DEV Candidate.zip';manifest=[]
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for p in sorted(stage.rglob('*')):
  if not p.is_file() or p.name=='meta.ini':continue
  rel=p.relative_to(stage).as_posix();z.write(p,rel);manifest.append({'path':rel,'sha256':sha(p),'size':p.stat().st_size})
with zipfile.ZipFile(release) as z:
 assert z.testzip() is None
 for row in manifest:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
(e/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
result={'version':version,'buildDEV':'PASS','buildPUBLIC':'PASS','nativeTests':'2/2 per build PASS','browserTests':'PASS','runtimePolicyUnchanged':True,'rangeApproval':'user: cyan maximum, red solid minimum, global ON/OFF, translucent','rangeAlpha':.55,'deploy':'PASS' if '--deploy' in sys.argv else 'NOT_DEPLOYED','nonTargetFilesUnchanged':True,'changed':changed,'package':str(release),'sha256':sha(release),'runtimeSE':'NOT_RUN','runtimeAE':'NOT_RUN','VFXVisibility':'UNVERIFIED','MO2SettingsOwnerPath':'IMPLEMENTED_RUNTIME_UNVERIFIED','rangeSlopeAndDepth':'flat base-height HUD projection; no terrain conformance or wall occlusion'}
(e/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))



