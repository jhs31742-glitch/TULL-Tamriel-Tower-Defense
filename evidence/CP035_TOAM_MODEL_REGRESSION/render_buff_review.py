"""Three review-only maintenance concepts on the actual turret. No install writes."""
from pathlib import Path
import sys,bpy,math
from mathutils import Vector,Matrix
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP035_MAINTENANCE_REVIEW';e.mkdir(exist_ok=True)
scope={};exec((r/'Source/Tools/render_cp026_candidates.py').read_text().split('items=[')[0],scope)
load=scope['load'];scene_setup=scope['scene_setup']
def emission(name,color,strength=2):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*color,1);em.inputs[1].default_value=strength;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],o.inputs[0]);return m,em
def line(name,points,color,radius=.009):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=2;sp=c.splines.new('POLY');sp.points.add(len(points)-1)
 for p,v in zip(sp.points,points):p.co=(*v,1)
 ob=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(ob);m,em=emission(name,color,3);c.materials.append(m);return ob,em
def orb(name,color,radius=.016):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=radius);ob=bpy.context.object;ob.name=name;m,em=emission(name,color,4);ob.data.materials.append(m);return ob,em
for mode in ['A','B','C']:
 s=scene_setup((0,.1,.75),3.7);s.cycles.samples=5;s.render.resolution_x=540;s.render.resolution_y=380
 s.camera.location=Vector((3.3,-3.3,2.3));s.camera.rotation_euler=(Vector((0,.1,.75))-s.camera.location).to_track_quat('-Z','Y').to_euler()
 tower=load(r/'assets/Data/meshes/TTTD/Towers/TTTD_Rapid.nif',.012,tower=True)
 for ob in tower:
  if ob.name=='HTBuffGeometry':ob.hide_render=True
 def center(ob):return sum((ob.matrix_world@Vector(v.co) for v in ob.data.vertices),Vector())/len(ob.data.vertices)
 copper=[ob for ob in tower if any(x in ob.name for x in ['Copper','Rune','Crystal'])];trim=[ob for ob in tower if 'Gold' in ob.name and 'HoverBase' not in ob.name]
 contact=Vector((.48,-.16,.60));chamber=Vector((0,.32,.93))
 glowing=[]
 for ob in copper+(trim if mode=='A' else []):
  clone=ob.copy();clone.data=ob.data.copy();clone.name='ReviewGlow_'+ob.name;bpy.context.collection.objects.link(clone);clone.data.materials.clear()
  color=(1,.47,.035) if mode=='A' else ((.06,.7,1) if mode=='B' else (1,.12,.015));mat,em=emission(clone.name,color,2);clone.data.materials.append(mat);glowing.append((clone,em))
 arcs=[]
 if mode=='A':
  for j in range(3):
   end=chamber+Vector(((-1+j)*.22,.05*j,-.1*j));points=[contact.lerp(end,k/16)+Vector((0,0,.12*math.sin(math.pi*k/16))) for k in range(17)];arcs.append(line('ContactConduit'+str(j),points,(1,.65,.15),.008))
 elif mode=='B':
  for j in range(2):
   points=[chamber+Vector((math.cos(a)*(.27+j*.04),.23*j,math.sin(a)*(.27+j*.04))) for a in [k*math.tau/64 for k in range(65)]];arcs.append(line('BarrelInduction'+str(j),points,(.1,.8,1),.012))
  for j in range(4):
   a=j*math.pi/2;points=[chamber+Vector((math.cos(a+k*.09)*.31,.3*k/12,math.sin(a+k*.09)*.31)) for k in range(13)];arcs.append(line('InductionArc'+str(j),points,(1,.72,.2),.009))
 else:
  for j in range(6):
   a=j*math.tau/6;points=[chamber+Vector((math.cos(a)*(.18+.11*k/8),-.15,.12*math.sin(k*.6+j)))+Vector((0,k*.05,0)) for k in range(9)];arcs.append(line('OverdrivePulse'+str(j),points,(1,.29,.035),.012))
 particles=[orb('FeedbackSpark'+str(i),(1,.73,.22) if mode!='B' else (.25,.85,1),.014 if mode!='C' else .019) for i in range(22)]
 flash,flash_em=orb('ActivationContact',(1,.82,.46),.07)
 bpy.ops.object.light_add(type='POINT',location=contact);light=bpy.context.object;light.data.color=(1,.45,.12) if mode!='B' else (.12,.7,1);light.data.shadow_soft_size=.22
 folder=e/mode;folder.mkdir(exist_ok=True)
 for f in range(36):
  t=f/36;hit=math.exp(-((t-.12)/.06)**2);on=min(1,max(0,(t-.08)/.12));pulse=.65+.35*math.sin(f*.55)**2
  flash.location=contact;flash.scale=(hit+.001,)*3;flash_em.inputs[1].default_value=3+12*hit;light.data.energy=3+65*hit+12*on*pulse
  for ob,em in glowing:ob.hide_render=t<.08;em.inputs[1].default_value=(.55+1.7*pulse)*on+4*hit
  for j,(ob,em) in enumerate(arcs):
   ob.hide_render=t<.1;em.inputs[1].default_value=(1.6+2*pulse)*on
   if mode=='A':ob.hide_render=t<.1 or t>.37;em.inputs[1].default_value=6*max(0,1-abs(t-.2)/.17)
  for i,(ob,em) in enumerate(particles):
   phase=(t*2+i/22)%1;a=i*2.399963
   if mode=='A':ob.location=contact.lerp(chamber,phase)+Vector((math.sin(a)*.04,0,math.cos(a)*.04));ob.hide_render=t<.1 or t>.45
   elif mode=='B':ob.location=chamber+Vector((math.cos(a+f*.2)*.32,phase*.3,math.sin(a+f*.2)*.32));ob.hide_render=t<.1
   else:ob.location=chamber+Vector((math.sin(a)*(.14+.14*phase),-.15,phase*.43));ob.hide_render=t<.1
   em.inputs[1].default_value=3+5*hit
  s.render.filepath=str(folder/f'{f:03}.png');bpy.ops.render.render(write_still=True)
print('MAINTENANCE_A_B_C_REVIEW_ONLY_COMPLETE')
