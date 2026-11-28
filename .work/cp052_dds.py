from pathlib import Path
import sys
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps');from PIL import Image
r=Path('G:/SkyrimDev/TTTD/assets/Data/textures')
for p in [r/'TTTD/CP051/FireFlipbook.dds',r/'TTTD/CP051/FireGradient.dds',r/'TTTD/CP047/mx_fireanim04loop.dds']:
 if p.exists():
  im=Image.open(p).convert('RGBA');print(p.name,im.size,im.getextrema(),[im.getpixel((im.width//2,y)) for y in [0,im.height//2,im.height-1]])
