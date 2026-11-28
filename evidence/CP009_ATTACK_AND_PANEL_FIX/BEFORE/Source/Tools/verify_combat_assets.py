import sys,json,hashlib,struct
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from nif_components import components
root=Path(r'G:\SkyrimDev\TTTD');data=root/'assets/Data'
base=NifFile(str(root/'evidence/CP003_COMBAT/TTTD_HoverTurret_before.nif'))
n=NifFile(str(data/'meshes/TTTD/TTTD_HoverTurret.nif'))
removal=json.loads((root/'Source/Tools/rear_removal.json').read_text())
def triangle_data(shape,tri):
    return tuple((tuple(shape.verts[v]),tuple(shape.uvs[v]),tuple(shape.normals[v]))for v in tri)
for s in base.shapes:
    removed=set(removal['remove_triangle_indices'].get(s.name,[]))
    expected=Counter(triangle_data(s,tri)for i,tri in enumerate(s.tris)if i not in removed)
    if not expected:
        assert not any(v.name==s.name for v in n.shapes);continue
    new=next(v for v in n.shapes if v.name==s.name)
    assert Counter(triangle_data(new,tri)for tri in new.tris)==expected,s.name
    assert new.parent.name==s.parent.name
    assert not [c for c in components(new) if c['closed'] and c['volume']<-.001]
for i in range(1,4):
    node=n.nodes[f'HTFlash{i}'];assert node.parent.name==f'HTMuzzle{i}'
    assert abs(node.transform.scale-.001)<1e-6
for mesh in [n,NifFile(str(data/'meshes/TTTD/TTTD_Bullet.nif'))]:
    for shape in mesh.shapes:
        for slot,texture in shape.shader.textures.items():
            if texture:assert (data/texture.replace('\\','/')).is_file(),texture
dds=(data/'textures/TTTD/TTTD_Flash_d.dds').read_bytes()
assert dds[:4]==b'DDS ' and dds[84:88]==b'DXT5'
assert struct.unpack_from('<I',dds,28)[0]==3
normal=(data/'textures/TTTD/HT_Atlas_n.dds').read_bytes()
assert normal[:4]==b'DDS ' and normal[84:88]==b'DXT5'
assert struct.unpack_from('<II',normal,12)==(1024,1024)
assert struct.unpack_from('<I',normal,28)[0]==11
assert (data/'meshes/TTTD/MagMuzzle.nif').read_bytes()==(root/'references/CallToArms/MagMuzzle.nif').read_bytes()
result={'status':'PASS','remaining_geometry_winding_uv_normals':'exact retained triangle match to CP002 except approved named rear objects','removed_triangles':removal['triangle_count'],'removed_objects':len(removal['objects']),'flash_parenting':'3/3 correct; hidden by default','shader_texture_dependencies':'all present','flash_dds':'DXT5 full 3 mips','original_call_to_arms_muzzle':'byte identical','actual_render':'NOT_TESTED_IN_GAME'}
(root/'evidence/CP003_HF2_FIRE_CTD/ASSET_CHECK.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
