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
 s=scene((0,0,0),3.5,(3,-4,3));obs=load(r/'assets/Data/meshes/TTTD/Weapons/TTTD_Wrench.nif',.025,tower=True)
 points=[ob.matrix_world@v.co for ob in obs for v in ob.data.vertices];lo=Vector(tuple(min(v[k] for v in points) for k in range(3)));hi=Vector(tuple(max(v[k] for v in points) for k in range(3)));center=(lo+hi)/2
 for ob in obs:ob.location-=center;ob.location.z+=.4
 s.camera.data.ortho_scale=max(hi-lo)*1.4;s.camera.location=Vector((3,-4,3))*max(hi-lo);s.camera.rotation_euler=(Vector((0,0,.4))-s.camera.location).to_track_quat('-Z','Y').to_euler()
 for ob in obs:
  if 'Rune' in ob.name or 'Crystal' in ob.name or 'Gold_1' in ob.name:
   ob.data.materials.clear();ob.data.materials.append(emit('DefaultGlow',(.045,.65,.83) if mode=='A' else (1,.51,.06),2.2 if 'Crystal' in ob.name else .8))
 render(s,'W_'+mode)
print('CP039_REVIEW_ONLY_RENDER_COMPLETE')
