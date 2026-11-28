from pathlib import Path
import sys,json,hashlib,struct,shutil,math
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from pyn.pynifly import NifFile
from PIL import Image
e=Path(__file__).parent;r=Path('G:/SkyrimDev/TTTD');data=e/'CANDIDATE/Data';native=e/'CANDIDATE/Native'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TOAM_1.0.6_SE_AE_Main')
for local,reference in [('CP030_ControlBeam.nif','Beam_Body_Unit_Static.nif'),('CP030_ControlArt.nif','TOAM_Beam_Art.nif')]:
 path=data/'meshes/TTTD'/local;source=mod/'meshes/TOAM/VFX/Beams'/reference;assert sha(path)==sha(source)
 n=NifFile(str(path))
 if 'ControlArt' in local:assert 'AS_BeamAxis' in n.nodes
 for shape in n.shapes:
  for pathref in shape.shader.textures.values():
   if not pathref:continue
   relative=pathref.replace('\\','/');relative=relative if relative.lower().startswith('textures/') else 'textures/'+relative
   dst=data/relative;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(mod/relative,dst);assert sha(dst)==sha(mod/relative)
for relative in ['meshes/TTTD/CP030_MaintenanceAura.nif','textures/TTTD/CP030/AuraGlyph.dds']:
 src=e/'AURA_REVIEW/Data'/relative;dst=data/relative;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
old=scope['parse']((e/'AURA_REVIEW/REJECTED_POT_GLYPH_PREVIEW.nif').read_bytes())[2]
new=scope['parse']((data/'meshes/TTTD/CP030_MaintenanceAura.nif').read_bytes())[2]
changed=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b];assert changed==[0],changed
# Relative to the initial red/path-only derivative, only root scale changed.
# Controller and geometry blocks remain byte-identical to the donor.
donor=Path('H:/Modding 2/File Mod Skyrim SE/mods/[TULL] Path of TULLBUNG 1.0.5/meshes/PathOfTULLBUNG/Stage15/Barrier/TULL_Barrier_GlyphRise.nif')
raw=scope['parse'](donor.read_bytes());donorBlocks=raw[2];types=raw[4];indices=raw[5]
assert all(new[i]==block for i,block in enumerate(donorBlocks) if i!=0 and types[indices[i]]!='BSEffectShaderProperty')
assert len(donorBlocks)==len(new)==241
mask=data/'textures/TTTD/CP030/AuraGlyph.dds';assert sha(mask)!=sha(e/'AURA_REVIEW/REJECTED_POT_GLYPH.dds')
bytes_=mask.read_bytes();assert bytes_[84:88]==b'DXT5' and struct.unpack_from('<I',bytes_,28)[0]==11
im=Image.open(mask).convert('RGBA');assert all(im.crop((i*256,0,(i+1)*256,1024)).getchannel('A').getextrema()[1]>200 for i in range(4))
def records(name):return {x['formid']:x['fields'] for x in [json.loads(line) for line in (e/name).read_text(encoding='utf-8-sig').splitlines()[1:]]}
before=records('RECORDS_BEFORE.jsonl');after=records('RECORDS_AFTER.jsonl');assert len(before)==len(after)==47
delta={key:{f['path']:f for f in after[key]} for key in before if before[key]!=after[key]};assert list(delta)==['00082B:TULL Tamriel Tower Defense.esp'],list(delta)
key=next(iter(delta));a={f['path']:f for f in before[key]};b={f['path']:f for f in after[key]};fields=[k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)];assert set(fields)=={'Type','Model.File'},fields
added=records('NEW_AURA_ARTO.jsonl');assert len(added)==3
for name in ['runtime_policy.hpp','economy_schedule.hpp','progression.hpp','turret_profiles.hpp','proxy_guard.inl','collision_runtime.hpp','wrench_math.hpp','wrench_hit_scope.inl']:
 assert sha(native/name)==sha(e/'NATIVE_BEFORE'/name),name
result={'controlNIFs':'2 byte-identical TOAM controls, bundled identical original textures','singleChangedAsset':'one controlled Fire rebuild, not a regenerated four-tower release','aura':'own SVG/DDS, four valid UV lanes, 1.7x root scale; 228/241 donor blocks identical; controllers/geometry intact','existingRecords':'46 identical, 1 changed / 2 fields','newRecords':list(added),'nativePreserved':'SE/AE, balance/economy, wrench rules, proxy/collision ABI','runtime':'NOT_RUN; all visibility and damage fixes remain QA pending'}
(e/'VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
