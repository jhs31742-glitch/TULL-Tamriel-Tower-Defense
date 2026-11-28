import bpy,bmesh,json,sys
from pathlib import Path
root=Path(r"G:\SkyrimDev\TTTD\evidence\CP002_MESH_RENDER_FIX")
root.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=r"G:\SkyrimDev\HoverTurret_Prototype_R6\Source\HT_HoverTurret_R6.blend")
rows=[]
for ob in bpy.context.scene.objects:
    if ob.type!="MESH" or ob.name.startswith("PREVIEW_"):continue
    bm=bmesh.new();bm.from_mesh(ob.data)
    closed=all(e.is_manifold for e in bm.edges)
    vol=bm.calc_volume(signed=True)
    rows.append({"object":ob.name,"closed":closed,"signed_volume":vol,"polygons":len(bm.faces)})
    bm.free()
report={"negative_closed":[r for r in rows if r["closed"] and r["signed_volume"] < -1e-10],
"closed_count":sum(r["closed"] for r in rows),"object_count":len(rows),"objects":rows}
(root/"BLENDER_WINDING_DIAGNOSIS.json").write_text(json.dumps(report,indent=2))
print("NEGATIVE_CLOSED",len(report["negative_closed"]))
print(json.dumps(report["negative_closed"]))
