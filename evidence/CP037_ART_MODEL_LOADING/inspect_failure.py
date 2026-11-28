from pathlib import Path
import sys,json,hashlib,re,shutil,subprocess,concurrent.futures,struct
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;e.mkdir(exist_ok=True)
log=e/'USER_CP036_FAIL.log'
if not log.exists():shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),log)
lines=log.read_text(encoding='utf-8').splitlines();summary={}
for event in ['ART_REQUEST','ART_EFFECT','ART_FIRST_POSE','ART_TIMEOUT','ART_POSE_TIMEOUT','BUFF_A_READY']:
 selected=[s for s in lines if event in s];summary[event]={'count':len(selected),'examples':selected[:4]}
paths=[r/'assets/Data/meshes/TTTD/CP031/Beam.nif',r/'assets/Data/meshes/TTTD/CP035/Rapid.nif',r/'assets/Data/meshes/TTTD/CP035/Flame.nif',r/'assets/Data/meshes/TTTD/CP035/Charge.nif'];raws=[]
scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
for p in paths:
 raw=p.read_bytes();head,_,blocks,tail,types,indices=scope['parse'](raw);textures=re.findall(rb'(?:textures[\\/])[^\x00-\x1f]+?\.dds',raw)
 raws.append(dict(path=str(p),sha256=hashlib.sha256(raw).hexdigest(),root=blocks[0].hex(),footer=tail.hex(),textures=[s.decode() for s in textures]))
(e/'FAILURE_ANALYSIS.json').write_text(json.dumps(dict(events=summary,rawModels=raws),indent=2),encoding='utf-8');print(json.dumps(dict(events=summary,paths=[dict(path=x['path'],textures=x['textures'],footer=x['footer']) for x in raws]),indent=2))
sys.path.insert(0,str(r/'.work/video_deps'));import imageio_ffmpeg
from PIL import Image,ImageDraw
def video(name):
 p=Path('E:/새 폴더/Captures')/f'Skyrim Special Edition 2026-11-27 {name}.mp4';reader=imageio_ffmpeg.read_frames(str(p));metadata=next(reader);reader.close();folder=e/name;folder.mkdir(exist_ok=True);(folder/'METADATA.json').write_text(json.dumps(metadata,indent=2))
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-i',str(p),'-vf','fps=1/5,scale=480:-1','-q:v','3',str(folder/'%03d.jpg')],check=True)
 files=sorted(folder.glob('*.jpg'));sheet=Image.new('RGB',(1920,294*((len(files)+3)//4)),(20,20,20));draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(files):x=i%4*480;y=i//4*294;sheet.paste(Image.open(p),(x,y+24));draw.text((x+5,y+4),f'{i*5+2.5}s approx',fill='white')
 sheet.save(folder/'OVERVIEW.jpg');return dict(name=name,metadata=metadata,frames=len(files))
with concurrent.futures.ThreadPoolExecutor(2) as pool:print(list(pool.map(video,['17-00-36','17-05-12'])))
