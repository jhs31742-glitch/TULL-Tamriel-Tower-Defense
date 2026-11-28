import bpy,bmesh,json
from pathlib import Path
r=Path(r"G:\SkyrimDev\TTTD")
bpy.ops.wm.open_mainfile(filepath=str(r/'Source/Dwemer/DW_Wrench_B.blend'))
out=[]
for ob in bpy.context.scene.objects:
 if ob.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(ob.data)
 bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True)
 if bad or vol<0:out.append({'name':ob.name,'bad_edges':bad,'volume':vol,'verts':len(bm.verts),'polygons':len(bm.faces)})
 bm.free()
(r/'evidence/CP019_EFFECTS_RAPID_WRENCH/WRENCH_OBJECTS.json').write_text(json.dumps(out,indent=2));print(out)
