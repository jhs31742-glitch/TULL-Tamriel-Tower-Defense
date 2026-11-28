from pathlib import Path
import sys
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
n=NifFile('G:/SkyrimDev/TTTD/assets/Data/meshes/TTTD/CP031/Flame.nif')
for s in n.shapes:print(s.name,'verts',s.verts,'uvs',s.uvs,'textures',s.shader.textures)
