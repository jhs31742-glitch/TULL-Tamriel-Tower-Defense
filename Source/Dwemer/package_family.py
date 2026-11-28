"""Package asset-only family after exact geometry/motion/install hash checks."""
from pathlib import Path
import hashlib,json,zipfile,sys
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP006_DWEMER_VARIANTS';D=ROOT/'assets/Data'
INSTALL=Path(r'H:\Modding 2\File Mod Skyrim SE\mods\TULL Tamriel Tower Defense - DEV')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
family=json.loads((E/'FAMILY_VALIDATION.json').read_text());assert family['status']=='PASS'and family['common_A_chassis_identical']is True
records={r['kind']:r for r in family['reports']};payload={};cases=0
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
    p=D/'meshes/TTTD/Towers'/('TTTD_'+kind+'.nif')
    m=json.loads(((ROOT/'evidence/CP005_ART_FIDELITY/RAPID_NIF_MOTION.json')if kind=='Rapid'else E/(kind+'_NIF_MOTION.json')).read_text())
    assert m['status']=='PASS'and not m['surface_intersections']
    assert sha(p)==records[kind]['sha256']==m['sha256'],kind
    cases+=m['cases'];payload[p.relative_to(D).as_posix()]=p
payload['meshes/TTTD/TTTD_HoverTurret.nif']=D/'meshes/TTTD/Towers/TTTD_Rapid.nif'
for s in ['d','n','g']:payload[f'textures/TTTD/DW_Atlas_{s}.dds']=D/f'textures/TTTD/DW_Atlas_{s}.dds'
payload['TTTD_ART_STATE_KO.md']=E/'ART_STATE_KO.md'
if '--preflight'in sys.argv:
    print('PREFLIGHT PASS',len(payload),'files',cases,'poses');sys.exit(0)
manifest=[]
for relative,p in payload.items():
    assert sha(p)==sha(INSTALL/relative),relative
    manifest.append({'path':relative,'bytes':p.stat().st_size,'sha256':sha(p),'installed_identical':True})
before=ROOT/'evidence/CP004_DWEMER_DEPLOY/BEFORE'
assert sha(INSTALL/'TULL Tamriel Tower Defense.esp')==sha(before/'TULL Tamriel Tower Defense.esp')
assert sha(INSTALL/'SKSE/Plugins/TTTDNative.dll')==sha(before/'TTTDNative.dll')
release=ROOT/'releases/TULL Tamriel Tower Defense - Dwemer Four Towers CP006 Appearance Candidate.zip'
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
    for name,p in payload.items():z.write(p,name)
with zipfile.ZipFile(release)as z:
    assert z.testzip()is None
    assert not any(name.lower().endswith(('.esp','.dll','.pex'))for name in z.namelist())
    for r in manifest:assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
result={'status':'INSTALLED_ASSET_CANDIDATE','models':['Rapid','Heavy','LongRange','Howitzer'],'common_A_base':'exact vertex/triangle/UV/normal/color match','central_floor':'flush crystal and rune circuit on all four','motion_cases':cases,'motion_surface_intersections':0,'current_active_runtime':'HF2 unchanged; basic Rapid summon only','four_hand_spells':'0.3.0 staged candidate, not deployed','game_SE':'NOT_RUN','game_AE':'NOT_RUN','performance':'NOT_MEASURED','installed_folder':str(INSTALL),'payload':manifest,'release':str(release),'release_sha256':sha(release)}
(E/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
