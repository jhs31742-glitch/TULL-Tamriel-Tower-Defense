from pathlib import Path
import hashlib,json,shutil,zipfile,re,sys,subprocess,difflib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP026_IMPLEMENTATION';data=r/'assets/Data';before=e/'INSTALLED_BEFORE';install=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
baseline=manifest(before);current=manifest(install)
assert {k for k,v in current.items() if baseline.get(k)!=v}<={'TULL Tamriel Tower Defense.esp','meta.ini'},'Unexpected concurrent installed change'
strip_stamp=lambda text:re.sub(r'(?m)^editedInPlace=.*$','editedInPlace=',text)
assert strip_stamp((install/'meta.ini').read_text(encoding='utf-8-sig'))==strip_stamp((before/'meta.ini').read_text(encoding='utf-8-sig')),'Unexpected mod metadata change'
assert not (set(baseline)-set(current))
for mode in ['DEV','PUBLIC']:
 assert '100% tests passed' in (e/f'TEST_{mode}.log').read_text(encoding='utf-8-sig')
 assert 'error C' not in (e/f'BUILD_{mode}.log').read_text(encoding='utf-8-sig')
assert json.loads((e/'UI_TEST.json').read_text())['stages']==57
b=json.loads((e/'BALANCE_AFTER.json').read_text(encoding='utf-8-sig'));old=json.loads((r/'evidence/CP025_ECONOMY/BALANCE_AFTER.json').read_text(encoding='utf-8-sig'))
assert b['fullPointCost']==50 and b['totalPurchases']==57 and b['totalMaterials']==old['totalMaterials'] and b['upgrades']==old['upgrades']
assert b['profiles'][2]['maxRange']==2000
for i in [0,1,3]:assert b['profiles'][i]==old['profiles'][i]
for key in b['profiles'][2]:
 if key not in ['range','maxRange']:assert b['profiles'][2][key]==old['profiles'][2][key]
deltas=[json.loads(x) for x in (e/'ESP_DELTA.jsonl').read_text(encoding='utf-8-sig').splitlines()][1:]
assert len(deltas)==47
changed=[x for x in deltas if x.get('delta_count',0)]
assert {x['formid'].split(':')[0] for x in changed}=={'000805','00080C','00080D','000820'}
errors=[x for x in deltas if 'error' in x];assert len(errors)==1 and errors[0]['formid'].startswith('00082E:')
assert sum(x.get('delta_count',0) for x in changed)==6
sys.path.insert(0,str(r/'.work/disasm_deps'));import pefile
for mode in ['native','native-public']:
 path=r/f'build/{mode}/Release/TTTDNative.dll';pe=pefile.PE(str(path));assert {'SKSEPlugin_Query','SKSEPlugin_Version','SKSEPlugin_Load'}<={s.name.decode() for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name}
 assert path.stat().st_mtime>=max(p.stat().st_mtime for p in (r/'Source/Native').rglob('*') if p.suffix in {'.cpp','.inl','.hpp','.h'})
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
shutil.copy2(install/'TULL Tamriel Tower Defense.esp',data/'TULL Tamriel Tower Defense.esp')
sourceBefore=manifest(e/'DATA_BEFORE');sourceNow=manifest(data);changes={k:v for k,v in sourceNow.items() if sourceBefore.get(k)!=v}
allowed=lambda k:k.startswith('meshes/TTTD/CP026_') or k.startswith('textures/TTTD/CP026/') or k in {'TULL Tamriel Tower Defense.esp','SKSE/Plugins/TTTDNative.dll','PrismaUI/views/TTTD/panel.html','PrismaUI/views/TTTD/panel-preview.js','RELEASE_NOTES_CP026_KO.md'}
assert all(allowed(k) for k in changes),[k for k in changes if not allowed(k)]
stage=e/'PACKAGE_STAGE';shutil.copytree(before,stage,dirs_exist_ok=True)
for rel in changes:
 dst=stage/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,dst)
(stage/'meta.ini').write_text(re.sub(r'(?m)^version=.*$','version=0.6.1-cp026',(install/'meta.ini').read_text(encoding='utf-8-sig')),encoding='utf-8')
stageManifest=manifest(stage);delta={k:v for k,v in stageManifest.items() if baseline.get(k)!=v};assert set(delta)==set(changes)|{'meta.ini'}
package=r/'releases/TULL Tamriel Tower Defense - 0.6.1-cp026 DEV Candidate.zip';packed={}
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for rel,value in sorted(stageManifest.items()):
  if rel in {'meta.ini','SKSE/Plugins/TTTDSettings.ini'}:continue
  z.write(stage/rel,rel);packed[rel]=value
with zipfile.ZipFile(package) as z:
 assert z.testzip() is None
 for rel,value in packed.items():assert hashlib.sha256(z.read(rel)).hexdigest()==value
(e/'PACKAGE_MANIFEST.json').write_text(json.dumps(packed,indent=2),encoding='utf-8')
(e/'INSTALLED_PRE_SHA256.json').write_text(json.dumps(baseline,indent=2),encoding='utf-8')
result={'version':'0.6.1-cp026','artApproval':'USER_ACCEPTED rapid / flame C / longrange C / meteor E / maintenance B','source':'IMPLEMENTED','build':'PASS DEV and PUBLIC','tests':'3/3 each','UI':'PASS 57 stages','assets':'PASS independent NIF/DDS checks; original explosion bytes','ESP':'42 unchanged records; 4 edited records/6 field deltas; 1 new EFSH','longrangeMax':2000,'economy':'57 purchases / 50P unchanged','runtime':'NOT_RUN; previous visual failure not promoted to PASS','package':str(package),'packageSHA256':sha(package),'changedFiles':list(delta),'deploy':'NOT_RUN'}
if '--deploy' in sys.argv:
 check=subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}else{exit 0}'],capture_output=True)
 assert check.returncode==0,'Game is running; do not replace loaded DLL'
 for rel in delta:
  dst=install/rel;assert install.resolve() in dst.resolve().parents;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(stage/rel,dst)
 assert manifest(install)==stageManifest,'Installed readback mismatch'
 assert sha(install/'SKSE/Plugins/TTTDSettings.ini')==sha(before/'SKSE/Plugins/TTTDSettings.ini')
 result['deploy']='PASS';result['personalSettingsPreserved']=True;result['nonTargetFilesUnchanged']=True
 (e/'INSTALLED_POST_SHA256.json').write_text(json.dumps(manifest(install),indent=2),encoding='utf-8')
diff=[]
for path in sorted((r/'Source/Native').glob('*')):
 if not path.is_file():continue
 oldpath=e/'NATIVE_BEFORE'/path.name
 if oldpath.exists() and sha(oldpath)==sha(path):continue
 diff.extend(difflib.unified_diff(oldpath.read_text(encoding='utf-8-sig').splitlines() if oldpath.exists() else [],path.read_text(encoding='utf-8-sig').splitlines(),fromfile=str(oldpath),tofile=str(path),lineterm=''))
(e/'SOURCE_DIFF.patch').write_text('\n'.join(diff)+'\n',encoding='utf-8')
(e/'RESULT.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(result,indent=2,ensure_ascii=False))
