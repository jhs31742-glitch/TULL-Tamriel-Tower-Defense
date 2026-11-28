from pathlib import Path
import sys
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
n=NifFile(str(Path(__file__).parent/'AURA_REVIEW/Data/meshes/TTTD/CP030_MaintenanceAura.nif'))
for s in n.shapes:print(s.name,'UV',min(u for u,v in s.uvs),max(u for u,v in s.uvs),min(v for u,v in s.uvs),max(v for u,v in s.uvs),'verts',min(z for x,y,z in s.verts),max(z for x,y,z in s.verts))
