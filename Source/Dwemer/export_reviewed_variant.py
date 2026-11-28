"""Export editable reviewed source, adding the requested common floor inset once."""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
kind=sys.argv[sys.argv.index('--')+1];assert kind in ('Rapid','Heavy','LongRange','Howitzer')
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer'/('DW_'+kind+'.blend')))
groups={o.name:o for o in bpy.context.scene.objects if o.type=='EMPTY'};parts=[o for o in bpy.context.scene.objects if o.type=='MESH'and o.parent];materials={name:bpy.data.materials[name]for name in names}
for ob in list(parts):
    # Obsolete seed fasteners do not lie on the rebuilt curved cheek plates.
    if ob.name.split('.')[0]=='Arm_fastener':parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
if not any(o.name=='Floor_inset_core'for o in parts):
    # Flush jewel: the decorative socket reaches .841m; the lens stays below it.
    tube('Floor_inset_border',(0,-.055,.836),.132,.123,.006,'Bronze','HTYaw',n=48)
    cyl('Floor_inset_shadow',(0,-.055,.833),.119,.005,'Dark','HTYaw',verts=48)
    tube('Floor_core_socket',(0,-.055,.837),.051,.038,.008,'Gold','HTYaw',n=32)
    core=gem('Floor_inset_core',(0,-.055,.829),(.037,.040,.007),'Crystal','HTYaw');core['flush_revision']=1
    for k in range(8):
        a=k*math.tau/8;rad=Vector((math.cos(a),math.sin(a),0));tan=Vector((-math.sin(a),math.cos(a),0));p=Vector((0,-.055,.838))+rad*.083
        points=[(-.012,-.013),(-.012,.014),(.012,.014),(.012,-.002),(0,-.002)]
        for (x,y),(xx,yy)in zip(points,points[1:]):
            rod('Floor_rune_inlay',p+tan*x+rad*y,p+tan*xx+rad*yy,.0016,'Rune'if k%2==0 else'Gold','HTYaw')
    for side in [-1,1]:
        path=[(side*.14,-.055),(side*.23,-.055),(side*.23,-.15),(side*.32,-.15)]
        for (x,y),(xx,yy)in zip(path,path[1:]):rod('Floor_power_channel',(x,y,.836),(xx,yy,.836),.0022,'Gold','HTYaw')
core=next(o for o in parts if o.name=='Floor_inset_core')
if not core.get('flush_revision'):
    core.location.z-=.008;core.scale.z*=.007/.009;core['flush_revision']=1
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer'/('DW_'+kind+'.blend')))
muzzles={'Rapid':[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)],'Heavy':[(0,1.23,0)]*3,'LongRange':[(0,1.97,0)]*3,'Howitzer':[(0,.90,0)]*3}[kind]
reference=NifFile(str(DATA/'meshes/TTTD/Towers/TTTD_Rapid.nif'))
report=export(kind,muzzles,canonical_base=reference)
(ROOT/'evidence/CP006_DWEMER_VARIANTS'/(kind+'_EXPORT_FINAL.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print('REVIEWED_VARIANT_EXPORTED',kind)
