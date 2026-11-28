"""Check the houseCARL read-back contracts, not an invented binary parser."""
from pathlib import Path
import json
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP004_DWEMER_DEPLOY'
rows=[json.loads(l)for l in (E/'RECORD_READBACK_FINAL.jsonl').read_text(encoding='utf-8-sig').splitlines()if l.strip()][1:]
records={int(r['formid'].split(':')[0],16):{f['path']:f.get('value',f.get('note'))for f in r['fields']}for r in rows}
ref=lambda x:f'{x:06X}:TULL Tamriel Tower Defense.esp'
for i,kind in enumerate(['Rapid','Heavy','LongRange','Howitzer']):
    spell=records[0x81c+i];effect=records[0x818+i];proj=records[0x814+i]
    assert spell['Type']=='Spell' and spell['EquipmentType']=='013F44:Skyrim.esm'
    assert spell['CastType']=='FireAndForget' and spell['TargetType']=='Aimed'
    assert spell['Effects']=='[list: 1 item(s)]' and spell['Effects[0].BaseEffect']==ref(0x818+i)
    assert effect['Archetype.Type']=='Script' and effect['Projectile']==ref(0x814+i)
    assert effect['TargetType']=='Aimed' and effect['CastType']=='FireAndForget'
    assert proj['Type']=='Missile' and float(proj['Speed'])==1500 and float(proj['Gravity'])==0
    assert '\ufffd'not in spell['Name'] and '\ufffd'not in effect['Name']
    base=records[[0x800,0x808,0x809,0x80a][i]]
    assert base['Model.File'].replace('\\','/')==f'TTTD/Towers/TTTD_{kind}.nif'
    shot=records[[0x807,0x811,0x812,0x813][i]]
    assert float(shot['Effects[0].Data.Magnitude'])==[9,60,75,100][i]
    shot_effect=records[[0x806,0x80e,0x80f,0x810][i]]
    assert shot_effect['Projectile']==ref([0x805,0x80b,0x80c,0x80d][i])
result={'status':'PASS','records':len(rows),'either_hand_aimed_install_spells':4,'projectile_and_native_profile_links':4,'game_test':'NOT_RUN'}
(E/'RECORD_VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(result)
