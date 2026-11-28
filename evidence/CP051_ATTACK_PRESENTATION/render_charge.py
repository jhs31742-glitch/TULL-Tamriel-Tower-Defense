from pathlib import Path
import bpy,math
from mathutils import Vector,Matrix
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP051_ATTACK_PRESENTATION';out=e/'PREVIEWS';out.mkdir(exist_ok=True)
scope={};exec((r/'evidence/CP039_VISUAL_REVIEW/render_review.py').read_text().split("for mode in ['A','B']:")[0],scope);scope['out']=out
for j,(progress,cold) in enumerate([(.1,True),(1,True),(1,False)]):
 scene=scope['scene']((0,.6,.85),3.6,(4,-.8,2.1));scene.cycles.samples=8;muzzle=scope['tower']('TTTD_LongRange.nif' if cold else 'TTTD_Howitzer.nif');tn=scope['NifFile'](str(r/('assets/Data/meshes/TTTD/Towers/'+('TTTD_LongRange.nif' if cold else 'TTTD_Howitzer.nif'))));axis=scope['matrix'](tn.nodes['HTMuzzle1']).to_3x3().normalized();shot=axis@Vector((0,1,0));n=scope['NifFile'](str(e/'MESHES_BEFORE/Beam.nif'));scale=.012*(.8+.2*progress)
 for k,sh in enumerate(n.shapes):
  rad=[.416,1.04,1.6,1.92][k];diam=[14,22,32,40][k];angle=progress*.6 if k==1 else -progress*.4 if k==2 else 0;c,s=math.cos(angle),math.sin(angle);forward=[15,5+4*(1-progress),-2+4*(1-progress),7][k]
  mat=Matrix(((diam/(2*rad)*c,-diam/512*s,0,diam*.5*s),(0,0,.0001/rad,forward),(diam/(2*rad)*s,diam/512*c,0,-diam*.5*c),(0,0,0,1)))
  if k==0:
   center=muzzle+shot*((6+15*(.8+.2*progress))*.012);normal=(scene.camera.location-center).normalized();right=normal.cross(Vector((0,0,1))).normalized();up=right.cross(normal).normalized();bill=axis.transposed()@Matrix((right,normal,up)).transposed();rot=bill@mat.to_3x3();mat=rot.to_4x4();mat.translation=Vector((0,15,0))-rot@Vector((0,256,0))
  verts=[tuple((mat@Vector((*v,1))).xyz) for v in sh.verts];me=bpy.data.meshes.new(sh.name);me.from_pydata(verts,[],sh.tris);me.update();uv=me.uv_layers.new(name='NIF_UV')
  for loop in me.loops:u,v=sh.uvs[loop.vertex_index];uv.data[loop.index].uv=(u,1-v)
  ob=bpy.data.objects.new(sh.name,me);bpy.context.collection.objects.link(ob);ob.matrix_world=Matrix.Translation(muzzle+shot*(6*.012))@axis.to_4x4()@Matrix.Scale(scale,4)
  material=bpy.data.materials.new('Private_'+sh.name);material.use_nodes=True;nt=material.node_tree;nt.nodes.clear();tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(e/f'CANDIDATE/Data/textures/TTTD/CP051/Charge_{k}_Folded.dds'))
  em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*((.24,.72,1) if cold else (1,.52,.09)),1);em.inputs[1].default_value=[3.4,2,1.8,1.4][k]*(.3+.7*progress)
  alpha=nt.nodes.new('ShaderNodeMath');alpha.operation='MULTIPLY';alpha.inputs[1].default_value=[.95,.95,.8,.18][k];nt.links.new(tex.outputs['Alpha'],alpha.inputs[0]);trans=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');nt.links.new(alpha.outputs[0],mix.inputs[0]);nt.links.new(trans.outputs[0],mix.inputs[1]);nt.links.new(em.outputs[0],mix.inputs[2]);dest=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(mix.outputs[0],dest.inputs[0]);me.materials.append(material)
 scope['render'](scene,f'CHARGE_PRIVATE_{j}')
print('CP051_ACTUAL_BEAM_UV_PRIVATE_TRANSFORM_PREVIEW_ONLY')
