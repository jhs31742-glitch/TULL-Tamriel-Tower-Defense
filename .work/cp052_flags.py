from pathlib import Path
import struct
r=Path('G:/SkyrimDev/TTTD');scope={};exec((r/'Source/Tools/recover_cp022_vfx.py').read_text().split('reports=[]')[0],scope)
for name in ['meshes/TTTD/CP031/Flame.nif','meshes/TTTD/CP031/Meteor.nif','meshes/TTTD/CP051/FlameMaster.nif']:
 a=scope['parse']((r/'assets/Data'/name).read_bytes());print(name)
 for i,b in enumerate(a[2]):
  t=a[4][a[5][i]]
  if t in ['BSXFlags','BSValueNode','NiStringExtraData','BSMasterParticleSystem']:print(i,t,b.hex())
