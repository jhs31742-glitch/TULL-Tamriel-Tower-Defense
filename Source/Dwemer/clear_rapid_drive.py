"""Correct swept-volume contacts found in the R6 test; keep drive connected."""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for ob in list(parts):
    name=ob.name.split('.')[0]
    if name=='Front_reduction_case':ob.location.y+=.10;ob.scale.y=.20/.28
    if name=='Gearcase_inspection_lid':ob.location.y+=.10;ob.scale.y=.17/.22
    if name=='Inspection_lid_bolt':ob.location.y+=.115 if ob.matrix_world.translation.y<.32 else .085
    if name=='Outboard_elevation_case':ob.scale.x=.45
    if name=='Outboard_elevation_output':parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
for side in [-1,1]:rod('Outboard_elevation_output',(side*.55,-.04,.965),(side*.55,-.04,1.34),.022,'Iron','HTYaw')
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
report=export('Rapid',[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)])
(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_R6_EXPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('RAPID_DRIVE_CLEARANCE_REPAIRED')
