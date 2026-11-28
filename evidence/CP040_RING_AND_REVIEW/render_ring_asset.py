from pathlib import Path
import bpy,math
from mathutils import Vector,Matrix
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP040_RING_AND_REVIEW';out=e/'PREVIEWS';scope={};exec((r/'evidence/CP039_VISUAL_REVIEW/render_review.py').read_text().split("for mode in ['A','B']:")[0],scope);scope['out']=out
for j,progress in enumerate([.15,.55,1.]):
 s=scope['scene']((0,.6,.85),3.6,(4,-.8,2.1));muzzle=scope['tower']('TTTD_LongRange.nif');s.cycles.samples=12
 n=scope['NifFile'](str(e/'CANDIDATE/Data/meshes/TTTD/CP040/ChargeRing.nif'))
 for k,sh in enumerate(n.shapes):
  me=bpy.data.meshes.new(sh.name);me.from_pydata(sh.verts,[],sh.tris);me.update();ob=bpy.data.objects.new(sh.name,me);bpy.context.collection.objects.link(ob);relative=scope['matrix'](n.nodes['AS_BeamAxis']).inverted()@scope['matrix'](sh);ob.matrix_world=Matrix.Translation(muzzle+Vector((0,9*.012,0)))@Matrix.Scale(.012*(.65+.35*progress),4)@relative
  for p in me.polygons:p.use_smooth=True
  mat=scope['emit'](sh.name,(.35,.78,1) if k==0 else (.06,.4,1),3 if k==0 else 2.1);me.materials.append(mat)
  if k==3:ob.hide_render=True
 scope['render'](s,f'RING_ASSET_{j}')
print('ACTUAL_RING_ASSET_REVIEW_ONLY_COMPLETE')
