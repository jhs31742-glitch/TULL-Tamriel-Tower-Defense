"""Read the written NIFs back and render review images. Not Skyrim/GPU proof.
Motion below is an offline illustration of the proposed native phase animation.
"""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Vector,Matrix
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP026_NATIVE_VFX';data=e/'ART_CANDIDATE/Data';out=e/'PREVIEWS';out.mkdir(exist_ok=True)
def matrix(obj):
 x=obj.transform;m=Matrix([[x.rotation[i][j]*x.scale for j in range(3)] for i in range(3)]).to_4x4()
 for i in range(3):m[i][3]=x.translation[i]
 return matrix(obj.parent)@m if obj.parent else m
def load(path,scale=1,shift=(0,0,0),tower=False):
 n=NifFile(str(path));objects=[]
 for sh in n.shapes:
  if tower and ('Flash' in sh.name or 'Aura' in sh.name):continue
  me=bpy.data.meshes.new(sh.name);me.from_pydata(sh.verts,[],sh.tris);me.update();uv=me.uv_layers.new(name='UV')
  for loop in me.loops:u,v=sh.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
  ob=bpy.data.objects.new(sh.name,me);bpy.context.collection.objects.link(ob)
  ob.matrix_world=Matrix.Translation(Vector(shift))@Matrix.Scale(scale,4)@matrix(sh);objects.append(ob)
  mat=bpy.data.materials.new(sh.name);mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();dest=nt.nodes.new('ShaderNodeOutputMaterial')
  props=sh.shader.properties
  if tower:
   bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.inputs['Metallic'].default_value=.65;bs.inputs['Roughness'].default_value=.36;nt.links.new(bs.outputs[0],dest.inputs[0])
   diffuse=sh.shader.textures.get('Diffuse','');p=r/'assets/Data'/diffuse.replace('\\','/')
   if p.exists():im=bpy.data.images.load(str(p),check_existing=True);tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
   else:bs.inputs['Base Color'].default_value=(.38,.2,.07,1)
  else:
   color=tuple(props.Emissive_Color)[:3];em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*color,1);em.inputs[1].default_value=2.2
   transparent=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=float(props.Alpha);nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],dest.inputs[0])
   texture=sh.shader.textures.get('Diffuse','');p=data/texture.replace('\\','/')
   if 'Ribbon' in texture and p.exists():tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(p),check_existing=True);mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=float(props.Alpha);nt.links.new(tex.outputs['Alpha'],mul.inputs[0]);nt.links.new(mul.outputs[0],mix.inputs[0])
   mat.surface_render_method='DITHERED'
  me.materials.append(mat)
 return objects
def scene_setup(center=(0,0,0),span=3):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True
 scene.render.resolution_x=760;scene.render.resolution_y=460;scene.render.resolution_percentage=100
 scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.026,.034,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.4
 bpy.ops.object.camera_add(location=(3.3,-1.8,2.3));cam=bpy.context.object;cam.location+=Vector(center);cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span;scene.camera=cam
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.38));floor=bpy.context.object;mat=bpy.data.materials.new('Slate');mat.diffuse_color=(.028,.04,.05,1);floor.data.materials.append(mat)
 bpy.ops.object.light_add(type='AREA',location=(2,-1,4));bpy.context.object.data.energy=500;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=4
 scene.view_settings.view_transform='AgX';scene.use_nodes=True;nt=scene.node_tree;nt.nodes.clear();layers=nt.nodes.new('CompositorNodeRLayers');glow=nt.nodes.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.quality='HIGH';glow.threshold=1.3;glow.size=6;dest=nt.nodes.new('CompositorNodeComposite');nt.links.new(layers.outputs['Image'],glow.inputs['Image']);nt.links.new(glow.outputs['Image'],dest.inputs['Image'])
 return scene
items=[('RAPID','TTTD_RapidRound_CP026.nif',.025),('FLAME','TTTD_FlameJet_CP026.nif',.008),('FROST','TTTD_IceLance_CP026.nif',.027),('MORTAR','TTTD_MortarOrb_CP026.nif',.055)]
for label,name,scale in items:
 scene=scene_setup((0,-.7,0),4.2) if label=='MORTAR' else scene_setup();objects=load(data/'meshes/TTTD'/name,scale)
 if label=='FLAME':
  for ob in objects:ob.location.y-=1.0
 scene.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
scene=scene_setup((0,.25,.7),4.1);tower=load(r/'assets/Data/meshes/TTTD/Towers/TTTD_Rapid.nif',.012,tower=True);aura=load(data/'meshes/TTTD/TTTD_MaintenanceFlow_CP026.nif',.012)
scene.render.filepath=str(out/'MAINTENANCE.png');bpy.ops.render.render(write_still=True)
if '--motion' in sys.argv:
 scene.render.resolution_x=480;scene.render.resolution_y=360;scene.cycles.samples=6
 original={ob:ob.matrix_world.copy() for ob in aura}
 for frame in range(18):
  phase=frame/18
  for ob in aura:
   ob.matrix_world=original[ob].copy();ob.location.z+=.28*phase
   ob.rotation_euler.z+=phase*.25
  scene.render.filepath=str(out/f'FLOW_{frame:02d}.png');bpy.ops.render.render(write_still=True)
print('CP026_ACTUAL_NIF_REVIEW_RENDER_COMPLETE')
