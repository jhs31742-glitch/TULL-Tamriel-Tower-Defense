"""CP040 second revision: references supplied by user, review only."""
from pathlib import Path
import bpy,math
from mathutils import Vector
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP040_RING_AND_REVIEW';out=e/'PREVIEWS';scope={};exec((e/'render_revised.py').read_text().split('s=scene((0,2.35')[0],scope);scope['out']=out;op=scope['op'];scene=scope['scene'];tower=scope['tower'];render=scope['render']
s=scene((0,2.35,1.1),6.5,(7,1,2.8));s.cycles.samples=24;s.render.resolution_x=1000;s.render.resolution_y=620;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.15,.18,.22,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.8
for ob in s.objects:
 if ob.type=='MESH' and ob.name.startswith('Plane'):
  for mat in ob.data.materials:mat.diffuse_color=(.12,.14,.17,1)
muzzle=tower('TTTD_Heavy.nif')
bpy.ops.mesh.primitive_cube_add(size=2,location=muzzle+Vector((0,1.7,.45)));box=bpy.context.object;box.scale=(1.18,1.7,1.7);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
m=bpy.data.materials.new('ReferenceFlameVolume');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();dest=nt.nodes.new('ShaderNodeOutputMaterial');vol=nt.nodes.new('ShaderNodeVolumePrincipled');nt.links.new(vol.outputs[0],dest.inputs['Volume']);box.data.materials.append(m);vol.inputs['Color'].default_value=(.018,.014,.009,1)
geo=nt.nodes.new('ShaderNodeNewGeometry');rel=nt.nodes.new('ShaderNodeVectorMath');rel.operation='SUBTRACT';rel.inputs[1].default_value=muzzle;nt.links.new(geo.outputs['Position'],rel.inputs[0]);sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(rel.outputs[0],sep.inputs[0]);x,y,z=[sep.outputs[k] for k in ['X','Y','Z']]
moving=nt.nodes.new('ShaderNodeVectorMath');moving.operation='ADD';nt.links.new(rel.outputs[0],moving.inputs[0])
noise=nt.nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=5.2;noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.72;noise.inputs['Distortion'].default_value=1.3;noise.inputs['W'].default_value=1.4;nt.links.new(moving.outputs[0],noise.inputs['Vector'])
large=nt.nodes.new('ShaderNodeTexNoise');large.inputs['Scale'].default_value=2.7;large.inputs['Detail'].default_value=3;nt.links.new(moving.outputs[0],large.inputs['Vector'])
phase=nt.nodes.new('ShaderNodeValue');phase.outputs[0].default_value=0
cx=op(nt,'MULTIPLY',op(nt,'SINE',op(nt,'ADD',op(nt,'MULTIPLY',y,5),phase.outputs[0])),.027);cz=op(nt,'MULTIPLY',op(nt,'SINE',op(nt,'ADD',op(nt,'MULTIPLY',y,6),phase.outputs[0])),.027)
xx=op(nt,'SUBTRACT',x,cx);zz=op(nt,'SUBTRACT',z,op(nt,'ADD',cz,op(nt,'MULTIPLY',op(nt,'MULTIPLY',y,y),.022)));radius=op(nt,'SQRT',op(nt,'ADD',op(nt,'MULTIPLY',xx,xx),op(nt,'MULTIPLY',zz,zz)))
width=op(nt,'ADD',.065,op(nt,'MULTIPLY',y,.23));lumpy=op(nt,'MULTIPLY',width,op(nt,'ADD',.21,op(nt,'MULTIPLY',large.outputs['Fac'],1.9)));edge=op(nt,'MAXIMUM',op(nt,'SUBTRACT',1,op(nt,'DIVIDE',radius,lumpy)),0)
grain=op(nt,'MULTIPLY',op(nt,'MAXIMUM',op(nt,'SUBTRACT',noise.outputs['Fac'],.43),0),3.2);tip=op(nt,'MINIMUM',op(nt,'MAXIMUM',op(nt,'MULTIPLY',op(nt,'SUBTRACT',3.4,y),1.15),0),1);field=op(nt,'MULTIPLY',op(nt,'MULTIPLY',edge,grain),tip)
coreWidth=op(nt,'ADD',.026,op(nt,'MULTIPLY',y,.07));coreFade=op(nt,'MAXIMUM',op(nt,'SUBTRACT',1,op(nt,'MULTIPLY',y,3.5)),0);core=op(nt,'MULTIPLY',op(nt,'MAXIMUM',op(nt,'SUBTRACT',1,op(nt,'DIVIDE',radius,coreWidth)),0),coreFade)
smokeFactor=nt.nodes.new('ShaderNodeValue');smokeFactor.outputs[0].default_value=0
smokeZ=op(nt,'SUBTRACT',z,op(nt,'ADD',.2,op(nt,'MULTIPLY',y,.3)));smokeR=op(nt,'SQRT',op(nt,'ADD',op(nt,'MULTIPLY',x,x),op(nt,'MULTIPLY',smokeZ,smokeZ)));smokeEdge=op(nt,'MAXIMUM',op(nt,'SUBTRACT',1,op(nt,'DIVIDE',smokeR,op(nt,'ADD',.05,op(nt,'MULTIPLY',y,.25)))),0);smoke=op(nt,'MULTIPLY',op(nt,'MULTIPLY',op(nt,'MULTIPLY',smokeEdge,grain),tip),op(nt,'MULTIPLY',smokeFactor.outputs[0],op(nt,'MAXIMUM',op(nt,'SUBTRACT',y,1.1),0)))
nt.links.new(op(nt,'ADD',op(nt,'MULTIPLY',field,3),smoke),vol.inputs['Density']);nt.links.new(op(nt,'ADD',op(nt,'MULTIPLY',field,12),op(nt,'MULTIPLY',core,12)),vol.inputs['Emission Strength'])
ramp=nt.nodes.new('ShaderNodeValToRGB');cr=ramp.color_ramp;cr.elements.remove(cr.elements[1]);cr.elements[0].position=0;cr.elements[0].color=(.3,.006,.0002,1)
for pos,col in [(.1,(1,.035,.001,1)),(.32,(1,.22,.006,1)),(.65,(1,.62,.08,1)),(.9,(1,.97,.7,1))]:cr.elements.new(pos).color=col
coreHeat=op(nt,'MULTIPLY',core,2);nt.links.new(op(nt,'ADD',op(nt,'MULTIPLY',field,2.3),coreHeat),ramp.inputs[0]);nt.links.new(ramp.outputs[0],vol.inputs['Emission Color'])
for name,factor in [('F_D_LIGHT_SMOKE',.65),('F_E_MORE_SMOKE',3.5)]:smokeFactor.outputs[0].default_value=factor;render(s,name)
smokeFactor.outputs[0].default_value=.65;s.cycles.samples=8;s.render.resolution_x=700;s.render.resolution_y=434
for i in range(12):
 t=i/12;moving.inputs[1].default_value=(0,-t*2.8,0);phase.outputs[0].default_value=t*math.tau;noise.inputs['W'].default_value=1.4+t*.6;render(s,f'F_MOTION_{i:02}')
print('USER_REFERENCES_REVISED_FLAME_COMPLETE')
