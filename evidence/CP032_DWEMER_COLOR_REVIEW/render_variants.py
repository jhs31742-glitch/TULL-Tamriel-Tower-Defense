from pathlib import Path
import bpy
from mathutils import Vector
base=Path('G:/SkyrimDev/TTTD/Source/Tools/render_cp026_candidates.py').read_text(encoding='utf-8')
exec(base.split('items=[')[0])
e=Path('G:/SkyrimDev/TTTD/evidence/CP032_DWEMER_COLOR_REVIEW');out=e/'PREVIEWS';out.mkdir(exist_ok=True)
for asset in ['TOWER','WRENCH']:
 for label in ['A_Original','B_Bronze_Preserved','C_Researcher_Patina']:
  s=scene_setup((0,.25,.7),4.1);s.cycles.samples=8;s.render.resolution_x=640;s.render.resolution_y=430
  s.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.17,.19,1)
  s.world.node_tree.nodes['Background'].inputs[1].default_value=.65
  for light in [ob for ob in bpy.data.objects if ob.type=='LIGHT']:light.data.energy=850
  path=r/'assets/Data/meshes/TTTD'/('Towers/TTTD_Rapid.nif' if asset=='TOWER' else 'Weapons/TTTD_Wrench.nif')
  objects=load(path,.012,tower=True)
  atlas=bpy.data.images.load(str(e/'VARIANTS'/label/'Data/textures/TTTD/DW_Atlas_d.dds'),check_existing=False)
  for ob in objects:
   for mat in ob.data.materials:
    for node in mat.node_tree.nodes:
     if node.type=='TEX_IMAGE' and node.image and 'DW_Atlas_d' in node.image.name:node.image=atlas
  if asset=='WRENCH':
   points=[ob.matrix_world@Vector(c)for ob in objects for c in ob.bound_box]
   low=Vector(tuple(min(v[i]for v in points)for i in range(3)));high=Vector(tuple(max(v[i]for v in points)for i in range(3)))
   center=(low+high)*.5;extent=high-low;thin=min(range(3),key=lambda i:extent[i]);long=max(range(3),key=lambda i:extent[i]);other=3-thin-long
   direction=Vector((0,0,0));direction[thin]=4;direction[long]=.5;direction[other]=.6
   s.camera.location=center+direction;s.camera.rotation_euler=(center-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=max(extent)*1.35
   # The floor lies well behind the weapon, outside its silhouette.
   for ob in bpy.data.objects:
    if ob.name.startswith('Plane'):ob.location.z=-2
   bpy.ops.object.light_add(type='AREA',location=center+direction);bpy.context.object.data.energy=450;bpy.context.object.data.size=4
  s.render.filepath=str(out/f'{asset}_{label}.png');bpy.ops.render.render(write_still=True)
print('ACTUAL_NIF_DDS_COLOR_COMPARISON_COMPLETE; OFFLINE ONLY')
