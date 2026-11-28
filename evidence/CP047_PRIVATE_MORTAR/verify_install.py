from pathlib import Path
import json,struct,re,hashlib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP047_PRIVATE_MORTAR';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
rows=lambda p:list(map(json.loads,p.read_text().splitlines()))
a=rows(e/'ASSET_WINNERS.jsonl');assert len(a)==9
for x in a[1:]:assert x['exists'] and x['winner_mod']=='TULL Tamriel Tower Defense - DEV',x
b=rows(e/'ADDN_INDEX_AFTER.jsonl');new=[]
for index in [1001,1002,1003]:
 found=[x for x in b[1:] if any(f['path']=='NodeIndex' and int(f['value'])==index for f in x['fields'])]
 assert len(found)==1 and found[0]['winner']=='TULL Tamriel Tower Defense.esp',found;new+=found
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];refs=[]
for p in [m/'meshes/TTTD/CP031/Meteor.nif',*(m/'meshes/TTTD/CP047').glob('*.nif')]:
 a=parse(p.read_bytes());values=[]
 for i,t in enumerate(a[5]):
  block=a[2][i]
  if a[4][t]=='BSValueNode':values.append(struct.unpack_from('<i',block,len(block)-5)[0])
  for match in re.finditer(rb'[A-Za-z0-9_ \\/.\-]+\.(?:dds|nif|bgsm|bgem)',block,re.I):
   ref=match.group().decode();assert ref.lower().startswith('textures\\tttd\\'),ref;assert (m/ref.replace('\\','/')).exists();refs.append(ref)
 if p.name=='Meteor.nif':assert sorted(values)==[1001,1002,1003]
 else:assert not values
assert rows(e/'RECORD_CHECK.jsonl')[0]['row_count']==0
result=json.loads((e/'RESULT.json').read_text());result.update(postInstall='PASS:8/8 asset winners TTTD DEV;3 unique ADDN; all reachable file paths TTTD and present;0 record/script findings',reachableTextureRefs=len(refs));(e/'RESULT.json').write_text(json.dumps(result,indent=2));print(result['postInstall']);print('DLL SHA',hashlib.sha256((m/'SKSE/Plugins/TTTDNative.dll').read_bytes()).hexdigest())
