"""Review-only irregular meteor body. No deployed files changed."""
from pathlib import Path
import math,json
base=Path('G:/SkyrimDev/TTTD/Source/Tools/build_cp026_art_candidates.py').read_text(encoding='utf-8')
exec(base.split('# Rapid:')[0])
data=e/'ART_CANDIDATE_E/Data';mesh=data/'meshes/TTTD';tex=data/'textures/TTTD/CP026'
mesh.mkdir(parents=True,exist_ok=True);tex.mkdir(parents=True,exist_ok=True)
dds('White.dds',4,4,lambda *p:(255,255,255,255));dds('FlatNormal.dds',4,4,lambda *p:(128,128,255,255))
n=new('TTTD_MeteorCore_E.nif')
ellipsoid(n,'Meteor_MoltenInterior',(0,0,0),(.16,.20,.145),(1,.11,.002),1,rings=7,segs=12)
for i in range(11):
 a=i*2.399963;z=1-2*(i+.5)/11;radius=math.sqrt(1-z*z)
 center=(.14*math.cos(a)*radius,.18*math.sin(a)*radius,.14*z)
 ellipsoid(n,f'Meteor_Crust_{i}',center,(.105+.015*math.sin(i),.12,.095),(.055,.022,.009),1,rings=5,segs=7)
finish(n,'TTTD_MeteorCore_E.nif')
(e/'NEW_ASSETS_E.json').write_text(json.dumps(reports,indent=2),encoding='utf-8');print(json.dumps(reports))
