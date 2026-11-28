"""Offline approval concepts only; never exports game assets."""
from pathlib import Path
import bpy,math
from mathutils import Vector
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP040_RING_AND_REVIEW';out=e/'PREVIEWS';out.mkdir(parents=True,exist_ok=True)
scope={};exec((r/'evidence/CP039_VISUAL_REVIEW/render_review.py').read_text().split("for mode in ['A','B']:")[0],scope)
scene=scope['scene'];tower=scope['tower'];load=scope['load'];render=scope['render'];scope['out']=out
def op(nt,kind,*args):
 n=nt.nodes.new('ShaderNodeMath');n.operation=kind
 for i,v in enumerate(args):
  if isinstance(v,(int,float)):n.inputs[i].default_value=v
  else:nt.links.new(v,n.inputs[i])
 return n.outputs[0]
for mode,strength in [('C',1.5),('D',3.2)]:
 s=scene((0,0,0),3.5,(3,-4,3));s.cycles.samples=16;s.render.resolution_x=1000;s.render.resolution_y=620
 obs=load(r/'assets/Data/meshes/TTTD/Weapons/TTTD_Wrench.nif',.025,tower=True);points=[ob.matrix_world@v.co for ob in obs for v in ob.data.vertices];lo=Vector(tuple(min(v[k] for v in points) for k in range(3)));hi=Vector(tuple(max(v[k] for v in points) for k in range(3)));center=(lo+hi)/2
 for ob in obs:
  ob.location-=center;ob.location.z+=.4
  if any(name in ob.name for name in ['Gold','Rune','Crystal']):
   for mat in ob.data.materials:
    nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Emission Color'].default_value=(1,.58,.075,1);bs.inputs['Emission Strength'].default_value=strength
 for node in s.node_tree.nodes:
  if node.type=='GLARE':node.threshold=.45;node.size=7
 s.camera.data.ortho_scale=max(hi-lo)*1.4;s.camera.location=Vector((3,-4,3))*max(hi-lo);s.camera.rotation_euler=(Vector((0,0,.4))-s.camera.location).to_track_quat('-Z','Y').to_euler();render(s,'W_'+mode)
print('REVISED_CONCEPTS_COMPLETE')
