from pathlib import Path
import sys,shutil,hashlib,json,re,subprocess
from collections import Counter
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;e.mkdir(exist_ok=True);mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre={str(p):sha(p) for p in list((r/'Source/Native').iterdir())+list(mod.rglob('*')) if p.is_file()};(e/'PROTECTED_PRE_HASHES.json').write_text(json.dumps(pre,indent=2))
log=e/'USER_CP038_TEST.log';shutil.copy2(Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log'),log);lines=log.read_text(encoding='utf-8').splitlines();events=Counter();charge=[]
for line in lines:
 for token in ['ART_REQUEST','ART_EFFECT','ART_FIRST_POSE','ART_TIMEOUT','ART_POSE_TIMEOUT','ART_MATERIAL_PRIVATE_REJECT','ART_MATERIAL_PRIVATE_READY','DEPLOY_IMPACT','MORTAR_INITIAL_TRAVEL']:
  if token in line:events[token]+=1
 if re.search(r'ART_(?:REQUEST|FIRST_POSE).*slot=2[789]\b',line):charge.append(line)
(e/'LOG_ANALYSIS.json').write_text(json.dumps(dict(events=events,charge=charge),indent=2),encoding='utf-8');print('EVENTS',dict(events));print('CHARGE',len(charge),'examples',charge[:3])
sys.path.insert(0,str(r/'.work/video_deps'));import imageio_ffmpeg
from PIL import Image,ImageDraw
video=Path('E:/새 폴더/Captures/Skyrim Special Edition 2026-11-27 18-21-00.mp4');reader=imageio_ffmpeg.read_frames(str(video));metadata=next(reader);reader.close();(e/'VIDEO_METADATA.json').write_text(json.dumps(metadata,indent=2));print('VIDEO',metadata)
folder=e/'FRAMES';folder.mkdir(exist_ok=True);subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-v','error','-i',str(video),'-vf','fps=1/4,scale=480:-1','-q:v','3',str(folder/'%03d.jpg')],check=True)
files=sorted(folder.glob('*.jpg'));sheet=Image.new('RGB',(1920,294*((len(files)+3)//4)),(20,20,20));draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):x=i%4*480;y=i//4*294;sheet.paste(Image.open(p),(x,y+24));draw.text((x+5,y+4),f'{i*4+2}s approx',fill='white')
sheet.save(e/'OVERVIEW.jpg');print('SAMPLES',len(files))
sys.path.insert(0,'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly');from pyn.pynifly import NifFile
for rel in ['Weapons/TTTD_Wrench.nif','Towers/TTTD_LongRange.nif','Towers/TTTD_Heavy.nif']:
 n=NifFile(str(r/'assets/Data/meshes/TTTD'/rel));print(rel,[s.name for s in n.shapes]);print('MUZZLE',[(x.name,tuple(x.transform.translation)) for x in n.nodes.values() if x.name.startswith('HTMuzzle')])
