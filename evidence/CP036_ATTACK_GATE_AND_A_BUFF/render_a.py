from pathlib import Path
import bpy,math
from mathutils import Matrix,Vector
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent
scope={};exec((r/'Source/Tools/render_cp026_candidates.py').read_text().split('items=[')[0],scope)
def matrix(obj):
 x=obj.transform;scale=1 if obj.name.startswith('HTBuffA') and obj.blockname=='NiNode' else x.scale
 m=Matrix([[x.rotation[i][j]*scale for j in range(3)] for i in range(3)]).to_4x4()
 for i in range(3):m[i][3]=x.translation[i]
 return matrix(obj.parent)@m if obj.parent else m
scope['matrix']=matrix
s=scope['scene_setup']((0,.1,.75),3.7);s.cycles.samples=8;s.render.resolution_x=640;s.render.resolution_y=450
s.camera.location=Vector((3.3,-3.3,2.3));s.camera.rotation_euler=(Vector((0,.1,.75))-s.camera.location).to_track_quat('-Z','Y').to_euler()
path=e/'CANDIDATE/Data/meshes/TTTD/Towers/TTTD_Rapid.nif';objects=scope['load'](path,.012,tower=True)
source=scope['NifFile'](str(path));shapes={s.name:s for s in source.shapes}
for ob in objects:
 if ob.name=='HTBuffGeometry':ob.hide_render=True
 if ob.name.startswith('HTBuffA'):
  ob.data.materials.clear();m=bpy.data.materials.new(ob.name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');props=shapes[ob.name].shader.properties;em.inputs[0].default_value=tuple(props.baseColor);em.inputs[1].default_value=props.baseColorScale;out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0]);ob.data.materials.append(m)
for name in ['CONTACT','SUSTAIN']:
 for ob in objects:
  if ob.name.startswith('HTBuffA'):
   ob.hide_render=(name=='SUSTAIN' and ('Contact' in ob.name or 'Flow' in ob.name))
 s.render.filepath=str(e/f'A_{name}.png');bpy.ops.render.render(write_still=True)
print('ACTUAL_CANDIDATE_A_OFFLINE_RENDER_COMPLETE')
