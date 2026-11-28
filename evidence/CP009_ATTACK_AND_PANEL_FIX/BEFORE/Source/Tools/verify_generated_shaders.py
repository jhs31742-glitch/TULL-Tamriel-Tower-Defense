"""Regression: reject the authored glow configuration present in the spawn-CTD build."""
import sys,json,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import ShaderFlags1,ShaderFlags2
ROOT=Path(r'G:\SkyrimDev\TTTD');E=ROOT/'evidence/CP003_HF1_SPAWN_CTD'
def check(path):
    mesh=NifFile(str(path));issues=[];count=0
    for s in mesh.shapes:
        p=s.shader.properties
        generated=s.name.startswith('HTFlashGeometry') or s.name=='TTTDTracer'
        if p.Shader_Flags_2 & int(ShaderFlags2.GLOW_MAP) and p.Shader_Type!=2:
            issues.append(s.name+': Glow_Map flag with non-GlowShader type')
        if not generated:continue
        count+=1;tex=s.shader.textures
        if not tex.get('Diffuse'):issues.append(s.name+': missing diffuse map')
        if not tex.get('Normal'):issues.append(s.name+': missing normal map')
        if not tex.get('Glow'):issues.append(s.name+': missing glow map')
        if not (p.Shader_Flags_1 & int(ShaderFlags1.OWN_EMIT)):issues.append(s.name+': missing Own_Emit')
        for i,(a,b,c) in enumerate(s.tris):
            va,vb,vc=s.uvs[a],s.uvs[b],s.uvs[c]
            determinant=(vb[0]-va[0])*(vc[1]-va[1])-(vb[1]-va[1])*(vc[0]-va[0])
            if abs(determinant)<1e-6:issues.append(s.name+f': degenerate UV triangle {i}')
        for normal in s.normals:
            if not all(math.isfinite(v) for v in normal) or abs(sum(v*v for v in normal)-1)>.05:
                issues.append(s.name+': invalid normal')
    return {'file':str(path),'generated_shapes':count,'issues':issues}
before=[check(E/'BEFORE'/name) for name in ['TTTD_HoverTurret.nif','TTTD_Bullet.nif']]
after=[check(ROOT/'assets/Data/meshes/TTTD'/name) for name in ['TTTD_HoverTurret.nif','TTTD_Bullet.nif']]
assert all(v['issues'] for v in before),'Regression did not detect old bad assets'
assert all(not v['issues'] for v in after),after
report={'status':'PASS','before_rejected':before,'after_accepted':after,'game_retest':'PENDING'}
(ROOT/'evidence/CP003_HF2_FIRE_CTD/SHADER_REGRESSION.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
