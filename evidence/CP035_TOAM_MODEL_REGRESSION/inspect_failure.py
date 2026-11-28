from pathlib import Path
import sys,json,re,hashlib,subprocess
from collections import Counter
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent
sys.path.insert(0,str(r/'.work/video_deps'))
from PIL import Image,ImageDraw
import imageio_ffmpeg
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
paths=[r/'assets/Data/meshes/TTTD/CP034/Rapid.nif',r/'assets/Data/meshes/TTTD/CP031/Beam.nif',r/'assets/Data/meshes/TTTD/CP031/Aura.nif',Path('H:/Modding 2/File Mod Skyrim SE/mods/TOAM_1.0.6_SE_AE_Main/meshes/TOAM/Arcana/VFX/Arcana_Beam.nif')]
rows=[]
for p in paths:
 raw=p.read_bytes();head,_,blocks,tail,types,indices=scope['parse'](raw)
 rows.append(dict(path=str(p),bytes=len(raw),types=Counter(types[i] for i in indices),header=head.hex(),root=blocks[0].hex(),sha256=hashlib.sha256(raw).hexdigest()))
log=(e/'USER_CP034_FAIL.log').read_text(encoding='utf-8');summary={}
for token in ['ART_REQUEST','ART_EFFECT','ART_FIRST_POSE','ART_TIMEOUT','ART_POSE_TIMEOUT']:
 found=[line for line in log.splitlines() if token in line];summary[token]=dict(count=len(found),models=Counter(re.search(r'model=([^ ]+)',line)[1] if 'model=' in line else 'not_logged' for line in found))
(e/'FAILURE_ANALYSIS.json').write_text(json.dumps(dict(models=rows,events=summary),indent=2),encoding='utf-8')
video=Path(r'E:/새 폴더/Captures/Skyrim Special Edition 2026-11-27 13-44-39.mp4')
reader=imageio_ffmpeg.read_frames(str(video));metadata=next(reader);reader.close();print(metadata)
frames=e/'FRAMES';frames.mkdir(exist_ok=True)
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-i',str(video),'-vf','fps=1/8,scale=480:-1','-q:v','3',str(frames/'%03d.jpg')],check=True)
files=sorted(frames.glob('*.jpg'));sheet=Image.new('RGB',(1920,294*((len(files)+3)//4)),(20,20,20));draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):x=i%4*480;y=i//4*294;sheet.paste(Image.open(p),(x,y+24));draw.text((x+5,y+4),f'{i*8+4}s approx',fill='white')
sheet.save(e/'VIDEO_OVERVIEW.jpg');print(json.dumps(dict(models=[{k:v for k,v in x.items() if k not in ('header','root')} for x in rows],events=summary),indent=2))
