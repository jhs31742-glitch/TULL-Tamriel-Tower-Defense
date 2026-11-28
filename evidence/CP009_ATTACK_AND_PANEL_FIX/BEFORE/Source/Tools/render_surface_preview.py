"""Offline A/B preview from the written SSE NIF and DDS textures, not an in-game test."""
import bpy,sys
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP003_HF1_SPAWN_CTD';OUT=E/'SURFACE'
bpy.ops.wm.open_mainfile(filepath=r'G:\SkyrimDev\HoverTurret_Prototype_R6\Source\HT_HoverTurret_R6.blend')
for ob in bpy.context.scene.objects:
    if ob.type=='MESH' and not ob.name.startswith('PREVIEW_'):ob.hide_render=True
    if ob.type=='LIGHT' and ob.data.type=='POINT':ob.hide_render=True
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24
scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.camera.location=(3.5,5.5,3.5);scene.camera.rotation_euler=(Vector((0,.18,1.05))-scene.camera.location).to_track_quat('-Z','Y').to_euler();scene.camera.data.ortho_scale=2.9
images={}
for key,path in {'d':ROOT/'evidence/CP002_MESH_RENDER_FIX/DDS_DECODED/HT_Atlas_d.png','g':ROOT/'evidence/CP002_MESH_RENDER_FIX/DDS_DECODED/HT_Atlas_g.png','old':OUT/'OLD/HT_Atlas_n.png','new':OUT/'DECODED/HT_Atlas_n.png'}.items():
    images[key]=bpy.data.images.load(str(path),check_existing=False)
    if key in ('old','new'):images[key].colorspace_settings.name='Non-Color'
def local_matrix(ob):
    xf=ob.transform;m=Matrix([[xf.rotation[i][j] for j in range(3)]for i in range(3)]).to_4x4()
    for i in range(3):
        for j in range(3):m[i][j]*=xf.scale
        m[i][3]=xf.translation[i]/70
    return m
def world_matrix(ob):
    m=local_matrix(ob);p=ob.parent
    while p:m=local_matrix(p)@m;p=p.parent
    return m
n=NifFile(str(ROOT/'assets/Data/meshes/TTTD/TTTD_HoverTurret.nif'));materials=[]
for s in n.shapes:
    if s.name.startswith('HTFlashGeometry'):continue
    me=bpy.data.meshes.new(s.name);me.from_pydata([tuple(v/70 for v in p)for p in s.verts],[],s.tris);me.update()
    for poly in me.polygons:poly.use_smooth=True
    me.normals_split_custom_set_from_vertices(s.normals);uv=me.uv_layers.new(name='NIF_UV')
    for loop in me.loops:u,v=s.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
    ob=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(ob);ob.matrix_world=world_matrix(s)
    mat=bpy.data.materials.new(s.name);mat.use_nodes=True;me.materials.append(mat);nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=.6;bs.inputs['Roughness'].default_value=.4
    d=nt.nodes.new('ShaderNodeTexImage');d.image=images['d'];nt.links.new(d.outputs['Color'],bs.inputs['Base Color'])
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=images['old']
    separate=nt.nodes.new('ShaderNodeSeparateXYZ');combine=nt.nodes.new('ShaderNodeCombineXYZ');inv=nt.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1
    nt.links.new(tex.outputs['Color'],separate.inputs[0]);nt.links.new(separate.outputs['X'],combine.inputs['X']);nt.links.new(separate.outputs['Y'],inv.inputs[1]);nt.links.new(inv.outputs[0],combine.inputs['Y']);nt.links.new(separate.outputs['Z'],combine.inputs['Z'])
    normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=1
    nt.links.new(combine.outputs[0],normal.inputs['Color']);nt.links.new(normal.outputs[0],bs.inputs['Normal'])
    # Offline approximation of specular-alpha material variation.
    rough=nt.nodes.new('ShaderNodeMath');rough.operation='MULTIPLY_ADD';rough.inputs[1].default_value=-.55;rough.inputs[2].default_value=.78
    nt.links.new(tex.outputs['Alpha'],rough.inputs[0]);nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
    if s.shader.textures.get('Glow'):
        g=nt.nodes.new('ShaderNodeTexImage');g.image=images['g'];nt.links.new(g.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=2.2
    materials.append(tex)
for label,key in [('BEFORE_SURFACE','old'),('AFTER_SURFACE','new')]:
    for tex in materials:tex.image=images[key]
    scene.render.filepath=str(OUT/(label+'.png'));bpy.ops.render.render(write_still=True)
print('TTTD_NORMAL_MAP_PREVIEW_COMPLETE')
