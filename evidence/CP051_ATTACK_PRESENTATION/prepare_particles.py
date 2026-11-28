from pathlib import Path
import subprocess,struct,json,hashlib,shutil
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP051_ATTACK_PRESENTATION';data=e/'CANDIDATE/Data';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];reports=[]
def save(rel,a,blocks):
 h=bytearray(a[0])
 for i,b in enumerate(blocks):struct.pack_into('<I',h,a[1]+i*4,len(b))
 p=data/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(bytes(h)+b''.join(blocks)+a[3]);assert parse(p.read_bytes())[2]==blocks;reports.append(dict(path=rel,changedBlocks=[i for i,b in enumerate(blocks) if b!=a[2][i]],sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
src=e/'MPS_BEFORE/MortarFire.nif'
for mode in ['flame','mortar']:
 tmp=e/f'{mode}_serialized.nif';proc=subprocess.run([str(e/'BUILD/Release/particle_author.exe'),str(src),str(tmp),mode,str(e/'MESHES_BEFORE/Flame.nif')],capture_output=True);assert proc.returncode==0,proc.stdout+proc.stderr;print(mode,proc.stdout.decode());a=parse(src.read_bytes());b=parse(tmp.read_bytes());assert a[4:]==b[4:];blocks=list(a[2]);allowed={0,1,5,7,9,10,12,13,14,16,17,18,21}
 for i in allowed:blocks[i]=b[2][i]
 save('meshes/TTTD/CP051/FlameMaster.nif' if mode=='flame' else 'meshes/TTTD/CP047/MortarFire.nif',a,blocks)
# Keep engine-proven Flame resource path; one owned ADDN instead of the embedded non-emitting system.
a=parse((e/'MESHES_BEFORE/Flame.nif').read_bytes());blocks=list(a[2])
for index in [95,115]:
 root=bytearray(blocks[index]);extra=struct.unpack_from('<I',root,4)[0];at=72+extra*4;count=struct.unpack_from('<I',root,at)[0];children=list(struct.unpack_from('<'+'I'*count,root,at+4))
 if index==95:assert children==[97];children=[]
 else:assert 92 not in children;children.append(92)
 blocks[index]=root[:at]+struct.pack('<I',len(children))+b''.join(struct.pack('<I',x) for x in children)+root[at+4+4*count:]

b=bytearray(blocks[92]);assert len(b)==85 and struct.unpack_from('<i',b,80)[0]==5;struct.pack_into('<i',b,80,1004);struct.pack_into('<3f',b,16,0,0,0);struct.pack_into('<9f',b,28,1,0,0,0,1,0,0,0,1);blocks[92]=bytes(b);save('meshes/TTTD/CP031/Flame.nif',a,blocks)
# Keep the mortar's world-space stamp trail close to the body; the emitter no longer fires another jet.
a=parse((e/'MESHES_BEFORE/Meteor.nif').read_bytes());blocks=list(a[2])
for i,y in [(74,-6),(75,-5),(87,-4)]:
 b=bytearray(blocks[i]);extra=struct.unpack_from('<I',b,4)[0];struct.pack_into('<3f',b,16+4*extra,0,y,0);blocks[i]=bytes(b)
b=bytearray(blocks[72]);# BSEffect shader values patched through a separate author later; preserve current core for now.
save('meshes/TTTD/CP031/Meteor.nif',a,blocks)
for old,new in [('fxfireanim04loop.dds','FireFlipbook.dds'),('gradflame01.dds','FireGradient.dds')]:
 p=data/'textures/TTTD/CP051'/new;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(r/'assets/Data/textures/TTTD/CP038'/old,p)
(e/'ASSET_SCOPE.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))
