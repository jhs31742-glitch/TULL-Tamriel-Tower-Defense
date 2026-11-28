"""Orthographic engineering sheets from actual NIF surfaces, with BVH hidden-line removal.
Run with Blender. No recolored beauty render or triangle-wire overlay is used.
Dimensions are unscaled mesh reference units, not invented physical centimetres.
"""
import sys,math,json
from pathlib import Path
from collections import defaultdict
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
ROOT=Path(r'G:\SkyrimDev\TTTD');OUT=ROOT/'assets/Data/PrismaUI/views/TTTD/images'
E=ROOT/'evidence/CP009_ATTACK_AND_PANEL_FIX'
def matrix(ob):
 x=ob.transform;m=Matrix([[x.rotation[i][j]*x.scale for j in range(3)]for i in range(3)]).to_4x4();m.translation=Vector(x.translation)
 return matrix(ob.parent)@m if ob.parent else m
reports=[]
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
 mesh=NifFile(str(ROOT/'assets/Data/meshes/TTTD/Towers'/('TTTD_'+kind+'.nif')))
 points=[];faces=[];edges=[]
 for shape in mesh.shapes:
  if shape.name.startswith(('HTFlash','HTBuff')):continue
  mat=matrix(shape);weld={};vs=[];indices=[];es=defaultdict(list)
  for v in shape.verts:
   p=mat@Vector(v);key=tuple(round(c,4)for c in p)
   if key not in weld:weld[key]=len(vs);vs.append(p)
   indices.append(weld[key])
  start=len(points);points.extend(vs)
  for tri in shape.tris:
   a,b,c=[indices[i]for i in tri];normal=(vs[b]-vs[a]).cross(vs[c]-vs[a])
   if normal.length_squared<1e-10:continue
   normal.normalize();faces.append((start+a,start+b,start+c))
   for i,j in [(a,b),(b,c),(c,a)]:es[tuple(sorted((i,j)))].append(normal)
  for (a,b),ns in es.items():
   if (vs[a]-vs[b]).length>.35:edges.append((vs[a],vs[b],ns))
 tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
 parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="1100" viewBox="0 0 1100 1100">
 <defs><pattern id="fine" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#66a6ce" stroke-opacity=".09"/></pattern><pattern id="grid" width="100" height="100" patternUnits="userSpaceOnUse"><rect width="100" height="100" fill="url(#fine)"/><path d="M100 0H0V100" fill="none" stroke="#72bbdf" stroke-opacity=".16"/></pattern><marker id="arrow" markerWidth="7" markerHeight="7" refX="3.5" refY="3.5" orient="auto-start-reverse"><path d="M7 0L0 3.5 7 7" fill="none" stroke="#83c4e4"/></marker></defs>
 <rect width="1100" height="1100" fill="#0b2847"/><rect x="22" y="22" width="1056" height="1056" fill="url(#grid)" stroke="#98cce6"/>
 <g fill="#c1e5f4" font-family="monospace"><text x="52" y="64" font-size="24" letter-spacing="3">TULL / ARCANE ENGINEERING</text></g>
 <path d="M42 86H1058M550 100V1000M42 630H1058M42 1002H1058" stroke="#86c9e0" stroke-opacity=".45" fill="none"/>
 ''']
 def txt(x,y,s,size=15):return f'<text x="{x}" y="{y}" fill="#b9daed" font-family="monospace" font-size="{size}">{s}</text>'
 views=[('FRONT ELEVATION',Vector((0,1,0)),Vector((-1,0,0)),Vector((0,0,1)),(65,135,440,405)),('SIDE ELEVATION',Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)),(585,135,440,405)),('PLAN / ROTATING ASSEMBLY',Vector((0,0,1)),Vector((1,0,0)),Vector((0,1,0)),(75,687,415,250))]
 counts=[]
 for label,eye,right,up,(x,y,w,h)in views:
  projected=[(v.dot(right),-v.dot(up))for v in points];xmin=min(p[0]for p in projected);xmax=max(p[0]for p in projected);ymin=min(p[1]for p in projected);ymax=max(p[1]for p in projected)
  scale=min(w/(xmax-xmin),h/(ymax-ymin));cx=(xmin+xmax)/2;cy=(ymin+ymax)/2
  def pt(p):return (x+w/2+(p.dot(right)-cx)*scale,y+h/2+(-p.dot(up)-cy)*scale)
  paths=[]
  for a,b,ns in edges:
   # Creases on back-facing surfaces disappear; BVH removes occluded front faces.
   silhouette=len(ns)==1 or (len(ns)>1 and min(n.dot(eye)for n in ns)<=0<=max(n.dot(eye)for n in ns))
   crease=len(ns)>1 and ns[0].dot(ns[1])<.72
   if not(silhouette or crease)or max(n.dot(eye)for n in ns)<-.02:continue
   visible=[]
   for i in range(5):
    t=(i+.5)/5;p=a.lerp(b,t);origin=p+eye*1000;hit,_,_,distance=tree.ray_cast(origin,-eye,1002)
    visible.append(hit is None or distance>=999.65)
   i=0
   while i<5:
    if not visible[i]:i+=1;continue
    start=i
    while i<5 and visible[i]:i+=1
    p,q=pt(a.lerp(b,start/5)),pt(a.lerp(b,i/5));paths.append(f'M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}')
  counts.append(len(paths));parts.append(f'<path d="{"".join(paths)}" stroke="#c3e6f6" stroke-width="1.05" fill="none" stroke-linecap="round"/>')
  parts.append(txt(x,y-20,label,16))
  # Aligned, measured dimensions; centre lines are independent of the model edges.
  l=x+w/2-(xmax-xmin)*scale/2;r=x+w/2+(xmax-xmin)*scale/2;top=y+h/2-(ymax-ymin)*scale/2;bottom=y+h/2+(ymax-ymin)*scale/2
  parts.append(f'<g fill="none" stroke="#79b6d5" stroke-width=".9"><path d="M{l} {bottom+8}V{bottom+32}M{r} {bottom+8}V{bottom+32}"/><path d="M{l+3} {bottom+24}H{r-3}" marker-start="url(#arrow)" marker-end="url(#arrow)"/><path d="M{x+w/2} {top-8}V{bottom+8}" stroke-dasharray="12 4 2 4" stroke-opacity=".5"/></g>')
  parts.append(txt(round(x+w/2-45),round(bottom+47),f'{xmax-xmin:.1f} REF',13))
  if label=='FRONT ELEVATION':
   parts.append(f'<path d="M{l-16} {top+3}V{bottom-3}" stroke="#79b6d5" marker-start="url(#arrow)" marker-end="url(#arrow)"/>')
   parts.append(f'<text transform="translate({l-24},{y+h/2+35}) rotate(-90)" fill="#b9daed" font-family="monospace" font-size="13">{ymax-ymin:.1f} REF</text>')
 # Assembly legend and schematic inspection notes, separate from the actual geometry views.
 parts.append(txt(585,681,'ASSEMBLY / SERVICE NOTES',17))
 names={'Rapid':['01  THREE-BARREL ROTOR','02  TRUNNION / PITCH DRIVE'], 'Heavy':['01  HEAVY BORE / MUZZLE BRAKE','02  RECOIL SLIDE / PITCH DRIVE'], 'LongRange':['01  FACETED PRECISION BARREL','02  CRYSTAL FOCUS / TRUNNION'], 'Howitzer':['01  HIGH-ANGLE MORTAR TUBE','02  ELEVATION LOCK / TRUNNION']}[kind]
 for i,s in enumerate(names+['03  AZIMUTH GEAR / BEARING','04  RUNIC POWER DISTRIBUTOR','05  DWEMER HOVER RING','06  CRYSTAL LIFT MODULES']):parts.append(txt(585,720+i*32,s,15))
 parts.append('<circle cx="617" cy="949" r="17" stroke="#a6d4eb" fill="none"/><path d="M600 949H634M617 932V966M642 949H680" stroke="#a6d4eb"/><path d="M658 934L678 949 658 964Z" stroke="#a6d4eb" fill="none"/>')
 parts.append(txt(700,953,'ORTHOGRAPHIC / REV B',13));parts.append(txt(52,1034,'TTTD / '+kind.upper(),20));parts.append(txt(52,1061,'MESH REFERENCE UNITS / NOT TO SCALE / DESIGN LOCKED',13));parts.append(txt(808,1035,'DWEMER SERIES',16));parts.append(txt(808,1060,'SHEET 01 / 01',13));parts.append('</svg>')
 (OUT/(kind+'_Blueprint.svg')).write_text(''.join(parts),encoding='utf-8');reports.append({'kind':kind,'views':3,'visible_line_sections':counts,'source':'actual NIF surface BVH occlusion, orthographic','dimensions':'unscaled NIF reference units'});print('SHEET',reports[-1],flush=True)
(E/'BLUEPRINTS.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
