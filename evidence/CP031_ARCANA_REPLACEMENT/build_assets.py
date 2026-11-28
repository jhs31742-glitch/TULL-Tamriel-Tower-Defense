from pathlib import Path
import sys,struct,json,hashlib,math,re,shutil
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');out=e/'CANDIDATE/Data'
sys.path[:0]=[str(r/'.work/cp026_python'),r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly']
from PIL import Image
from pyn.pynifly import NifFile
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
def wrap(raw,name):
    head,_,blocks,tail,types,indices=scope['parse'](raw)
    # Parse the original string table; preserve all existing block indices.
    p=raw.index(b'\n')+1+4+1+4+4+4
    for _ in range(3): n=raw[p];p+=1+n
    nt=struct.unpack_from('<H',raw,p)[0];p+=2
    for _ in range(nt): n=struct.unpack_from('<I',raw,p)[0];p+=4+n
    p+=len(blocks)*2+len(blocks)*4
    ns,maxlen=struct.unpack_from('<II',raw,p);p+=8;strings=[]
    for _ in range(ns): n=struct.unpack_from('<I',raw,p)[0];p+=4;strings.append(raw[p:p+n]);p+=n
    groups=raw[p:len(head)]
    assert tail==struct.pack('<II',1,0),'one root is required'
    root=bytearray(blocks[0]);ne=struct.unpack_from('<I',root,4)[0];at=12+4*ne
    # NiAVObject flags, translation, rotation, scale, collision precede children.
    childat=at+4+12+36+4+4
    count=struct.unpack_from('<I',root,childat)[0]
    children=root[childat+4:childat+4+4*count]
    nameidx=len(strings);strings.append(name.encode())
    node=struct.pack('<IIiI',nameidx,0,-1,14)+struct.pack('<3f9ff',0,0,0,1,0,0,0,1,0,0,0,1,1)+struct.pack('<iI',-1,count)+children+struct.pack('<I',0)
    root=root[:childat]+struct.pack('<II',1,len(blocks))+root[childat+4+4*count:]
    blocks[0]=bytes(root);blocks.append(node);indices.append(types.index('NiNode'))
    # Rebuild only the NIF tables; all original controller/geometry payloads remain exact.
    prefix=bytearray(raw[:raw.index(b'\n')+1+4+1+4]);prefix+=struct.pack('<II',len(blocks),100)
    q=raw.index(b'\n')+1+4+1+4+4+4
    for _ in range(3): n=raw[q];prefix+=raw[q:q+1+n];q+=1+n
    prefix+=struct.pack('<H',len(types))
    for t in types: b=t.encode();prefix+=struct.pack('<I',len(b))+b
    prefix+=struct.pack('<'+'H'*len(indices),*indices)+struct.pack('<'+'I'*len(blocks),*[len(b) for b in blocks])
    prefix+=struct.pack('<II',len(strings),max(map(len,strings)))
    for b in strings:prefix+=struct.pack('<I',len(b))+b
    return bytes(prefix)+groups+b''.join(blocks)+tail
def put(rel,raw):
    p=out/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);return p
reports=[]
van=r/'.work/cp018_vanilla/meshes/magic'
for source,dest,node in [(van/'firesprayfx01.nif','Flame','AS_BeamAxis'),(van/'fireballprojectile01.nif','Meteor','AS_CirclePose'),(van/'frostbolthandfx01.nif','Charge','AS_CirclePose'),(r/'assets/Data/meshes/TTTD/CP030_MaintenanceAura.nif','Aura','AS_CirclePose')]:
    before=source.read_bytes();raw=wrap(before,node)
    p=put(f'meshes/TTTD/CP031/{dest}.nif',raw);n=NifFile(str(p));assert node in n.nodes
    old=scope['parse'](before)[2];new=scope['parse'](raw)[2];assert old[1:]==new[1:-1]
    reports.append(dict(asset=dest,source=str(source),preserved=len(old)-1,wrapper=node,sha256=hashlib.sha256(raw).hexdigest()))
    # Dependencies for untouched vanilla shaders remain vanilla paths.
beam=r/'assets/Data/meshes/TTTD/CP030_ControlArt.nif'
put('meshes/TTTD/CP031/Beam.nif',beam.read_bytes())
# Replace the rejected symbolic glyph artwork with continuous soft energy flow.
# Real donor controllers move/fade these columns; no preview-only motion is needed.
im=Image.new('RGBA',(512,512));pix=im.load()
for y in range(512):
    v=y/511;fade=math.sin(math.pi*v)**.8
    for x in range(512):
        u=(x%128)/127;center=.5+.09*math.sin(v*15+x//128*1.7)
        streak=math.exp(-((u-center)/.08)**2)+.38*math.exp(-((u-center-.18*math.sin(v*11))/.19)**2)
        strength=min(1,streak*(.5+.5*math.sin(v*25+x//128)**2)*fade)
        pix[x,y]=(255,255,255,round(200*strength))
tex=out/'textures/TTTD/CP030/AuraGlyph.dds';tex.parent.mkdir(parents=True,exist_ok=True)
import io
parts=[];size=512
while True:
    bio=io.BytesIO();im.resize((size,size)).save(bio,format='DDS',pixel_format='DXT5');parts.append(bio.getvalue());
    if size==1:break
    size//=2
header=bytearray(parts[0][:128]);struct.pack_into('<I',header,8,struct.unpack_from('<I',header,8)[0]|0x20000);struct.pack_into('<I',header,28,len(parts));struct.pack_into('<I',header,108,0x401008)
tex.write_bytes(bytes(header)+b''.join(p[128:] for p in parts));im.save(e/'AURA_FLOW_MASK.png')
spec=[]
for i in range(30):
    model='Beam' if i<16 else 'Meteor' if i<24 else 'Flame' if i<27 else 'Charge'
    spec.append(dict(record_type='ArtObject',editorid=f'TTTD_CP031_Art_{i:02d}',ops=[dict(field_path='FormVersion',value='44'),dict(field_path='Type',value='MagicHitEffect'),dict(field_path='Model.File',value=f'TTTD\\CP031\\{model}.nif')]))
(e/'ARTO_CREATE.json').write_text(json.dumps(spec,indent=2))
(e/'NIF_AUDIT.json').write_text(json.dumps(reports,indent=2))
print(json.dumps(reports,indent=2))
