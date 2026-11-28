import sys,json,math,struct,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(r'G:\SkyrimDev\TTTD');DATA=ROOT/'assets/Data';E=ROOT/'evidence/CP004_DWEMER_DEPLOY'
sys.path.insert(0,str(ROOT/'Source/Tools'))
from nif_components import components
from pyn.pynifly import NifFile
required=['HTRoot','HTHoverBase','HTYaw','HTPitch','HTRecoil','HTBarrelSpin']+[f'HTMuzzle{i}'for i in range(1,4)]+[f'HTFlash{i}'for i in range(1,4)]
base_signature=None;reports=[];fail=[]
for kind in (sys.argv[1:]or ['Rapid','Heavy','LongRange','Howitzer']):
    path=DATA/'meshes/TTTD/Towers'/('TTTD_'+kind+'.nif');mesh=NifFile(str(path))
    assert mesh.game=='SKYRIMSE'
    assert all(name in mesh.nodes for name in required)
    assert mesh.nodes['HTPitch'].parent.name=='HTYaw'
    for i in range(1,4):assert mesh.nodes[f'HTMuzzle{i}'].parent.name=='HTBarrelSpin'
    signature=[];bad_volume=[];zero_uv=0
    for shape in mesh.shapes:
        vertices=list(shape.verts);tris=list(shape.tris);normal=list(shape.normals);uvs=list(shape.uvs);tex=shape.shader.textures;p=shape.shader.properties
        assert len(vertices)<=60000,shape.name
        assert tex.get('Diffuse') and tex.get('Normal'),shape.name
        if p.Shader_Flags_2&64:assert p.Shader_Type==2 and tex.get('Glow')
        for value in tex.values():
            if value:assert (DATA/value.replace('\\','/')).is_file(),value
        assert all(all(math.isfinite(v)for v in vertex)for vertex in vertices)
        assert all(0<=i<len(vertices)for tri in tris for i in tri)
        assert len(normal)==len(vertices) and len(uvs)==len(vertices)
        for c in components(shape):
            if c['closed'] and c['volume']<-.001:bad_volume.append({'shape':shape.name,'volume':c['volume']})
        for a,b,c in tris:
            u,v,w=uvs[a],uvs[b],uvs[c]
            if abs((v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0]))<1e-10:zero_uv+=1
        if shape.parent.name=='HTHoverBase':signature.append((shape.name,vertices,tris,uvs,normal,list(shape.colors)))
    signature.sort(key=lambda x:x[0])
    if base_signature is None:base_signature=signature
    assert signature==base_signature,'Common A chassis differs'
    if bad_volume:fail.extend(bad_volume)
    if zero_uv:fail.append({'kind':kind,'zero_uv_triangles':zero_uv})
    reports.append({'kind':kind,'shapes':len(mesh.shapes),'triangles':sum(len(s.tris)for s in mesh.shapes),'negative_closed_components':bad_volume,'zero_uv_triangles':zero_uv,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
result={'status':'PASS'if not fail else'FAIL','common_A_chassis_identical':True if len(reports)>1 else 'NOT_COMPARED_SINGLE_PROTOTYPE','reports':reports,'game_validation':'NOT_RUN'}
destination=(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_NIF_VALIDATION.json'if reports[0]['kind']=='Rapid'else ROOT/'evidence/CP006_DWEMER_VARIANTS'/(reports[0]['kind']+'_NIF_VALIDATION.json'))if len(reports)==1 else ROOT/'evidence/CP006_DWEMER_VARIANTS/FAMILY_VALIDATION.json'
destination.write_text(json.dumps(result,indent=2));print(json.dumps(result));assert not fail,fail
