from pathlib import Path
import json,hashlib,sys,struct,subprocess,re
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP053_FLAME_CP038_RESTORE';data=e/'CANDIDATE/Data';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();old=r/'evidence/CP038_CHARGE_FLAME_MORTAR/CANDIDATE/Data';baseline=json.loads((r/'evidence/CP038_CHARGE_FLAME_MORTAR/INSTALLED_POST_HASHES.json').read_text());assets=[]
for p in data.rglob('*'):
 if p.is_file():rel=p.relative_to(data).as_posix();assert p.read_bytes()==(old/rel).read_bytes() and sha(p)==baseline[rel],rel;assets.append(dict(path=rel,sha256=sha(p)))
p=data/'meshes/TTTD/CP031/Flame.nif';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);a=scope['parse'](p.read_bytes());seen=set();values=[]
def visit(i):
 if i in seen:return
 seen.add(i);typ=a[4][a[5][i]];b=a[2][i]
 if typ=='BSValueNode':values.append(struct.unpack_from('<i',b,len(b)-5)[0])
 if typ in ['BSFadeNode','NiNode','BSValueNode','NiBillboardNode']:
  at=72+4*struct.unpack_from('<I',b,4)[0];n=struct.unpack_from('<I',b,at)[0]
  for c in struct.unpack_from('<'+'I'*n,b,at+4):visit(c)
visit(0);assert sorted(values)==[5,5,34,34,34],values;assert 97 in seen
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
nif=NifFile(str(p));assert len(nif.shapes)==2
for i,b in enumerate(a[2]):
 for match in re.finditer(rb'[A-Za-z0-9_ \\/.\-]+\.dds',b,re.I):
  ref=match.group().decode();assert (data/ref.replace('\\','/')).exists() or (r/'assets/Data'/ref.replace('\\','/')).exists(),ref
proc=subprocess.run([str(r/'evidence/CP048_VISIBLE_VFX_REFINEMENT/BUILD/Release/particle_audit.exe'),str(p)],capture_output=True);assert proc.returncode==0;(e/'FLAME_NIF_LOAD.txt').write_bytes(proc.stdout)
before=(e/'NATIVE_BEFORE/engine_art_vfx.inl').read_text(encoding='utf-8');now=(r/'Source/Native/engine_art_vfx.inl').read_text(encoding='utf-8');cp038=(e/'CP038_engine_art_vfx.inl').read_text(encoding='utf-8')
def function(s,prefix):
 at=s.index(prefix);start=s.index('{',at);depth=0
 for i in range(start,len(s)):
  if s[i]=='{':depth+=1
  elif s[i]=='}':
   depth-=1
   if not depth:return s[at:i+1]
for prefix in ['void charge(','void shot(','void submit(','void request(','void alpha(','RE::NiMatrix3 frame(']:assert function(now,prefix)==function(before,prefix),prefix
assert function(now,'void flame(')==function(cp038,'void flame(')
assert function(now,'void submit(')==function(cp038,'void submit(') and function(now,'void request(')==function(cp038,'void request(')
# Approved charge shape and material blocks remain byte-for-byte identical.
for prefix in ['}else if(s.mode==Mode::Charge){',' if(s.mode==Mode::Charge){']:
 assert function(before,prefix)==function(now,prefix),prefix
assert 'alpha(root,1.f);root->Update(update);root->UpdateWorldBound();return true;' in function(now,'bool poseFlameCP038(')
assert 'desired.rotate.entry[r][0]*=1.15f;desired.rotate.entry[r][1]*=s.span/512.f;desired.rotate.entry[r][2]*=1.15f;' in now
assert 'alpha(node(s,"Cylinder09"),0)' not in now
changes=[]
for p in (e/'NATIVE_BEFORE').rglob('*'):
 if p.is_file() and p.read_bytes()!=(r/'Source/Native'/p.relative_to(e/'NATIVE_BEFORE')).read_bytes():assert p.name in {'engine_art_vfx.inl','CMakeLists.txt','plugin.cpp','progression_panel.inl'},p;changes.append(p.name)
(e/'VERIFICATION.json').write_text(json.dumps(dict(status='PASS',baseline='0.6.9-cp038, 2026-11-27 18:27:03',assets=assets,reachableADDN=values,embedded97=True,independentShapes=len(nif.shapes),flameActivation='exact CP038',flamePose='CP038 operations/scales, full model visibility, same resource path',preserved='non-flame request/charge/shot/material/shape branches; all other Native files',nativeChanges=changes,runtime='NOT_LAUNCHED; restoration visible in-game pending'),indent=2));print('CP038 asset equality, five ADDN branches, independent load and non-flame preservation PASS')

