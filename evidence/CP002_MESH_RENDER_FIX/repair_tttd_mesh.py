"""TTTD custom NIF export correction. Original authoring used reflected Y tubes and Blender UVs."""
import sys,ctypes,hashlib,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,r"C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly")
from pyn.pynifly import NifFile
from nif_components import components

def repair(source,destination):
    source,destination=Path(source),Path(destination)
    old=NifFile(str(source))
    assert old.game=="SKYRIMSE" and len(old.shapes)==23
    assert max(v for s in old.shapes for u,v in s.uvs)<.5,"Refusing a second V conversion"
    new=NifFile();new.initialize("SKYRIMSE",str(destination),"BSFadeNode",old.root.name)
    new.root.flags=old.root.flags;new.root.transform=old.root.transform
    nodes={old.root.name:new.root}
    pending=[v for v in old.nodes.values() if v.name!=old.root.name and v.blockname=="NiNode"]
    while pending:
        progress=False
        for ob in list(pending):
            if ob.parent.name in nodes:
                child=new.add_node(ob.name,ob.transform,nodes[ob.parent.name])
                child.flags=ob.flags;nodes[ob.name]=child
                pending.remove(ob);progress=True
        assert progress,"Unknown node parent"
    changed=[];expect={}
    identity_fields={"nameID","controllerID","textureSetID","rootMaterialNameID"}
    for s in old.shapes:
        vs=list(s.verts);ts=list(s.tris);ns=list(s.normals)
        inverted=[c for c in components(s) if c["closed"] and c["volume"]<-.001]
        flip_vertices=set()
        for c in inverted:
            for ti in c["indices"]:
                a,b,cc=ts[ti];ts[ti]=(a,cc,b);flip_vertices.update((a,b,cc))
            changed.append({"shape":s.name,"triangles":len(c["indices"]),"old_signed_volume":c["volume"]})
        for vi in flip_vertices:ns[vi]=tuple(-v for v in ns[vi])
        uvs=[(u,1-v) for u,v in s.uvs]
        out=new.createShapeFromData(s.name,vs,ts,uvs,ns,parent=nodes[s.parent.name])
        out.flags=s.flags;out.transform=s.transform
        for slot,path in s.shader.textures.items():
            if path:out.set_texture(slot,path.replace("textures\\HoverTurret\\","textures\\TTTD\\"))
        oldp=s.shader.properties;p=out.shader.properties
        for field,_ in oldp._fields_:
            if field not in identity_fields and field not in {"bufSize","bufType"}:
                setattr(p,field,getattr(oldp,field))
        out.save_shader_attributes()
        expect[s.name]={"verts":vs,"tris":ts,"uvs":uvs,"normals":ns,"parent":s.parent.name,"flags1":oldp.Shader_Flags_1,"flags2":oldp.Shader_Flags_2}
    assert len(changed)==24
    new.save()
    read=NifFile(str(destination))
    assert len(read.shapes)==len(old.shapes)
    negatives=[]
    for s in read.shapes:
        e=expect[s.name]
        assert list(s.verts)==e["verts"],"Coordinates changed"
        assert list(s.tris)==e["tris"],"Triangle winding serialization mismatch"
        assert s.parent.name==e["parent"]
        assert s.shader.properties.Shader_Flags_1==e["flags1"]
        assert s.shader.properties.Shader_Flags_2==e["flags2"]
        assert max(abs(a-b) for uv,eu in zip(s.uvs,e["uvs"]) for a,b in zip(uv,eu))<.0006
        assert min(sum(a*b for a,b in zip(n,en)) for n,en in zip(s.normals,e["normals"]))>.97
        negatives.extend((s.name,c["volume"]) for c in components(s) if c["closed"] and c["volume"]<-.001)
    assert not negatives,negatives
    for name,ob in old.nodes.items():
        if name in nodes:
            assert tuple(ob.transform.translation)==tuple(read.nodes[name].transform.translation)
    return {"source":str(source),"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
            "candidate":str(destination),"candidate_sha256":hashlib.sha256(destination.read_bytes()).hexdigest(),
            "corrected_closed_components":len(changed),"reversed_triangles":sum(x["triangles"] for x in changed),
            "negative_closed_components_after":0,"shape_count":len(read.shapes),"triangles":sum(len(s.tris) for s in read.shapes),
            "vertex_positions":"BYTE_VALUES_IDENTICAL","node_translations_and_parents":"IDENTICAL",
            "shader_flags":"IDENTICAL; no double-sided bypass","uv_conversion":"(u,v) -> (u,1-v)",
            "runtime":"NOT_RETESTED","components":changed}

if __name__=="__main__":
    src=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.parent.mkdir(parents=True,exist_ok=True)
    report=repair(src,dst)
    (dst.parents[3]/"REPAIR_RESULT.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
