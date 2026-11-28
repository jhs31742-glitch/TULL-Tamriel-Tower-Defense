from pathlib import Path
import sys,struct,json,re,hashlib
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
sys.path.insert(0,r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
from PIL import Image,ImageDraw
out=Path(__file__).parent
scope={};exec(Path('G:/SkyrimDev/TTTD/Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
paths=[
Path('H:/Modding 2/File Mod Skyrim SE/mods/TOAM_1.0.6_SE_AE_Main/meshes/TOAM/VFX/Beams/Beam_Body_Unit_Static.nif'),
Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV/meshes/TTTD/TTTD_Bullet.nif'),
Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV/meshes/TTTD/CP026_Fire.nif'),
Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV/meshes/TTTD/CP026_Rapid.nif')]
rows=[]
for path in paths:
 raw=path.read_bytes();head,offset,blocks,tail,types,indices=scope['parse'](raw)
 rows.append({'path':str(path),'length':len(raw),'header_hex':raw[:100].hex(),'footer_hex':tail.hex(),'types':types,'blocks':[{'id':i,'type':types[indices[i]],'length':len(block),'hex':block.hex() if len(block)<500 else block[:100].hex()} for i,block in enumerate(blocks)]})
(out/'NIF_BINARY_COMPARE.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
im=Image.open('I:/꿀캠/Honeycam 2026-10-21 18-19-17.webp'); count=im.n_frames
sheet=Image.new('RGB',(im.width*5,im.height+30),(20,20,20));draw=ImageDraw.Draw(sheet)
for j,index in enumerate([int((count-1)*f/4) for f in range(5)]):
 im.seek(index);sheet.paste(im.convert('RGB'),(j*im.width,30));draw.text((j*im.width+8,8),f'frame {index}',fill='white')
sheet.save(out/'REFERENCE_ANIMATION_FRAMES.jpg')
log=(out/'TTTDNative_USER_2259.log').read_text(encoding='utf-8-sig')
samples=[]
for line in log.splitlines():
 if 'SHOT_OBSERVATION' not in line:continue
 m=re.search(r'kind=(\d).*?target=(\w+) hpBefore=([-\d.]+) hpAfter=([-\d.]+)',line)
 if m:samples.append({'kind':int(m[1]),'target':m[2],'before':float(m[3]),'after':float(m[4]),'line':line})
summary={'animation_frames':count,'samples':{str(kind):{'total':sum(x['kind']==kind for x in samples),'unchanged':sum(x['kind']==kind and x['before']==x['after'] for x in samples),'decreased':sum(x['kind']==kind and x['before']>x['after'] for x in samples),'increased':sum(x['kind']==kind and x['before']<x['after'] for x in samples)} for kind in range(4)},'attribution':'0.5s samples do not prove per-shot hit, miss, or cause','vfx_resource':list(dict.fromkeys(re.findall(r'asset=(\d).*?osReadable=(\w+) resourceReadable=(\w+).*?demandError=(\d+) root=(\w+)',log))),'noProductionChanges':True}
(out/'LOG_REVIEW.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
for row in rows:print(Path(row['path']).name,row['length'],row['footer_hex'],[(b['type'],b['length']) for b in row['blocks'][:4]])
