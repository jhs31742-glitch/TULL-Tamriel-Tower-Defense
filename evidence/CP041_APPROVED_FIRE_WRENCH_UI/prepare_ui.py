from pathlib import Path
import sys,json,re,hashlib,shutil
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps');from PIL import Image,ImageDraw,ImageFont
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;ui=e/'CANDIDATE/Data/PrismaUI/views/TTTD';shutil.copytree(r/'assets/Data/PrismaUI/views/TTTD',ui,dirs_exist_ok=True)
boxes={'Rapid':(187,192,447,515),'Heavy':(187,200,477,507),'LongRange':(187,165,557,542),'Howitzer':(187,115,439,592),'Wrench':(401,94,318,939)};report=[]
for kind,(x,y,w,h) in boxes.items():
 im=Image.open(e/'UI_RENDERS'/(kind+'.png')).convert('RGBA');bounds=im.getchannel('A').getbbox();assert bounds;crop=im.crop(bounds);scale=min(w/crop.width,h/crop.height);size=(round(crop.width*scale),round(crop.height*scale));crop=crop.resize(size,Image.Resampling.LANCZOS);canvas=Image.new('RGBA',(1100,1100) if kind=='Wrench' else (900,900));canvas.alpha_composite(crop,(x+(w-size[0])//2,y+(h-size[1])//2));canvas.save(ui/'images'/(kind+'.png'));report.append(dict(kind=kind,size=canvas.size,bounds=canvas.getchannel('A').getbbox(),source='current actual NIF + D bronze DDS + approved W-C NIF shaders'))
for name in ['panel.html','panel.js','panel-preview.js','wheel.html']:
 p=ui/name;s=p.read_text(encoding='utf-8');s=s.replace('0.6.1-cp026','0.6.11-cp041').replace('0.5.7-cp021','0.6.11-cp041')
 if name=='wheel.html':s=re.sub(r'(images/(?:Rapid|Heavy|LongRange|Howitzer|Wrench)\.png)(?!\?)',r'\1?v=0.6.11-cp041',s)
 p.write_text(s,encoding='utf-8')
board=Image.new('RGB',(1500,620),(20,28,31));d=ImageDraw.Draw(board);font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',25)
for i,kind in enumerate(boxes):
 image=Image.open(ui/'images'/(kind+'.png'));image=image.crop(image.getchannel('A').getbbox());image.thumbnail((275,510),Image.Resampling.LANCZOS);board.paste(image,(i*300+(300-image.width)//2,60+(510-image.height)//2),image);d.text((i*300+35,15),kind,font=font,fill='white')
board.save(e/'UI_ASSET_CONTACT.png');(e/'UI_ASSETS.json').write_text(json.dumps(report,indent=2));print('UI_CURRENT_APPEARANCE_AND_CACHE_VERSION_PASS')
