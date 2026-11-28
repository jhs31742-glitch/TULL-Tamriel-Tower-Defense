from pathlib import Path
import hashlib,json,zipfile,sys
e=Path(__file__).parent;dll=e/'BUILD/Release/TTTDNative.dll';installed=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV/SKSE/Plugins/TTTDNative.dll')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(installed)==sha(e/'TTTDNative_INSTALLED_BEFORE.dll')
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/disasm_deps');import pefile
pe=pefile.PE(str(dll));assert {'SKSEPlugin_Query','SKSEPlugin_Load','SKSEPlugin_Version'}<={x.name.decode() for x in pe.DIRECTORY_ENTRY_EXPORT.symbols if x.name}
assert dll.stat().st_mtime>=max(f.stat().st_mtime for f in (e/'CANDIDATE_SOURCE/Native').glob('*') if f.is_file())
zip_path=e/'TTTD_CP027_Surface_Off_DIAGNOSTIC_NOT_INSTALLED.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:z.write(dll,'SKSE/Plugins/TTTDNative.dll');z.write(e/'DIAGNOSIS_KO.md','CP027_DIAGNOSIS_KO.md')
with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None;assert hashlib.sha256(z.read('SKSE/Plugins/TTTDNative.dll')).hexdigest()==sha(dll)
result={'userObservation':'Freeze at Z; unable to progress','cause':'NOT_CONFIRMED','primaryIsolationCandidate':'Maintenance surface shader path','rapidAsset':'FAIL_RUNTIME_RESOURCE_LOOKUP error=1 root=false','diagnosticBuild':'PASS','installedChanged':False,'runtimeRetest':'NOT_RUN','installedDLL_SHA256':sha(installed),'candidateDLL_SHA256':sha(dll),'package':str(zip_path)}
(e/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
