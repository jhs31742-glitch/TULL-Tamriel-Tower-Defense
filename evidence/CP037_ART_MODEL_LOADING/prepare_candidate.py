from pathlib import Path
import json,hashlib,shutil,re
e=Path(__file__).parent;r=e.parents[1];mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()},indent=2))
 p=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(p/k):sha(p/k) for k in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
data=e/'CANDIDATE/Data';rows=[]
oldlog=(r/'evidence/CP033_USER_TEST_TRIAGE/USER_20261127_123745_125526.log').read_text(encoding='utf-8');ready=[int(s) for s in re.findall(r'ART_FIRST_POSE slot=(\d+)',oldlog)]
for name,indices in [('Beam',range(16)),('Meteor',range(16,24)),('Flame',range(24,27)),('Charge',range(27,30))]:
 src=r/f'evidence/CP031_ARCANA_REPLACEMENT/CANDIDATE/Data/meshes/TTTD/CP031/{name}.nif';installed=mod/f'meshes/TTTD/CP031/{name}.nif';assert sha(src)==sha(installed)==sha(r/f'assets/Data/meshes/TTTD/CP031/{name}.nif')
 dst=data/f'meshes/TTTD/CP031/{name}.nif';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 rows.append(dict(model=name,sha256=sha(dst),source='CP031 actual user-tested candidate',priorReadyPoses=sum(s in indices for s in ready),bytesUnchanged=True))
ops=[dict(formid=f'{0x832+i:06X}:TULL Tamriel Tower Defense.esp',field_path='Model.File',value='TTTD\\CP031\\'+('Beam' if i<16 else 'Meteor' if i<24 else 'Flame' if i<27 else 'Charge')+'.nif') for i in range(30)]
(e/'MODEL_LINK_OPS.json').write_text(json.dumps(ops,indent=2));(e/'CARRIER_VERIFICATION.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
# Preserve user-accepted maintenance evidence without claiming all art was approved.
state=r/'evidence/CP035_MAINTENANCE_REVIEW/REVIEW_STATE.json';report=json.loads(state.read_text(encoding='utf-8'));shutil.copy2(state,e/'MAINTENANCE_STATE_BEFORE.json');report.update(status='USER_CONFIRMED_CHANGED',selected='A',installed=True,userReport='정비이펙트는 제대로 바뀜',confirmationDate='2026-11-27',attack='CP036 FAIL; CP037 candidate in progress');state.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
