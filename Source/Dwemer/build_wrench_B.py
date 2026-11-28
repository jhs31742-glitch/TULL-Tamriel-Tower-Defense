"""Approved concept B, 2026-11-19. New flat tool grip/ring, compact angled jaws.
Not derived from the rejected mace-handle R1. Model-space Z length, Y thickness.
WEAP integration contract: OneHandMace / OneHanded / WeapTypeMace.
"""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_wrench_preview.py').read_text(encoding='utf-8').split("plate('Forged continuous handle'")[0],'wrench_helpers','exec'))
import json
# CP019: plate caps and walls must have consistent outward normals BEFORE
# bevel/boolean operations. The old helper applied bevels to inconsistent faces.
import bmesh
_original_finish=finish
def finish(ob,name,material,bevel=.01):
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
    return _original_finish(ob,name,material,bevel)
OUT=ROOT/'evidence/CP007_PROGRESS_AND_FOUR_SPELLS/WRENCH_B';OUT.mkdir(exist_ok=True)
for name in ['Bronze','Gold','Iron']:
    nt=materials[name].node_tree;bs=nt.nodes.get('Principled BSDF');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=5
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.20;ramp.color_ramp.elements[1].position=.80
    colors={'Bronze':[(.08,.067,.032,1),(.34,.235,.10,1)],'Gold':[(.14,.095,.037,1),(.46,.33,.15,1)],'Iron':[(.025,.031,.032,1),(.14,.155,.15,1)]}[name]
    for element,color in zip(ramp.color_ramp.elements,colors):element.color=color
    nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.46;bs.inputs['Metallic'].default_value=.8
def rim(name,center,outer,inner,depth,material='Bronze',n=48):
    cx,cy,cz=center;verts=[];faces=[]
    for y in [-depth/2,depth/2]:
        for radius in [outer,inner]:
            for i in range(n):
                a=i*math.tau/n;verts.append((cx+radius*math.cos(a),cy+y,cz+radius*math.sin(a)))
    for i in range(n):
        j=(i+1)%n;faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);return finish(ob,name,material,.003)
body=plate('Continuous forged wrench body',[(-.105,-.775),(-.13,-.65),(-.10,.32),(-.11,.46),(-.22,.57),(-.29,.68),(-.23,.77),(.08,.86),(.15,.94),(.12,1.10),(.05,1.23),(.10,1.26),(.22,1.20),(.33,1.03),(.36,.84),(.31,.64),(.18,.48),(.10,.43),(.095,.29),(.105,-.65),(.095,-.775)],.14,'Bronze')
rim('Hanging ring forged pommel',(0,0,-.86),.155,.084,.14,'Bronze',48)
for side in [-1,1]:rim('Pommel worn rim',(0,side*.071,-.86),.145,.136,.014,'Gold',48)
# A steel tang and long recessed panel keep the grip flat and tool-like.
gripOutline=[(-.066,-.70),(-.082,-.58),(-.061,.33),(0,.38),(.061,.33),(.066,-.59),(.057,-.70)]
for side in [-1,1]:
    panel=plate('Recessed grip panel',gripOutline,.012,'Iron');panel.location.y=side*.073
    # Stepped inlaid meander, contained inside its supporting panel.
    meander=[(-.035,-.64),(-.035,-.37),(.035,-.37),(.035,-.55),(0,-.55),(0,-.43),(-.006,-.43),(-.006,-.21),(.034,-.21),(.034,-.07),(-.035,-.07),(-.035,.09),(.025,.09),(.025,.24),(-.005,.24)]
    for a,b in zip(meander,meander[1:]):rod('Dwemer grip inlay',(a[0],side*.081,a[1]),(b[0],side*.081,b[1]),.006,'Gold')
    for z in [-.65,.25]:box('Grip panel transverse border',(0,side*.078,z),(.15,.015,.018),'Gold',.003)
for z in [-.74,.31]:box('Load bearing grip collar',(0,0,z),(.231,.17,.032),'Gold',.006)
# The moving jaw seats in a rail across the head, opposed to the fixed right jaw.
plate('Sliding left jaw',[(-.26,.77),(-.10,.82),(-.10,.94),(-.23,1.10),(-.28,1.08),(-.31,.90)],.16,'Iron')
rail=box('Jaw slide rail',(-.035,0,.795),(.44,.16,.045),'Iron',.006);rail.rotation_euler.y=-.20
for i in range(10):
    tooth=box('Meshing rack tooth',(-.19+i*.028,0,.758+i*.0055),(.016,.135,.016),'Iron',.002);tooth.rotation_euler.y=-.20
# Actual through-window exposes the adjustment screw.
window=box('Worm window cutter',(.02,0,.675),(.255,.5,.155),'Iron',.02);bpy.context.view_layer.objects.active=body
mod=body.modifiers.new('Machined worm access','BOOLEAN');mod.operation='DIFFERENCE';mod.object=window;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(window,do_unlink=True)
cyl('Adjustment axle',(.02,0,.675),.031,.30,'Iron','X',32)
points=[]
for i in range(361):
    t=i/360;a=t*9*math.tau;points.append(Vector((-.09+.22*t,.048*math.cos(a),.675+.048*math.sin(a))))
vs=[];fs=[]
for i,p in enumerate(points):
    tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized();a=tangent.cross(Vector((0,0,1))).normalized();b=tangent.cross(a).normalized()
    for j in range(6):vs.append(p+.007*(a*math.cos(j*math.tau/6)+b*math.sin(j*math.tau/6)))
for i in range(len(points)-1):
    for j in range(6):fs.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
fs.extend([tuple(range(5,-1,-1)),tuple(range(len(vs)-6,len(vs)))]);
me=bpy.data.meshes.new('Helical adjustment screw');me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new('Helical adjustment screw',me);bpy.context.collection.objects.link(ob);finish(ob,'Helical adjustment screw','Gold',0)
# Tool steel plates spread loads across the jaw bodies rather than floating on their edges.
right=plate('Fixed jaw tool steel facing',[(.06,.87),(.14,.95),(.11,1.10),(.045,1.225),(.10,1.255),(.215,1.19),(.31,1.03),(.31,.93)],.18,'Iron')
for side in [-1,1]:
    # Compact shoulder escutcheon with no bulbous projecting jewel.
    y=side*.074
    path=[(-.075,.38),(-.09,.49),(-.18,.59),(-.19,.72)]
    for a,b in zip(path,path[1:]):rod('Shoulder stepped border',(a[0],y,a[1]),(b[0],y,b[1]),.008,'Gold')
    path=[(.07,.38),(.10,.49),(.20,.58),(.23,.72)]
    for a,b in zip(path,path[1:]):rod('Shoulder stepped border',(a[0],y,a[1]),(b[0],y,b[1]),.008,'Gold')
    cyl('Recessed crystal seat',(0,side*.075,.405),.047,.019,'Iron','Y',24);cyl('Crystal bronze bezel',(0,side*.087,.405),.037,.014,'Gold','Y',24)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(0,side*.096,.405));ob=bpy.context.object;ob.scale=(.025,.007,.028);finish(ob,'Small flush crystal','Crystal',0)
    for x in [-.023,.023]:rod('Faint maintenance rune',(x,side*.075,.35),(x,side*.075,.31),.002,'Rune')
    for x,z in [(-.18,.62),(.23,.60)]:cyl('Recessed shoulder pin',(x,side*.076,z),.017,.017,'Iron','Y',8)
# All render assets are actual geometry of approved B, not an AI render substituted for a mesh.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=40;scene.render.resolution_x=1100;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.world.color=(.14,.14,.14)
for name,pos,energy,size in [('Key',(2,-4,5),600,4),('Fill',(-3,-2,2),350,4),('Rim',(1,3,4),650,3)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.size=size;ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,0,.15))-ob.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',data);bpy.context.collection.objects.link(camera);scene.camera=camera;data.type='ORTHO';data.ortho_scale=2.7
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Wrench_B.blend'))
for label,pos in [('AERIAL',(1.3,-6,2.0)),('FRONT',(0,-6,.15)),('SIDE',(6,0,.15)),('REAR',(0,6,.15))]:
    camera.location=pos;camera.rotation_euler=(Vector((0,0,.15))-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
    if label=='AERIAL':scene.render.filepath=str(ROOT/'assets/Data/PrismaUI/views/TTTD/images/Wrench.png');bpy.ops.render.render(write_still=True)
(OUT/'MODEL_STATE.json').write_text(json.dumps({'concept':'B approved by user 2026-11-19','source':'DW_Wrench_B.blend','weapon_animation':'OneHandMace','skill':'OneHanded','keyword':'WeapTypeMace 01E714:Skyrim.esm','status':'actual editable model; NIF/WEAP export and game pose not yet verified','rejected_sources':'R0/R1 not reused as grip/head'},indent=2),encoding='utf-8')
print('WRENCH_B_MODEL_COMPLETE')
