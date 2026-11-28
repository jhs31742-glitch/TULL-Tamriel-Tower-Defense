from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
e=Path('G:/SkyrimDev/TTTD/evidence/CP026_NATIVE_VFX')
paths=[Path('G:/SkyrimDev/PathOfTULLBUNG/evidence/STAGE_EVIDENCE/S20_DEV09_090_POLISH_20261108_041916_411/GITHUB_SNAPSHOT/mod/meshes/PathOfTULLBUNG/Stage15/Barrier/TULL_Barrier_GlyphRise.nif'),Path('G:/SkyrimDev/SexLabLifetimeProgression/evidence/CHECKPOINTS/TDS_CP008_QA008_R1/package/meshes/TDS/Aura/aura_00.nif'),e/'VANILLA_EXPLOSION/meshes/magic/fireballexp01.nif']
rows=[]
for path in paths:
 n=NifFile(str(path));shapes=[]
 for s in n.shapes:
  shapes.append({'name':s.name,'vertices':len(s.verts),'triangles':len(s.tris),'textures':s.shader.textures if s.shader else {}})
 rows.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'root':n.rootNode.name,'shapes':shapes,'scope':'Offline reference only; not evidence of runtime visibility.'})
(e/'REFERENCE_NIFS.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps([{'path':r['path'],'shapes':len(r['shapes']),'names':[s['name'] for s in r['shapes']][:8]} for r in rows],ensure_ascii=False))
