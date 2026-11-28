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
s=scene((0,2.35,1),6.4,(7,1,2.6));s.cycles.samples=32;s.render.resolution_x=1000;s.render.resolution_y=620
muzzle=tower('TTTD_Heavy.nif')
bpy.ops.mesh.primitive_cube_add(size=2,location=muzzle+Vector((0,1.7,.18)));box=bpy.context.object;box.scale=(1.18,1.7,1.35);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
m=bpy.data.materials.new('Review_Volumetric_Flame');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();dest=nt.nodes.new('ShaderNodeOutputMaterial');vol=nt.nodes.new('ShaderNodeVolumePrincipled');nt.links.new(vol.outputs[0],dest.inputs['Volume']);box.data.materials.append(m)
geo=nt.nodes.new('ShaderNodeNewGeometry');subtract=nt.nodes.new('ShaderNodeVectorMath');subtract.operation='SUBTRACT';subtract.inputs[1].default_value=muzzle;nt.links.new(geo.outputs['Position'],subtract.inputs[0]);sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(subtract.outputs['Vector'],sep.inputs[0]);x,y,z=[sep.outputs[k] for k in ['X','Y','Z']]
noise=nt.nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=5.2;noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.7;noise.inputs['Distortion'].default_value=.8;noise.inputs['W'].default_value=2.3;nt.links.new(subtract.outputs[0],noise.inputs['Vector'])
large=nt.nodes.new('ShaderNodeTexNoise');large.inputs['Scale'].default_value=2.6;large.inputs['Detail'].default_value=3;nt.links.new(subtract.outputs[0],large.inputs['Vector'])
lift=op(nt,'MULTIPLY',op(nt,'MULTIPLY',y,y),.027);zz=op(nt,'SUBTRACT',z,lift);radius=op(nt,'SQRT',op(nt,'ADD',op(nt,'MULTIPLY',x,x),op(nt,'MULTIPLY',zz,zz)))
width=op(nt,'ADD',.06,op(nt,'MULTIPLY',y,.235));lumpy=op(nt,'MULTIPLY',width,op(nt,'ADD',.25,op(nt,'MULTIPLY',large.outputs['Fac'],1.8)));edge=op(nt,'SUBTRACT',1,op(nt,'DIVIDE',radius,lumpy));edge=op(nt,'MAXIMUM',edge,0)
grain=op(nt,'MULTIPLY',op(nt,'MAXIMUM',op(nt,'SUBTRACT',noise.outputs['Fac'],.43),0),3.2);tip=op(nt,'MINIMUM',op(nt,'MAXIMUM',op(nt,'MULTIPLY',op(nt,'SUBTRACT',3.4,y),1.1),0),1);field=op(nt,'MULTIPLY',op(nt,'MULTIPLY',edge,grain),tip)
nt.links.new(op(nt,'MULTIPLY',field,3),vol.inputs['Density']);nt.links.new(op(nt,'MULTIPLY',field,10),vol.inputs['Emission Strength']);vol.inputs['Color'].default_value=(.035,.012,.003,1)
ramp=nt.nodes.new('ShaderNodeValToRGB');cr=ramp.color_ramp;cr.elements.remove(cr.elements[1]);cr.elements[0].position=0;cr.elements[0].color=(.3,.006,.0002,1)
for pos,col in [(.12,(1,.045,.001,1)),(.3,(1,.24,.009,1)),(.65,(1,.66,.11,1)),(.9,(1,.96,.63,1))]:cr.elements.new(pos).color=col
near=op(nt,'MULTIPLY',op(nt,'MAXIMUM',op(nt,'SUBTRACT',1,op(nt,'MULTIPLY',y,1.2)),0),edge);heat=op(nt,'ADD',op(nt,'MULTIPLY',field,2.5),op(nt,'MULTIPLY',near,1.6));nt.links.new(heat,ramp.inputs[0]);nt.links.new(ramp.outputs['Color'],vol.inputs['Emission Color'])
render(s,'F_C_SIDE');s.camera.location=Vector((5,-2.6,3));s.camera.rotation_euler=(Vector((0,2.1,1))-s.camera.location).to_track_quat('-Z','Y').to_euler();render(s,'F_C_OBLIQUE')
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
