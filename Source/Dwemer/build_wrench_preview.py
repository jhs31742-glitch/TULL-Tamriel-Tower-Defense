"""Editable, connected 3D wrench proposal for the growth panel; not yet exported as weapon NIF."""
import bpy,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(r'G:\SkyrimDev\TTTD');OUT=ROOT/'evidence/CP007_PROGRESS_AND_FOUR_SPELLS/WRENCH';OUT.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
materials={}
for name,color,metal,rough in [('Bronze',(.28,.16,.055,1),.8,.34),('Gold',(.59,.36,.12,1),.8,.28),('Iron',(.055,.072,.07,1),.75,.4),('Grip',(.033,.041,.035,1),.3,.55),('Crystal',(.025,.5,.48,1),.25,.16),('Rune',(.04,.42,.36,1),.5,.3)]:
    m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=color;bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=140;noise.inputs['Roughness'].default_value=.7;bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.008;m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    if name in ('Crystal','Rune'):bs.inputs['Emission Color'].default_value=color;bs.inputs['Emission Strength'].default_value=1.5
    materials[name]=m
def finish(ob,name,material,bevel=.01):
    ob.name=name;ob.data.materials.append(materials[material]);bpy.context.view_layer.objects.active=ob;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=ob.modifiers.new('Machined edges','BEVEL');mod.width=bevel;mod.segments=3;bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob
def box(name,loc,size,material='Bronze',bevel=.01):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);ob=bpy.context.object;ob.scale=size;return finish(ob,name,material,bevel)
def cyl(name,loc,r,depth,material='Gold',axis='Z',verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc,rotation=(math.pi/2,0,0)if axis=='Y'else(0,math.pi/2,0)if axis=='X'else(0,0,0));return finish(bpy.context.object,name,material,.005)
def rod(name,a,b,r,material):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=d.length,location=(a+b)/2);ob=bpy.context.object;ob.rotation_euler=d.to_track_quat('Z','Y').to_euler();return finish(ob,name,material,.001)
def plate(name,outline,depth,material):
    n=len(outline);v=[(x,y,z)for y in(-depth/2,depth/2)for x,z in outline];f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);return finish(ob,name,material,.018)
plate('Forged continuous handle',[(-.13,-1.15),(-.18,-1.03),(-.11,.63),(-.22,.91),(.19,.91),(.11,.63),(.18,-1.03),(.12,-1.15)],.14,'Bronze')
box('Iron grip inset',(0,-.085,-.49),(.19,.05,.97),'Grip',.035)
box('Rear grip inset',(0,.085,-.49),(.19,.05,.97),'Grip',.035)
for z in [-.91,-.69,-.47,-.25]:
    box('Grip retaining band',(0,0,z),(.265,.21,.035),'Gold',.009)
for side in [-1,1]:
    cyl('Grip tang rivet',(0,side*.12,-1.025),.045,.025,'Gold','Y',12)
    cyl('Crystal bezel',(0,side*.10,.32),.145,.06,'Gold','Y',40)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,side*.15,.32));ob=bpy.context.object;ob.scale=(.105,.045,.16);finish(ob,'Faceted soul crystal','Crystal',0)
    # Protected rune conductor from the crystal socket into the jaw housing.
    for x in [-.055,.055]:rod('Insulated rune conduit',(x,side*.09,.48),(x,side*.09,.74),.009,'Rune')
plate('Fixed open jaw and shoulder',[(-.19,.70),(-.34,.99),(-.34,1.56),(-.12,1.56),(-.12,1.18),(.21,1.18),(.21,.92),(.14,.70)],.22,'Bronze')
box('Hardened fixed jaw face',(-.115,0,1.40),(.06,.235,.29),'Iron',.005)
box('Movable jaw rail',(.16,0,1.01),(.32,.24,.11),'Iron',.008)
box('Sliding jaw',(.25,0,1.35),(.20,.24,.43),'Gold',.012)
box('Hardened moving jaw face',(.135,0,1.42),(.045,.25,.24),'Iron',.004)
for i in range(7):
    box('Jaw serration fixed',(-.078,0,1.30+i*.033),(.015,.20,.011),'Iron',.002)
    box('Jaw serration movable',(.105,0,1.32+i*.032),(.014,.20,.010),'Iron',.002)
cyl('Adjustment screw axle',(-.01,0,1.025),.075,.40,'Iron','X')
for i in range(13):cyl('Worm screw thread',(-.175+i*.026,0,1.025),.095,.012,'Gold','X',32)
for side in [-1,1]:
    box('Mechanical cheek plate',(-.21,side*.133,1.09),(.19,.035,.25),'Gold',.012)
    for z in [.99,1.19]:cyl('Cheek screw',(-.21,side*.159,z),.031,.025,'Iron','Y',8)
    # Recessed-looking stepped Dwemer meanders on both shoulder cheeks.
    for n in range(3):
        x=-.10+n*.065;z=.79;y=side*.12
        for a,b in [((x,y,z),(x,y,z+.07)),((x,y,z+.07),(x+.035,y,z+.07)),((x+.035,y,z+.07),(x+.035,y,z+.035))]:rod('Shoulder rune inlay',a,b,.005,'Rune')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Wrench.blend'))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.world.color=(.15,.15,.15)
for name,pos,energy,size in [('Key',(2,-4,5),700,4),('Fill',(-3,-2,2),600,3),('Rim',(1,3,4),1000,3)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.size=size;ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,0,.2))-ob.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',data);bpy.context.collection.objects.link(camera);scene.camera=camera;data.type='ORTHO';data.ortho_scale=3.35
for label,pos in [('AERIAL',(2,-5,3)),('FRONT',(0,-6,.2)),('SIDE',(6,0,.2)),('REAR',(0,6,.2))]:
    camera.location=pos;camera.rotation_euler=(Vector((0,0,.2))-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
    if label=='AERIAL':scene.render.filepath=str(ROOT/'assets/Data/PrismaUI/views/TTTD/images/Wrench.png');bpy.ops.render.render(write_still=True)
print('WRENCH_EDITABLE_PROPOSAL_COMPLETE')
