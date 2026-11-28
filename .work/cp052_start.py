from pathlib import Path
import json,hashlib,shutil
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP052_FLAME_AND_SETTINGS';e.mkdir(exist_ok=True);m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (e/'INSTALLED_PRE_HASHES.json').exists()
(e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2))
profile=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(profile/n):sha(profile/n) for n in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copytree(r/'assets/Data/PrismaUI/views/TTTD',e/'UI_BEFORE');shutil.copy2(m/'TULL Tamriel Tower Defense.esp',e/'ESP_BEFORE.esp');shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),e/'RUNTIME_CP051.log')
p=r/'assets/Data/PrismaUI/views/TTTD/panel.js';s=p.read_text(encoding='utf-8');s=s.replace("stat('DEV',options.developer?'ON':'OFF','')","stat('사거리 표시',options.rangeDisplay?'ON':'OFF','')")
lines=s.splitlines();lines=[x for x in lines if not ('const wheelShade=' in x or 'const wheelReset=' in x)];s='\n'.join(lines)+'\n';line=next(x for x in s.splitlines() if "const dev=elem('button'" in x);s=s.replace(line,'  if(options.developerAvailable){'+line.strip()+'}')
p.write_text(s,encoding='utf-8');p=r/'assets/Data/PrismaUI/views/TTTD/panel-i18n.js';s=p.read_text(encoding='utf-8');s=s.replace("'전체 포탑 사거리':", "'사거리 표시':'Range display','전체 포탑 사거리':");p.write_text(s,encoding='utf-8');print(e)
