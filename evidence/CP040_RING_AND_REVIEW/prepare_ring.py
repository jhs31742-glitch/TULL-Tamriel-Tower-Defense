from pathlib import Path
import sys,shutil,json,hashlib,subprocess,struct
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(mod).as_posix():sha(p) for p in mod.rglob('*') if p.is_file()},indent=2));shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copy2(mod/'TULL Tamriel Tower Defense.esp',e/'ESP_BEFORE.esp')
 profile=Path('H:/Modding 2/File Mod Skyrim SE/profiles/TuLED (SL)');(e/'PROFILE_PRE_HASHES.json').write_text(json.dumps({str(profile/p):sha(profile/p) for p in ['modlist.txt','plugins.txt','loadorder.txt']},indent=2))
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope);parse=scope['parse']
src=r/'assets/Data/meshes/TTTD/CP031/Beam.nif';tmp=e/'SERIALIZED_RING.nif';subprocess.run([str(e/'AUTHOR_BUILD/Release/charge_author.exe'),str(src),str(tmp)],check=True)
a=parse(src.read_bytes());b=parse(tmp.read_bytes());assert a[4:]==b[4:] and len(a[2])==len(b[2]);geom=[i for i,k in enumerate(a[5]) if a[4][k]=='BSTriShape'];assert len(geom)==4
# Existing shape block references remain anchored to the original identical graph.
blocks=list(a[2]);diffs=[]
for i in range(len(blocks)):
 if blocks[i]!=b[2][i]:diffs.append((i,a[4][a[5][i]]))
for i in geom:blocks[i]=b[2][i];assert len(blocks[i])==len(a[2][i])
header=bytearray(a[0]);dst=e/'CANDIDATE/Data/meshes/TTTD/CP040/ChargeRing.nif';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(bytes(header)+b''.join(blocks)+a[3]);c=parse(dst.read_bytes());assert c[0]==a[0] and c[3:]==a[3:] and all(c[2][i]==a[2][i] for i in range(len(blocks)) if i not in geom)
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
x=NifFile(str(src));y=NifFile(str(dst));report=[]
for old,new in zip(x.shapes,y.shapes):
 assert old.name==new.name and old.tris==new.tris and old.uvs==new.uvs and old.shader.textures==new.shader.textures
 assert old.transform==new.transform or tuple(old.transform.translation)==tuple(new.transform.translation)
 report.append(dict(name=new.name,vertices=len(new.verts),triangles=len(new.tris),bounds=[[min(v[k] for v in new.verts),max(v[k] for v in new.verts)] for k in range(3)]))
(e/'ASSET_VERIFICATION.json').write_text(json.dumps(dict(changedBlocks=geom,writerDiffs=diffs,nonGeometryBlocks='byte-identical',headerFooter='byte-identical',topologyUVShaderTransforms='unchanged',sha256=sha(dst),shapes=report),indent=2));print('RAW_GEOMETRY_TRANSPLANT_PASS',geom,diffs)
