"""Correct R4 cheek overlay parent transform in saved R5 source."""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for inset in [p for p in parts if p.name.startswith('Stepped_cheek_armor')]:
    sign=1 if sum(v.co.x for v in inset.data.vertices)>0 else -1
    cradle=next(p for p in parts if p.name.startswith('Swept_cradle')and sum(v.co.x for v in p.data.vertices)*sign>0)
    inset.matrix_world=cradle.matrix_world.copy()
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
report=export('Rapid',[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)])
(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_R5_EXPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('RAPID_PLATE_PARENT_CORRECTED')
