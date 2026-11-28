"""Apply the same R3 mechanical corrections to the saved Rapid prototype only.
Full generator retains these edits for reproducibility. No SF work.
"""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0], 'build_dwemer_definitions','exec'))
kind='Rapid'
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for ob in parts:
    name=ob.name.split('.')[0]
    if name in ('Elevation_drive','Drive_pinion','Drive_secondary_gear','Drive_bearing','Drive_bearing_bolt','Gearbox_mount'):ob.location.z-=.20
    if name in ('Elevation_gear','Axle_cap','Axle_bolt','Trunnion_concentric'):
        ob.location.x+=.12 if ob.matrix_world.translation.x>0 else -.12
for side in [-1,1]:
    cyl('Trunnion_shaft',(side*.43,0,1.56),.055,.40,'Iron','HTPitch','X',32)
    tube('Fixed_bearing_race',(side*.51,0,1.56),.086,.065,.035,'Gold','HTYaw','X',n=32)
    ob=next(x for x in parts if x.name.startswith('Swept_cradle')and x.matrix_world.translation.x*side>=0 and sum(v.co.x for v in x.data.vertices)*side>0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.065,depth=1.8,location=(0,0,1.56),rotation=(0,math.pi/2,0))
    cutter=bpy.context.object;bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Trunnion_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
bpy.context.view_layer.update()
report=export(kind,[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)])
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_R3_EXPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('RAPID_MECHANICAL_REPAIR_COMPLETE')
