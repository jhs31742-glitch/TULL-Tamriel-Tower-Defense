"""R1: real vanilla Dwemer textured tang, forged crescent jaws, exposed worm screw.
Editable geometry proposal only. No weapon NIF / first-person collision export claimed.
"""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_wrench_preview.py').read_text(encoding='utf-8').split("plate('Forged continuous handle'")[0],'wrench_helpers','exec'))
import sys,json
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
DONOR=ROOT/'evidence/CP007_PROGRESS_AND_FOUR_SPELLS/VANILLA_DWEMER';OUT=ROOT/'evidence/CP007_PROGRESS_AND_FOUR_SPELLS/WRENCH_R1';OUT.mkdir(exist_ok=True)
for name in ['Bronze','Gold','Iron']:
    m=materials[name];nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.8
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[1].position=.78
    if name=='Iron':colors=[(.028,.033,.031,1),(.12,.13,.115,1)]
    else:colors=[(.065,.065,.035,1),(.32,.20,.065,1)]if name=='Bronze'else[(.12,.085,.032,1),(.48,.32,.12,1)]
    for e,c in zip(ramp.color_ramp.elements,colors):e.color=c
    nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.43 if name!='Gold'else .35
def donor_material(shape):
    m=bpy.data.materials.new('Vanilla_'+shape.name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.72;bs.inputs['Roughness'].default_value=.43
    for slot,kind in [('Diffuse','d'),('Normal','n')]:
        path=DONOR/shape.shader.textures[slot].replace('\\','/');image=bpy.data.images.load(str(path));tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image
        if kind=='d':nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        else:
            image.colorspace_settings.name='Non-Color';sep=nt.nodes.new('ShaderNodeSeparateXYZ');comb=nt.nodes.new('ShaderNodeCombineXYZ');inv=nt.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;normal=nt.nodes.new('ShaderNodeNormalMap')
            nt.links.new(tex.outputs['Color'],sep.inputs[0]);nt.links.new(sep.outputs['X'],comb.inputs['X']);nt.links.new(sep.outputs['Y'],inv.inputs[1]);nt.links.new(inv.outputs[0],comb.inputs['Y']);nt.links.new(sep.outputs['Z'],comb.inputs['Z']);nt.links.new(comb.outputs[0],normal.inputs['Color']);nt.links.new(normal.outputs[0],bs.inputs['Normal'])
    return m
mace=NifFile(str(DONOR/'meshes/weapons/dwarven/dwarvenmace.nif'));shape=next(s for s in mace.shapes if s.name=='DwarvenMace:0');v=shape.verts
tri=[t for t in shape.tris if max(v[i][1]for i in t)<24.5]
me=bpy.data.meshes.new('Vanilla Dwemer fluted tang');me.from_pydata([((p[0]+21.22)/25,-p[2]/25,(p[1]+12)/25-.90)for p in v],[],tri);me.update()
uv=me.uv_layers.new();
for loop in me.loops:u,w=shape.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-w)
for face in me.polygons:face.use_smooth=True
ob=bpy.data.objects.new('Vanilla Dwemer fluted tang',me);bpy.context.collection.objects.link(ob);me.materials.append(donor_material(shape))
# Continuous forged shoulder: neck and curved fixed jaw are a single plate.
outline=[(-.09,.38),(-.20,.48),(-.31,.65),(-.36,.86),(-.34,1.06),(-.26,1.22),(-.15,1.25),(-.10,1.19),(-.17,1.05),(-.19,.90),(-.14,.81),(.19,.81),(.28,.74),(.26,.60),(.16,.47),(.08,.38)]
head=plate('Forged crescent fixed jaw',outline,.22,'Bronze')
# Real opening through the plate, with screw occupying the opening rather than buried in it.
cutter=box('Adjustment access window',(0,0,.66),(.29,.5,.13),'Iron',.02);bpy.context.view_layer.objects.active=head
mod=head.modifiers.new('Worm access cutout','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
for y in [-.113,.113]:
    for a,b in zip(outline,outline[1:]+outline[:1]):rod('Forged perimeter bead',(a[0],y,a[1]),(b[0],y,b[1]),.006,'Gold')
plate('Sliding opposing jaw',[(.04,.76),(.17,.76),(.31,.90),(.33,1.08),(.27,1.15),(.19,1.12),(.14,.99),(.04,.91)],.225,'Bronze')
box('Moving jaw rack carrier',(.12,0,.755),(.27,.16,.07),'Iron',.004)
for i in range(9):box('Rack tooth',(.01+i*.027,0,.707),(.018,.13,.017),'Gold',.002)
cyl('Worm axle',(0,0,.66),.032,.35,'Iron','X',32)
# Continuous helical screw, not a stack of floating decorative rings.
points=[]
for i in range(521):
    t=i/520;angle=t*13*math.tau;points.append(Vector((-.14+t*.28,.045*math.cos(angle),.66+.045*math.sin(angle))))
verts=[];faces=[]
for i,p in enumerate(points):
    tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized();a=tangent.cross(Vector((0,0,1))).normalized();b=tangent.cross(a).normalized()
    for j in range(6):verts.append(p+.006*(a*math.cos(j*math.tau/6)+b*math.sin(j*math.tau/6)))
for i in range(len(points)-1):
    for j in range(6):faces.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
mesh=bpy.data.meshes.new('Continuous worm thread');mesh.from_pydata(verts,[],faces);mesh.update();ob=bpy.data.objects.new('Continuous worm thread',mesh);bpy.context.collection.objects.link(ob);finish(ob,'Continuous worm thread','Gold',0)
# Tool steel contact pads follow the jaw faces.
fixed=box('Fixed jaw steel contact',(-.174,0,1.025),(.025,.235,.18),'Iron',.004);fixed.rotation_euler.y=-.18
moving=box('Sliding jaw steel contact',(.155,0,1.035),(.027,.24,.17),'Iron',.004);moving.rotation_euler.y=.35
box('Tang clamping ferrule',(0,0,.355),(.225,.21,.29),'Iron',.018)
box('Ferrule upper rolled lip',(0,0,.465),(.235,.22,.035),'Gold',.008)
box('Ferrule lower rolled lip',(0,0,.23),(.23,.22,.03),'Bronze',.006)
for side in [-1,1]:
    y=side*.12
    for x,z in [(-.245,.74),(-.27,.96),(.21,.66)]:cyl('Recessed jaw pin',(x,y,z),.025,.024,'Iron','Y',8);cyl('Pin washer',(x,y-side*.008,z),.034,.012,'Gold','Y')
    # Engraved angular plate, dark inset with narrow worn lip.
    path=[(-.13,.51),(-.20,.57),(-.23,.64),(-.23,.81),(-.28,.89)]
    for a,b in zip(path,path[1:]):rod('Cut inlaid channel',(a[0],y,a[1]),(b[0],y,b[1]),.012,'Iron');rod('Inlay edge',(a[0]-.008,y+side*.004,a[1]),(b[0]-.008,y+side*.004,b[1]),.003,'Gold')
    cyl('Small recessed crystal housing',(0,side*.095,.435),.065,.04,'Iron','Y',12);cyl('Crystal socket rim',(0,side*.119,.435),.052,.015,'Gold','Y',12)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,side*.13,.435));ob=bpy.context.object;ob.scale=(.033,.009,.043);finish(ob,'Inset maintenance crystal','Crystal',0)
    for x in [-.042,.042]:rod('Fine rune conductor',(x,side*.106,.39),(x,side*.106,.325),.0025,'Rune')
    # Small mechanical inspection cover follows the neck, leaving the grip unobstructed.
    for x in [-.077,.077]:cyl('Neck fastening',(x,side*.116,.27),.014,.027,'Gold','Y',8)
    # Small recessed-looking geometric inscriptions are supported by the shoulder plate.
    for k in [-1,0,1]:
        x=k*.055;z=.545;pts=[(x-.016,z-.018),(x-.016,z+.018),(x+.014,z+.018),(x+.014,z),(x,z)]
        for a,b in zip(pts,pts[1:]):rod('Etched Dwemer inspection mark',(a[0],side*.113,a[1]),(b[0],side*.113,b[1]),.003,'Iron')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=40;scene.render.resolution_x=1100;scene.render.resolution_y=1100;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.world.color=(.14,.14,.14)
for name,pos,energy,size in [('Key',(2,-4,5),500,3),('Fill',(-3,-2,2),300,4),('Rim',(1,3,4),650,3)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.size=size;ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,0,.15))-ob.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',data);bpy.context.collection.objects.link(camera);scene.camera=camera;data.type='ORTHO';data.ortho_scale=2.6
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Wrench_R1.blend'))
for label,pos in [('AERIAL',(2.0,-6,2.4)),('FRONT',(0,-6,.15)),('SIDE',(6,0,.15)),('REAR',(0,6,.15))]:
    camera.location=pos;camera.rotation_euler=(Vector((0,0,.15))-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
    if label=='AERIAL':scene.render.filepath=str(ROOT/'assets/Data/PrismaUI/views/TTTD/images/Wrench.png');bpy.ops.render.render(write_still=True)
(OUT/'PROVENANCE.json').write_text(json.dumps({'status':'editable 3D proposal; not weapon NIF','handle':'Skyrim - Meshes1.bsa / meshes/weapons/dwarven/dwarvenmace.nif, faces below localY24.5; original UV retained','textures':'vanilla DwarvenMace diffuse + normal from Skyrim - Textures7.bsa','head':'own crescent jaw, boolean-cut access window, continuous helical worm, carrier and contacts','old':'archive/art/WRENCH_R0_REJECTED'},indent=2),encoding='utf-8')
print('WRENCH_R1_DWEMER_PROPOSAL_COMPLETE')
