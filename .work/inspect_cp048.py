from pathlib import Path
import sys,json,hashlib,shutil,subprocess,re
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP048_VISIBLE_VFX_REFINEMENT';e.mkdir(exist_ok=True);sys.path.insert(0,str(r/'.work/video_deps'));from PIL import Image,ImageDraw
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
if not (e/'INSTALLED_PRE_HASHES.json').exists():
 (e/'INSTALLED_PRE_HASHES.json').write_text(json.dumps({p.relative_to(m).as_posix():sha(p) for p in m.rglob('*') if p.is_file()},indent=2));shutil.copytree(r/'Source/Native',e/'NATIVE_BEFORE');shutil.copytree(r/'Source/Tools/HologramEditor',e/'EDITOR_BEFORE');shutil.copytree(r/'assets/Data/meshes/TTTD/CP031',e/'MESHES_BEFORE');shutil.copy2(m/'TULL Tamriel Tower Defense.esp',e/'ESP_BEFORE.esp');shutil.copy2(m/'SKSE/Plugins/TTTD_Hologram_Layout.json',e/'LAYOUT_BEFORE.json')
log=Path('C:/Users/jhs31/Documents/My Games/Skyrim Special Edition/SKSE/TTTDNative.log');shutil.copy2(log,e/'USER_CP047.log');text=log.read_text(encoding='utf-8');events=['HOLO_REQUEST','HOLO_FIRST_POSE','HOLO_TIMEOUT','HOLO_SURFACE_REJECT','ART_REQUEST','ART_FIRST_POSE','ART_TIMEOUT','CHARGE_RING_POSE','ART_MATERIAL_PRIVATE_REJECT']
print('LOG',len(text.splitlines()),{k:text.count(k) for k in events});print('\n'.join(x for x in text.splitlines() if any(k in x for k in ['CHARGE_RING_POSE','HOLO_LAYOUT_ACCEPT','HOLO_FIRST_POSE']))[:3800])
ff=r/'.work/video_deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe'
for key,name in [('A','Skyrim Special Edition 2026-11-28 12-56-53.mp4'),('B','Skyrim Special Edition 2026-11-28 12-57-33.mp4')]:
 p=Path('E:/새 폴더/Captures')/name;res=subprocess.run([str(ff),'-hide_banner','-i',str(p)],capture_output=True);msg=res.stderr.decode('utf-8',errors='replace');duration=re.search(r'Duration: (\d+):(\d+):([\d.]+)',msg);h,mi,s=map(float,duration.groups());length=h*3600+mi*60+s;print(key,length)
 out=e/f'VIDEO_{key}';out.mkdir(exist_ok=True);res=subprocess.run([str(ff),'-hide_banner','-loglevel','error','-i',str(p),'-vf','fps=1/5,scale=640:-1','-q:v','3',str(out/'%03d.jpg')],capture_output=True);assert res.returncode==0,res.stderr
 files=sorted(out.glob('*.jpg'));cols=3;rows=(len(files)+cols-1)//cols;sheet=Image.new('RGB',(640*cols,380*rows),(15,15,15));draw=ImageDraw.Draw(sheet)
 for i,f in enumerate(files):
  im=Image.open(f);x=(i%cols)*640;y=(i//cols)*380;sheet.paste(im,(x,y));draw.text((x+8,y+360),f'{key} ~{2.5+i*5:.1f}s',fill='white')
 sheet.save(e/f'CONTACT_{key}.jpg')
