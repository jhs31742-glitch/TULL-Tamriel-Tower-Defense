"""New weapon modules on the approved R6 Rapid chassis/receiver. One at a time."""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
kind=sys.argv[sys.argv.index('--')+1];assert kind in ('Heavy','LongRange','Howitzer')
E=ROOT/'evidence/CP006_DWEMER_VARIANTS';E.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for ob in list(parts):
    if ob.parent.name=='HTBarrelSpin':parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
compression={'Heavy':.80,'LongRange':.88,'Howitzer':.72}[kind]
for ob in parts:
    if ob.parent.name=='HTRecoil':
        w=ob.matrix_world.copy();inverse=w.inverted()
        for vertex in ob.data.vertices:
            p=w@vertex.co
            if p.y<0:p.y*=compression
            vertex.co=inverse@p
        ob.data.update()
z=groups['HTPitch'].matrix_world.translation.z
length,radius={'Heavy':(1.08,.175),'LongRange':(1.82,.090),'Howitzer':(.68,.235)}[kind]
tube(kind+'_rifled_bore',(0,length/2+.08,z),radius,radius*.66,length,'Iron','HTRecoil','Y',n=64)
tube('Breech_barrel_lock',(0,.115,z),radius*1.22,radius*.94,.18,'Bronze','HTRecoil','Y',n=48)
for y in [.10,length+.065]:
    tube('Machined_jacket_end',(0,y,z),radius*1.16,radius*.66,.055,'Gold','HTRecoil','Y',n=48)
for y in [.30,length*.65]:tube('Copper_expansion_seal',(0,y,z),radius*1.025,radius*.96,.026,'Copper','HTRecoil','Y')
if kind=='Heavy':
    for y in [.36,.72]:tube('Heavy_jacket_band',(0,y,z),.206,.174,.075,'Bronze','HTRecoil','Y')
    for a in range(0,360,60):
        t=math.radians(a);rod('Heavy_jacket_spine',(.188*math.cos(t),.22,z+.188*math.sin(t)),(.188*math.cos(t),.92,z+.188*math.sin(t)),.010,'Gold','HTRecoil')
    tube('Heavy_muzzle_brake',(0,1.13,z),.224,.116,.14,'Iron','HTRecoil','Y',n=48)
    tube('Heavy_brake_lip',(0,1.205,z),.228,.116,.025,'Gold','HTRecoil','Y',n=48)
    # Real lateral gas ports through both the brake and the underlying bore wall.
    for side in [-1,1]:
        for y in [1.095,1.165]:
            bpy.ops.mesh.primitive_cube_add(size=1,location=(side*.18,y,z));cutter=bpy.context.object;cutter.scale=(.24,.028,.075)
            bpy.context.view_layer.objects.active=cutter;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
            for ob in [o for o in parts if o.name in ('Heavy_muzzle_brake','Heavy_rifled_bore')]:
                bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Lateral_gas_port','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter,do_unlink=True)
    muzzle=1.23
elif kind=='LongRange':
    for y in [.42,.87,1.28]:tube('Precision_focusing_ring',(0,y,z),.127,.091,.040,'Bronze','HTRecoil','Y')
    for x in [-.115,.115]:
        rod('Precision_stiffening_rail',(x,.21,z),(x,1.36,z),.012,'Gold','HTRecoil')
        rod('Rail_receiver_mount',(x,-.03,z),(x,.24,z),.024,'Bronze','HTRecoil')
    tube('Precision_muzzle_crown',(0,1.92,z),.112,.059,.075,'Iron','HTRecoil','Y')
    box('Sight_integral_mount',(0,-.10,z+.307),(.15,.27,.048),'Bronze','HTRecoil',.010)
    cyl('Optic_housing',(0,-.08,z+.375),.057,.19,'Iron','HTRecoil','Y',32)
    tube('Optic_retainer',(0,.021,z+.375),.065,.046,.018,'Gold','HTRecoil','Y',n=32)
    cyl('Optic_lens',(0,.018,z+.375),.045,.007,'Crystal','HTRecoil','Y',32)
    muzzle=1.97
else:
    for y in [.26,.52]:tube('Howitzer_heavy_hoop',(0,y,z),.266,.23,.075,'Bronze','HTRecoil','Y')
    tube('Howitzer_bell_muzzle',(0,.78,z),.279,.155,.16,'Iron','HTRecoil','Y',n=64)
    tube('Howitzer_crown_lip',(0,.868,z),.284,.155,.025,'Gold','HTRecoil','Y',n=64)
    for a in range(0,360,60):
        t=math.radians(a);rod('Howitzer_jacket_rib',(.247*math.cos(t),.17,z+.247*math.sin(t)),(.247*math.cos(t),.63,z+.247*math.sin(t)),.012,'Bronze','HTRecoil')
    muzzle=.90
if kind in ('Heavy','Howitzer'):
    for side in [-1,1]:
        # Trunnion-mounted recoil cylinders remain clear of the rotating breech.
        x=side*.328
        tube('Recoil_fixed_cylinder',(x,-.02,z-.12),.041,.024,.31,'Bronze','HTPitch','Y',n=32)
        cyl('Recoil_cylinder_backcap',(x,-.183,z-.12),.041,.016,'Bronze','HTPitch','Y',32)
        rod('Recoil_sliding_piston',(x,-.02,z-.12),(x,.47,z-.12),.022,'Pale','HTRecoil')
        rod('Recoil_barrel_attachment',(x,.47,z-.12),(side*radius*.86,.47,z-.12),.025,'Bronze','HTRecoil')
        tube('Cylinder_end_seal',(x,.143,z-.12),.047,.023,.024,'Gold','HTPitch','Y',n=32)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer'/('DW_'+kind+'.blend')))
canonical=NifFile(str(DATA/'meshes/TTTD/Towers/TTTD_Rapid.nif'))
report=export(kind,[(0,muzzle,0)]*3,canonical_base=canonical)
(E/(kind+'_EXPORT.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print('VARIANT_EXPORTED',kind)
