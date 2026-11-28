import bpy,numpy as np
from pathlib import Path
p=Path(r'G:\SkyrimDev\TTTD\evidence\CP010_MID_AUDIT\VIDEO');files=sorted(p.glob('frame_*.jpg'));board=np.ones((4*225,4*400,4),dtype=np.float32);board[:,:,:3]=.018
for i,f in enumerate(files):
 image=bpy.data.images.load(str(f),check_existing=False);image.scale(400,225);a=np.empty(400*225*4,dtype=np.float32);image.pixels.foreach_get(a);a=a.reshape((225,400,4));col=i%4;row=3-i//4;board[row*225:(row+1)*225,col*400:(col+1)*400]=a
out=bpy.data.images.new('ContactSheet',1600,900);out.pixels.foreach_set(board.ravel());out.filepath_raw=str(p/'CONTACT_SHEET.png');out.file_format='PNG';out.save()
