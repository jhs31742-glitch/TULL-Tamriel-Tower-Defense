from pathlib import Path
import json,hashlib,shutil
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP052_FLAME_AND_SETTINGS';m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();post=json.loads((e/'INSTALLED_POST_HASHES.json').read_text());assert all(sha(m/k)==v for k,v in post.items());assert all(sha(Path(p))==v for p,v in json.loads((e/'PROFILE_PRE_HASHES.json').read_text()).items())
src=Path('C:/Users/jhs31/AppData/Local/houseCARL/server/results/asset_status_20261128-102239_e2-1921d8e86caf247d.jsonl');shutil.copy2(src,e/'ASSET_WINNERS.jsonl');rows=[json.loads(s) for s in src.read_text(encoding='utf-8-sig').splitlines()][1:];assert len(rows)==3 and all(x['winner_mod']==m.name for x in rows),rows
print(json.dumps({'postHashes':len(post),'profile':'unchanged','winners':[{k:x[k] for k in ['path','winner_mod']} for x in rows]},indent=2))
