"""R5: deliberately shaped A chassis; sloping shoulder, curved underside,
recessed architectural panels and mechanically caged soul crystals.
"""
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD')
exec(compile((ROOT/'Source/Dwemer/build_dwemer.py').read_text(encoding='utf-8').split('\nresults=[]')[0],'build_dwemer_definitions','exec'))
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'evidence/CP005_ART_FIDELITY/R4/DW_Rapid.blend'))
groups={ob.name:ob for ob in bpy.context.scene.objects if ob.type=='EMPTY'}
parts=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob.parent]
materials={name:bpy.data.materials[name]for name in names}
for ob in list(parts):
    if ob.parent.name=='HTHoverBase':parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
groups['HTYaw'].location.z-=.13;bpy.context.view_layer.update()
# Remove the old tall pedestal's upper bearing; replace with the shallow A race.
for ob in list(parts):
    if ob.name.split('.')[0]in ('Yaw_bearing','Yaw_race'):parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
def lathe(name,profile,mat='Bronze',segments=96):
    vs=[(r*math.cos(k*math.tau/segments),r*math.sin(k*math.tau/segments),z)for r,z in profile for k in range(segments)]
    faces=[]
    for j in range(len(profile)):
        jj=(j+1)%len(profile)
        for k in range(segments):kk=(k+1)%segments;faces.append((j*segments+k,j*segments+kk,jj*segments+kk,jj*segments+k))
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);finish(ob,name,mat,'HTHoverBase')
lathe('A_shaped_pressure_shell',[(.28,.21),(.39,.17),(.51,.19),(.60,.235),(.65,.29),(.675,.34),(.675,.465),(.65,.51),(.60,.554),(.55,.585),(.31,.585),(.29,.55),(.29,.25)])
lathe('A_sloped_upper_armor',[(.315,.588),(.55,.588),(.635,.535),(.646,.518),(.637,.508),(.54,.568),(.315,.568)],'Bronze')
for z,r,width in [(.524,.643,.010),(.493,.666,.008),(.306,.666,.012),(.275,.640,.009),(.575,.552,.009)]:
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=8,location=(0,0,z),major_radius=r,minor_radius=width)
    finish(bpy.context.object,'Rounded_machined_lip','Gold','HTHoverBase')
tube('Band_recess',(0,0,.401),.678,.670,.157,'Dark')
for k in range(12):
    a=k*math.tau/12;b=(k+1)*math.tau/12
    sector('Architectural_panel_frame',.676,.694,.322,.479,a+.012,b-.012,'Gold')
    sector('Recessed_bronze_field',.693,.696,.342,.459,a+.036,b-.036,'Bronze')
    # Continuous angular fret: bronze relief on an inset dark channel.
    for offset in [.075,.25,.415]:
        t=a+offset;rad=Vector((math.cos(t),math.sin(t),0));tan=Vector((-math.sin(t),math.cos(t),0));p=rad*.699+Vector((0,0,.400))
        pattern=[(-.034,-.043),(-.034,.037),(.030,.037),(.030,-.020),(-.009,-.020),(-.009,.010),(.011,.010)]
        for (u,z),(uu,zz)in zip(pattern,pattern[1:]):
            rod('Inset_fret_channel',p+tan*u+Vector((0,0,z)),p+tan*uu+Vector((0,0,zz)),.006,'Dark')
            rod('Fret_relief',p+rad*.003+tan*u+Vector((0,0,z)),p+rad*.003+tan*uu+Vector((0,0,zz)),.0025,'Gold')
    t=a+math.pi/12
    rod('Shoulder_panel_seam',(.351*math.cos(a),.351*math.sin(a),.592),(.626*math.cos(a),.626*math.sin(a),.543),.003,'Dark')
    cyl('Shoulder_bolt_seat',(.483*math.cos(t),.483*math.sin(t),.592),.026,.009,'Dark',verts=16)
    cyl('Shoulder_bolt',(.483*math.cos(t),.483*math.sin(t),.600),.015,.014,'Pale',verts=8)
    # Stepped lower bowl ribs continue into the rounded outer body.
    rod('Underbelly_rib',(.39*math.cos(a),.39*math.sin(a),.185),(.625*math.cos(a),.625*math.sin(a),.274),.012,'Bronze')
for k in range(3):
    a=math.pi/2+k*math.tau/3;rad=Vector((math.cos(a),math.sin(a),0));tan=Vector((-math.sin(a),math.cos(a),0));p=rad*.667+Vector((0,0,.400))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.151,depth=.065,location=p-rad*.008)
    ob=bpy.context.object;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=rad.to_track_quat('Z','Y');finish(ob,'Inset_crystal_socket','Dark','HTHoverBase')
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=p,rotation=(0,0,a-math.pi/2))
    ob=bpy.context.object;ob.scale=(.102,.072,.123);finish(ob,'Recessed_soul_crystal','Crystal','HTHoverBase')
    for j in range(32):
        t0=j*math.tau/32;t1=(j+1)*math.tau/32
        rod('Oval_bronze_bezel',p+rad*.045+tan*.134*math.cos(t0)+Vector((0,0,.155*math.sin(t0))),p+rad*.045+tan*.134*math.cos(t1)+Vector((0,0,.155*math.sin(t1))),.012,'Gold')
    rod('Crystal_vertical_guard',p+rad*.080+Vector((0,0,-.165)),p+rad*.080+Vector((0,0,.165)),.011,'Bronze')
    rod('Crystal_horizontal_guard',p+rad*.080-tan*.140,p+rad*.080+tan*.140,.010,'Bronze')
    for dz in [-.171,.171]:
        gem('Cage_load_anchor',p-rad*.004+Vector((0,0,dz)),(.031,.034,.037),'Gold')
cyl('Lower_glow_core',(0,0,.169),.29,.018,'Crystal')
tube('Glow_core_recess',(0,0,.178),.35,.29,.032,'Iron')
cyl('Shallow_yaw_socket',(0,0,.614),.31,.055,'Iron')
tube('Yaw_lower_machined_race',(0,0,.642),.328,.268,.022,'Gold')
cyl('A_yaw_spindle',(0,0,.685),.263,.095,'Bronze','HTYaw')
tube('A_yaw_upper_lip',(0,0,.718),.275,.235,.025,'Gold','HTYaw')
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Source/Dwemer/DW_Rapid.blend'))
report=export('Rapid',[(0,1.07,.145),(-.126,1.07,-.073),(.126,1.07,-.073)])
(ROOT/'evidence/CP005_ART_FIDELITY/RAPID_R5_EXPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('RAPID_R5_CHASSIS_EXPORTED')
