"""Approved R1 Dwemer family: shared A chassis, four connected weapon modules.
Blender geometry and numerical material generation, then explicit SSE NIF export.
"""
import bpy,bmesh,math,sys,json,struct
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
ROOT=Path(r'G:\SkyrimDev\TTTD');OUT=ROOT/'evidence/CP004_DWEMER_DEPLOY'
DATA=ROOT/'assets/Data';(OUT/'TEXTURES').mkdir(parents=True,exist_ok=True)
sys.path.insert(0,r'C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly')
from pyn.pynifly import NifFile
from pyn.nifdefs import TransformBuf,ShaderFlags1,ShaderFlags2
sys.path.insert(0,str(ROOT/'Source/Tools'))
from build_combat_mesh import spear
palette=[('Bronze',(.34,.215,.085),.55),('Gold',(.57,.38,.145),.68),('Iron',(.07,.077,.073),.44),('Copper',(.33,.14,.058),.53),('Crystal',(.035,.42,.40),.16),('Rune',(.82,.40,.045),.1),('Dark',(.027,.032,.03),.28),('Pale',(.67,.49,.25),.65)]
names=[p[0]for p in palette];rng=np.random.default_rng(231119)
W=1024;T=256;diff=np.ones((W,W,4),np.float32);diff[:,:,:3]=.025
norm=np.ones_like(diff);norm[:,:,:3]=(.5,.5,1);norm[:,:,3]=.35
glow=np.zeros_like(diff);glow[:,:,3]=1
yy,xx=np.mgrid[:T,:T]
for i,(name,color,spec)in enumerate(palette):
    ty,tx=i//4,i%4;sl=np.s_[ty*T:(ty+1)*T,tx*T:(tx+1)*T]
    grain=rng.normal(0,1,(T,T));coarse=(np.sin(xx*.045+np.cos(yy*.035))*np.sin(yy*.04)+1)/2
    rgb=np.clip(np.array(color)*(0.82+.25*coarse[:,:,None])+grain[:,:,None]*.009,0,1)
    patina=np.clip((coarse-.68)*.28,0,.1)[:,:,None]
    if name in ('Bronze','Gold','Copper','Pale'):rgb=rgb*(1-patina)+np.array([.05,.17,.13])*patina
    height=grain*.04+np.sin(yy*.75)*.12
    if name not in ('Crystal','Rune'):
        for j in range(35):
            sx,sy=rng.uniform(12,244,2);angle=rng.uniform(-.8,.8);dx=xx-sx;dy=yy-sy
            along=dx*np.cos(angle)+dy*np.sin(angle);across=-dx*np.sin(angle)+dy*np.cos(angle)
            mask=np.exp(-across*across/1.5)*np.clip((rng.uniform(8,30)-np.abs(along))/4,0,1)
            height-=mask*.5;rgb+=mask[:,:,None]*.012
    dy,dx=np.gradient(height);v=np.stack((-dx,dy,np.ones_like(dx)),axis=2);v/=np.linalg.norm(v,axis=2,keepdims=True)
    diff[sl][:,:,:3]=np.clip(rgb,0,1);norm[sl][:,:,:3]=v*.5+.5;norm[sl][:,:,3]=np.clip(spec+grain*.018,.04,.9)
    if name in ('Crystal','Rune'):glow[sl][:,:,:3]=color
for suffix,array in [('d',diff),('n',norm),('g',glow)]:
    img=bpy.data.images.new('DW_Atlas_'+suffix,width=W,height=W,alpha=True)
    if suffix=='n':img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(array.ravel());img.filepath_raw=str(OUT/'TEXTURES'/('DW_Atlas_'+suffix+'.png'));img.file_format='PNG';img.save()

def finish(ob,name,mat,group,bevel=0):
    ob.name=name;ob.data.materials.append(materials[mat]);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=ob.modifiers.new('Machined_edge','BEVEL');mod.width=bevel;mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in ob.data.polygons:p.use_smooth=abs(p.normal.z)<.98
    world=ob.matrix_world.copy();ob.parent=groups[group];ob.matrix_world=world;parts.append(ob);return ob
def cyl(name,p,r,L,mat='Bronze',group='HTHoverBase',axis='Z',verts=40):
    rot=(math.pi/2,0,0)if axis=='Y'else((0,math.pi/2,0)if axis=='X'else(0,0,0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=L,location=p,rotation=rot)
    return finish(bpy.context.object,name,mat,group,.005)
def box(name,p,scale,mat='Bronze',group='HTHoverBase',bevel=.015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);ob=bpy.context.object;ob.scale=scale
    return finish(ob,name,mat,group,bevel)
def rod(name,a,b,r=.015,mat='Gold',group='HTHoverBase'):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=d.length,location=(a+b)/2)
    ob=bpy.context.object;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=d.to_track_quat('Z','Y')
    return finish(ob,name,mat,group,.002)
def tube(name,p,outer,inner,L,mat='Bronze',group='HTHoverBase',axis='Z',teeth=0,n=48):
    if teeth:n=teeth*4
    vs=[];faces=[]
    for z in [-L/2,L/2]:
        for radius in [outer,inner]:
            for k in range(n):
                a=2*math.pi*k/n;r=radius
                if teeth and radius==outer:r*=1 if k%4 in(1,2)else.88
                vs.append((r*math.cos(a),r*math.sin(a),z))
    for k in range(n):
        j=(k+1)%n;faces.extend([(k,j,2*n+j,2*n+k),(n+j,n+k,3*n+k,3*n+j),(2*n+k,2*n+j,3*n+j,3*n+k),(j,k,n+k,n+j)])
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);ob.location=p
    if axis=='Y':ob.rotation_euler=(math.pi/2,0,0)
    if axis=='X':ob.rotation_euler=(0,math.pi/2,0)
    return finish(ob,name,mat,group)
def gem(name,p,scale,mat='Crystal',group='HTHoverBase'):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=p);ob=bpy.context.object;ob.scale=scale
    ob=finish(ob,name,mat,group)
    for face in ob.data.polygons:face.use_smooth=False
    return ob
def rune_ring(z,r,count=28,group='HTHoverBase',emissive=False):
    for k in range(count):
        a=k*2*math.pi/count;tangent=Vector((-math.sin(a),math.cos(a),0));center=Vector((r*math.cos(a),r*math.sin(a),z))
        mat='Rune' if emissive and k%4==0 else 'Gold'
        def pt(x,y):return center+tangent*x+Vector((0,0,y))
        strokes=[(-.018,-.027,-.018,.025),(-.018,.025,.018,.025),(-.018,-.002,.012,-.002)]
        if k%3:strokes.append((.012,-.002,.012,-.026))
        else:strokes.append((-.018,-.026,.018,-.026))
        for x1,y1,x2,y2 in strokes:rod('Geometric_rune',pt(x1,y1),pt(x2,y2),.0028,mat,group)
def frame_side(side):
    # Flat, full-thickness swept arms instead of unsupported decorative tubes.
    outline=[(-.25,.88),(-.30,1.03),(-.21,1.18),(-.14,1.38),(-.12,1.56),(.01,1.69),(.17,1.56),(.07,1.37),(0,1.19),(-.06,1.02),(.02,.93)]
    vertices=[(side*.44+dx,y,z)for dx in(-.05,.05)for y,z in outline];count=len(outline)
    faces=[tuple(range(count-1,-1,-1)),tuple(range(count,2*count))]
    faces.extend((k,(k+1)%count,(k+1)%count+count,k+count)for k in range(count))
    mesh=bpy.data.meshes.new('Swept_cradle');mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new('Swept_cradle',mesh);bpy.context.collection.objects.link(ob);finish(ob,'Swept_cradle','Bronze','HTYaw',.012)
    for z in [1.02,1.18]:cyl('Arm_fastener',(side*.515,-.15,z),.026,.02,'Gold','HTYaw','X',12)
    tube('Elevation_gear',(side*.49,0,1.56),.165,.07,.045,'Gold','HTPitch','X',teeth=16)
    cyl('Axle_cap',(side*.52,0,1.56),.105,.035,'Bronze','HTPitch','X',32)
    cyl('Axle_bolt',(side*.55,0,1.56),.038,.02,'Gold','HTPitch','X',8)
def base():
    cyl('Hover_core',(0,0,.34),.47,.28,'Dark');cyl('Bronze_drum',(0,0,.39),.57,.26)
    tube('Lower_rim',(0,0,.255),.59,.52,.04,'Gold');tube('Upper_rim',(0,0,.525),.59,.50,.035,'Gold')
    tube('Inset_band',(0,0,.39),.575,.567,.14,'Dark');rune_ring(.39,.579)
    for z in [.29,.49]:tube('Rim_bead',(0,0,z),.58,.565,.016,'Copper')
    cyl('Under_crystal',(0,0,.214),.32,.022,'Crystal');tube('Lower_guard',(0,0,.22),.44,.35,.025,'Bronze')
    for k in range(3):
        a=math.pi/2+k*2*math.pi/3;p=Vector((.55*math.cos(a),.55*math.sin(a),.39))
        gem('Stabilizer_frame',p,(.115,.115,.13),'Gold');gem('Stabilizer_crystal',p+Vector((.04*math.cos(a),.04*math.sin(a),0)),(.073,.073,.10))
    for k in range(12):
        a=k*math.pi/6;cyl('Deck_bolt',(.49*math.cos(a),.49*math.sin(a),.556),.018,.021,'Gold',verts=8)
    cyl('Yaw_plinth',(0,0,.62),.34,.15,'Iron');tube('Yaw_gear',(0,0,.70),.35,.25,.045,'Gold',teeth=24)
    cyl('Yaw_bearing',(0,0,.77),.29,.10,'Bronze','HTYaw');tube('Yaw_race',(0,0,.83),.31,.26,.025,'Gold','HTYaw')
    box('Cradle_floor',(0,-.08,.91),(.88,.48,.10),'Bronze','HTYaw',.035)
    for side in [-1,1]:frame_side(side)
    cyl('Elevation_drive',(0,-.10,1.02),.08,.40,'Iron','HTYaw','X',24)
    tube('Drive_pinion',(.17,-.1,1.02),.105,.04,.07,'Gold','HTYaw','X',teeth=12)
def weapon(kind):
    z=1.56;single=kind!='Rapid';muzzles=[]
    r=.27 if kind!='LongRange'else.21
    cyl('Receiver',(0,-.12,z),r,.48,'Bronze','HTRecoil','Y')
    tube('Receiver_band',(0,-.34,z),r+.025,r-.025,.055,'Gold','HTRecoil','Y')
    cyl('Closed_breech',(0,-.385,z),r*.86,.045,'Iron','HTRecoil','Y')
    gem('Breech_power_core',(0,-.414,z),(.10,.025,.10),'Rune','HTRecoil')
    if kind=='Rapid':
        for x,dz in [(0,.145),(-.126,-.073),(.126,-.073)]:
            tube('Rotary_barrel',(x,.56,z+dz),.077,.045,.98,'Iron','HTBarrelSpin','Y',n=32)
            for y in [.12,.94]:tube('Barrel_ferrule',(x,y,z+dz),.086,.045,.045,'Gold','HTBarrelSpin','Y',n=32)
            muzzles.append((x,1.07,dz))
        for y in [.18,.87]:tube('Rotor_collar',(0,y,z),.268,.216,.06,'Bronze','HTBarrelSpin','Y',n=48)
        cyl('Rotor_axle',(0,.57,z),.045,.9,'Iron','HTBarrelSpin','Y',20)
        tube('Rotor_drive',(0,-.01,z),.295,.22,.06,'Gold','HTBarrelSpin','Y',teeth=24)
    else:
        length={'Heavy':1.02,'LongRange':1.70,'Howitzer':.70}[kind]
        radius={'Heavy':.19,'LongRange':.085,'Howitzer':.255}[kind]
        front=length+.04
        tube('Cannon_barrel',(0,length/2,z),radius,radius*.67,length,'Iron','HTRecoil','Y',n=48)
        for y in [0,front-.055]:tube('Muzzle_band',(0,y,z),radius*1.17,radius*.67,.075,'Gold','HTRecoil','Y',n=48)
        if kind=='LongRange':
            tube('Long_reinforcement',(0,.82,z),radius*1.25,radius*.98,.055,'Gold','HTRecoil','Y')
            rod('Sight_arm',(0,-.24,z+.15),(0,-.10,z+.40),.018,'Gold','HTRecoil')
            gem('Focus_crystal',(0,-.10,z+.43),(.055,.055,.08),'Crystal','HTRecoil')
        else:
            for x in [-.29,.29]:
                rod('Recoil_rod',(x,-.20,z-.09),(x,.41,z-.09),.035,'Pale','HTRecoil')
                cyl('Recoil_sleeve',(x,-.13,z-.09),.05,.22,'Bronze','HTPitch','Y',24)
        muzzles=[(0,front+.02,0)]*3
    return muzzles

def export(kind,muzzles):
    nif=NifFile();path=DATA/'meshes/TTTD'/('DW_'+kind+'.nif');nif.initialize('SKYRIMSE',str(path),'BSFadeNode','HTRoot')
    nif.root.flags=0x8000E;nodes={'HTRoot':nif.root}
    for name,ob in groups.items():
        if name=='HTRoot':continue
        xf=TransformBuf();xf.set_identity();xf.translation=tuple(v*70 for v in ob.location)
        nodes[name]=nif.add_node(name,xf,nodes[ob.parent.name])
    for i,p in enumerate(muzzles,1):
        xf=TransformBuf();xf.set_identity();xf.translation=tuple(v*70 for v in p)
        # Local coordinates in pitch frame, whose origin is already at the bore axis.
        muzzle=nif.add_node('HTMuzzle'+str(i),xf,nodes['HTBarrelSpin'])
        hidden=TransformBuf();hidden.set_identity();hidden.scale=.001
        flash=nif.add_node('HTFlash'+str(i),hidden,muzzle)
        spear(nif,'HTFlashGeometry'+str(i),flash,22,4)
    batches={}
    for ob in parts:
        me=ob.data;me.calc_loop_triangles();matrix=ob.parent.matrix_world.inverted()@ob.matrix_world;nm=matrix.to_3x3().inverted().transposed()
        mat=ob.data.materials[0].name;mi=names.index(mat);tx,ty=mi%4,mi//4
        verts,triangles,uvs,normals=batches.setdefault((ob.parent.name,mat),([],[],[],[]))
        for tri in me.loop_triangles:
            face_normal=nm@me.polygons[tri.polygon_index].normal
            axis=max(range(3),key=lambda q:abs(face_normal[q]));axes=[q for q in range(3)if q!=axis]
            indices=[]
            for li in tri.loops:
                p=me.vertices[me.loops[li].vertex_index].co;position=matrix@p;normal=nm@me.corner_normals[li].vector;normal.normalize()
                # Continuous planar face detail; pad tile margins to protect mip sampling.
                u=.15+.7*((position[axes[0]]*.7+.5)%1);v=.15+.7*((position[axes[1]]*.7+.5)%1)
                indices.append(len(verts));verts.append(tuple(c*70 for c in position));normals.append(tuple(normal));uvs.append(((tx+u)/4,1-(ty+v)/4))
            # SSE stores UVs as half floats. Preserve a usable tangent basis even
            # on tiny bevel/rune triangles after that actual storage quantisation.
            half=lambda value:struct.unpack('<e',struct.pack('<e',value))[0]
            a,b,c=[tuple(half(v)for v in uvs[i])for i in indices]
            if abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-10:
                for index,(u,v)in zip(indices,((.2,.2),(.8,.2),(.5,.8))):uvs[index]=((tx+u)/4,1-(ty+v)/4)
            triangles.append(tuple(indices))
    for (group,mat),(verts,tris,uvs,normals)in batches.items():
        shape=nif.createShapeFromData(group+'_'+mat,verts,tris,uvs,normals,parent=nodes[group]);p=shape.shader.properties
        shape.set_texture('Diffuse',r'textures\TTTD\DW_Atlas_d.dds');shape.set_texture('Normal',r'textures\TTTD\DW_Atlas_n.dds')
        p.Shader_Type=0;p.Shader_Flags_1=int(ShaderFlags1.SPECULAR|ShaderFlags1.ZBUFFER_TEST);p.Shader_Flags_2=int(ShaderFlags2.ZBUFFER_WRITE)
        p.Glossiness=30;p.Spec_Str=.55;p.Spec_Color=(.75,.68,.53);p.Alpha=1
        if mat in('Crystal','Rune'):
            p.Shader_Type=2;p.Shader_Flags_1|=int(ShaderFlags1.OWN_EMIT);p.Shader_Flags_2|=int(ShaderFlags2.GLOW_MAP)
            p.Emissive_Color=(*palette[names.index(mat)][1],1);p.Emissive_Mult=2.8
            shape.set_texture('Glow',r'textures\TTTD\DW_Atlas_g.dds')
        shape.save_shader_attributes()
    if kind=='Howitzer':
        xf=nodes['HTPitch'].transform;rotation=Matrix.Rotation(math.radians(50),3,'X')
        xf.rotation=tuple(tuple(rotation[i][j]for j in range(3))for i in range(3));nodes['HTPitch'].transform=xf
    nif.save();read=NifFile(str(path));assert len(read.shapes)==len(batches)+3
    return {'kind':kind,'path':str(path),'triangles':sum(len(s.tris)for s in read.shapes),'shapes':len(read.shapes),'nodes':list(read.nodes)}

results=[]
for kind in ['Rapid','Heavy','LongRange','Howitzer']:
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    materials={}
    for name,color,spec in palette:
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);materials[name]=m
    # Exact material names are used in the export atlas lookup.
    for name,m in materials.items():m.name=name
    groups={};parts=[]
    def empty(name,loc,parent=None):
        ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob);ob.location=loc
        if parent:ob.parent=groups[parent]
        groups[name]=ob
    empty('HTRoot',(0,0,0));empty('HTHoverBase',(0,0,0),'HTRoot');empty('HTYaw',(0,0,.77),'HTRoot')
    empty('HTPitch',(0,0,.79),'HTYaw');empty('HTRecoil',(0,0,0),'HTPitch');empty('HTBarrelSpin',(0,0,0),'HTRecoil')
    bpy.context.view_layer.update();base();muzzles=weapon(kind);bpy.context.view_layer.update()
    # Blender name suffixes from previous variants must not change atlas indexing.
    for ob in parts:
        material=ob.data.materials[0];base_name=material.name.split('.')[0];material.name=base_name
    results.append(export(kind,muzzles))
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer'/('DW_'+kind+'.blend')))
    # Clear materials so the next family's semantic names remain stable.
    for m in list(bpy.data.materials):bpy.data.materials.remove(m)
(OUT/'DWEMER_ASSETS.json').write_text(json.dumps(results,indent=2));print('DWEMER_EXPORT_COMPLETE',json.dumps(results))
