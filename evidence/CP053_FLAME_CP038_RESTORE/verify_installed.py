from pathlib import Path
import json,hashlib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP053_FLAME_CP038_RESTORE';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pre=json.loads((e/'INSTALLED_PRE_HASHES.json').read_text());post=json.loads((e/'INSTALLED_POST_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in post.items());assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
protected=[k for k in pre if k.startswith(('PrismaUI/','Tools/','textures/','meshes/')) and k!='meshes/TTTD/CP031/Flame.nif'];assert all(pre[k]==post[k] for k in protected)
assert sha(m/'meshes/TTTD/CP031/Flame.nif')=='10495b5ba0a0e892c774d7156c29fc98e1837dd6efd2d87be953095d98d9aa74'
rows=[json.loads(line) for line in (e/'INSTALLED_WINNERS.jsonl').read_text(encoding='utf-8-sig').splitlines()][1:];assert len(rows)==2 and all(x['winner_mod']==m.name for x in rows)
report=dict(status='PASS',postFiles=len(post),protectedVisualUIFiles=len(protected),flameExactCP038=True,profile='unchanged',winners='TTTD DEV',runtime='NOT_RUN')
(e/'FINAL_READBACK.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
