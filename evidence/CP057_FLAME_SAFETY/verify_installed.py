from pathlib import Path
import json,hashlib,zipfile,sys,struct
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP057_FLAME_SAFETY';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());post=json.loads((e/'INSTALLED_POST_HASHES.json').read_text());actual={p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()};assert post==actual
allowed={'meshes/TTTD/CP031/Flame.nif','SKSE/Plugins/TTTDNative.dll','meta.ini','RELEASE_NOTES_CP057_KO.md'}
assert all(post[k]==v for k,v in pre.items() if k not in allowed)
assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
for rel in ['meshes/TTTD/CP031/Flame.nif','SKSE/Plugins/TTTDNative.dll']:assert sha(m/rel)==sha(e/'CANDIDATE/Data'/rel)==sha(r/'assets/Data'/rel)
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
f=NifFile(str(m/'meshes/TTTD/CP031/Flame.nif'));assert f.rootNode.properties.controllerID==0xffffffff and [(x.blockname,x.name) for x in f.rootNode.extra_data()]==[('BSXFlags','BSX')]
rows=[json.loads(x) for x in (e/'INSTALLED_WINNERS.jsonl').read_text(encoding='utf-8-sig').splitlines()][1:];assert len(rows)==2 and all(x['winner_mod']==m.name for x in rows)
result=json.loads((e/'RESULT.json').read_text())
for item in result['packages']:
 p=Path(item['path']);assert sha(p)==item['sha256']
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  assert hashlib.sha256(z.read('meshes/TTTD/CP031/Flame.nif')).hexdigest()==post['meshes/TTTD/CP031/Flame.nif']
  assert 'SKSE/Plugins/TTTDSettings.ini' not in z.namelist() and 'SKSE/Plugins/TTTD_Hologram_Layout.json' not in z.namelist()
report=dict(status='PASS',installedFiles=len(post),unchangedExistingFiles=len([k for k in pre if k not in allowed]),protected='ESP / INI / Hologram JSON / Beam / Meteor / all DDS / UI / profile preserved',winner=m.name,version=result['version'],backup=str(e/'TRANSACTION_BEFORE'),packages='reopened and hash-verified',runtime='NOT_RUN; CTD and close-range gameplay not yet verified')
(e/'FINAL_READBACK.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
