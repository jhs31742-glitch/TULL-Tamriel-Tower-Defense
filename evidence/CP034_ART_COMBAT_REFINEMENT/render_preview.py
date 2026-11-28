"""Read candidate NIFs and render a still arrangement. Not game-output evidence."""
from pathlib import Path
import sys,math,bpy
from mathutils import Vector,Matrix
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
e=Path(__file__).parent;data=e/'CANDIDATE/Data'
def scene():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True;s.render.resolution_x=720;s.render.resolution_y=400;s.render.resolution_percentage=100
 s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.07,.08,.09,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
 bpy.ops.object.camera_add(location=(5,-3,3));s.camera=bpy.context.object;s.camera.rotation_euler=(Vector((0,1.8,.3))-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.type='ORTHO';s.camera.data.ortho_scale=6
 s.view_settings.view_transform='AgX';return s
def load(name):
 n=NifFile(str(data/f'meshes/TTTD/CP034/{name}.nif'));groups={}
 for sh in n.shapes:
  me=bpy.data.meshes.new(sh.name);me.from_pydata(sh.verts,[],sh.tris);me.update();uv=me.uv_layers.new(name='UV')
  for loop in me.loops:u,v=sh.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
  ob=bpy.data.objects.new(sh.name,me);bpy.context.collection.objects.link(ob);groups.setdefault(sh.parent.name,[]).append(ob)
  p=sh.shader.properties;mat=bpy.data.materials.new(sh.name);mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
  output=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=tuple(p.baseColor);em.inputs[1].default_value=p.baseColorScale
  transparent=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],output.inputs[0]);mix.inputs[0].default_value=p.baseColor[3]
  path=sh.shader.textures.get('Diffuse','') or bytes(p.sourceTexture).split(b'\0')[0].decode()
  if path:
   im=bpy.data.images.load(str(data/path.replace('\\','/')),check_existing=True);tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im
   mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=tuple(p.baseColor);nt.links.new(tex.outputs['Color'],mul.inputs[1]);nt.links.new(mul.outputs[0],em.inputs[0]);nt.links.new(tex.outputs['Alpha'],mix.inputs[0])
  me.materials.append(mat);ob.hide_render=True
 return groups
def put(groups,label,p,w,h,opacity=1,solid=False):
 for ob in groups.get(label,[]):
  ob.hide_render=opacity<=0
  if solid:rot=Matrix.Identity(4);scale=Matrix.Scale(w*.01,4)
  else:
   normal=(bpy.context.scene.camera.location-Vector(p)).normalized();rot=normal.to_track_quat('Y','Z').to_matrix().to_4x4();scale=Matrix.Diagonal((w*.01,1,h*.01,1))
  ob.matrix_world=Matrix.Translation(Vector(p))@rot@scale
for name in ['Rapid','ColdCharge','Ice','Flame','Meteor']:
 s=scene();g=load(name)
 if name=='Rapid':put(g,'Core',(0,1.5,.3),.8,1,solid=True)
 if name=='Ice':put(g,'Core',(0,1.5,.3),1.05,1,solid=True)
 if name=='ColdCharge':
  put(g,'Core',(0,1,.3),45,45)
  for i in range(18):a=i*2.399963;r=(.1+i/18*.45);put(g,f'Gather{i:02}',(math.cos(a)*r,1+math.sin(a)*r*.3,.3+math.sin(a+.5)*r),12,12)
 if name=='Flame':
  put(g,'Core',(0,.1,.3),65,65)
  for i in range(40):f=i/40;a=i*2.399963;put(g,f'Fire{i:02}',(math.sin(a)*(5+42*f)*.01,3.9*f,.3+(24*f+math.cos(a)*23*f)*.01),22+38*f,(22+38*f)*2.1)
  for i in range(12):f=i/12;put(g,f'Spark{i:02}',(math.sin(i*2.4)*f*.5,3.9*f,.3+.5*f),3,12)
 if name=='Meteor':
  put(g,'Core',(0,2.8,.7),85,1,solid=True)
  for i in range(14):a=i*2.399963;put(g,f'Head{i:02}',(math.cos(a)*.12,2.8,.7+math.sin(a)*.12),24,44)
  for i in range(32):f=i/31;put(g,f'Wake{i:02}',(math.sin(i*2.4)*.1,2.8-f*2.2,.7+.55*math.sin(f*2)),30-f*12,50-f*18)
  for i in range(12):f=i/11;put(g,f'Smoke{i:02}',(math.sin(i*2.4)*.2,2.5-f*2,.9+.4*math.sin(f*2)),45+f*25,50+f*25)
  for i in range(14):f=i/13;put(g,f'Spark{i:02}',(math.sin(i*2.4)*f*.5,2.8-f*2.5,.7+math.cos(i*2.4)*f*.5),3,10)
 s.render.filepath=str(e/f'PREVIEW_{name}.png');bpy.ops.render.render(write_still=True)
print('Candidate NIF preview complete. Static offline arrangement, not Skyrim rendering.')
