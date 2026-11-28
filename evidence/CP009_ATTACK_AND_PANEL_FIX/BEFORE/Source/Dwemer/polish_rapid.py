"""R4: layered cheek armor and segmented receiver, on reviewed R3 mechanics."""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'evidence/CP005_ART_FIDELITY/R3/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for ob in list(parts):
    if ob.name.startswith('Swept_cradle'):
        side=1 if sum(v.co.x for v in ob.data.vertices)>0 else -1
        me=ob.data.copy()
        for v in me.vertices:
            v.co.x=side*.506+(v.co.x-side*.44)*.16
            v.co.y*=.94;v.co.z=1.56+(v.co.z-1.56)*.94
        inset=bpy.data.objects.new('Stepped_cheek_armor',me);bpy.context.collection.objects.link(inset)
        inset.parent=ob.parent;inset.matrix_world=ob.matrix_world
        me.materials.clear();me.materials.append(materials['Copper']);parts.append(inset)
        # The hole is bored again at full radius after narrowing the rim.
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.065,depth=1.8,location=(0,0,1.56),rotation=(0,math.pi/2,0))
        cutter=bpy.context.object;bpy.context.view_layer.objects.active=inset
        mod=inset.modifiers.new('Clear_bearing_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
        for k in range(4):
            z=1.03+k*.10;y=-.30-.03*math.sin(k*.7)
            cyl('Cheek_recessed_fastener',(side*.520,y,z),.012,.008,'Iron','HTYaw','X',8)
# Closed armor sectors around the receiver; seams and lips are real geometry.
for k in range(8):
    a=k*math.tau/8+.04;b=(k+1)*math.tau/8-.04
    for r0,r1,y0,y1,mat,label in [(.274,.284,-.325,-.075,'Dark','Receiver_seam_bed'),(.283,.303,-.308,-.090,'Bronze','Receiver_armor_sector')]:
        vs=[];steps=8
        for y in (y0,y1):
            for r in (r0,r1):vs.extend((r*math.cos(a+(b-a)*j/steps),y,1.56+r*math.sin(a+(b-a)*j/steps))for j in range(steps+1))
        n=steps+1;faces=[]
        for j in range(steps):faces.extend([(j,j+1,2*n+j+1,2*n+j),(n+j,3*n+j,3*n+j+1,n+j+1),(j,n+j,n+j+1,j+1),(2*n+j,2*n+j+1,3*n+j+1,3*n+j)])
        faces.extend([(0,2*n,3*n,n),(steps,n+steps,3*n+steps,2*n+steps)])
        me=bpy.data.meshes.new(label);me.from_pydata(vs,[],faces)
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
        ob=bpy.data.objects.new(label,me);bpy.context.collection.objects.link(ob);finish(ob,label,mat,'HTRecoil',.002)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
report=export('Rapid',[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)])
(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_R4_EXPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('RAPID_R4_POLISH_EXPORTED')
