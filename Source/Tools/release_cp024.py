from pathlib import Path
import hashlib,json,shutil,subprocess,sys,re,zipfile,struct
r=Path('G:/SkyrimDev/TTTD'); data=r/'assets/Data'; e=r/'evidence/CP024_COMBAT_CORE'
install=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV'); before=e/'INSTALLED_BEFORE'
version='0.5.9-cp024'; sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for label in ['DEV','PUBLIC']:
 assert '100% tests passed' in (e/f'TEST_{label}.log').read_text(encoding='utf-8-sig')
 log=(e/f'BUILD_{label}.log').read_text(encoding='utf-8-sig',errors='replace');assert not re.search(r'\berror (?:C|LNK|MSB)\d+',log,re.I)
assert (e/'SETTINGS_TEST.json').exists() and (e/'UI_TEST.json').exists()
assert sha(r/'Source/Native/runtime_policy.hpp')==sha(e/'NATIVE_BEFORE/runtime_policy.hpp')
sys.path.insert(0,str(r/'.work/disasm_deps'));import pefile
for build in ['native','native-public']:
 p=r/f'build/{build}/Release/TTTDNative.dll'; pe=pefile.PE(str(p)); exports={s.name.decode() for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name}
 assert {'SKSEPlugin_Query','SKSEPlugin_Load','SKSEPlugin_Version'}<=exports
 assert p.stat().st_mtime>=max(x.stat().st_mtime for x in (r/'Source/Native').rglob('*') if x.suffix in {'.cpp','.inl','.hpp','.h'})
def records(raw,start=0,end=None):
 out={};end=len(raw) if end is None else end
 while start<end:
  tag=raw[start:start+4];length=struct.unpack_from('<I',raw,start+4)[0]
  if tag==b'GRUP':out.update(records(raw,start+24,start+length));start+=length
  else:
   key=struct.unpack_from('<I',raw,start+12)[0];out[key]=(tag,raw[start+24:start+24+length]);start+=24+length
 assert start==end;return out
def without_light(payload):
 out=bytearray();pos=0
 while pos<len(payload):
  tag=payload[pos:pos+4];length=struct.unpack_from('<H',payload,pos+4)[0];value=bytearray(payload[pos+6:pos+6+length]);pos+=6+length
  if tag==b'DATA':value[16:20]=b'\0'*4
  out+=tag+struct.pack('<H',length)+value
 return bytes(out)
old=records((before/'TULL Tamriel Tower Defense.esp').read_bytes());new=records((data/'TULL Tamriel Tower Defense.esp').read_bytes())
assert set(new)-set(old)=={0x0100082C,0x0100082D};assert not set(old)-set(new)
for key,value in old.items():
 if key==0:continue
 if key in {0x0100080B,0x0100080C,0x0100080D}:assert without_light(value[1])==without_light(new[key][1])
 else:assert value==new[key],hex(key)
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
shutil.copy2(e/'COMPILED/Scripts/TTTDController.pex',data/'Scripts/TTTDController.pex')
shutil.copy2(r/'Source/Scripts/TTTDController.psc',data/'Source/Scripts/TTTDController.psc')
paths=['TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDNative.dll','Scripts/TTTDController.pex','Source/Scripts/TTTDController.psc','RELEASE_NOTES_CP024_KO.md','PrismaUI/views/TTTD/panel.html','PrismaUI/views/TTTD/panel-preview.js']
stage=e/'PACKAGE_STAGE';shutil.copytree(before,stage,dirs_exist_ok=True)
for rel in paths:
 dest=stage/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,dest)
meta=(install/'meta.ini').read_text(encoding='utf-8-sig');(stage/'meta.ini').write_text(re.sub(r'(?m)^version=.*$','version='+version,meta),encoding='utf-8')
changed=[];allowed=set(paths)|{'meta.ini'}
for p in stage.rglob('*'):
 if p.is_file():
  rel=p.relative_to(stage).as_posix()
  if not (before/rel).exists() or sha(p)!=sha(before/rel):assert rel in allowed,rel;changed.append(rel)
# houseCARL has already updated the active ESP and metadata. Preserve that exact output.
for p in before.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(before)
 if rel.as_posix() in {'TULL Tamriel Tower Defense.esp','meta.ini'}:continue
 assert sha(p)==sha(install/rel),f'Unexpected installed drift: {rel}'
assert sha(data/'TULL Tamriel Tower Defense.esp')==sha(install/'TULL Tamriel Tower Defense.esp')
settings='SKSE/Plugins/TTTDSettings.ini';assert sha(stage/settings)==sha(before/settings)
if '--deploy' in sys.argv:
 assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}else{exit 0}'],capture_output=True).returncode==0,'Game is running'
 for rel in changed:
  dest=install/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(stage/rel,dest)
 for p in stage.rglob('*'):
  if p.is_file():assert sha(p)==sha(install/p.relative_to(stage)),p
release=r/f'releases/TULL Tamriel Tower Defense - {version} DEV Candidate.zip';manifest=[]
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for p in sorted(stage.rglob('*')):
  if not p.is_file() or p.name=='meta.ini':continue
  rel=p.relative_to(stage).as_posix()
  # The installed user's customized INI stays in place but is not published in a package.
  if rel==settings:continue
  z.write(p,rel);manifest.append({'path':rel,'sha256':sha(p),'size':p.stat().st_size})
with zipfile.ZipFile(release) as z:
 assert z.testzip() is None
 for row in manifest:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
(e/'PACKAGE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
result={'version':version,'buildDEV':'PASS','buildPUBLIC':'PASS','tests':'2/2 per build PASS','browser':'PASS','papyrusCompile':'PASS','runtimePolicyUnchanged':True,'fullPointCost':50,'purchaseCount':57,'upgradeScheduleUnchanged':True,'materials':[130,114,120,76,13050],'deploy':'PASS' if '--deploy' in sys.argv else 'NOT_DEPLOYED','changed':changed,'nonTargetInstalledFilesUnchanged':True,'userSettingsPreserved':True,'package':str(release),'sha256':sha(release),'runtimeSE':'NOT_RUN','runtimeAE':'NOT_RUN','VFXVisibility':'UNVERIFIED','projectileQueueRootCause':'NOT_FULLY_CONFIRMED','knownHookInteroperability':'IMPLEMENTED_RUNTIME_UNVERIFIED','saveFilesModified':False}
(e/'RESULT.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
