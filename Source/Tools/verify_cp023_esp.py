from pathlib import Path
import struct,json,zlib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP023_WHEEL_SETTINGS'
def records(path):
 b=path.read_bytes();out={}
 def visit(start,end):
  while start<end:
   sig=b[start:start+4];size=struct.unpack_from('<I',b,start+4)[0]
   if sig==b'GRUP':visit(start+24,start+size);start+=size;continue
   head=b[start:start+24];body=b[start+24:start+24+size];flags,form=struct.unpack_from('<II',head,8)
   if flags&0x40000:body=zlib.decompress(body[4:])
   out[(sig.decode(),form)]=(head,body);start+=24+size
 visit(0,len(b));return out
def subrecords(body):
 out=[];p=0;extended=None
 while p<len(body):
  sig=body[p:p+4];size=struct.unpack_from('<H',body,p+4)[0];p+=6
  if sig==b'XXXX':extended=struct.unpack_from('<I',body,p)[0];p+=size;continue
  size=extended if extended is not None else size;extended=None;out.append((sig,body[p:p+size]));p+=size
 assert p==len(body);return out
before=records(e/'ESP_BEFORE.esp');after=records(r/'assets/Data/TULL Tamriel Tower Defense.esp');assert before.keys()==after.keys()
changes=[]
for key,(head,body) in before.items():
 newhead,newbody=after[key]
 if body==newbody:continue
 old=subrecords(body);new=subrecords(newbody)
 if key[0]=='TES4':
  # Mutagen may update HEDR record count; preserve every other header subrecord.
  assert [(s,v) for s,v in old if s!=b'HEDR']==[(s,v) for s,v in new if s!=b'HEDR'];changes.append({'record':key,'field':'HEDR bookkeeping'});continue
 assert (key[0],key[1]&0xffffff) in [('SPEL',0x825),('MGEF',0x824)],key
 assert [(s,v)for s,v in old if s!=b'FULL']==[(s,v)for s,v in new if s!=b'FULL'],key
 name=next(v for s,v in new if s==b'FULL').rstrip(b'\0').decode('utf-8');assert name=='TTTD 포탑 관리'
 changes.append({'record':key,'field':'FULL Name','name':name})
assert len([x for x in changes if x['field']=='FULL Name'])==2
(e/'ESP_NAME_CHECK.json').write_text(json.dumps({'recordCount':len(after),'changes':changes,'nonTargetRecordBodies':'byte-identical'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(changes,ensure_ascii=False))

