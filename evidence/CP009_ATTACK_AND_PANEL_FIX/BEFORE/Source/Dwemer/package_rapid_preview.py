"""Verify and package ONLY the reviewed appearance prototype against HF2.
Does not copy/deploy the 0.3.0 spell/runtime candidate.
"""
from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP005_ART_FIDELITY'
INSTALL=Path(r'H:\Modding 2\File Mod Skyrim SE\mods\TULL Tamriel Tower Defense - DEV')
data=ROOT/'assets/Data';digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
model=data/'meshes/TTTD/Towers/TTTD_Rapid.nif'
check=json.loads((E/'RAPID_NIF_VALIDATION.json').read_text());motion=json.loads((E/'RAPID_NIF_MOTION.json').read_text())
assert check['status']==motion['status']=='PASS'
assert digest(model)==check['reports'][0]['sha256']==motion['sha256']
assert digest(INSTALL/'TULL Tamriel Tower Defense.esp')==digest(ROOT/'evidence/CP004_DWEMER_DEPLOY/BEFORE/TULL Tamriel Tower Defense.esp')
assert digest(INSTALL/'SKSE/Plugins/TTTDNative.dll')==digest(ROOT/'evidence/CP004_DWEMER_DEPLOY/BEFORE/TTTDNative.dll')
payload={'meshes/TTTD/TTTD_HoverTurret.nif':model,'TTTD_ART_STATE_KO.md':E/'ART_STATE_KO.md'}
for suffix in ['d','n','g']:payload[f'textures/TTTD/DW_Atlas_{suffix}.dds']=data/f'textures/TTTD/DW_Atlas_{suffix}.dds'
manifest=[]
for relative,source in payload.items():
    assert digest(INSTALL/relative)==digest(source),relative
    manifest.append({'path':relative,'sha256':digest(source),'installed_identical':True,'bytes':source.stat().st_size})
release=ROOT/'releases/TULL Tamriel Tower Defense - Dwemer Rapid R6 Appearance Preview.zip'
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
    for relative,source in payload.items():z.write(source,relative)
with zipfile.ZipFile(release)as z:assert z.testzip()is None
result={'state':'INSTALLED_ART_PROTOTYPE_ONLY','revision':'Dwemer Rapid R6','installed_folder':str(INSTALL),'native_runtime':'unchanged HF2','esp':'TULL Tamriel Tower Defense.esp; baseline matches HF2','hand_spell_030':'CANDIDATE_ONLY_NOT_DEPLOYED','mesh_validation':'PASS','nif_pose_cases':motion['cases'],'surface_intersections':len(motion['surface_intersections']),'game_SE':'NOT_RUN','game_AE':'NOT_RUN','performance':'NOT_MEASURED','concept_fidelity':'IN_REVIEW_NOT_FINAL','payload':manifest,'release':str(release),'sha256':digest(release)}
(E/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
