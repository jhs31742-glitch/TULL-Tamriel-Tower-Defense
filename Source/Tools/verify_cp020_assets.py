from pathlib import Path
import sys,json
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
r=Path(r'G:/SkyrimDev/TTTD');data=r/'assets/Data';out=[]
for p in sorted((data/'meshes/TTTD/VFX').glob('*.nif'))+[data/'meshes/TTTD/Weapons/TTTD_Wrench.nif']:
 n=NifFile(str(p));textures=[];cores=[]
 for sh in n.shapes:
  for slot,tex in sh.shader.textures.items():
   if tex:
    assert (data/tex.replace('\\','/')).is_file(),(p,tex)
    if '/VFX/' in str(p).replace('\\','/'):assert '/' not in tex,(p,tex)
    textures.append(tex)
  if sh.name.startswith(('TTTDVisibleCore','TTTDFlameRibbon')):
   cores.append({'name':sh.name,'alpha':sh.shader.properties.Alpha,'triangles':len(sh.tris)})
 if p.name!='TTTD_Wrench.nif':assert cores,p
 else:
  assert all(not s.has_alpha_property and s.shader.properties.Alpha==1 for s in n.shapes)
  assert any(x.name=='Prn' and x.string_data=='WeaponMace' for x in n.root.extra_data())
 out.append({'file':str(p.relative_to(data)),'shapes':len(n.shapes),'triangles':sum(len(s.tris) for s in n.shapes),'textureReferences':len(textures),'cores':cores})
(r/'evidence/CP020_SELECTION_WHEEL/ASSET_CHECK.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))

