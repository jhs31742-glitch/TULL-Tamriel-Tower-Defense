from pathlib import Path
import sys,subprocess,json,hashlib,struct
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP052_FLAME_AND_SETTINGS';p=e/'CANDIDATE/Data/meshes/TTTD/CP031/Flame.nif';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];a=parse(p.read_bytes());b=parse((e/'Flame_CP051.nif').read_bytes());changed=[i for i in range(len(a[2])) if a[2][i]!=b[2][i]];assert changed==[92,95,115],changed
seen=set();values=[]
def visit(i):
 if i in seen:return
 seen.add(i);typ=a[4][a[5][i]];x=a[2][i]
 if typ=='BSValueNode':values.append(struct.unpack_from('<i',x,len(x)-5)[0])
 if typ in ['BSFadeNode','NiNode','BSValueNode']:
  at=72+4*struct.unpack_from('<I',x,4)[0];n=struct.unpack_from('<I',x,at)[0]
  for c in struct.unpack_from('<'+'I'*n,x,at+4):visit(c)
visit(0);assert 97 in seen and values==[],(seen,values)
audit=r/'evidence/CP048_VISIBLE_VFX_REFINEMENT/BUILD/Release/particle_audit.exe';proc=subprocess.run([str(audit),str(p)],capture_output=True);assert proc.returncode==0;(e/'FLAME_NIF_LOAD.txt').write_bytes(proc.stdout);assert b'18 NiPSysEmitterCtlr flags=72' in proc.stdout and b'26 NiFloatInterpolator value=180' in proc.stdout
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
independent=NifFile(str(p));assert len(independent.nodes)>0
native=r/'Source/Native';allowed={'engine_art_vfx.inl','CMakeLists.txt','plugin.cpp','progression_panel.inl'};deltas=[]
for old in (e/'NATIVE_BEFORE').rglob('*'):
 if old.is_file() and old.read_bytes()!=(native/old.relative_to(e/'NATIVE_BEFORE')).read_bytes():assert old.name in allowed,old;deltas.append(old.name)
s=(native/'engine_art_vfx.inl').read_text();helper=s.split('void flameWorldPose')[1].split('void flameParticleSample')[0];assert '->Update(' not in helper and 'UpdateControllers' not in helper;assert 'UpdateWorldData(&update)' in helper
assert 'if(s.mode==Mode::Flame)flameWorldPose(root,update);else{update.flags.set' in s
assert 'if(s.mode==Mode::Flame){flameWorldPose(root,update);flameParticleSample(s);}else{root->Update(update)' in s
for build in ['native','native-public']:assert '100% tests passed' in (e/f'TEST_{build}.log').read_text(encoding='utf-8-sig')
assert json.loads((e/'UI_TEST.json').read_text())['status']=='PASS'
report=dict(status='PASS',nifChangedBlocks=changed,reachableEmbeddedParticles=97,reachableExternalADDN=values,independentNifNodes=len(independent.nodes),nativeChanges=deltas,flamePose='transform/bounds-only; no controller update or synthetic clock',runtime='NOT_LAUNCHED; particle output and art acceptance unverified')
(e/'VERIFICATION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
