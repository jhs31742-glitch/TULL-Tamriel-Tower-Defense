from pathlib import Path
import struct,zlib,json
e=Path(__file__).parent
def records(path):
 data=path.read_bytes();result={}
 def visit(a,b):
  while a<b:
   sig=data[a:a+4];size=struct.unpack_from('<I',data,a+4)[0]
   if sig==b'GRUP':visit(a+24,a+size);a+=size;continue
   flags,ident=struct.unpack_from('<II',data,a+8);body=data[a+24:a+24+size]
   if flags&0x40000:body=zlib.decompress(body[4:])
   result[(sig.decode(),ident)]=(flags,body);a+=24+size
 visit(0,len(data));return result
def strip_model(body):
 p=0;out=b''
 while p<len(body):
  size=struct.unpack_from('<H',body,p+4)[0];block=body[p:p+6+size]
  if body[p:p+4]!=b'MODL':out+=block
  p+=6+size
 return out
before=records(e/'ESP_BEFORE.esp');after=records(e/'CANDIDATE/Data/TULL Tamriel Tower Defense.esp');assert before.keys()==after.keys()
changed=[]
for key in before:
 oldflags,old=before[key];newflags,new=after[key];assert oldflags==newflags,key
 if key[0]=='ARTO' and 0x832<=(key[1]&0xffffff)<0x850:
  assert strip_model(old)==strip_model(new),key;changed.append(key[1])
 else:assert old==new,key
assert len(changed)==30
result=dict(status='PASS',sameRecordIds=len(before),onlyModelFileChangedOn30Arts=True,otherPayloads='byte-identical after decompress',mastersAndFlags='unchanged')
(e/'ESP_SCOPE.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
