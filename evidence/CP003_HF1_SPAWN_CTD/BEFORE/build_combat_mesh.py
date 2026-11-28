"""Extend the corrected CP002 mesh with authored, muzzle-parented emissive flash geometry."""
import sys, math, json, hashlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import TransformBuf, ShaderFlags1, ShaderFlags2

ROOT=Path(r'G:\SkyrimDev\TTTD')
DATA=ROOT/'assets/Data'
SOURCE=ROOT/'evidence/CP002_MESH_RENDER_FIX/candidate/Data/meshes/TTTD/TTTD_HoverTurret.nif'
if not SOURCE.exists():
    SOURCE=ROOT/'evidence/CP003_COMBAT/TTTD_HoverTurret_before.nif'

def spear(n,name,parent,length,radius):
    verts=[(0,length,0),(radius,0,0),(0,0,radius),(-radius,0,0),(0,0,-radius),(0,-1,0)]
    tris=[(0,2,1),(0,3,2),(0,4,3),(0,1,4),(5,1,2),(5,2,3),(5,3,4),(5,4,1)]
    sh=n.createShapeFromData(name,verts,tris,[(0.5,0.5)]*6,[(0,0,1)]*6,parent=parent)
    sh.set_texture(0,r'textures\TTTD\TTTD_Flash_d.dds')
    sh.set_texture(2,r'textures\TTTD\TTTD_Flash_d.dds')
    p=sh.shader.properties;p.Shader_Flags_1=int(ShaderFlags1.OWN_EMIT|ShaderFlags1.ZBUFFER_TEST)
    p.Shader_Flags_2=int(ShaderFlags2.GLOW_MAP|ShaderFlags2.ZBUFFER_WRITE|ShaderFlags2.DOUBLE_SIDED)
    p.Emissive_Color=(1.0,.52,.12,1);p.Emissive_Mult=5
    sh.save_shader_attributes()

def main():
    src=NifFile(str(SOURCE));dst=DATA/'meshes/TTTD/TTTD_HoverTurret.nif'
    assert len(src.shapes)==23,'Input must be corrected CP002 baseline, not this output'
    out=NifFile();out.initialize('SKYRIMSE',str(dst),'BSFadeNode',src.root.name)
    out.root.flags=src.root.flags;out.root.transform=src.root.transform
    nodes={src.root.name:out.root}
    todo=[v for v in src.nodes.values() if v.blockname=='NiNode']
    while todo:
        progress=False
        for old in list(todo):
            if old.parent.name in nodes:
                new=out.add_node(old.name,old.transform,nodes[old.parent.name]);new.flags=old.flags;nodes[old.name]=new;todo.remove(old);progress=True
        assert progress
    ignored={'nameID','controllerID','textureSetID','rootMaterialNameID','bufSize','bufType'}
    for old in src.shapes:
        new=out.createShapeFromData(old.name,list(old.verts),list(old.tris),list(old.uvs),list(old.normals),parent=nodes[old.parent.name])
        new.flags=old.flags;new.transform=old.transform
        for slot,path in old.shader.textures.items():
            if path:new.set_texture(slot,path)
        for field,_ in old.shader.properties._fields_:
            if field not in ignored:setattr(new.shader.properties,field,getattr(old.shader.properties,field))
        new.save_shader_attributes()
    for i in range(1,4):
        transform=TransformBuf();transform.scale=.001
        flash=out.add_node(f'HTFlash{i}',transform,nodes[f'HTMuzzle{i}'])
        spear(out,f'HTFlashGeometry{i}',flash,22,4)
    out.save()
    tracer=NifFile();tracer.initialize('SKYRIMSE',str(DATA/'meshes/TTTD/TTTD_Bullet.nif'),'BSFadeNode','TTTDBullet')
    tracer.root.flags=0x8000E;spear(tracer,'TTTDTracer',tracer.root,20,.5);tracer.save()
    check=NifFile(str(dst));assert len(check.shapes)==26
    for old in src.shapes:
        new=next(s for s in check.shapes if s.name==old.name)
        assert list(new.verts)==list(old.verts) and list(new.tris)==list(old.tris)
        assert new.parent.name==old.parent.name
    result={'input':str(SOURCE),'input_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'existing_geometry_unchanged':True,'flash_nodes':3,'runtime':'NOT_TESTED'}
    (ROOT/'evidence/CP003_COMBAT/COMBAT_MESH.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
if __name__=='__main__':main()
