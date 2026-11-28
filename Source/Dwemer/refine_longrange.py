"""Concept C correction: faceted/tapered engraved barrel and crystal arch."""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'evidence/CP006_DWEMER_VARIANTS/BEFORE/LongRange_Module_R1.blend'))
groups={o.name:o for o in bpy.context.scene.objects if o.type=='EMPTY'};parts=[o for o in bpy.context.scene.objects if o.type=='MESH'and o.parent];materials={name:bpy.data.materials[name]for name in names}
remove=('LongRange_rifled_bore','Breech_barrel_lock','Machined_jacket_end','Copper_expansion_seal','Precision_focusing_ring','Precision_stiffening_rail','Rail_receiver_mount','Precision_muzzle_crown','Sight_integral_mount','Optic_housing','Optic_retainer','Optic_lens','Receiver_armor_sector','Receiver_seam_bed','Receiver_longitudinal_rib')
for ob in list(parts):
    if ob.name.split('.')[0]in remove:parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
z=groups['HTPitch'].matrix_world.translation.z
def solid(name,verts,faces,mat,group='HTRecoil'):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);finish(ob,name,mat,group)
    for p in me.polygons:p.use_smooth=False
    return ob
profile=[(.12,.155),(.29,.145),(.46,.133),(1.22,.117),(1.36,.113),(1.86,.104),(1.93,.101)]
n=32;vs=[]
for inner in (False,True):
    for y,r in profile:
        for k in range(n):
            a=k*math.tau/n;phi=(a+math.pi/8)%(math.pi/4)-math.pi/8
            rr=.059 if inner else r*math.cos(math.pi/8)/math.cos(phi)
            vs.append((rr*math.cos(a),y,z+rr*math.sin(a)))
offset=n*len(profile);faces=[]
for j in range(len(profile)-1):
    for k in range(n):
        kk=(k+1)%n;a=j*n+k;b=j*n+kk;c=(j+1)*n+kk;d=(j+1)*n+k
        faces.extend([(a,b,c,d),(offset+d,offset+c,offset+b,offset+a)])
for ring in (0,len(profile)-1):
    for k in range(n):kk=(k+1)%n;a=ring*n+k;b=ring*n+kk;faces.append((a,offset+a,offset+b,b))
solid('C_faceted_tapered_barrel',vs,faces,'Iron')
for y,r in [(.20,.174),(.48,.151),(1.28,.138),(1.90,.119)]:
    ob=tube('C_octagonal_locking_band',(0,y,z),r,r*.73,.055,'Gold','HTRecoil','Y',n=8)
    for p in ob.data.polygons:p.use_smooth=False
def radius(y):
    for (a,r),(b,s)in zip(profile,profile[1:]):
        if a<=y<=b:return (r+(s-r)*(y-a)/(b-a))*math.cos(math.pi/8)
    return profile[-1][1]*math.cos(math.pi/8)
def strip(name,p,q,normal,width,mat):
    p,q=Vector(p),Vector(q);t=normal.cross(q-p).normalized()*width/2;d=normal*.001
    solid(name,[p-t,p+t,q+t,q-t,p-t+d,p+t+d,q+t+d,q-t+d],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
for normal,tangent in [(Vector((1,0,0)),Vector((0,0,1))),(Vector((-1,0,0)),Vector((0,0,1))),(Vector((0,0,1)),Vector((1,0,0))),(Vector((0,0,-1)),Vector((1,0,0)))]:
    for j in range(8):
        center=.41+j*.17;path=[(-.023,-.054),(-.023,.041),(.024,.041),(.024,-.026),(-.005,-.026),(-.005,.012),(.010,.012)]
        for (u,y),(v,yy)in zip(path,path[1:]):
            a=center+y;b=center+yy;p=normal*(radius(a)+.0007)+tangent*u+Vector((0,a,z));q=normal*(radius(b)+.0007)+tangent*v+Vector((0,b,z))
            strip('C_dark_engraving',p,q,normal,.006,'Dark')
            strip('C_fret_highlight',p+normal*.001,q+normal*.001,normal,.002,'Bronze')
for name,r,inner,L,y,mat in [('C_receiver_octagonal_armor',.312,.274,.31,-.075,'Bronze'),('C_receiver_front_frame',.322,.262,.036,.096,'Gold')]:
    ob=tube(name,(0,y,z),r,inner,L,mat,'HTRecoil','Y',n=8)
    for p in ob.data.polygons:p.use_smooth=False
cyl('C_octagonal_rear_plate',(0,-.345,z),.28,.035,'Bronze','HTRecoil','Y',8)
for k in range(8):
    a=k*math.tau/8;cyl('C_adapter_bolt',(.243*math.cos(a),.119,z+.243*math.sin(a)),.014,.018,'Iron','HTRecoil','Y',8)
# Crystal is physically held by a socket; arch roots in the receiver top.
box('C_crystal_socket_foot',(0,.12,z+.292),(.14,.14,.055),'Bronze','HTRecoil',.010)
cyl('C_crystal_socket',(0,.12,z+.348),.045,.070,'Gold','HTRecoil',verts=16)
gem('C_focusing_crystal',(0,.12,z+.429),(.053,.053,.073),'Crystal','HTRecoil')
arc=[];steps=24
for x in [-.022,.022]:
    for r in [.222,.263]:
        for k in range(steps+1):
            a=math.radians(50+130*k/steps);arc.append((x,.025+r*math.cos(a),z+.270+r*math.sin(a)))
nn=steps+1;faces=[]
for k in range(steps):faces.extend([(k,k+1,nn+k+1,nn+k),(2*nn+k,3*nn+k,3*nn+k+1,2*nn+k+1),(k,2*nn+k,2*nn+k+1,k+1),(nn+k,nn+k+1,3*nn+k+1,3*nn+k)])
faces.extend([(0,nn,3*nn,2*nn),(steps,2*nn+steps,3*nn+steps,nn+steps)])
solid('C_crystal_arch',arc,faces,'Gold')
box('C_arch_anchor',(0,-.225,z+.274),(.09,.10,.065),'Bronze','HTRecoil',.012)
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_LongRange.blend'))
print('LONGRANGE_C_GEOMETRY_REFINED')
