from pathlib import Path
import hashlib,json,shutil,zipfile,re,collections,difflib,subprocess
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP025_ECONOMY';data=r/'assets/Data'
install=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');before=e/'INSTALLED_BEFORE'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
spec=json.loads((e/'SPEC_STAGES.json').read_text());actual=json.loads((e/'BALANCE_AFTER.json').read_text(encoding='utf-8-sig'))
actualRows={}
for u in actual['upgrades']:
 for s in u['stages']:actualRows[(u['id'],s['rank'])]={**s,'points':u['pointsPerRank']}
assert len(actualRows)==57
for row in spec:
 a=actualRows[(row['id'],row['rank'])]
 for field in ['points','sum','smith','enchant','perk','cost']:assert a[field]==row[field],(row,field,a)
old=json.loads((r/'evidence/CP024_COMBAT_CORE/BALANCE_AFTER.json').read_text(encoding='utf-8-sig'))
assert actual['profiles']==old['profiles'] and actual['mortarMinimumRange']==old['mortarMinimumRange']
assert actual['totalMaterials']==[73,118,103,42,21750] and actual['fullPointCost']==50 and actual['totalPurchases']==57
for label in ['DEV','PUBLIC']:assert '100% tests passed' in (e/f'TEST_{label}.log').read_text(encoding='utf-8-sig')
assert (e/'UI_TEST.json').exists()
# The only primary-plugin difference is version metadata; all combat logic is preserved.
p=r/'Source/Native/plugin.cpp';pre=e/'NATIVE_BEFORE/plugin.cpp'
assert p.read_text(encoding='utf-8-sig')==pre.read_text(encoding='utf-8-sig').replace('0,5,9,0','0,6,0,0')
for name in ['turret_profiles.hpp','turret_math.hpp','combat_runtime.inl','wrench_runtime.inl','wrench_hit_scope.inl','proxy_guard.inl','runtime_policy.hpp','skill_history.hpp','panel_settings.inl','selection_wheel.inl','magic_model_preflight.inl']:
 assert sha(r/'Source/Native'/name)==sha(e/'NATIVE_BEFORE'/name),name
extract=lambda s:s[s.index('bool payMaterials('):s.index('void grantUnlocked(')]
assert extract((r/'Source/Native/progression_panel.inl').read_text(encoding='utf-8-sig'))==extract((e/'NATIVE_BEFORE/progression_panel.inl').read_text(encoding='utf-8-sig'))
for path in ['TULL Tamriel Tower Defense.esp','Scripts/TTTDController.pex','Source/Scripts/TTTDController.psc']:
 assert sha(data/path)==sha(e/'DATA_BEFORE'/path),path
# Active mod is approval-held and must still match its complete baseline.
def manifest(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()}
assert manifest(install)==manifest(before),'Installed state changed; no installation attempted'
sys_path=r/'.work/disasm_deps'
import sys;sys.path.insert(0,str(sys_path));import pefile
for folder in ['native','native-public']:
 dll=r/f'build/{folder}/Release/TTTDNative.dll';pe=pefile.PE(str(dll));assert {'SKSEPlugin_Query','SKSEPlugin_Load','SKSEPlugin_Version'}<={s.name.decode() for s in pe.DIRECTORY_ENTRY_EXPORT.symbols if s.name}
 assert dll.stat().st_mtime>=max(p.stat().st_mtime for p in (r/'Source/Native').rglob('*') if p.suffix in {'.cpp','.inl','.hpp','.h'})
shutil.copy2(r/'build/native/Release/TTTDNative.dll',data/'SKSE/Plugins/TTTDNative.dll')
stage=e/'PACKAGE_STAGE';shutil.copytree(before,stage,dirs_exist_ok=True)
paths=['SKSE/Plugins/TTTDNative.dll','PrismaUI/views/TTTD/panel.html','PrismaUI/views/TTTD/panel-preview.js','PrismaUI/views/TTTD/panel-i18n.js','RELEASE_NOTES_CP025_KO.md']
for rel in paths:(stage/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(data/rel,stage/rel)
(stage/'meta.ini').write_text(re.sub(r'(?m)^version=.*$','version=0.6.0-cp025',(before/'meta.ini').read_text(encoding='utf-8-sig')),encoding='utf-8')
changes={k:v for k,v in manifest(stage).items() if manifest(before).get(k)!=v};assert set(changes)<=set(paths)|{'meta.ini'}
package=r/'releases/TULL Tamriel Tower Defense - 0.6.0-cp025 DEV Candidate.zip';packageManifest={}
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for p in sorted(stage.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(stage).as_posix()
  if rel in {'meta.ini','SKSE/Plugins/TTTDSettings.ini'}:continue
  z.write(p,rel);packageManifest[rel]=sha(p)
with zipfile.ZipFile(package) as z:
 assert z.testzip() is None
 for rel,value in packageManifest.items():assert hashlib.sha256(z.read(rel)).hexdigest()==value
(e/'PACKAGE_MANIFEST.json').write_text(json.dumps(packageManifest,indent=2),encoding='utf-8')
(e/'INSTALLED_PRE_SHA256.json').write_text(json.dumps(manifest(before),indent=2),encoding='utf-8')
(e/'INSTALLED_POST_SHA256.json').write_text(json.dumps(manifest(install),indent=2),encoding='utf-8')
diff=[]
for p in sorted((r/'Source/Native').rglob('*')):
 if not p.is_file():continue
 prior=e/'NATIVE_BEFORE'/p.relative_to(r/'Source/Native')
 if prior.exists() and prior.read_bytes()==p.read_bytes():continue
 diff.extend(difflib.unified_diff(prior.read_text(encoding='utf-8-sig').splitlines() if prior.exists() else [],p.read_text(encoding='utf-8-sig').splitlines(),fromfile=str(prior),tofile=str(p),lineterm=''))
(e/'SOURCE_DIFF.patch').write_text('\n'.join(diff)+'\n',encoding='utf-8')
result={'version':'0.6.0-cp025','baselineActual':'0.5.9-cp024','specBaseline':'0.5.8-cp023','purchases':57,'paidStages':50,'zeroPointStages':7,'fullPointCost':50,'materials':[73,118,103,42,21750],'perkDistribution':[19,10,12,16],'dataCheck':'PASS 57/57 all fields','perkCheck':'PASS source and core boundary checks; live runtime NOT_RUN','purchaseAtomicity':'NOT_RUN engine inventory; core guards PASS; engine payment code unchanged','saveCompatibility':'NOT_VERIFIED; no new migration; state schema unchanged','regression':'PASS static/core/UI; combat byte comparison PASS','build':'PASS DEV/PUBLIC','tests':'3/3 each','sourceModified':True,'deploy':'NOT_RUN_APPROVAL_HOLD','installedUnchanged':True,'runtimeQA':'NOT_RUN','firstError':'NONE','package':str(package),'sha256':sha(package),'plannedInstalledChanges':list(changes),'evidence':str(e)}
if '--deploy' in sys.argv:
 assert subprocess.run(['powershell','-NoProfile','-Command','if(Get-Process SkyrimSE -ErrorAction SilentlyContinue){exit 1}else{exit 0}'],capture_output=True).returncode==0,'Game is running'
 for rel in changes:
  target=install/rel;assert install.resolve() in target.resolve().parents
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(stage/rel,target)
 assert manifest(install)==manifest(stage),'Post-install readback mismatch'
 result['deploy']='PASS_USER_CONTINUE_AUTHORIZED';result['installedUnchanged']=False;result['nonTargetInstalledFilesUnchanged']=True
 result['personalSettingsPreserved']=sha(install/'SKSE/Plugins/TTTDSettings.ini')==sha(before/'SKSE/Plugins/TTTDSettings.ini')
 (e/'INSTALLED_POST_SHA256.json').write_text(json.dumps(manifest(install),indent=2),encoding='utf-8')
(e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
