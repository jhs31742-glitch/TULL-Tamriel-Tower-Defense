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
    rgb=np.clip(np.array(color)*(.94+.09*coarse[:,:,None])+grain[:,:,None]*.004,0,1)
    patina=np.clip((coarse-.68)*.28,0,.1)[:,:,None]
    if name in ('Bronze','Gold','Copper','Pale'):rgb=rgb*(1-patina)+np.array([.05,.17,.13])*patina
    height=grain*.007+np.sin(yy*.75)*.008
    if name not in ('Crystal','Rune'):
        for j in range(35):
            sx,sy=rng.uniform(12,244,2);angle=rng.uniform(-.8,.8);dx=xx-sx;dy=yy-sy
            along=dx*np.cos(angle)+dy*np.sin(angle);across=-dx*np.sin(angle)+dy*np.cos(angle)
            mask=np.exp(-across*across/1.5)*np.clip((rng.uniform(8,30)-np.abs(along))/4,0,1)
            height-=mask*.08;rgb+=mask[:,:,None]*.007
    dy,dx=np.gradient(height);v=np.stack((-dx,dy,np.ones_like(dx)),axis=2);v/=np.linalg.norm(v,axis=2,keepdims=True)
    diff[sl][:,:,:3]=np.clip(rgb,0,1);norm[sl][:,:,:3]=v*.5+.5;norm[sl][:,:,3]=np.clip(spec+grain*.018,.04,.9)
    if name in ('Crystal','Rune'):glow[sl][:,:,:3]=color
for suffix,array in [('d',diff),('n',norm),('g',glow)]:
    if (OUT/'TEXTURES'/('DW_Atlas_'+suffix+'.png')).is_file() and '--textures'not in sys.argv and '--rebuild-family'not in sys.argv:continue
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
    outline=[(-.27,.88),(-.34,.94),(-.39,1.04),(-.41,1.18),(-.39,1.34),(-.32,1.49),(-.19,1.63),(-.07,1.70),(.07,1.68),(.17,1.59),(.13,1.49),(.01,1.49),(-.12,1.47),(-.23,1.34),(-.28,1.18),(-.26,1.06),(-.20,1.02),(.02,1.02),(.06,.90)]
    vertices=[(side*.44+dx,y,z)for dx in(-.05,.05)for y,z in outline];count=len(outline)
    faces=[tuple(range(count-1,-1,-1)),tuple(range(count,2*count))]
    faces.extend((k,(k+1)%count,(k+1)%count+count,k+count)for k in range(count))
    mesh=bpy.data.meshes.new('Swept_cradle');mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new('Swept_cradle',mesh);bpy.context.collection.objects.link(ob);finish(ob,'Swept_cradle','Bronze','HTYaw',.012)
    for z in [1.02,1.18]:cyl('Arm_fastener',(side*.515,-.15,z),.026,.02,'Gold','HTYaw','X',12)
    tube('Elevation_gear',(side*.61,0,1.56),.165,.07,.045,'Gold','HTPitch','X',teeth=16)
    cyl('Axle_cap',(side*.64,0,1.56),.105,.035,'Bronze','HTPitch','X',32)
    cyl('Axle_bolt',(side*.67,0,1.56),.038,.02,'Gold','HTPitch','X',8)
    # Both cheeks are machined curved plates with a continuous inner/outer lip.
    for path in [[(-.27,.93),(-.33,1.02),(-.35,1.17),(-.33,1.32),(-.26,1.46),(-.14,1.59)],
                 [(-.20,.98),(-.22,1.09),(-.23,1.20),(-.19,1.34),(-.10,1.44)]]:
        for (y1,z1),(y2,z2) in zip(path,path[1:]):
            rod('Cradle_edge_inlay',(side*.496,y1,z1),(side*.496,y2,z2),.011,'Gold','HTYaw')
    for k in range(6):
        z=.99+k*.065;y=-.30-.03*math.sin(k*.6)
        rod('Cheek_engraving',(side*.500,y-.018,z),(side*.500,y+.022,z+.018),.0035,'Dark','HTYaw')
    for r,L,mat in [(.123,.012,'Gold'),(.085,.015,'Dark'),(.072,.018,'Bronze')]:
        tube('Trunnion_concentric',(side*.663,0,1.56),r,r-.012,L,mat,'HTPitch','X',n=40)
    cyl('Trunnion_shaft',(side*.43,0,1.56),.055,.40,'Iron','HTPitch','X',32)
    tube('Fixed_bearing_race',(side*.51,0,1.56),.086,.065,.035,'Gold','HTYaw','X',n=32)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.065,depth=1.8,location=(0,0,1.56),rotation=(0,math.pi/2,0))
    cutter=bpy.context.object;bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Trunnion_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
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
    chassis_detail()

def sector(name,r0,r1,z0,z1,a0,a1,mat='Bronze',group='HTHoverBase',steps=8):
    # Closed annular armor segment. Separate panels give actual recessed seams.
    vs=[]
    for z in (z0,z1):
        for r in (r0,r1):
            vs.extend((r*math.cos(a0+(a1-a0)*j/steps),r*math.sin(a0+(a1-a0)*j/steps),z)for j in range(steps+1))
    n=steps+1;faces=[]
    for j in range(steps):
        faces.extend([(j,j+1,2*n+j+1,2*n+j),(n+j,3*n+j,3*n+j+1,n+j+1),
                      (j,n+j,n+j+1,j+1),(2*n+j,2*n+j+1,3*n+j+1,3*n+j)])
    faces.extend([(0,2*n,3*n,n),(steps,n+steps,3*n+steps,2*n+steps)])
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    return finish(ob,name,mat,group,.003)

def chassis_detail():
    # A's broad, layered bronze platform, with recessed architectural fretwork.
    for k in range(12):
        a=k*math.tau/12;b=a+math.tau/12
        sector('Deck_armor',.34,.645,.526,.566,a+.012,b-.012)
        sector('Lower_armor',.49,.632,.22,.258,a+.012,b-.012)
        sector('Inset_architectural_panel',.574,.590,.305,.474,a+.017,b-.017,'Gold')
        sector('Recessed_panel_face',.589,.596,.325,.455,a+.035,b-.035,'Bronze')
        for offset in [.065,.22,.37]:
            t=a+offset;radial=Vector((math.cos(t),math.sin(t),0));tan=Vector((-math.sin(t),math.cos(t),0));p=radial*.601+Vector((0,0,.39))
            pattern=[(-.025,-.038),(-.025,.032),(.022,.032),(.022,-.009),(-.002,-.009),(-.002,.012)]
            for (x,z),(xx,zz)in zip(pattern,pattern[1:]):
                rod('Dwemer_fret',p+tan*x+Vector((0,0,z)),p+tan*xx+Vector((0,0,zz)),.0045,'Dark')
        a+=math.pi/12
        cyl('Deck_counterbore',(.566*math.cos(a),.566*math.sin(a),.570),.027,.008,'Dark',verts=16)
        cyl('Deck_bolt_head',(.566*math.cos(a),.566*math.sin(a),.578),.015,.013,'Pale',verts=8)
    tube('Armored_top_lip',(0,0,.535),.653,.625,.032,'Gold')
    tube('Armored_bottom_lip',(0,0,.248),.647,.620,.026,'Gold')
    tube('Lower_recess_shadow',(0,0,.218),.562,.49,.032,'Dark')
    # Round soul crystals enclosed by real bronze meridians, rather than cubes.
    for k in range(3):
        a=math.pi/2+k*math.tau/3;radial=Vector((math.cos(a),math.sin(a),0));tan=Vector((-math.sin(a),math.cos(a),0));p=radial*.625+Vector((0,0,.39))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=p,rotation=(0,0,0))
        ob=bpy.context.object;ob.scale=(.095,.095,.125);finish(ob,'Caged_soul_crystal','Crystal','HTHoverBase')
        for plane in [0,math.pi/2]:
            equator=tan*math.cos(plane)+radial*math.sin(plane)
            for j in range(20):
                t0=j*math.tau/20;t1=(j+1)*math.tau/20
                rod('Crystal_protection_rib',p+equator*.107*math.cos(t0)+Vector((0,0,.139*math.sin(t0))),p+equator*.107*math.cos(t1)+Vector((0,0,.139*math.sin(t1))),.009,'Gold')
        for dz in [-.145,.145]:
            cyl('Crystal_cage_anchor',p+Vector((0,0,dz)),.029,.034,'Bronze',verts=16)
    # Meshed elevating drive: input shaft, paired gears and bolted bearing blocks.
    for side in [-1,1]:
        box('Gearbox_mount',(side*.15,-.10,.94),(.13,.22,.09),'Bronze','HTYaw',.015)
        tube('Drive_secondary_gear',(side*.15,-.1,1.10),.10,.04,.04,'Bronze','HTYaw','X',teeth=16)
        cyl('Drive_bearing',(side*.24,-.10,1.02),.060,.035,'Gold','HTYaw','X',24)
        cyl('Drive_bearing_bolt',(side*.26,-.10,1.02),.022,.025,'Iron','HTYaw','X',8)
    for x in [-.32,.32]:
        box('Foot_bracket',(x,-.10,.93),(.12,.35,.09),'Gold','HTYaw',.009)
        for y in [-.23,.03]:cyl('Foot_bolt',(x,y,.99),.020,.025,'Iron','HTYaw',verts=8)
    # Keep the whole central drive below the breech's swept volume at high angle.
    for ob in parts:
        if ob.name.split('.')[0] in ('Elevation_drive','Drive_pinion','Drive_secondary_gear','Drive_bearing','Drive_bearing_bolt','Gearbox_mount'):
            ob.location.z-=.20

def receiver_detail(kind):
    r=.27 if kind!='LongRange'else.21;z=1.56
    # Concentric sealed breech with crossed load-bearing straps and fasteners.
    for rad,y,mat in [(r*.95,-.419,'Gold'),(r*.76,-.433,'Bronze'),(r*.48,-.447,'Gold')]:
        tube('Breech_machined_ring',(0,y,z),rad,rad-.016,.018,mat,'HTRecoil','Y')
    for k in range(8):
        a=k*math.tau/8;x=math.cos(a);zz=math.sin(a)
        rod('Receiver_longitudinal_rib',(x*(r+.01),-.35,z+zz*(r+.01)),(x*(r+.01),.09,z+zz*(r+.01)),.014,'Gold','HTRecoil')
        cyl('Breech_flange_bolt',(x*r*.83,-.452,z+zz*r*.83),.015,.022,'Pale','HTRecoil','Y',8)
        if k%2==0:
            rod('Breech_cross_strap',(x*.065,-.470,z+zz*.065),(x*r,-.470,z+zz*r),.024,'Bronze','HTRecoil')
    for y in [-.25,.04]:tube('Receiver_double_seal',(0,y,z),r+.014,r-.015,.025,'Copper','HTRecoil','Y')
    # Recessed rune sockets visible on the housing, with restrained amber glow.
    for k in range(8):
        a=k*math.tau/8;p=Vector((math.cos(a)*(r+.012),-.26,z+math.sin(a)*(r+.012)))
        gem('Receiver_rune_socket',p,(.032,.045,.032),'Dark','HTRecoil')
        gem('Receiver_rune_inlay',p+Vector((math.cos(a)*.006,0,math.sin(a)*.006)),(.012,.029,.012),'Rune','HTRecoil')
def weapon(kind):
    z=1.56;single=kind!='Rapid';muzzles=[]
    r=.27 if kind!='LongRange'else.21
    cyl('Receiver',(0,-.12,z),r,.48,'Bronze','HTRecoil','Y')
    tube('Receiver_band',(0,-.34,z),r+.025,r-.025,.055,'Gold','HTRecoil','Y')
    cyl('Closed_breech',(0,-.385,z),r*.86,.045,'Iron','HTRecoil','Y')
    gem('Breech_power_core',(0,-.414,z),(.10,.025,.10),'Rune','HTRecoil')
    receiver_detail(kind)
    if kind=='Rapid':
        for x,dz in [(0,.145),(-.126,-.073),(.126,-.073)]:
            tube('Rotary_barrel',(x,.56,z+dz),.077,.045,.98,'Iron','HTBarrelSpin','Y',n=32)
            for y in [.12,.94]:tube('Barrel_ferrule',(x,y,z+dz),.086,.045,.045,'Gold','HTBarrelSpin','Y',n=32)
            muzzles.append((x,1.07,dz))
        for y in [.18,.87]:tube('Rotor_collar',(0,y,z),.268,.216,.06,'Bronze','HTBarrelSpin','Y',n=48)
        cyl('Rotor_axle',(0,.57,z),.045,.9,'Iron','HTBarrelSpin','Y',20)
        tube('Rotor_drive',(0,-.01,z),.295,.22,.06,'Gold','HTBarrelSpin','Y',teeth=24)
        for y in [.18,.87]:
            tube('Rotor_edge_bead',(0,y-.035,z),.280,.255,.014,'Gold','HTBarrelSpin','Y')
            for k in range(6):
                a=k*math.tau/6;cyl('Rotor_collar_bolt',(.252*math.cos(a),y+.04,z+.252*math.sin(a)),.018,.022,'Pale','HTBarrelSpin','Y',8)
        for x,dz in [(0,.145),(-.126,-.073),(.126,-.073)]:
            for k in range(4):
                a=k*math.tau/4;rod('Barrel_jacket_rail',(x+.080*math.cos(a),.24,z+dz+.080*math.sin(a)),(x+.080*math.cos(a),.82,z+dz+.080*math.sin(a)),.007,'Bronze','HTBarrelSpin')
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
        for y in [.15,length*.62]:
            tube('Cannon_sleeve_seal',(0,y,z),radius*1.10,radius*.97,.035,'Copper','HTRecoil','Y')
        for k in range(8):
            a=k*math.tau/8
            rod('Breech_to_jacket_spine',(math.cos(a)*radius*1.03,.07,z+math.sin(a)*radius*1.03),(math.cos(a)*radius*1.03,length*.65,z+math.sin(a)*radius*1.03),.008,'Bronze','HTRecoil')
        if kind=='LongRange':
            for x in [-.11,.11]:rod('Focus_rail',(x,.1,z),(x,1.25,z),.012,'Gold','HTRecoil')
            for y in [.35,.75,1.15]:tube('Focusing_ring',(0,y,z),.13,.10,.025,'Bronze','HTRecoil','Y')
    return muzzles

BASE_BATCHES=None
def export(kind,muzzles,canonical_base=None):
    global BASE_BATCHES
    nif=NifFile();path=DATA/'meshes/TTTD'/('DW_'+kind+'.nif');nif.initialize('SKYRIMSE',str(path),'BSFadeNode','HTRoot')
    nif.root.flags=0x8000E;nodes={'HTRoot':nif.root}
    for name,ob in groups.items():
        if name=='HTRoot':continue
        xf=TransformBuf();xf.set_identity();xf.translation=tuple(v*70 for v in ob.location)
        if kind=='Howitzer' and name=='HTPitch':
            rotation=Matrix.Rotation(math.radians(50),3,'X')
            xf.rotation=tuple(tuple(rotation[i][j]for j in range(3))for i in range(3))
        nodes[name]=nif.add_node(name,xf,nodes[ob.parent.name])
    for i,p in enumerate(muzzles,1):
        xf=TransformBuf();xf.set_identity();xf.translation=tuple(v*70 for v in p)
        # Local coordinates in pitch frame, whose origin is already at the bore axis.
        muzzle=nif.add_node('HTMuzzle'+str(i),xf,nodes['HTBarrelSpin'])
        hidden=TransformBuf();hidden.set_identity();hidden.scale=.001
        flash=nif.add_node('HTFlash'+str(i),hidden,muzzle)
        spear(nif,'HTFlashGeometry'+str(i),flash,22,4)
    batches={};chunks={}
    for ob in parts:
        me=ob.data;me.calc_loop_triangles();matrix=ob.parent.matrix_world.inverted()@ob.matrix_world;nm=matrix.to_3x3().inverted().transposed()
        mat=ob.data.materials[0].name;mi=names.index(mat);tx,ty=mi%4,mi//4
        for tri in me.loop_triangles:
            key=(ob.parent.name,mat);chunk=chunks.get(key,0)
            verts,triangles,uvs,normals=batches.setdefault((*key,chunk),([],[],[],[]))
            if len(verts)+3>60000:
                chunk+=1;chunks[key]=chunk
                verts,triangles,uvs,normals=batches.setdefault((*key,chunk),([],[],[],[]))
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
            for index,quantized in zip(indices,(a,b,c)):uvs[index]=quantized
            if abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<1e-10:
                for index,(u,v)in zip(indices,((.2,.2),(.8,.2),(.5,.8))):uvs[index]=((tx+u)/4,1-(ty+v)/4)
            triangles.append(tuple(indices))
    if BASE_BATCHES is None:BASE_BATCHES={k:v for k,v in batches.items()if k[0]=='HTHoverBase'}
    else:
        batches={k:v for k,v in batches.items()if k[0]!='HTHoverBase'};batches.update(BASE_BATCHES)
    if canonical_base:
        batches={k:v for k,v in batches.items()if k[0]!='HTHoverBase'}
        for s in canonical_base.shapes:
            if s.parent.name=='HTHoverBase':
                group,mat,chunk=s.name.rsplit('_',2)
                batches[(group,mat,int(chunk))]=(list(s.verts),list(s.tris),list(s.uvs),list(s.normals))
    for (group,mat,chunk),(verts,tris,uvs,normals)in batches.items():
        assert len(verts)<=60000
        shape=nif.createShapeFromData(group+'_'+mat+'_'+str(chunk),verts,tris,uvs,normals,parent=nodes[group]);p=shape.shader.properties
        shape.set_texture('Diffuse',r'textures\TTTD\DW_Atlas_d.dds');shape.set_texture('Normal',r'textures\TTTD\DW_Atlas_n.dds')
        p.Shader_Type=0;p.Shader_Flags_1=int(ShaderFlags1.SPECULAR|ShaderFlags1.ZBUFFER_TEST);p.Shader_Flags_2=int(ShaderFlags2.ZBUFFER_WRITE)
        p.Glossiness=30;p.Spec_Str=.55;p.Spec_Color=(.75,.68,.53);p.Alpha=1
        if mat in('Crystal','Rune'):
            p.Shader_Type=2;p.Shader_Flags_1|=int(ShaderFlags1.OWN_EMIT);p.Shader_Flags_2|=int(ShaderFlags2.GLOW_MAP)
            p.Emissive_Color=(*palette[names.index(mat)][1],1);p.Emissive_Mult=2.8
            shape.set_texture('Glow',r'textures\TTTD\DW_Atlas_g.dds')
        shape.save_shader_attributes()
    nif.save();read=NifFile(str(path));assert len(read.shapes)==len(batches)+3
    return {'kind':kind,'path':str(path),'triangles':sum(len(s.tris)for s in read.shapes),'shapes':len(read.shapes),'nodes':list(read.nodes)}

results=[]
if '--rebuild-family' not in sys.argv:
    raise SystemExit('Historical family seed builder. Current reviewed Rapid source is DW_Rapid.blend: use export_rapid.py, then bake_rapid_ao.py. Pass --rebuild-family only to intentionally replace every saved variant.')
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
