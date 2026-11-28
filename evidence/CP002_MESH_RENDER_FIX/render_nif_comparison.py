import bpy,sys,json,math
from pathlib import Path
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
sys.path.insert(0,r"C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly")
from pyn.pynifly import NifFile
stage=Path(r"G:\SkyrimDev\TTTD\evidence\CP002_MESH_RENDER_FIX")
bpy.ops.wm.open_mainfile(filepath=r"G:\SkyrimDev\HoverTurret_Prototype_R6\Source\HT_HoverTurret_R6.blend")
for ob in bpy.context.scene.objects:
    if ob.type=="MESH" and not ob.name.startswith("PREVIEW_"):ob.hide_render=True
    if ob.type=="LIGHT" and ob.data.type=="POINT":ob.hide_render=True
scene=bpy.context.scene;scene.cycles.samples=32
scene.render.resolution_x=1100;scene.render.resolution_y=1100
scene.camera.location=(3.5,5.5,3.5)
scene.camera.rotation_euler=(Vector((0,.18,1.0))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
scene.camera.data.ortho_scale=3.15
images={}
for k in ["d","g"]:
    images[k]=bpy.data.images.load(str(stage/f"DDS_DECODED/HT_Atlas_{k}.png"),check_existing=True)
def local_matrix(ob):
    xf=ob.transform
    rot=Matrix([[xf.rotation[i][j] for j in range(3)] for i in range(3)]).to_4x4()
    for i in range(3):
        for j in range(3):rot[i][j]*=xf.scale
        rot[i][3]=xf.translation[i]/70
    return rot
def world_matrix(ob):
    mat=local_matrix(ob);p=ob.parent
    while p:mat=local_matrix(p)@mat;p=p.parent
    return mat
made=[]
for label,path in [
("BEFORE_NIF",Path(r"G:\SkyrimDev\TTTD\assets\Data\meshes\TTTD\TTTD_HoverTurret.nif")),
("AFTER_NIF",stage/"CANDIDATE/Data/meshes/TTTD/TTTD_HoverTurret.nif")]:
    for ob in made:bpy.data.objects.remove(ob,do_unlink=True)
    made=[]
    n=NifFile(str(path))
    for s in n.shapes:
        me=bpy.data.meshes.new(s.name);me.from_pydata([tuple(v/70 for v in pos) for pos in s.verts],[],s.tris);me.update()
        for p in me.polygons:p.use_smooth=True
        me.normals_split_custom_set_from_vertices(s.normals)
        uv=me.uv_layers.new(name="NIF_reimport_UV")
        for loop in me.loops:
            u,v=s.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
        ob=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(ob)
        ob.matrix_world=world_matrix(s);made.append(ob)
        m=bpy.data.materials.new(label+"_"+s.name);m.use_nodes=True
        nt=m.node_tree;bs=nt.nodes.get("Principled BSDF")
        bs.inputs["Metallic"].default_value=.35;bs.inputs["Roughness"].default_value=.48
        tex=nt.nodes.new("ShaderNodeTexImage");tex.image=images["d"]
        nt.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
        if s.shader.textures.get("Glow"):
            g=nt.nodes.new("ShaderNodeTexImage");g.image=images["g"]
            nt.links.new(g.outputs["Color"],bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value=2.2
        # Explicit transparent backs reproduce one-sided NIF visibility in Cycles.
        geom=nt.nodes.new("ShaderNodeNewGeometry");mix=nt.nodes.new("ShaderNodeMixShader")
        transparent=nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(geom.outputs["Backfacing"],mix.inputs[0]);nt.links.new(bs.outputs["BSDF"],mix.inputs[1]);nt.links.new(transparent.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
        me.materials.append(m)
    scene.render.filepath=str(stage/(label+".png"))
    bpy.ops.render.render(write_still=True)
print("NIF_ROUNDTRIP_PREVIEWS_COMPLETE")
