"""Preserve vanilla controllers and blocks verbatim; remap only sized DDS strings.
Unlike a NIF writer roundtrip this never regenerates the graph or shader structures.
"""
from pathlib import Path
import struct,re,json,hashlib
r=Path('G:/SkyrimDev/TTTD'); e=r/'evidence/CP022_MAGIC_VFX';data=r/'assets/Data'
def parse(b):
 pos=b.index(b'\n')+1
 def read(fmt):
  nonlocal pos
  v=struct.unpack_from(fmt,b,pos)[0];pos+=struct.calcsize(fmt);return v
 assert read('<I')==0x14020007 and read('<B')==1 and read('<I')==12
 count=read('<I');assert read('<I')==100
 for _ in range(3):n=read('<B');pos+=n
 nt=read('<H');types=[]
 for _ in range(nt):n=read('<I');types.append(b[pos:pos+n].decode());pos+=n
 indices=[read('<H') for _ in range(count)];size_offset=pos;sizes=[read('<I') for _ in range(count)]
 ns=read('<I');read('<I')
 for _ in range(ns):n=read('<I');pos+=n
 ng=read('<I');pos+=ng*4
 blocks=[]
 for n in sizes:blocks.append(b[pos:pos+n]);pos+=n
 return bytearray(b[:pos-sum(sizes)]),size_offset,blocks,b[pos:],types,indices
reports=[]
for original,target in [('firesprayfx01.nif','FlameSpray.nif'),('iceprojectile02.nif','IceLance.nif'),('fireballprojectile01.nif','MortarOrb.nif'),('frostbolthandfx01.nif','FrostCharge.nif')]:
 source=r/'.work/cp018_vanilla/meshes/magic'/original;b=source.read_bytes();header,offset,blocks,tail,types,indices=parse(b);changes=[]
 for i,block in enumerate(blocks):
  matches=list(re.finditer(rb'(?:textures\\)?(?:effects|cubemaps)\\[A-Za-z0-9_\\ .-]+\.dds',block,re.I))
  for m in reversed(matches):
   old=m.group();assert m.start()>=4 and struct.unpack_from('<I',block,m.start()-4)[0]==len(old),(target,i,old)
   relative=re.sub(rb'^textures\\',b'',old,flags=re.I);new=b'textures\\TTTD\\VFX\\'+relative
   assert (data/new.decode().replace('\\','/')).is_file(),new
   block=block[:m.start()-4]+struct.pack('<I',len(new))+new+block[m.end():];changes.append({'block':i,'type':types[indices[i]],'old':old.decode(),'new':new.decode()})
  blocks[i]=block
 hidden=[]
 if target=='MortarOrb.nif':
  # Verified original blocks: FlameSide:0 and Cylinder02:0 are long streak geometry.
  # Only the NiAVObject APP_CULLED bit changes; the animation/controller graph is untouched.
  for i in [77,84]:
   block=bytearray(blocks[i]);extra=struct.unpack_from('<I',block,4)[0];at=12+extra*4
   assert struct.unpack_from('<I',block,at)[0]==0xc000e
   struct.pack_into('<I',block,at,0xc000f);blocks[i]=bytes(block);hidden.append(i)
 for i,block in enumerate(blocks):struct.pack_into('<I',header,offset+i*4,len(block))
 result=bytes(header)+b''.join(blocks)+tail;newheader,_,check,newtail,_,_=parse(result);assert check==blocks and newtail==tail
 destination=data/'meshes/TTTD/VFX'/target
 destination.write_bytes(result)
 reports.append({'source':str(source),'target':str(destination),'blocks':len(blocks),'ddsChanges':changes,'hiddenStreakBlocks':hidden,'unchangedBlocks':len(blocks)-len({x['block'] for x in changes}|set(hidden)),'sha256':hashlib.sha256(result).hexdigest(),'runtime':'NOT_RUN'})
(e/'VANILLA_BLOCK_PRESERVATION.json').write_text(json.dumps(reports,indent=2),encoding='utf-8');print(json.dumps(reports,indent=2))

