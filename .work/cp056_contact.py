from pathlib import Path
import sys
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps');from PIL import Image,ImageDraw
p=Path('G:/SkyrimDev/TTTD/evidence/CP056_FG_FRAME_STABILITY');out=Image.new('RGB',(1200,390),(20,20,20));d=ImageDraw.Draw(out)
for y,view in enumerate(['SIDE','OBLIQUE']):
 for x,t in enumerate(['0_16','0_45','0_8','1_15']):
  im=Image.open(p/f'FG_{view}_{t}.png').convert('RGB');im.thumbnail((300,168));out.paste(im,(x*300,y*195+20));d.text((x*300+8,y*195+4),view+' '+t.replace('_','.')+'s',fill='white')
out.save(p/'FG_MOTION_CONTACT.png')

