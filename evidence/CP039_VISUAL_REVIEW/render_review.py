"""Review-only actual mesh previews. Does not write NIFs, source, or installation."""
from pathlib import Path
import bpy,math,random
from mathutils import Vector
r=Path('G:/SkyrimDev/TTTD');out=r/'evidence/CP039_VISUAL_REVIEW/PREVIEWS';out.mkdir(exist_ok=True)
scope={};exec((r/'Source/Tools/render_cp026_candidates.py').read_text().split('items=[')[0],scope)
load=scope['load'];setup=scope['scene_setup'];matrix=scope['matrix'];NifFile=scope['NifFile']
def emit(name,color,power):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();a=n.new('ShaderNodeEmission');a.inputs[0].default_value=(*color,1);a.inputs[1].default_value=power;b=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(a.outputs[0],b.inputs[0]);return m
def orb(p,rad,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=rad,location=p);ob=bpy.context.object;ob.data.materials.append(mat);return ob
def line(points,mat,thick=.009):
 c=bpy.data.curves.new('ReviewArc','CURVE');c.dimensions='3D';c.bevel_depth=thick;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(len(points)-1)
 for p,v in zip(s.points,points):p.co=(*v,1)
 ob=bpy.data.objects.new('ReviewArc',c);bpy.context.collection.objects.link(ob);c.materials.append(mat);return ob
def scene(center,span,location):
 s=setup(center,span);s.cycles.samples=6;s.render.resolution_x=800;s.render.resolution_y=520;s.camera.location=Vector(location);s.camera.rotation_euler=(Vector(center)-s.camera.location).to_track_quat('-Z','Y').to_euler();return s
def tower(name):
 path=r/'assets/Data/meshes/TTTD/Towers'/name
 obs=load(path,.012,tower=True)
 for ob in obs:
  if ob.name.startswith('HTBuff'):ob.hide_render=True
 n=NifFile(str(path));return (matrix(n.nodes['HTMuzzle1']).translation*.012)
def render(s,name):s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
for mode in ['A','B']:
 for stage,p in enumerate([.15,.55,1.]):
  s=scene((0,.6,.85),3.6,(4,-.8,2.1));muzzle=tower('TTTD_LongRange.nif');muzzle.y+=.1
  core=emit('ColdCore',(.48,.86,1),4);edge=emit('ColdEdge',(.025,.42,1),2.5);hot=emit('WhiteCore',(.8,.97,1),6)
  orb(muzzle,.035+.095*p,core);orb(muzzle,.018+.045*p,hot)
  rng=random.Random(22)
  for i in range(28):
   a=rng.random()*math.tau;b=rng.uniform(-1,1);rr=(.19+.19*(1-p))*rng.uniform(.6,1)
   q=muzzle+Vector((math.cos(a)*rr,math.sin(a)*rr,b*rr));orb(q,.007+.005*p,edge)
   if i%4==0:line([q,q.lerp(muzzle,.18)],edge,.003)
  if mode=='B':
   for j in range(2):
    rad=.16+.025*j;pts=[muzzle+Vector((math.cos(a)*rad,(j-.5)*.06,math.sin(a)*rad)) for a in [k*math.tau/64 for k in range(65)]];line(pts,edge,.007+.003*p)
  render(s,f'C_{mode}_{stage}')
def firemat(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(r/'assets/Data/textures/TTTD/CP026/FireRibbon_C.dds'),check_existing=True)
 em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*color,1);em.inputs[1].default_value=2.1
 transparent=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(tex.outputs['Alpha'],mix.inputs[0]);nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);dest=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(mix.outputs[0],dest.inputs[0]);return m
for mode in ['A','B']:
 s=scene((0,2.3,1.05),6.7,(7,1,3.1));muzzle=tower('TTTD_Heavy.nif');rng=random.Random(51)
 mats=[firemat('Orange',(1,.12,.008)),firemat('Amber',(1,.36,.015)),firemat('Yellow',(1,.7,.13)),firemat('Core',(1,.96,.62))]
 # Individual textured flame cards, widening downstream. Review geometry only.
 for i in range(170):
  t=rng.random();length=3.35;spread=(.035+t*(.64 if mode=='A' else 1.04));a=rng.random()*math.tau;radius=spread*rng.random()**.6
  p=muzzle+Vector((math.cos(a)*radius,t*length,math.sin(a)*radius+.13*t*t));size=.09+.27*t+rng.random()*.12
  bpy.ops.mesh.primitive_plane_add(size=2,location=p);ob=bpy.context.object;ob.rotation_euler=s.camera.rotation_euler;ob.rotation_euler.rotate_axis('Z',rng.uniform(-1,1));ob.scale=(size*(.5+rng.random()*.5),size*(.8+rng.random()),1)
  ix=3 if t<.17 else (2 if radius<spread*.35 else (1 if rng.random()<.6 else 0));ob.data.materials.append(mats[ix])
 for i in range(26):
  t=rng.random();p=muzzle+Vector((rng.uniform(-1,1)*t*.6,t*3.5,rng.uniform(-.5,1)*t*.6));orb(p,.005+rng.random()*.009,mats[2])
 render(s,'F_'+mode)
for mode in ['A','B']:
 s=scene((0,0,0),3.5,(3,-4,3));obs=load(r/'assets/Data/meshes/TTTD/Weapons/TTTD_Wrench.nif',.025,tower=True)
 points=[ob.matrix_world@v.co for ob in obs for v in ob.data.vertices];lo=Vector(tuple(min(v[k] for v in points) for k in range(3)));hi=Vector(tuple(max(v[k] for v in points) for k in range(3)));center=(lo+hi)/2
 for ob in obs:ob.location-=center;ob.location.z+=.4
 s.camera.data.ortho_scale=max(hi-lo)*1.4;s.camera.location=Vector((3,-4,3))*max(hi-lo);s.camera.rotation_euler=(Vector((0,0,.4))-s.camera.location).to_track_quat('-Z','Y').to_euler()
 for ob in obs:
  if 'Rune' in ob.name or 'Crystal' in ob.name or 'Gold_1' in ob.name:
   ob.data.materials.clear();ob.data.materials.append(emit('DefaultGlow',(.045,.65,.83) if mode=='A' else (1,.51,.06),2.2 if 'Crystal' in ob.name else .8))
 render(s,'W_'+mode)
print('CP039_REVIEW_ONLY_RENDER_COMPLETE')
