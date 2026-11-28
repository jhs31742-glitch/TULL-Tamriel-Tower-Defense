from pathlib import Path
import struct
r=Path('G:/SkyrimDev/TTTD');s={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],s);a=s['parse']((r/'assets/Data/meshes/TTTD/CP031/Flame.nif').read_bytes())
for i in range(80,91):
 b=a[2][i];extra=struct.unpack_from('<I',b,4)[0];print(i,a[4][a[5][i]],'extra',extra,'controller',struct.unpack_from('<I',b,8+4*extra)[0] if extra<32 else None)
