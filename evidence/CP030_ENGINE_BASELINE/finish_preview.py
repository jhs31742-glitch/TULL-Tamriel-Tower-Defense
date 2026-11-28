from pathlib import Path
import sys,json
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/cp026_python')
from PIL import Image,ImageDraw
e=Path(__file__).parent;out=e/'AURA_REVIEW/PREVIEW';frames=[]
for p in sorted(out.glob('frame_*.png')):
 im=Image.open(p).convert('RGB');draw=ImageDraw.Draw(im);draw.rectangle((0,0,600,28),fill=(12,16,20));draw.text((12,9),'TTTD ENGINEERING AURA / OFFLINE MOTION REVIEW',fill=(230,230,230));frames.append(im)
assert len(frames)==24
frames[0].save(out/'MAINTENANCE_AURA_CP030_REVIEW.gif',save_all=True,append_images=frames[1:],duration=85,loop=0,optimize=False)
frames[8].save(out/'MAINTENANCE_AURA_CP030_REVIEW.png')
print(out/'MAINTENANCE_AURA_CP030_REVIEW.gif')
