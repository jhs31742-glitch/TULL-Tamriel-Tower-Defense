"""Author bounded ARTO scene pools using the approved CP026 geometry/textures.
No engine controllers, packed bytes, installed writes, or donor-mod edits.
"""
from pathlib import Path
import sys,json,hashlib,math,shutil
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import TransformBuf
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;out=e/'CANDIDATE/Data'
mesh=out/'meshes/TTTD/CP034';mesh.mkdir(parents=True,exist_ok=True)
source={name:NifFile(str(r/f'assets/Data/meshes/TTTD/CP026_{name}.nif')) for name in ['Fire','ColdCharge','WarmCharge','Muzzle','Smoke','Rapid','Ice','Meteor']}
reports=[]
def clone(n,asset,parent,color=None,strength=None):
    for old in source[asset].shapes:
        sh=n.createShapeFromData(old.name,old.verts,old.tris,old.uvs,old.normals,parent=parent)
        sh.flags=14
        p=type(old.shader.properties).from_buffer_copy(bytes(old.shader.properties))
        p.nameID=p.controllerID=0xffffffff;p.extraDataCount=0
        if color is not None:p.baseColor=(*color,1)
        if strength is not None:p.baseColorScale=strength
        if 'Crust' in old.name:p.baseColorScale=.3
        sh.shader._properties=p;sh.save_shader_attributes()
        sh.has_alpha_property=True
        sh.alpha_property.properties.flags=old.alpha_property.properties.flags
        sh.alpha_property.properties.threshold=0;sh.save_alpha_property()
def build(name,groups):
    n=NifFile();n.initialize('SKYRIMSE',str(mesh/(name+'.nif')),'NiNode','TTTD_CP034_'+name);n.root.flags=0x8000e
    axis=n.add_node('AS_CirclePose',TransformBuf(),n.root);axis.flags=14
    for label,asset,color,strength in groups:
        node=n.add_node(label,TransformBuf(),axis);node.flags=15 # hidden until engine acquisition + world pose
        clone(n,asset,node,color,strength)
    n.save();check=NifFile(str(mesh/(name+'.nif')))
    assert all(x[0] in check.nodes for x in groups) and 'AS_CirclePose' in check.nodes
    assert all(s.shader_block_name=='BSEffectShaderProperty' for s in check.shapes)
    textures=set()
    for sh in check.shapes:
        assert sh.verts and sh.tris and all(math.isfinite(x) for v in sh.verts for x in v)
        assert sh.has_alpha_property
        for path in sh.shader.textures.values():
            if path:
                rel=path.replace('\\','/');textures.add(rel)
                dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data'/rel,dst)
    reports.append(dict(asset=name,nodes=len(check.nodes),shapes=len(check.shapes),groups=[x[0] for x in groups],textures=sorted(textures),sha256=hashlib.sha256((mesh/(name+'.nif')).read_bytes()).hexdigest()))
def group(label,asset,color=None,strength=None):return label,asset,color,strength
build('Rapid',[group('Core','Rapid',strength=3)])
build('Ice',[group('Core','Ice',strength=3),group('Release','ColdCharge',strength=3)])
for name,asset in [('ColdCharge','ColdCharge'),('WarmCharge','WarmCharge')]:
    build(name,[group('Core',asset,strength=3),group('Release',asset,strength=4)]+[group(f'Gather{i:02}',asset,strength=2.6) for i in range(18)])
build('Flame',[group('Core','WarmCharge',(1,.72,.24),4)]+[group(f'Fire{i:02}','Fire',strength=2.8) for i in range(40)]+[group(f'Spark{i:02}','WarmCharge',(1,.55,.08),3.5) for i in range(12)])
build('Meteor',[group('Core','Meteor')]+[group(f'Head{i:02}','Fire',strength=3) for i in range(14)]+[group(f'Wake{i:02}','Fire',strength=2.5) for i in range(32)]+[group(f'Smoke{i:02}','Smoke',strength=.18) for i in range(12)]+[group(f'Spark{i:02}','WarmCharge',strength=3) for i in range(14)])
(e/'ASSET_AUDIT.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{k:v for k,v in x.items() if k not in ('groups','textures')} for x in reports],indent=2))
