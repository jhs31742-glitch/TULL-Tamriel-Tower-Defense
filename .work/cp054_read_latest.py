from pathlib import Path
import re,collections
p=Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log');s=p.read_text(encoding='utf-8-sig');lines=s.splitlines()
for i,x in enumerate(lines,1):
 if any(k in x for k in ['TTTDNative 0','FG_SURFACE','FLAME_FG','ART_POSE_TIMEOUT','ART_TIMEOUT','ART_MODEL_RECORD_MISMATCH']):print(str(i)+': '+x)
print('COUNTS',dict(collections.Counter(re.findall(r'(FG_SURFACE_REJECT|FG_SURFACE_READY|FLAME_FG_SPRITES_POSE|ART_POSE_TIMEOUT|ART_TIMEOUT)',s))))
print('REASONS',dict(collections.Counter(re.findall(r'FG_SURFACE_REJECT reason=(\S+)',s))))
print('TAIL');print('\n'.join(lines[-5:]))
