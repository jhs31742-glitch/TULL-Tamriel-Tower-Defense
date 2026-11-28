from pathlib import Path
import json,sys,re,shutil,subprocess
from collections import Counter
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;e.mkdir(exist_ok=True);log=e/'USER_CP037_TEST.log'
if not log.exists():shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),log)
lines=log.read_text(encoding='utf-8').splitlines();events=Counter();shots={};materials=[];current=None
for line in lines:
 for token in ['ART_REQUEST','ART_EFFECT','ART_FIRST_POSE','ART_TIMEOUT','ART_POSE_TIMEOUT','ART_MATERIAL_PRIVATE_READY','ART_MATERIAL_PRIVATE_REJECT']:
  if token in line:events[token]+=1
 if 'ART_FIRST_POSE' in line:current=re.search(r'slot=(\d+)',line)[1]
 if 'ART_MATERIAL_PRIVATE' in line:materials.append(line)
 if 'SHOT_BEGIN' in line:
  ident=re.search(r'id=(\d+)',line)[1];kind=re.search(r'kind=(\d+)',line)[1]
  if kind=='3':shots[ident]=dict(begin=line,events=[])
 match=re.search(r'SHOT_(?:MOVE|GONE|CONTACT|END) id=(\d+)',line)
 if match and match[1] in shots:shots[match[1]]['events'].append(line)
transports=[x for x in lines if 'TRANSPORT_READY' in x and 'kind=3' in x]
(e/'LOG_ANALYSIS.json').write_text(json.dumps(dict(events=events,mortarShots=shots,mortarTransport=transports,materials=materials),indent=2),encoding='utf-8');print('EVENTS',events);print('MORTAR',len(shots));print('\n'.join(transports[:8]));print('\n'.join(v['begin'] for v in list(shots.values())[:5]))
sys.path.insert(0,str(r/'.work/video_deps'));import imageio_ffmpeg
from PIL import Image,ImageDraw
video=Path('E:/새 폴더/Captures/Skyrim Special Edition 2026-11-27 17-28-38.mp4');reader=imageio_ffmpeg.read_frames(str(video));metadata=next(reader);reader.close();(e/'VIDEO_METADATA.json').write_text(json.dumps(metadata,indent=2));print('VIDEO',metadata)
folder=e/'FRAMES';folder.mkdir(exist_ok=True);subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-i',str(video),'-vf','fps=1/5,scale=480:-1','-q:v','3',str(folder/'%03d.jpg')],check=True)
files=sorted(folder.glob('*.jpg'));sheet=Image.new('RGB',(1920,294*((len(files)+3)//4)),(20,20,20));draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):x=i%4*480;y=i//4*294;sheet.paste(Image.open(p),(x,y+24));draw.text((x+5,y+4),f'{i*5+2.5}s approx',fill='white')
sheet.save(e/'OVERVIEW.jpg');print('SAMPLED',len(files))
