import sys,json,hashlib,shutil
from pathlib import Path
if '--baseline-only' not in sys.argv:
    raise SystemExit('Historical CP001/CP002 baseline builder. Pass --baseline-only explicitly; it overwrites the combat mesh. For CP003 use build_combat_mesh.py, make_flash_texture.py + texconv, then verify_combat_assets.py.')
sys.dont_write_bytecode=True
sys.path.insert(0,r"C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly")
from pyn.pynifly import NifFile
root=Path(r"G:\SkyrimDev\TTTD")
src=Path(r"G:\SkyrimDev\HoverTurret_Prototype_R6\Data\meshes\HoverTurret\HT_HoverTurret_R6.nif")
dst=root/"assets/Data/meshes/TTTD/TTTD_HoverTurret.nif"
from tttd_mesh_codec import repair
report=repair(src,dst)
r=NifFile(str(dst))
for name in ["HT_Atlas_d.dds","HT_Atlas_n.dds","HT_Atlas_g.dds"]:
    origin=src.parents[2]/"textures/HoverTurret"/name
    target=root/"assets/Data/textures/TTTD"/name
    shutil.copy2(origin,target)
    assert hashlib.sha256(origin.read_bytes()).digest()==hashlib.sha256(target.read_bytes()).digest()
for s in r.shapes:
    for path in s.shader.textures.values():
        if path:assert (root/"assets/Data"/path.replace("\\","/")).is_file(),path
donor=Path(r"H:\Modding 2\File Mod Skyrim SE\mods\(74) 더함_0315_마법) Call to Arms")
refs=[]
for i in range(1,4):
    rel=Path(f"sound/fx/Call_to_Arms_M16A4/wpn_assaultcarb_fire_3d_0{i}.wav")
    target=root/"references/CallToArms"/rel.name
    shutil.copy2(donor/rel,target)
    refs.append({"source":str(donor/rel),"reference":str(target),"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"status":"STAGED_REFERENCE_NOT_CONNECTED"})
shutil.copy2(donor/"meshes/Effect/MagMuzzle.nif",root/"references/CallToArms/MagMuzzle.nif")
refs.append({"source":str(donor/"meshes/Effect/MagMuzzle.nif"),"reference":str(root/"references/CallToArms/MagMuzzle.nif"),"sha256":hashlib.sha256((root/"references/CallToArms/MagMuzzle.nif").read_bytes()).hexdigest(),"status":"STAGED_REFERENCE_NOT_CONNECTED; BSValueNode/controller mesh, zero geometry"})
(root/"references/CallToArms/PROVENANCE.json").write_text(json.dumps({"provider":donor.name,"source_records":["00095B:Call to Arms.esp","000920:Call to Arms.esp"],"scope":"User-authorized local reuse investigation; no public redistribution rights inferred. Assets not included in summon-only runtime package.","assets":refs},indent=2),encoding="utf-8")
report.update({"source_mesh":str(src),"runtime":"NOT_RETESTED"})
(root/"evidence/CP001_SUMMON/ASSET_RESULT.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report))
