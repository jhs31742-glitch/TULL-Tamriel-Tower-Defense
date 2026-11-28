"""Offline art review using the written NIF geometry and original glyph texture.
Billboard facing/rise envelopes below illustrate the intended loop; this is not
a capture of Skyrim's controller evaluation or proof of game rendering.
"""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector,Matrix
base=Path('G:/SkyrimDev/TTTD/Source/Tools/render_cp026_candidates.py').read_text(encoding='utf-8')
exec(base.split('items=[')[0])
e=Path('G:/SkyrimDev/TTTD/evidence/CP030_ENGINE_BASELINE');data=e/'AURA_REVIEW/Data';out=e/'AURA_REVIEW/PREVIEW';out.mkdir(parents=True,exist_ok=True)
s=scene_setup((0,0,1),5.1);s.render.resolution_x=600;s.render.resolution_y=420;s.cycles.samples=4
s.camera.location=(3.5,-5,3.1);s.camera.rotation_euler=(Vector((0,0,1))-s.camera.location).to_track_quat('-Z','Y').to_euler()
tower=load(r/'assets/Data/meshes/TTTD/Towers/TTTD_Rapid.nif',.012,tower=True)
n=NifFile(str(data/'meshes/TTTD/CP030_MaintenanceAura.nif'));aura=[]
im=bpy.data.images.load(str(data/'textures/TTTD/CP030/AuraGlyph.dds'),check_existing=True)
for index,sh in enumerate(n.shapes):
 me=bpy.data.meshes.new(sh.name);me.from_pydata(sh.verts,[],sh.tris);me.update();uv=me.uv_layers.new(name='UV')
 for loop in me.loops:u,v=sh.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
 ob=bpy.data.objects.new(sh.name,me);bpy.context.collection.objects.link(ob)
 mat=bpy.data.materials.new(sh.name);mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
 dest=nt.nodes.new('ShaderNodeOutputMaterial');emit=nt.nodes.new('ShaderNodeEmission');emit.inputs[0].default_value=(1,.035,.012,1);emit.inputs[1].default_value=4
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;transparent=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.6
 nt.links.new(tex.outputs['Alpha'],mul.inputs[0]);nt.links.new(mul.outputs[0],mix.inputs[0]);nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(emit.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],dest.inputs[0]);me.materials.append(mat);mat.surface_render_method='DITHERED'
 # Same twelve independently phased columns as the donor; place their planes
 # just outside the turret silhouette and face the review camera as billboards.
 angle=math.tau*index/12;position=Vector((1.25*math.cos(angle),1.25*math.sin(angle),.35))
 scale=.0238;ob.matrix_world=Matrix.Translation(position)@Matrix.Rotation(math.atan2(s.camera.location.x-position.x,-(s.camera.location.y-position.y)),4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Scale(scale,4)
 aura.append((ob,ob.matrix_world.copy(),mul,index))
for frame in range(24):
 for ob,original,mul,index in aura:
  phase=(frame/24+index/12)%1;ob.matrix_world=original.copy();ob.location.z+=phase*1.55-.25
  mul.inputs[1].default_value=.75*math.sin(math.pi*phase)**.8
 s.render.filepath=str(out/f'frame_{frame:02d}.png');bpy.ops.render.render(write_still=True)
print('AURA_PREVIEW_COMPLETE offline illustration, not Skyrim rendering')
