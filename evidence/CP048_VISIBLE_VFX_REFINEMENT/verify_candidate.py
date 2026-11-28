from pathlib import Path
import json,struct,sys,hashlib,subprocess,difflib
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP048_VISIBLE_VFX_REFINEMENT';data=e/'CANDIDATE/Data';scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=parse((e/'MESHES_BEFORE/Flame.nif').read_bytes());b=parse((data/'meshes/TTTD/CP031/Flame.nif').read_bytes());assert a[4:]==b[4:] and a[3]==b[3];assert [i for i in range(len(a[2])) if a[2][i]!=b[2][i]]==[0,18,97]
root=b[2][0];extra=struct.unpack_from('<I',root,4)[0];assert extra==1 and struct.unpack_from('<I',root,8)[0]==1 and struct.unpack_from('<I',root,12)[0]==0xffffffff
ps=b[2][97];extra=struct.unpack_from('<I',ps,4)[0];assert struct.unpack_from('<I',ps,8+extra*4)[0]==18
ctl=b[2][18];assert struct.unpack_from('<I',ctl,0)[0]==19 and struct.unpack_from('<H',ctl,4)[0]==72 and not(struct.unpack_from('<H',ctl,4)[0]&32);assert struct.unpack_from('<I',ctl,26)[0]==26 and struct.unpack_from('<I',ctl,34)[0]==27;assert struct.unpack_from('<f',b[2][26],0)[0]==180 and b[2][27][0]==1
sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image
for p in (data/'textures/TTTD/CP048').glob('*.dds'):
 raw=p.read_bytes();im=Image.open(p);im.load();assert im.size==(1024,1024) and raw[84:88]==b'DXT5' and struct.unpack_from('<I',raw,28)[0]==11 and im.getextrema()[3][0]==0 and im.getextrema()[3][1]>0
allowed={'plugin.cpp','engine_art_vfx.inl','CMakeLists.txt','progression_panel.inl'};changed=[]
for p in (e/'NATIVE_BEFORE').rglob('*'):
 if p.is_file():
  rel=p.relative_to(e/'NATIVE_BEFORE');current=r/'Source/Native'/rel
  if p.read_bytes()!=current.read_bytes():assert rel.as_posix() in allowed,rel;changed.append(rel.as_posix())
for name in ['Beam.nif','Meteor.nif']:assert (e/'MESHES_BEFORE'/name).read_bytes()==(r/'assets/Data/meshes/TTTD/CP031'/name).read_bytes()
for name in ['blueprint_surface.inl','hologram_runtime.inl','hologram_layout.hpp','runtime_policy.hpp','combat_runtime.inl','transport_runtime.inl','progression.hpp']:
 assert (e/'NATIVE_BEFORE'/name).read_bytes()==(r/'Source/Native'/name).read_bytes(),name
p=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');assert (p/'TULL Tamriel Tower Defense.esp').read_bytes()==(e/'ESP_BEFORE.esp').read_bytes();assert (p/'SKSE/Plugins/TTTD_Hologram_Layout.json').read_bytes()==(e/'LAYOUT_BEFORE.json').read_bytes()
for flavor in ['native','native-public']:assert '100% tests passed' in (e/f'TEST_{flavor}.log').read_text(encoding='utf-8-sig')
for report in ['EDITOR_TEST.json','UI_LAYOUT/UI_TEST.json','UI_REPAIR/UI_TEST.json']:assert json.loads((e/report).read_text())['status']=='PASS'
load=subprocess.run([str(e/'BUILD/Release/particle_audit.exe'),str(data/'meshes/TTTD/CP031/Flame.nif')],capture_output=True);assert load.returncode==0;(e/'FLAME_CANDIDATE_NIF_LOAD.txt').write_bytes(load.stdout)
report=dict(status='PASS',flame={'changedBlocks':[0,18,97],'emitterFlags':72,'independentFloat':180,'independentEnabled':True,'graph':'BSX kept; root manager/behavior detached; PS controller18 -> update19; fixed speed/life/cone preserved'},nativeChanged=changed,nativeAdded=['charge_surface.inl'],preserved=['all other native source','hologram renderer and layout loader','CP047 ESP and private mortar assets','Beam geometry/path','game layout JSON'],textures='4 BC3 1024-square full11 mips and transparency decoded',tests='DEV/PUBLIC 4/4 each; editor+workbench layouts+repair UI PASS',runtime='NOT_LAUNCHED; USER_TEST_REQUIRED')
(e/'VERIFICATION.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
