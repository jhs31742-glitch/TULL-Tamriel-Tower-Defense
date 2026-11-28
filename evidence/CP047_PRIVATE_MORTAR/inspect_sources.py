from pathlib import Path
import json,hashlib,shutil,re,struct
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP047_PRIVATE_MORTAR';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2))
 shutil.copy2(m/'TULL Tamriel Tower Defense.esp',e/'ESP_BEFORE.esp')
 shutil.copytree(r/'assets/Data/meshes/TTTD/CP031',e/'MESHES_BEFORE',dirs_exist_ok=True)
 rows=[]
 for p in Path('H:/Modding 2/MO2/profiles/TuLED (SL)').glob('*.txt'):rows.append((str(p),sha(p)))
 (e/'PROFILE_PRE_HASHES.json').write_text(json.dumps(dict(rows),indent=2))
mods=m.parent
sources={'Spark':next((e/'VANILLA').rglob('*.nif')),'Smoke':mods/'[PBR] CS Particle Patch/meshes/MPS/MPSFireBallSmokeTrail.nif','Fire':mods/'[LED]Embers XD/meshes/MPS/MPSFireBoltFire01.nif'}
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
report=[]
for k,p in sources.items():
 dst=e/'SOURCE'/f'{k}.nif';dst.parent.mkdir(exist_ok=True);shutil.copy2(p,dst)
 a=parse(p.read_bytes());refs=[];addon=[]
 for i,b in enumerate(a[2]):
  for match in re.finditer(rb'[A-Za-z0-9_ \\/.\-]+\.(?:dds|nif|bgsm|bgem)',b,re.I):refs.append({'block':i,'type':a[4][a[5][i]],'path':match.group().decode()})
  if a[4][a[5][i]]=='BSValueNode':addon.append(i)
 report.append({'kind':k,'source':str(p),'sha256':sha(p),'blocks':len(a[2]),'refs':refs,'addonBlocks':addon})
(e/'SOURCE_INVENTORY.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
indices=[int(x['fields'][0]['value']) for x in map(json.loads,(e/'ADDN_INDEX_BEFORE.jsonl').read_text().splitlines()[1:])]
print('indices',sorted(indices));assert not set([1001,1002,1003])&set(indices)
a=parse((e/'MESHES_BEFORE/Meteor.nif').read_bytes())
for i in [74,75,87]:print('value tail',i,len(a[2][i]),a[2][i][-13:].hex())
