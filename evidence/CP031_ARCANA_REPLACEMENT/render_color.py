from pathlib import Path
import bpy
e=Path(__file__).parent
base=Path('G:/SkyrimDev/TTTD/Source/Tools/render_cp026_candidates.py').read_text(encoding='utf-8')
exec(base.split('items=[')[0])
e=Path('G:/SkyrimDev/TTTD/evidence/CP031_ARCANA_REPLACEMENT')
out=e/'COLOR_PREVIEW';out.mkdir(exist_ok=True)
for label,folder in [('ORIGINAL','01_Original'),('RESEARCHER_BRONZE','02_Researcher_Bronze')]:
 s=scene_setup((0,.25,.7),4.1);s.cycles.samples=6
 tower=load(r/'assets/Data/meshes/TTTD/Towers/TTTD_Rapid.nif',.012,tower=True)
 atlas=bpy.data.images.load(str(e/'TEXTURE_OPTIONS'/folder/'Data/textures/TTTD/DW_Atlas_d.dds'),check_existing=False)
 for ob in tower:
  for mat in ob.data.materials:
   for node in mat.node_tree.nodes:
    if node.type=='TEX_IMAGE' and node.image and 'DW_Atlas_d' in node.image.name:node.image=atlas
 s.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
print('OFFLINE_COLOR_REVIEW_COMPLETE')
