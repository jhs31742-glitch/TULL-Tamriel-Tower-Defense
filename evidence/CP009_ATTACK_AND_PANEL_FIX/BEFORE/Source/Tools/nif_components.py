import sys,math,json,hashlib
from pathlib import Path
from collections import defaultdict
sys.dont_write_bytecode=True
sys.path.insert(0,r"C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly")
from pyn.pynifly import NifFile
ROOT=Path(r"G:\SkyrimDev\TTTD")
STAGE=ROOT/"evidence/CP002_MESH_RENDER_FIX"
SOURCE=ROOT/"assets/Data/meshes/TTTD/TTTD_HoverTurret.nif"
def components(s):
    verts=list(s.verts);tris=list(s.tris)
    welded={};ids=[]
    for v in verts:
        key=tuple(round(float(c),5) for c in v)
        if key not in welded:welded[key]=len(welded)
        ids.append(welded[key])
    parent=list(range(len(tris)))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[b]=a
    edges=defaultdict(list)
    for ti,tri in enumerate(tris):
        for a,b in zip(tri,(tri[1],tri[2],tri[0])):
            edges[tuple(sorted((ids[a],ids[b])))].append(ti)
    for owners in edges.values():
        for ti in owners[1:]:union(owners[0],ti)
    groups=defaultdict(list)
    for ti in range(len(tris)):groups[find(ti)].append(ti)
    result=[]
    for group in groups.values():
        group_edges=defaultdict(int)
        for ti in group:
            tri=tris[ti]
            for a,b in zip(tri,(tri[1],tri[2],tri[0])):
                group_edges[tuple(sorted((ids[a],ids[b])))]+=1
        closed=all(count==2 for count in group_edges.values())
        ref=verts[tris[group[0]][0]]
        vol=0.
        for ti in group:
            a,b,c=[[verts[vi][q]-ref[q] for q in range(3)] for vi in tris[ti]]
            cross=(b[1]*c[2]-b[2]*c[1],b[2]*c[0]-b[0]*c[2],b[0]*c[1]-b[1]*c[0])
            vol+=sum(a[q]*cross[q] for q in range(3))/6
        result.append({"indices":group,"closed":closed,"volume":vol})
    return result
if __name__=="__main__":
    n=NifFile(str(SOURCE));rows=[]
    for s in n.shapes:
        for c in components(s):
            if c["closed"] and c["volume"] < -.001:
                rows.append({"shape":s.name,"triangles":len(c["indices"]),"volume":c["volume"]})
    report={"source":str(SOURCE),"sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),"negative_closed_count":len(rows),"components":rows,
    "uv_v_range":[min(v for s in n.shapes for u,v in s.uvs),max(v for s in n.shapes for u,v in s.uvs)],
    "uv_contract_evidence":"Installed PyNifly nif/export_nif.py:1636 explicitly converts Blender (u,v) to NIF (u,1-v). The original custom authoring omitted this."}
    (STAGE/"NIF_DIAGNOSIS.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
