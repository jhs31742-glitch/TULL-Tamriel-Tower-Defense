from pathlib import Path
import json,struct,subprocess,hashlib,re,sys
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP051_ATTACK_PRESENTATION';data=e/'CANDIDATE/Data';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();reports=json.loads((e/'ASSET_SCOPE.json').read_text())
for row in reports:
 p=data/row['path'];assert sha(p)==row['sha256'];proc=subprocess.run([str(r/'evidence/CP048_VISIBLE_VFX_REFINEMENT/BUILD/Release/particle_audit.exe'),str(p)],capture_output=True);assert proc.returncode==0;(e/(p.stem+'_NIF_LOAD.txt')).write_bytes(proc.stdout)
 if 'Master' in p.name:assert b'speed=1110' in proc.stdout and b'value=100 ' in proc.stdout
 if p.name=='MortarFire.nif':assert b'speed=0 ' in proc.stdout and b'life=0.12' in proc.stdout
 a=parse(p.read_bytes())
 for block in a[2]:
  for match in re.finditer(rb'[A-Za-z0-9_ \\/.\-]+\.(?:dds|nif|bgsm|bgem)',block,re.I):
   ref=match.group().decode()
   if ref.lower().endswith('.dds'):assert ref.lower().startswith('textures\\tttd\\'),ref;assert (data/ref.replace('\\','/')).exists() or (r/'assets/Data'/ref.replace('\\','/')).exists(),ref
# Traverse attachment branches, not unlinked historical blocks.
a=parse((data/'meshes/TTTD/CP031/Flame.nif').read_bytes());seen=set();values=[]
def visit(i):
 if i in seen:return
 seen.add(i);typ=a[4][a[5][i]];b=a[2][i]
 if typ=='BSValueNode':values.append(struct.unpack_from('<i',b,len(b)-5)[0])
 if typ in ['BSFadeNode','NiNode','BSValueNode']:
  extra=struct.unpack_from('<I',b,4)[0];at=72+4*extra;n=struct.unpack_from('<I',b,at)[0]
  for c in struct.unpack_from('<'+'I'*n,b,at+4):visit(c)
visit(0);assert values==[1004] and 97 not in seen,(values,seen)
assert 3*100*(.35+.04)<128
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
for p in (data/'textures/TTTD/CP051').glob('*.dds'):im=Image.open(p);im.load();assert im.width>0
allowed={'CMakeLists.txt','plugin.cpp','engine_art_vfx.inl','charge_surface.inl','progression_panel.inl'};changed=[]
for p in (e/'NATIVE_BEFORE').iterdir():
 if p.is_file() and p.read_bytes()!=(r/'Source/Native'/p.name).read_bytes():assert p.name in allowed,p.name;changed.append(p.name)
assert (e/'MESHES_BEFORE/Beam.nif').read_bytes()==(r/'assets/Data/meshes/TTTD/CP031/Beam.nif').read_bytes()
assert json.loads((e/'ESP_SCOPE.json').read_text())['status']=='PASS'
for f in ['native','native-public']:assert '100% tests passed' in (e/f'TEST_{f}.log').read_text(encoding='utf-8-sig')
for f in ['UI_LAYOUT/UI_TEST.json','UI_REPAIR/UI_TEST.json']:assert json.loads((e/f).read_text())['status']=='PASS'
(e/'VERIFICATION.json').write_text(json.dumps({'status':'PASS','reachableFlameADDN':values,'embeddedParticle97Reachable':False,'worstCaseLiveParticles':117,'pool':128,'nativeChanged':changed,'ESP':'one own ADDN;87 existing records unchanged','models':'4 independent NIF loads;all DDS refs TTTD and present','charge':'same Beam resource;private folded textures and billboard core','tests':'4/4 each DEV/PUBLIC;UI10views and repair10/40/70/100 pass','game':'NOT_LAUNCHED; runtime unverified'},indent=2));print('CP051_CANDIDATE_VERIFIED')
