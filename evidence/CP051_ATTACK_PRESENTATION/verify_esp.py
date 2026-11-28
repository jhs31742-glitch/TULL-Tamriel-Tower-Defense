from pathlib import Path
import struct,zlib,json
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP051_ATTACK_PRESENTATION';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
def read(p):
 raw=p.read_bytes();records={}
 def walk(start,end):
  at=start
  while at<end:
   sig=raw[at:at+4];size=struct.unpack_from('<I',raw,at+4)[0]
   if sig==b'GRUP':walk(at+24,at+size);at+=size;continue
   flags,fid=struct.unpack_from('<II',raw,at+8);body=raw[at+24:at+24+size]
   if flags&0x40000:body=zlib.decompress(body[4:])
   records[fid]=(sig,flags,raw[at+16:at+24],body);at+=24+size
  assert at==end
 walk(0,len(raw));return records
a=read(e/'ESP_BEFORE.esp');b=read(m/'TULL Tamriel Tower Defense.esp');added=set(b)-set(a);assert {x & 0xFFFFFF for x in added}=={0x857},added
assert not set(a)-set(b)
assert all(a[k]==b[k] for k in a if k!=0),'existing record changed'
# Header's record count/next object ID change; every other TES4 subrecord is preserved.
def subs(body):
 out=[];at=0
 while at<len(body):
  sig=body[at:at+4];n=struct.unpack_from('<H',body,at+4)[0];out.append((sig,body[at+6:at+6+n]));at+=6+n
 assert at==len(body);return out
x=subs(a[0][3]);y=subs(b[0][3]);assert len(x)==len(y)
for (sx,bx),(sy,by) in zip(x,y):
 assert sx==sy
 if sx==b'HEDR':assert bx[:4]==by[:4];assert struct.unpack_from('<I',by,4)[0]==struct.unpack_from('<I',bx,4)[0]+1
 else:assert bx==by,(sx,bx,by)
(e/'ESP_SCOPE.json').write_text(json.dumps({'status':'PASS','beforeRecords':len(a)-1,'afterRecords':len(b)-1,'added':['000857'],'existingRecords':'all headers and decompressed payloads byte-identical','TES4':'only HEDR count/next-ID changed; masters and flags identical'},indent=2));print((e/'ESP_SCOPE.json').read_text())


