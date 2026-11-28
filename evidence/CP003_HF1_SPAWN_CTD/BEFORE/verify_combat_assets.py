import sys,json,hashlib,struct
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from nif_components import components
root=Path(r'G:\SkyrimDev\TTTD');data=root/'assets/Data'
base=NifFile(str(root/'evidence/CP003_COMBAT/TTTD_HoverTurret_before.nif'))
n=NifFile(str(data/'meshes/TTTD/TTTD_HoverTurret.nif'))
for s in base.shapes:
    new=next(v for v in n.shapes if v.name==s.name)
    assert list(new.verts)==list(s.verts) and list(new.tris)==list(s.tris)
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
assert (data/'meshes/TTTD/MagMuzzle.nif').read_bytes()==(root/'references/CallToArms/MagMuzzle.nif').read_bytes()
result={'status':'PASS','existing_closed_geometry_and_winding':'preserved corrected CP002','flash_parenting':'3/3 correct; hidden by default','shader_texture_dependencies':'all present','flash_dds':'DXT5 full 3 mips','original_call_to_arms_muzzle':'byte identical','actual_render':'NOT_TESTED_IN_GAME'}
(root/'evidence/CP003_COMBAT/ASSET_CHECK.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
