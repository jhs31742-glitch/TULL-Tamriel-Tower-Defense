"""R6: bridge the visually empty cradle with a connected front transmission.
Leave the center/rear breech swept volume clear; outputs run outside the cheeks.
"""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'evidence/CP005_ART_FIDELITY/R5/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for ob in list(parts):
    if ob.name.split('.')[0]in ('Elevation_drive','Drive_pinion','Drive_secondary_gear','Drive_bearing','Drive_bearing_bolt','Gearbox_mount'):
        parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
box('Front_reduction_case',(0,.42,.855),(.30,.20,.13),'Bronze','HTYaw',.025)
box('Gearcase_inspection_lid',(0,.42,.926),(.23,.17,.018),'Gold','HTYaw',.010)
for x in [-.092,.092]:
    for y in [.36,.48]:cyl('Inspection_lid_bolt',(x,y,.942),.012,.013,'Iron','HTYaw',verts=8)
cyl('Connected_cross_drive',(0,.38,.965),.045,1.05,'Iron','HTYaw','X',32)
for side in [-1,1]:
    box('Connected_forward_bearing_foot',(side*.31,.21,.785),(.15,.49,.07),'Bronze','HTYaw',.018)
    box('Connected_cross_drive_bearing',(side*.31,.38,.866),(.13,.15,.16),'Bronze','HTYaw',.015)
    tube('Cross_drive_bearing_race',(side*.31,.38,.965),.077,.047,.065,'Gold','HTYaw','X',n=32)
    tube('Visible_reduction_gear',(side*.16,.38,.965),.105,.047,.044,'Gold','HTYaw','X',teeth=16)
    cyl('Reduction_retainer',(side*.202,.38,.965),.065,.025,'Bronze','HTYaw','X',24)
    # Output path: transverse shaft -> corner drive -> outboard shaft -> trunnion.
    box('Outboard_corner_case',(side*.53,.33,.958),(.13,.16,.14),'Bronze','HTYaw',.023)
    rod('Outboard_transfer_shaft',(side*.55,.33,.965),(side*.55,-.04,.965),.023,'Iron','HTYaw')
    box('Outboard_elevation_case',(side*.55,-.04,1.135),(.045,.12,.37),'Bronze','HTYaw',.012)
    rod('Outboard_elevation_output',(side*.55,-.04,.965),(side*.55,-.04,1.34),.022,'Iron','HTYaw')
    tube('Elevation_input_bearing',(side*.55,0,1.43),.075,.057,.055,'Bronze','HTYaw','X',n=32)
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
report=export('Rapid',[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)])
(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_R6_EXPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('RAPID_R6_CONNECTED_DRIVE_EXPORTED')
