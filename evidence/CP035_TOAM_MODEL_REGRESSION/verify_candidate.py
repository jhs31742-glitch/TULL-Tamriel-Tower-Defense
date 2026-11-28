from pathlib import Path
import sys,json,hashlib,re
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
rows=[]
for name in ['Rapid','Ice','Meteor','Flame','Charge']:
 path=e/f'CANDIDATE/Data/meshes/TTTD/CP035/{name}.nif';n=NifFile(str(path))
 assert n.root.blockname=='BSFadeNode' and 'AS_CirclePose' in n.nodes
 assert all(s.shader_block_name=='BSEffectShaderProperty' and s.has_alpha_property for s in n.shapes)
 oldnames=['ColdCharge','WarmCharge'] if name=='Charge' else [name];expected=[]
 for oldname in oldnames:
  old=NifFile(str(r/f'assets/Data/meshes/TTTD/CP034/{oldname}.nif'));assert old.root.blockname=='NiNode'
  expected.extend((s.verts,s.tris,s.uvs,tuple(s.shader.properties.baseColor),s.shader.properties.baseColorScale) for s in old.shapes)
 actual=[(s.verts,s.tris,s.uvs,tuple(s.shader.properties.baseColor),s.shader.properties.baseColorScale) for s in n.shapes]
 assert actual==expected,(name,'geometry/style difference')
 # The failing all-hidden flat pool must not silently become the accepted carrier.
 for s in n.shapes:assert s.parent.flags&1==0
 rows.append(dict(name=name,shapes=len(n.shapes),root=n.root.blockname,geometryStylePreserved=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
native=r/'Source/Native';before=e/'NATIVE_BEFORE';allowed={'engine_art_vfx.inl','CMakeLists.txt','plugin.cpp'}
for old in before.iterdir():
 if old.is_file() and old.name not in allowed:assert old.read_bytes()==(native/old.name).read_bytes(),old.name
code=(native/'engine_art_vfx.inl').read_text(encoding='utf-8');assert 'SetModel(' not in code
assert 'ART_MODEL_PROBE_TOAM' in code and 'BSModelDB::Demand' in code
for name in ['native','native-public']:
 assert '100% tests passed' in (e/f'TEST_{name}.log').read_text(encoding='utf-8-sig')
 assert not re.search(r'error (?:C\d+|LNK\d+)',(e/f'BUILD_{name}.log').read_text(encoding='utf-8-sig'))
result=dict(assetRegression='CP034 NiNode rejected; CP035 native TOAM BSFadeNode clones accepted structurally',models=rows,runtimeSetModel='REMOVED',damageAndMaintenanceRuntime='unchanged from CP034',runtime='NOT_YET_RUN')
(e/'VERIFICATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
