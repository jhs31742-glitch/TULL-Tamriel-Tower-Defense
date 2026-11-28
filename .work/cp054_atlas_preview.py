from pathlib import Path
import sys
sys.path.insert(0,'G:/SkyrimDev/TTTD/.work/video_deps');from PIL import Image
im=Image.open('G:/SkyrimDev/TTTD/assets/Data/textures/TTTD/CP038/fxfireanim04loop.dds').convert('RGBA');im.thumbnail((1024,512));im.save('G:/SkyrimDev/TTTD/evidence/CP054_FG_VISIBLE_FLAME/SOURCE_ATLAS.png')
