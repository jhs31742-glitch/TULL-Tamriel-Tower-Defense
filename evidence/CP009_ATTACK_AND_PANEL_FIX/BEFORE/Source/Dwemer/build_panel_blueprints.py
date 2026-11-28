"""Actual NIF feature edges projected to a lightweight SVG engineering drawing.
Run using Blender's Python for the existing PyNifly/mathutils environment.
No concept image synthesis or guessed silhouette: body transforms are the installed mesh transforms.
"""
import sys,math,json
from pathlib import Path
from collections import defaultdict
from mathutils import Matrix,Vector
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
ROOT=Path(r'G:\SkyrimDev\TTTD');OUT=ROOT/'assets/Data/PrismaUI/views/TTTD/images'
def matrix(ob):
    x=ob.transform;m=Matrix([[x.rotation[i][j]*x.scale for j in range(3)]for i in range(3)]).to_4x4()
    m.translation=Vector(x.translation)
    return matrix(ob.parent)@m if ob.parent else m
eye=Vector((3.1,5,2.3)).normalized();right=Vector((-eye.y,eye.x,0)).normalized();up=eye.cross(right).normalized()
reports=[]
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
    mesh=NifFile(str(ROOT/'assets/Data/meshes/TTTD/Towers'/('TTTD_'+kind+'.nif')));segments=[];bounds=[]
    for shape in mesh.shapes:
        if shape.name.startswith(('HTFlash','HTBuff')):continue
        mat=matrix(shape);verts=[mat@Vector(v) for v in shape.verts];tris=shape.tris
        # Quantization welds split UV / material seams before feature-edge detection.
        coords={};indices=[];points=[]
        for v in verts:
            key=tuple(round(c,4)for c in v)
            if key not in coords:coords[key]=len(points);points.append(v)
            indices.append(coords[key])
        edges=defaultdict(list)
        for tri in tris:
            a,b,c=[indices[i]for i in tri];normal=(points[b]-points[a]).cross(points[c]-points[a])
            if normal.length_squared<1e-10:continue
            normal.normalize()
            for i,j in [(a,b),(b,c),(c,a)]:edges[tuple(sorted((i,j)))].append(normal)
        projected=[(v.dot(right),-v.dot(up))for v in points];bounds.extend(projected)
        for (a,b),normals in edges.items():
            silhouette=len(normals)==1 or (len(normals)>1 and normals[0].dot(eye)*normals[1].dot(eye)<0)
            crease=len(normals)>1 and normals[0].dot(normals[1])<.67
            if silhouette or crease:
                p,q=projected[a],projected[b]
                if math.dist(p,q)>.18:segments.append((p,q,silhouette))
    xmin=min(v[0]for v in bounds);xmax=max(v[0]for v in bounds);ymin=min(v[1]for v in bounds);ymax=max(v[1]for v in bounds)
    scale=min(660/(xmax-xmin),640/(ymax-ymin));cx=(xmin+xmax)/2;cy=(ymin+ymax)/2
    def pt(p):return (450+(p[0]-cx)*scale,450+(p[1]-cy)*scale)
    paths=[[],[]]
    for p,q,strong in segments:
        a,b=pt(p),pt(q);paths[int(strong)].append(f'M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}')
    text=f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900">
<defs><pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="#73cdec" stroke-opacity=".11"/></pattern></defs>
<rect x="30" y="30" width="840" height="840" rx="5" fill="#082a3a" fill-opacity=".78" stroke="#73cdec" stroke-opacity=".4"/>
<rect x="30" y="30" width="840" height="840" fill="url(#grid)"/>
<g fill="none" stroke="#64bad7" stroke-width=".9" stroke-opacity=".3"><path d="{''.join(paths[0])}"/></g>
<g fill="none" stroke="#a4edff" stroke-width="1.25" stroke-opacity=".65"><path d="{''.join(paths[1])}"/></g>
<g stroke="#83d5ed" stroke-opacity=".65" fill="none"><path d="M95 770H805M105 755V785M795 755V785M95 105V740M80 115H110M80 730H110"/><path d="M430 450H470M450 430V470" stroke-dasharray="3 5"/></g>
<g fill="#a9ddec" font-family="monospace" font-size="16" letter-spacing="3"><text x="65" y="75">TTTD / {kind.upper()}</text><text x="65" y="825">ARCANE AUTOMATON / SCHEMATIC</text><text x="700" y="825">REV A</text></g></svg>'''
    (OUT/(kind+'_Blueprint.svg')).write_text(text,encoding='utf-8');reports.append({'kind':kind,'edges':len(segments),'source':'actual NIF'})
(ROOT/'evidence/CP007_PROGRESS_AND_FOUR_SPELLS/BLUEPRINTS.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print('BLUEPRINTS_COMPLETE',reports)
