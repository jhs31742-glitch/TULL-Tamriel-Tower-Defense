"""Repair approved CP026 geometry in place; preserve geometry, UVs and approval.
Reference effect-property values are read from the installed TOAM beam.
"""
from pathlib import Path
import sys, json, hashlib, io, struct, math, ctypes
sys.path.insert(0, r'C:/Users/jhs31/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons/io_scene_nifly')
sys.path.insert(0, 'G:/SkyrimDev/TTTD/.work/cp026_python')
from pyn.pynifly import NifFile
from pyn.nifdefs import PynBufferTypes
from PIL import Image
root=Path('G:/SkyrimDev/TTTD'); data=root/'assets/Data'; evidence=root/'evidence/CP028_VFX_REPAIR'
donor=Path('H:/Modding 2/File Mod Skyrim SE/mods/TOAM_1.0.6_SE_AE_Main/meshes/TOAM/VFX/Beams/Beam_Body_Unit_Static.nif')
reference=NifFile(str(donor)); template=reference.shapes[0].shader.properties
names=['Fire','ColdCharge','WarmCharge','Muzzle','Smoke','Rapid','Ice','Meteor']; rows=[]
for name in names:
    path=data/f'meshes/TTTD/CP026_{name}.nif'; source=NifFile(str(evidence/'DATA_BEFORE'/path.relative_to(data)))
    original=[(s.verts,s.tris,s.uvs) for s in source.shapes]
    n=NifFile(); n.initialize('SKYRIMSE',str(path),'NiNode',source.root.name); n.root.flags=source.root.flags
    for oldsh in source.shapes:
        old=oldsh.shader.properties; texture=oldsh.shader.textures.get('Diffuse','')
        sh=n.createShapeFromData(oldsh.name,oldsh.verts,oldsh.tris,oldsh.uvs,oldsh.normals,parent=n.root); sh.flags=oldsh.flags
        color=tuple(old.Emissive_Color)[:3]; alpha=old.Alpha; strength=old.Emissive_Mult
        p=type(template).from_buffer_copy(bytes(template))
        p.nameID=0xffffffff; p.controllerID=0xffffffff; p.extraDataCount=0
        p.bufType=PynBufferTypes.BSEffectShaderPropertyBufType
        p.Shader_Flags_1=0x80000000; p.Shader_Flags_2=0x10
        p.baseColor=(*color,alpha); p.baseColorScale=strength
        p.UV_Scale_U=p.UV_Scale_V=1; p.UV_Offset_U=p.UV_Offset_V=0
        p.sourceTexture=texture.replace('/','\\').encode(); p.LightingInfluence=0
        p.greyscaleTexture=p.envMapTexture=p.normalTexture=p.envMaskTexture=p.emitGradientTexture=b''
        sh.shader._properties=p; sh.save_shader_attributes()
        sh.has_alpha_property=True; sh.alpha_property.properties.flags=0x12ed if name=='Smoke' else 0x100d
        sh.alpha_property.properties.threshold=0; sh.save_alpha_property()
    n.save(); check=NifFile(str(path))
    assert [(s.verts,s.tris,s.uvs) for s in check.shapes]==original
    assert all(s.shader_block_name=='BSEffectShaderProperty' for s in check.shapes)
    rows.append({'file':str(path),'geometry_preserved':True,'shapes':len(check.shapes),'shader':'BSEffectShaderProperty','sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
# Grayscale alpha uses RGB luminance. CP026's constant-white RGB discarded the
# authored alpha-only flow. Encode the same approved pattern in RGB AND alpha.
path=data/'textures/TTTD/CP026/MaintenanceFlow.dds'; old=Image.open(path).convert('RGBA')
before=old.getextrema(); im=Image.new('RGBA',old.size)
im.putdata([(a,a,a,a) for r,g,b,a in old.getdata()])
def save_bc3(im,path):
    chunks=[]; first=None; count=0
    while True:
        buf=io.BytesIO(); im.save(buf,format='DDS',pixel_format='DXT5'); raw=buf.getvalue(); first=first or raw[:128]; chunks.append(raw[128:]);count+=1
        if im.size==(1,1):break
        im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
    head=bytearray(first);struct.pack_into('<I',head,8,struct.unpack_from('<I',head,8)[0]|0x20000);struct.pack_into('<I',head,28,count);struct.pack_into('<I',head,108,0x401008)
    path.write_bytes(head+b''.join(chunks))
save_bc3(im,path); after=Image.open(path).convert('RGBA').getextrema(); assert after[0][0]<after[0][1]
comparison={'TOAM':{'file':str(donor),'root':reference.root.blockname,'shader':reference.shapes[0].shader_block_name,'alpha':reference.shapes[0].alpha_property.properties.flags},'TTTD_before':'BSLighting Glow; SRC_ALPHA/INV_SRC_ALPHA; white RGB membrane mask','TTTD_after':rows,'maintenance_before_extrema':before,'maintenance_after_extrema':after,'runtime':'UNVERIFIED; file parsing is not engine rendering'}
(evidence/'ASSET_COMPARISON.json').write_text(json.dumps(comparison,indent=2),encoding='utf-8')
print('Repaired 8 effect prototypes; geometry preserved; membrane RGB mask repaired.')
