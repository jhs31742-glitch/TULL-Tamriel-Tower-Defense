from pathlib import Path
import struct,json,zlib,shutil
e=Path(__file__).parent
source=e/'ESP_BEFORE.esp'
stage=Path('H:/Modding 2/File Mod Skyrim SE/mods/houseCARL - TTTD_CP031_ARTO_STAGE/TTTD_CP031_ARTO_STAGE.esp')
def subrecords(body):
 out=[];p=0
 while p<len(body):
  sig=body[p:p+4];size=struct.unpack_from('<H',body,p+4)[0];p+=6
  assert sig!=b'XXXX','these small ARTO records need no extended subrecords'
  out.append((sig,body[p:p+size]));p+=size
 assert p==len(body);return out
def subs(items):return b''.join(sig+struct.pack('<H',len(v))+v for sig,v in items)
def walk(raw):
 out=[]
 def visit(a,b):
  while a<b:
   sig=raw[a:a+4];size=struct.unpack_from('<I',raw,a+4)[0]
   if sig==b'GRUP':visit(a+24,a+size);a+=size;continue
   head=raw[a:a+24];body=raw[a+24:a+24+size];out.append((head,body));a+=24+size
 visit(0,len(raw));return out
before=source.read_bytes();records=walk(before);ownIndex=max(struct.unpack_from('<I',h,12)[0]>>24 for h,b in records)
new=[]
for h,b in walk(stage.read_bytes()):
 if h[:4]!=b'ARTO':continue
 fields=subrecords(b);allowed={b'EDID',b'OBND',b'MODL',b'MODT',b'DNAM'};assert all(s in allowed for s,v in fields)
 editor=next(v for s,v in fields if s==b'EDID').rstrip(b'\0').decode();i=int(editor.rsplit('_',1)[1]);assert 0<=i<30
 # The beam uses the exact live Arcana model path, and identical bytes are bundled.
 if i<16:fields=[(s,b'TOAM\\Arcana\\VFX\\Arcana_Beam.nif\0' if s==b'MODL' else v) for s,v in fields]
 body=subs(fields);head=bytearray(h);struct.pack_into('<I',head,4,len(body));struct.pack_into('<I',head,12,(ownIndex<<24)|0x832+i)
 new.append((i,bytes(head)+body))
assert len(new)==30 and sorted(i for i,_ in new)==list(range(30))
add=b''.join(v for i,v in sorted(new));out=bytearray();p=0;changed=[]
while p<len(before):
 sig=before[p:p+4];size=struct.unpack_from('<I',before,p+4)[0]
 if sig==b'TES4':
  head=bytearray(before[p:p+24]);items=subrecords(before[p+24:p+24+size]);fixed=[]
  for s,v in items:
   if s==b'HEDR':v=bytearray(v);oldcount=struct.unpack_from('<I',v,4)[0];struct.pack_into('<II',v,4,oldcount+30,0x850);v=bytes(v)
   fixed.append((s,v))
  body=subs(fixed);struct.pack_into('<I',head,4,len(body));out+=head+body;p+=24+size;continue
 assert sig==b'GRUP';group=before[p:p+size]
 if group[8:12]==b'ARTO':
  content=bytearray()
  for h,b in walk(group):
   fid=struct.unpack_from('<I',h,12)[0]&0xffffff
   if fid in [0x82f,0x830,0x831]:
    assert not(struct.unpack_from('<I',h,8)[0]&0x40000)
    b=subs([(s,b'TTTD\\CP031\\Aura.nif\0' if s==b'MODL' else v)for s,v in subrecords(b)]);h=bytearray(h);struct.pack_into('<I',h,4,len(b));changed.append(fid)
   content+=h+b
  head=bytearray(group[:24]);struct.pack_into('<I',head,4,24+len(content)+len(add));out+=head+content+add
 else:out+=group
 p+=size
assert changed==[0x82f,0x830,0x831]
dest=e/'CANDIDATE/Data/TULL Tamriel Tower Defense.esp';dest.write_bytes(out)
old={(h[:4],struct.unpack_from('<I',h,12)[0]):b for h,b in records};after={(h[:4],struct.unpack_from('<I',h,12)[0]):b for h,b in walk(bytes(out))}
assert len(after)==len(old)+30
for k,b in old.items():
 if k[0]==b'TES4' or k[1]&0xffffff in changed:continue
 assert after[k]==b,k
(e/'ESP_SCOPE.json').write_text(json.dumps({'newARTO':30,'existingChangedModelOnly':[hex(x)for x in changed],'existingOtherBodies':'byte-identical','gameplayRecords':'byte-identical','profile':'unchanged; TTTD inactive','authoring':'houseCARL authored ARTO; structured project writer composes isolated inactive ESP'},indent=2))
print('ESP OK: 30 new ARTO, 3 existing model paths, all gameplay records identical')
