"""Offline application examples; no installed data or native code is changed."""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector,Matrix
base=Path('G:/SkyrimDev/TTTD/Source/Tools/render_cp026_candidates.py').read_text(encoding='utf-8')
exec(base.split("items=[")[0])
out=e/'PREVIEWS_B';out.mkdir(exist_ok=True)
FRAMES=32

def setup(center,span):
 s=scene_setup(center,span);s.render.resolution_x=560;s.render.resolution_y=360;s.cycles.samples=4
 s.camera.location=Vector(center)+Vector((7,-5,4));s.camera.rotation_euler=(Vector(center)-s.camera.location).to_track_quat('-Z','Y').to_euler()
 return s

def target(y):
 mat=bpy.data.materials.new('Training target');mat.diffuse_color=(.11,.19,.22,1)
 for loc,radius,depth in [((0,y,.55),.28,1.1),((0,y,1.25),.22,.28)]:
  bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=radius,depth=depth,location=loc);bpy.context.object.data.materials.append(mat)

def save(s,label,f):
 s.render.filepath=str(out/f'{label}_{f:02d}.png');bpy.ops.render.render(write_still=True)

def attack(label,towername,asset,scale,end):
 s=setup((0,1.7,.55),8.5)
 towerpath=r/'assets/Data/meshes/TTTD/Towers'/towername
 tower=load(towerpath,.012,shift=(0,-1.8,0),tower=True)
 n=NifFile(str(towerpath));node=n.nodes.get('HTMuzzle1')
 start=(Matrix.Translation(Vector((0,-1.8,0)))@Matrix.Scale(.012,4)@matrix(node)).translation if node else Vector((0,-.4,1.1))
 dest=Vector((0,end,.8));target(end)
 effects=load(data/'meshes/TTTD'/asset,scale)
 initial={ob:ob.matrix_world.copy() for ob in effects}
 bpy.ops.object.light_add(type='POINT',location=start);light=bpy.context.object;light.data.energy=45;light.data.shadow_soft_size=.35;light.data.color=(.22,.7,1) if label=='FROST' else (1,.19,.025)
 delta=dest-start
 for f in range(FRAMES):
  phase=f/FRAMES
  if label=='RAPID':u=(phase*4)%1
  else:u=phase
  pos=start+delta*u
  if label=='MORTAR':pos.z+=2.1*4*u*(1-u)
  forward=delta.copy()
  if label=='MORTAR':forward.z+=8.4*(1-2*u)
  rotation=forward.to_track_quat('Y','Z').to_matrix().to_4x4()
  for j,ob in enumerate(effects):
   if label=='FLAME':
    pulse=.92+.07*math.sin(f*.8+j*.9)
    stretch=Matrix.Diagonal(Vector((pulse,delta.length/(312*scale),pulse,1)))
    ob.matrix_world=Matrix.Translation(start)@rotation@stretch@initial[ob]
   else:ob.matrix_world=Matrix.Translation(pos)@rotation@initial[ob]
  light.location=start+delta*.45 if label=='FLAME' else pos
  light.data.energy=40+12*math.sin(f*.7)
  save(s,label,f)

def buff():
 s=setup((0,.2,.8),4.0);tower=load(r/'assets/Data/meshes/TTTD/Towers/TTTD_Rapid.nif',.012,tower=True)
 moving=[]
 for ob in tower:
  mat=ob.data.materials[0];nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');dest=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
  coords=nt.nodes.new('ShaderNodeTexCoord');mapping=nt.nodes.new('ShaderNodeVectorMath');mapping.operation='ADD';nt.links.new(coords.outputs['Position'] if 'Position' in coords.outputs else coords.outputs['Object'],mapping.inputs[0])
  # Object coordinates stay attached to the actual turret surface. Broad drifting
  # irregular patches mimic a membrane shader rather than free-standing rings.
  separate=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(mapping.outputs[0],separate.inputs[0])
  noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.6;noise.inputs['Detail'].default_value=2;nt.links.new(mapping.outputs[0],noise.inputs['Vector'])
  wave=nt.nodes.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='Z';wave.inputs['Scale'].default_value=1.6;wave.inputs['Distortion'].default_value=7;wave.inputs['Detail Scale'].default_value=1.3;nt.links.new(mapping.outputs[0],wave.inputs['Vector'])
  mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';nt.links.new(noise.outputs['Fac'],mult.inputs[0]);nt.links.new(wave.outputs['Color'],mult.inputs[1])
  ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(0,0,0,1);ramp.color_ramp.elements[1].position=.55;ramp.color_ramp.elements[1].color=(1,1,1,1);nt.links.new(mult.outputs[0],ramp.inputs[0])
  em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.008,.015,1);strength=nt.nodes.new('ShaderNodeMath');strength.operation='MULTIPLY';strength.inputs[1].default_value=.65;nt.links.new(ramp.outputs[0],strength.inputs[0]);nt.links.new(strength.outputs[0],em.inputs[1])
  add=nt.nodes.new('ShaderNodeAddShader');nt.links.new(bs.outputs[0],add.inputs[0]);nt.links.new(em.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],dest.inputs[0]);moving.append((mapping,wave))
 # Normalized coordinates avoid different flow scales on different mesh pieces.
 anchor=bpy.data.objects.new('TTTD_SurfaceFlow_Coordinates',None);bpy.context.collection.objects.link(anchor)
 for ob in tower:
  for node in ob.data.materials[0].node_tree.nodes:
   if node.type=='TEX_COORD':node.object=anchor
 for f in range(FRAMES):
  for mapping,wave in moving:
   mapping.inputs[1].default_value=(.08*math.sin(math.tau*f/FRAMES),0,-f/FRAMES*1.5)
   wave.inputs['Phase Offset'].default_value=0
  save(s,'BUFF',f)
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'TTTD_SurfaceFlow_REVIEW.blend'))

mode=sys.argv[-1]
if mode=='BUFF':buff()
else:
 table={'RAPID':('TTTD_Rapid.nif','TTTD_RapidRound_CP026.nif',.012,5.4),'FLAME':('TTTD_Heavy.nif','TTTD_FlameJet_CP026.nif',.012,2.9),'FROST':('TTTD_LongRange.nif','TTTD_IceLance_CP026.nif',.018,5.4),'MORTAR':('TTTD_Howitzer.nif','TTTD_MortarOrb_CP026.nif',.018,5.4)}
 attack(mode,*table[mode])
print('CP026_REVIEW_B_DONE',mode)
