from pathlib import Path
import json,shutil
e=Path(__file__).parent;r=e.parents[1];scope={'__file__':str(e/'verify_esp_scope.py')};exec((r/'evidence/CP037_ART_MODEL_LOADING/verify_esp_scope.py').read_text().split('before=records')[0],scope)
source=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV/TULL Tamriel Tower Defense.esp');dst=e/'CANDIDATE/Data'/source.name;shutil.copy2(source,dst)
before=scope['records'](e/'ESP_BEFORE.esp');after=scope['records'](dst);assert before.keys()==after.keys();changed=[];allowed={('ARTO',0x84D),('ARTO',0x84E),('ARTO',0x84F),('PROJ',0x80D)}
for key in before:
 a,b=before[key],after[key];assert a[0]==b[0]
 if a[1]!=b[1]:
  assert (key[0],key[1]&0xffffff) in allowed,key;assert scope['strip_model'](a[1])==scope['strip_model'](b[1]);changed.append((key[0],key[1]&0xffffff))
assert set(changed)==allowed
report=dict(status='PASS',records=len(before),changed=[dict(type=t,id=f'{v:06X}',field='Model.File') for t,v in changed],otherPayloads='byte-identical after decompress',mastersFlagsIds='unchanged');(e/'ESP_SCOPE.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
