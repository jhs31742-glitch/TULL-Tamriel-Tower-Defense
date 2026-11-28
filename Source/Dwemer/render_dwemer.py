"""Offline check of actual NIF meshes and decoded DDS; not a game screenshot."""
import bpy,sys,math
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP004_DWEMER_DEPLOY';OUT=E/'PREVIEW';OUT.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.world.color=(.16,.16,.16)
bpy.ops.mesh.primitive_plane_add(size=200);ground=bpy.context.object;ground.name='PreviewGround'
gm=bpy.data.materials.new('Ground');gm.diffuse_color=(.18,.18,.17,1);ground.data.materials.append(gm)
for name,pos,power,scale in [('Key',(3,4,6),1600,5),('Fill',(-4,2,3),1000,4),('Rim',(1,-4,5),1500,3)]:
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=scale
    ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
data=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',data);bpy.context.collection.objects.link(camera);scene.camera=camera;data.type='ORTHO';data.ortho_scale=3.0
images={suffix:bpy.data.images.load(str(E/'DECODED'/('DW_Atlas_'+suffix+'.png')))for suffix in('d','n','g')};images['n'].colorspace_settings.name='Non-Color'
POSE=None
def local_matrix(ob):
    xf=ob.transform;m=Matrix([[xf.rotation[i][j]for j in range(3)]for i in range(3)]).to_4x4()
    if ob.name=='HTPitch' and POSE is not None:m=Matrix.Rotation(math.radians(POSE),4,'X')
    for i in range(3):
        for j in range(3):m[i][j]*=xf.scale
        m[i][3]=xf.translation[i]/70
    return m
def world_matrix(ob):
    m=local_matrix(ob);parent=ob.parent
    while parent:m=local_matrix(parent)@m;parent=parent.parent
    return m
made=[]
lineup='--lineup'in sys.argv
ui_art='--ui'in sys.argv
if ui_art:
    ground.hide_render=True;scene.render.film_transparent=True
    scene.render.resolution_x=900;scene.render.resolution_y=900
    data.ortho_scale=3.35
    (ROOT/'assets/Data/PrismaUI/views/TTTD/images').mkdir(exist_ok=True)
lineup_kinds=[a for a in sys.argv[sys.argv.index('--')+1:]if not a.startswith('--')]if '--'in sys.argv else []
for kind in ([a for a in sys.argv[sys.argv.index('--')+1:]if not a.startswith('--')] if '--' in sys.argv else ['Rapid','Heavy','LongRange','Howitzer']):
    if not lineup:
        for ob in made:bpy.data.objects.remove(ob,do_unlink=True)
    made=[];mesh=NifFile(str(ROOT/'assets/Data/meshes/TTTD/Towers'/('TTTD_'+kind+'.nif')))
    for shape in mesh.shapes:
        if shape.name.startswith('HTFlashGeometry'):continue
        me=bpy.data.meshes.new(shape.name);me.from_pydata([tuple(v/70 for v in p)for p in shape.verts],[],shape.tris);me.update()
        for face in me.polygons:face.use_smooth=True
        me.normals_split_custom_set_from_vertices(shape.normals);uv=me.uv_layers.new()
        for loop in me.loops:u,v=shape.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
        ob=bpy.data.objects.new(shape.name,me);bpy.context.collection.objects.link(ob);ob.matrix_world=world_matrix(shape);made.append(ob)
        mat=bpy.data.materials.new(kind+'_'+shape.name);mat.use_nodes=True;me.materials.append(mat);nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.70;bs.inputs['Roughness'].default_value=.40
        d=nt.nodes.new('ShaderNodeTexImage');d.image=images['d'];nt.links.new(d.outputs['Color'],bs.inputs['Base Color'])
        if len(shape.colors)==len(shape.verts):
            colors=me.color_attributes.new(name='BakedContactShade',type='FLOAT_COLOR',domain='POINT')
            for item,value in zip(colors.data,shape.colors):item.color=value
            vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name=colors.name
            multiply=nt.nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1
            nt.links.new(d.outputs['Color'],multiply.inputs[1]);nt.links.new(vc.outputs['Color'],multiply.inputs[2]);nt.links.new(multiply.outputs[0],bs.inputs['Base Color'])
        n=nt.nodes.new('ShaderNodeTexImage');n.image=images['n'];separate=nt.nodes.new('ShaderNodeSeparateXYZ');combine=nt.nodes.new('ShaderNodeCombineXYZ');inv=nt.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1
        nt.links.new(n.outputs['Color'],separate.inputs[0]);nt.links.new(separate.outputs['X'],combine.inputs['X']);nt.links.new(separate.outputs['Y'],inv.inputs[1]);nt.links.new(inv.outputs[0],combine.inputs['Y']);nt.links.new(separate.outputs['Z'],combine.inputs['Z'])
        normal=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(combine.outputs[0],normal.inputs['Color']);nt.links.new(normal.outputs[0],bs.inputs['Normal'])
        if shape.shader.textures.get('Glow'):
            g=nt.nodes.new('ShaderNodeTexImage');g.image=images['g'];nt.links.new(g.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=2
    if lineup:
        right=Vector((5,-3.1,0)).normalized();offset=right*((lineup_kinds.index(kind)-(len(lineup_kinds)-1)/2)*2.4)
        for ob in made:ob.matrix_world.translation+=offset
        continue
    # Aerial/front three-quarter exposes the actual common chassis and module attachment.
    camera.location=(3.1,5.0,3.3);camera.rotation_euler=(Vector((0,.25,1.0))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(ROOT/'assets/Data/PrismaUI/views/TTTD/images'/(kind+'.png'))if ui_art else str(OUT/(kind+'_NIF.png'));bpy.ops.render.render(write_still=True)
    if '--poses' in sys.argv:
        data.ortho_scale=3.8
        for label,pos,target,pose in [('FRONT',(0,6,2.0),(0,0,1.0),0),('SIDE',(6,0,2.0),(0,.25,1.0),0),('REAR',(0,-6,2.0),(0,0,1.0),0),('ELEVATION45',(6,0,2.6),(0,.1,1.35),45),('ELEVATION85',(6,0,2.6),(0,.1,1.35),85),('BASE_DETAIL',(2.6,4,1.9),(0,0,.43),0),('FLOOR_DETAIL',(3,2.5,2.8),(0,0,.86),0)]:
            POSE=pose
            data.ortho_scale=1.95 if label=='BASE_DETAIL' else (1.65 if label=='FLOOR_DETAIL' else 3.8)
            for ob in made:ob.matrix_world=world_matrix(next(s for s in mesh.shapes if s.name==ob.name))
            camera.location=pos;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
            scene.render.filepath=str(OUT/(kind+'_'+label+'_NIF.png'));bpy.ops.render.render(write_still=True)
        POSE=None;data.ortho_scale=3.0
if lineup:
    scene.render.resolution_x=2200;scene.render.resolution_y=1000;data.ortho_scale=8.0
    camera.location=(3.1,5.0,3.3);camera.rotation_euler=(Vector((0,.25,1.05))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(ROOT/'evidence/CP006_DWEMER_VARIANTS/PREVIEW/FAMILY_NIF.png');bpy.ops.render.render(write_still=True)
print('DWEMER_NIF_PREVIEWS_COMPLETE')
