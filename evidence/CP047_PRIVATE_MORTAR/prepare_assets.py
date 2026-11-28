from pathlib import Path
import json,hashlib,shutil,re,struct
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP047_PRIVATE_MORTAR';data=e/'CANDIDATE/Data';mods=Path('H:/Modding 2/File Mod Skyrim SE/mods');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
textureSources={
 'textures\\effects\\FXGlowySparks.dds':next((e/'VANILLA').rglob('*.dds')),
 'textures\\effects\\MagicIceWisps.dds':mods/'[LED]Better Dragon Breath ALL INCLUDED/textures/effects/MagicIceWisps.dds',
 'textures\\EmbersHD\\mx_fireanim04loop.dds':mods/'[LED]Embers XD/textures/EmbersHD/mx_fireanim04loop.dds',
 'textures\\EmbersHD\\mx_lightglow02.dds':mods/'[LED]Embers XD/textures/EmbersHD/mx_lightglow02.dds'}
textures=[];mapping={}
for old,src in textureSources.items():
 new='textures\\TTTD\\CP047\\'+old.split('\\')[-1];dst=data/new.replace('\\','/');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert dst.read_bytes()[:4]==b'DDS '
 mapping[old]=new;textures.append(dict(source=str(src),path=dst.relative_to(data).as_posix(),sha256=sha(dst)))
reports=[]
def save(rel,a,blocks,allowed):
 changed=[i for i,b in enumerate(blocks) if b!=a[2][i]];assert set(changed)==set(allowed),(rel,changed,allowed)
 h=bytearray(a[0])
 for i,b in enumerate(blocks):struct.pack_into('<I',h,a[1]+i*4,len(b))
 dst=data/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(bytes(h)+b''.join(blocks)+a[3]);assert parse(dst.read_bytes())[2]==blocks
 reports.append(dict(path=rel,sha256=sha(dst),changedBlocks=changed,blockCount=len(blocks)))
for kind in ['Spark','Smoke','Fire']:
 a=parse((e/'SOURCE'/f'{kind}.nif').read_bytes());blocks=list(a[2]);changes=[]
 for i,b in enumerate(blocks):
  for old,new in mapping.items():
   old=old.encode();new=new.encode()
   if old in b:
    at=b.index(old);assert struct.unpack_from('<I',b,at-4)[0]==len(old)
    b=b[:at-4]+struct.pack('<I',len(new))+new+b[at+len(old):];changes.append(i)
  blocks[i]=b
 save(f'meshes/TTTD/CP047/Mortar{kind}.nif',a,blocks,changes)
a=parse((e/'MESHES_BEFORE/Meteor.nif').read_bytes());blocks=list(a[2]);nodes=[]
for i,old,new in [(74,5,1001),(75,6,1002),(87,35,1003)]:
 b=bytearray(blocks[i]);assert a[4][a[5][i]]=='BSValueNode' and len(b)==85
 assert struct.unpack_from('<i',b,len(b)-5)[0]==old
 struct.pack_into('<i',b,len(b)-5,new);blocks[i]=bytes(b);nodes.append(dict(block=i,old=old,new=new))
save('meshes/TTTD/CP031/Meteor.nif',a,blocks,[74,75,87])
# Confirm every dependency of the three private emitters is local and there are no nested ADDN nodes.
for p in (data/'meshes/TTTD/CP047').glob('*.nif'):
 a=parse(p.read_bytes());assert all(a[4][t]!='BSValueNode' for t in a[5])
 for b in a[2]:
  for match in re.finditer(rb'[A-Za-z0-9_ \\/.\-]+\.(?:dds|nif|bgsm|bgem)',b,re.I):
   ref=match.group().decode();assert ref.lower().startswith('textures\\tttd\\cp047\\'),ref;assert (data/ref.replace('\\','/')).is_file()
result=dict(status='PASS',meshes=reports,textures=textures,nodes=nodes,changes='four shader blocks DDS strings; three BSValueNode int values only; other bytes identical',runtime='NOT_TESTED')
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
