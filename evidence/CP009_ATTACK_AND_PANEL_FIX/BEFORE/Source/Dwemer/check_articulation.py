"""Rigid geometry sweep of editable source. No physics/game-runtime claim."""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP005_ART_FIDELITY'
results=[]
for kind in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['Rapid','Heavy','LongRange','Howitzer']):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Source/Dwemer'/('DW_'+kind+'.blend')))
    fixed=[];moving=[]
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or not ob.parent:continue
        ob.data.calc_loop_triangles();item=(ob.name,[ob.matrix_world@v.co for v in ob.data.vertices],[tuple(t.vertices)for t in ob.data.loop_triangles])
        (moving if ob.parent.name in ('HTPitch','HTRecoil','HTBarrelSpin')else fixed).append(item)
    def tree(items,xf=None):
        verts=[];tris=[];names=[]
        for name,points,faces in items:
            off=len(verts);verts.extend((xf@p if xf else p)for p in points);tris.extend(tuple(i+off for i in t)for t in faces);names.extend([name]*len(faces))
        return BVHTree.FromPolygons(verts,tris,all_triangles=True),names
    ft,fn=tree(fixed);pivot=bpy.data.objects['HTPitch'].matrix_world.translation;angles=[]
    for deg in range(-15,86,5):
        xf=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(deg),4,'X')@Matrix.Translation(-pivot)
        mt,mn=tree(moving,xf);pairs=ft.overlap(mt)
        named=sorted(set((fn[i],mn[j])for i,j in pairs))
        angles.append({'elevation':deg,'intersection_pairs':named})
    results.append({'kind':kind,'angles':angles})
(E/'ARTICULATION_SWEEP.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('ARTICULATION_SWEEP',[(r['kind'],[(a['elevation'],len(a['intersection_pairs']))for a in r['angles']if a['intersection_pairs']])for r in results])
