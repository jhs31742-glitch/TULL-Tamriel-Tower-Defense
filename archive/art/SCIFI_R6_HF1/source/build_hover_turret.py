import bpy, math, json, sys, os
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
OUT=Path(sys.argv[sys.argv.index("--")+1])
for d in ["Source","Preview","Data/meshes/HoverTurret","Data/textures/HoverTurret"]:
    (OUT/d).mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
# Authored geometry, no reference mesh or texture is imported.
palette=[
("Armor",(.12,.19,.21),.54,.52),
("Steel",(.23,.27,.28),.78,.42),
("Dark",(.045,.06,.065),.8,.40),
("Brass",(.34,.24,.11),.70,.47),
("Light",(.43,.48,.46),.72,.37),
("Glow",(.025,.40,.34),.25,.40),
("Rubber",(.022,.028,.029),.1,.65),
("Hot",(.12,.20,.22),.75,.35)]
mats={}; rng=np.random.default_rng(7247)
W=1024
pixels=np.zeros((W,W,4),dtype=np.float32);pixels[:,:,3]=1
glow=np.zeros_like(pixels);glow[:,:,3]=1
for i,(name,color,metal,rough) in enumerate(palette):
    tx,ty=i%4,i//4
    noise=rng.normal(0,.012,(256,256,1))
    a=np.clip(np.array(color).reshape(1,1,3)+noise,0,1)
    # Shared subtle milled finish; face UVs avoid all tile boundaries.
    yy,xx=np.mgrid[0:256,0:256]
    grunge=(np.sin(xx*.043+np.cos(yy*.071))*np.sin(yy*.029+np.sin(xx*.081))+1)/2
    a*=.82+.25*grunge[:,:,None]
    if name not in ["Glow","Rubber"]:
        for scratch in range(80):
            sx,sy=rng.uniform(0,256,2);length=rng.uniform(3,20);angle=rng.uniform(-.8,.8)
            dx=xx-sx;dy=yy-sy
            along=dx*np.cos(angle)+dy*np.sin(angle)
            across=-dx*np.sin(angle)+dy*np.cos(angle)
            mask=np.clip(1-np.abs(across)/rng.uniform(.35,1.1),0,1)*((along>0)&(along<length))
            mix=mask[:,:,None]*rng.uniform(.07,.23)
            a=a*(1-mix)+np.array([.40,.43,.43])[None,None,:]*mix
        stain=np.clip((grunge-.72)*1.7,0,.26)[:,:,None]
        a=a*(1-stain)+np.array([.12,.085,.05])[None,None,:]*stain
    pixels[ty*256:(ty+1)*256,tx*256:(tx+1)*256,:3]=a
    if name=="Glow":glow[ty*256:(ty+1)*256,tx*256:(tx+1)*256,:3]=color
atlas=bpy.data.images.new("HT_Atlas_d",width=W,height=W)
atlas.pixels.foreach_set(pixels.ravel());atlas.filepath_raw=str(OUT/"Source/HT_Atlas_d.png");atlas.file_format="PNG";atlas.save()
gmap=bpy.data.images.new("HT_Atlas_g",width=W,height=W)
gmap.pixels.foreach_set(glow.ravel());gmap.filepath_raw=str(OUT/"Source/HT_Atlas_g.png");gmap.file_format="PNG";gmap.save()
normal=bpy.data.images.new("HT_Atlas_n",width=256,height=256)
nn=np.ones((256,256,4),dtype=np.float32)
height=rng.normal(0,.035,(256,256));gy,gx=np.gradient(height)
nn[:,:,0]=np.clip(.5-gx*.4,0,1);nn[:,:,1]=np.clip(.5+gy*.4,0,1);nn[:,:,2]=1;nn[:,:,3]=.45
normal.colorspace_settings.name="Non-Color";normal.pixels.foreach_set(nn.ravel());normal.filepath_raw=str(OUT/"Source/HT_Atlas_n.png");normal.file_format="PNG";normal.save()
for i,(name,color,metal,rough) in enumerate(palette):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Metallic"].default_value=metal;bs.inputs["Roughness"].default_value=rough
    tx=m.node_tree.nodes.new("ShaderNodeTexImage");tx.image=atlas
    m.node_tree.links.new(tx.outputs["Color"],bs.inputs["Base Color"])
    if name=="Glow":
        bs.inputs["Emission Color"].default_value=(*color,1)
        bs.inputs["Emission Strength"].default_value=1.8
    mats[name]=m
groups={}
def empty(name,pos,parent=None):
    ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob)
    ob.location=pos
    if parent: ob.parent=groups[parent]
    groups[name]=ob
    return ob
empty("HTRoot",(0,0,0))
empty("HTHoverBase",(0,0,0),"HTRoot")
empty("HTYaw",(0,0,.95),"HTRoot")
empty("HTPitch",(0,.33,.626667),"HTYaw")
empty("HTRecoil",(0,0,0),"HTPitch")
empty("HTBarrelSpin",(0,0,0),"HTRecoil")
for i,(x,z) in enumerate([(0,.20),(-.17,-.09),(.17,-.09)]):
    empty("HTMuzzle"+str(i+1),(x,.95,z-.006667),"HTBarrelSpin")
# Every component is specified in rest-world coordinates for authoring.
parts=[]
def finish(ob,name,mat,group,bevel=0):
    ob.name=name;ob.data.materials.append(mats[mat])
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if mat=="Armor" and bevel:
        ob.data.materials.append(mats["Steel"])
    if len(ob.data.polygons)>12:
        for poly in ob.data.polygons:
            poly.use_smooth=abs(poly.normal.z)<.95
    if bevel:
        mod=ob.modifiers.new("Manufactured_edges","BEVEL");mod.width=bevel;mod.segments=3
        if mat=="Armor":mod.material=1
        mod.affect="EDGES"
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
    # Convert rest-world to the selected mechanical assembly.
    bpy.context.view_layer.update()
    world=ob.matrix_world.copy();ob.parent=groups[group]
    ob.matrix_world=world
    parts.append(ob)
    return ob
def box(name,pos,size,mat="Armor",group="HTHoverBase",bev=.025,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos,rotation=rot)
    ob=bpy.context.object;ob.scale=size
    return finish(ob,name,mat,group,bev)
def cyl(name,pos,r,depth,mat="Steel",group="HTHoverBase",axis="Z",verts=24,bev=.009):
    rot=(math.pi/2,0,0) if axis=="Y" else ((0,math.pi/2,0) if axis=="X" else (0,0,0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=pos,rotation=rot)
    return finish(bpy.context.object,name,mat,group,bev)
def tube(name,pos,ro,ri,length,mat="Steel",group="HTBarrelSpin",axis="Y",segments=24):
    vs=[];fs=[]
    for t in [-length/2,length/2]:
        for r in [ro,ri]:
            for k in range(segments):
                a=k*2*math.pi/segments
                vs.append((r*math.cos(a),t,r*math.sin(a)) if axis=="Y" else (r*math.cos(a),r*math.sin(a),t))
    for k in range(segments):
        j=(k+1)%segments
        fs.extend([(k,j,2*segments+j,2*segments+k),
                   (segments+j,segments+k,3*segments+k,3*segments+j),
                   (2*segments+k,2*segments+j,3*segments+j,3*segments+k),
                   (j,k,segments+k,segments+j)])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);ob.location=pos
    bpy.ops.object.select_all(action="DESELECT");ob.select_set(True);bpy.context.view_layer.objects.active=ob
    return finish(ob,name,mat,group)
def rod(name,a,b,r=.025,mat="Steel",group="HTHoverBase"):
    a,b=Vector(a),Vector(b);delta=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=delta.length,location=(a+b)/2)
    ob=bpy.context.object;ob.rotation_euler=delta.to_track_quat("Z","Y").to_euler()
    return finish(ob,name,mat,group,.005)
def ellipsoid(name,pos,size,mat,group):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=pos)
    ob=bpy.context.object;ob.scale=tuple(v/2 for v in size)
    for p in ob.data.polygons:p.use_smooth=True
    return finish(ob,name,mat,group)
def shield(side):
    yz=[(-.10,1.30),(.32,1.32),(.44,1.73),(.26,1.95),(-.10,1.82)]
    vs=[(side*.405+x,y,z) for x in [-.065,.065] for y,z in yz]
    fs=[tuple(range(4,-1,-1)),tuple(range(5,10))]
    for k in range(5):fs.append((k,(k+1)%5,(k+1)%5+5,k+5))
    me=bpy.data.meshes.new("Shield");me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new("Tapered_armour_shield",me);bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT");ob.select_set(True);bpy.context.view_layer.objects.active=ob
    return finish(ob,"Tapered_armour_shield","Armor","HTYaw",.025)
# Suspended lower hull and three directional levitation pods.
cyl("Lower_armoured_drum",(0,0,.49),.48,.23,"Dark",verts=32)
cyl("Upper_base_armour",(0,0,.60),.50,.12,"Armor",verts=32)
tube("Upper_base_lip",(0,0,.67),.50,.455,.035,"Brass","HTHoverBase","Z",48)
cyl("Lower_ring",(0,0,.385),.43,.05,"Steel",verts=32)
tube("Hover_circumference",(0,0,.36),.435,.395,.035,"Glow","HTHoverBase","Z",48)
cyl("Field_core",(0,0,.39),.22,.10,"Glow",verts=32)
cyl("Field_core_cap",(0,0,.33),.19,.035,"Dark",verts=24)
for k in range(3):
    a=math.radians(90+120*k);u=Vector((math.cos(a),math.sin(a),0))
    p=u*.48;p.z=.49
    box("Hover_pod_"+str(k),p,(.28,.51,.20),"Armor",bev=.075,rot=(0,0,a-math.pi/2))
    p2=u*.50;p2.z=.395
    box("Pod_field_"+str(k),p2,(.20,.39,.025),"Glow",bev=.009,rot=(0,0,a-math.pi/2))
    for d in [-.075,0,.075]:
        pp=u*(.54+d);pp.z=.60
        box("Pod_rib",pp,(.22,.025,.025),"Steel",bev=.004,rot=(0,0,a-math.pi/2))
    inner=u*.21;inner.z=.75;outer=u*.36;outer.z=.63
    rod("Suspension_link",inner,outer,.041,"Steel")
    cyl("Pod_fastener",(p.x,p.y,.605),.026,.026,"Brass",verts=12)
# Neck and exposed hydraulic detail.
cyl("Neck",(0,0,.79),.17,.24,"Dark")
for k in range(4):
    a=k*math.pi/2
    rod("Neck_piston",(math.cos(a)*.19,math.sin(a)*.19,.68),(math.cos(a+.4)*.22,math.sin(a+.4)*.22,.91),.028,"Steel")
cyl("Yaw_bearing",(0,0,.94),.33,.095,"Steel",group="HTYaw",verts=32)
cyl("Yaw_brass_race",(0,0,.976),.34,.025,"Brass",group="HTYaw",verts=32,bev=.004)
tube("Yaw_sensor_band",(0,0,1.0),.302,.28,.025,"Glow","HTYaw","Z",32)
box("Elevation_yoke",(0,.18,1.02),(.70,.48,.07),"Dark","HTYaw",.035)
for side in [-1,1]:
    box("Trunnion_support",(side*.40,.33,1.335),(.12,.20,.60),"Armor","HTYaw",.035)
    cyl("Pitch_joint",(side*.48,.33,1.576667),.14,.08,"Steel","HTYaw","X")
    cyl("Pitch_joint_inset",(side*.527,.33,1.576667),.086,.018,"Dark","HTYaw","X",16,.003)
    cyl("Pitch_joint_bolt",(side*.54,.33,1.576667),.036,.018,"Brass","HTYaw","X",8,.002)
# Broad rear housing with side armour, separate from the yaw base.
ellipsoid("Rear_control_and_cooling_housing",(0,-.50,1.30),(.59,.38,.42),"Armor","HTYaw")
ellipsoid("Rear_maintenance_cover",(0,-.70,1.30),(.44,.10,.30),"Dark","HTYaw")
box("Upper_spine",(0,-.50,1.53),(.26,.31,.06),"Steel","HTYaw",.025)
box("Spine_inlay",(0,-.50,1.565),(.09,.22,.012),"Brass","HTYaw",.004)
for side in [-1,1]:
    ellipsoid("Side_electronics_housing",(side*.40,-.50,1.30),(.20,.40,.30),"Armor","HTYaw")
    box("Side_housing_lid",(side*.51,-.50,1.30),(.025,.27,.19),"Steel","HTYaw",.009)
    for q in range(5):
        box("Cooling_slot",(side*.528,-.61+q*.055,1.30),(.012,.024,.125),"Dark","HTYaw",.003)
    # Upright shields make the front silhouette legible without reproducing logos.
    shield(side)
    box("Shield_side_panel",(side*.476,.10,1.62),(.015,.28,.32),"Steel","HTYaw",.008)
    box("Shield_tip_trim",(side*.405,.24,1.936),(.145,.31,.025),"Brass","HTYaw",.007)

    box("Status_light",(side*.51,-.64,1.38),(.015,.042,.055),"Glow","HTYaw",.004)
# Three hollow barrels with brass breech, dark bores and grouped recoil assembly.
cyl("Barrel_breech",(0,.33,1.346667),.29,.18,"Brass","HTRecoil","Y",24,.016)
cyl("Barrel_rear_seal",(0,.44,1.346667),.255,.045,"Dark","HTBarrelSpin","Y",24,.004)
for i,(x,z) in enumerate([(0,1.54),(-.17,1.25),(.17,1.25)]):
    tube("Barrel_sleeve_"+str(i),(x,.77,z),.086,.057,.65,"Steel")
    tube("Barrel_root_"+str(i),(x,.52,z),.103,.057,.13,"Dark")
    tube("Muzzle_"+str(i),(x,1.18,z),.108,.059,.20,"Steel")
    tube("Muzzle_brass_band_"+str(i),(x,1.105,z),.112,.100,.035,"Brass")
    cyl("Bore_shadow_"+str(i),(x,1.035,z),.056,.010,"Dark","HTBarrelSpin","Y",24,.0)
    tube("Heat_stained_tip",(x,1.255,z),.109,.059,.045,"Hot")
    for bandY in [.67,.90]:
        tube("Barrel_ferrule",(x,bandY,z),.091,.083,.04,"Dark")
# Exposed fasteners, barrel jacket and flexible service lines.
for side in [-1,1]:
    for z in [1.49,1.74]:
        for y in [.01,.19]:
            cyl("Armour_socket_bolt",(side*.491,y,z),.018,.018,"Dark","HTYaw","X",12,.003)
    for q in range(3):
        cyl("Receiver_fastener",(side*.53,-.61+q*.10,1.38),.018,.016,"Brass","HTYaw","X",12,.003)
    curve=bpy.data.curves.new("Service_conduit","CURVE");curve.dimensions="3D";curve.bevel_depth=.020;curve.bevel_resolution=2
    spl=curve.splines.new("BEZIER");spl.bezier_points.add(3)
    for pt,co in zip(spl.bezier_points,[(side*.16,-.23,1.00),(side*.25,-.28,1.03),(side*.27,-.48,1.08),(side*.20,-.49,1.16)]):
        pt.co=co;pt.handle_left_type="AUTO";pt.handle_right_type="AUTO"
    ob=bpy.data.objects.new("Armoured_service_hose",curve);bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT");ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target="MESH");finish(bpy.context.object,"Armoured_service_hose","Rubber","HTYaw")
box("Sight_mount_base",(0,.34,1.638),(.13,.19,.026),"Steel","HTRecoil",.004)
box("Sight_pedestal",(0,.38,1.685),(.10,.17,.095),"Steel","HTRecoil",.009)
box("Upper_sight",(0,.38,1.78),(.14,.23,.10),"Dark","HTRecoil",.018)
box("Sight_lens",(0,.503,1.78),(.08,.012,.045),"Glow","HTRecoil",.003)
# The ammunition cassette is carried by the elevation cradle. Only the rotor and
# barrels spin; the feed casing and recoil rails do not. Housing is behind yaw pivot.
cyl("Ammunition_cassette",(0,.065,1.346667),.295,.25,"Armor","HTPitch","Y",40,.018)
tube("Cassette_feed_lip",(0,.205,1.346667),.30,.27,.035,"Brass","HTPitch","Y",40)
cyl("Cassette_back_cover",(0,-.073,1.346667),.265,.035,"Dark","HTPitch","Y",32,.01)
box("Cassette_latch",(0,-.10,1.52),(.10,.055,.085),"Steel","HTPitch",.009)
for side in [-1,1]:
    cyl("Elevation_axle",(side*.30,.33,1.346667),.065,.42,"Steel","HTPitch","X",24,.005)
    rod("Recoil_slide_rail",(side*.235,.05,1.12),(side*.235,.49,1.12),.028,"Steel","HTPitch")
    box("Recoil_saddle",(side*.21,.48,1.17),(.10,.12,.15),"Steel","HTRecoil",.014)
    cyl("Recoil_buffer",(side*.235,.06,1.12),.05,.13,"Dark","HTPitch","Y",16,.005)
    rod("Rear_module_brace",(side*.20,-.12,1.01),(side*.20,-.49,1.16),.035,"Steel","HTYaw")
tube("Forward_barrel_support",(0,1.005,1.346667),.308,.259,.07,"Dark","HTBarrelSpin","Y",48)
tube("Rotor_bearing",(0,.52,1.346667),.285,.245,.055,"Steel","HTBarrelSpin","Y",40)
for k in range(12):
    a=k*math.pi/6
    x=.29*math.cos(a);z=1.346667+.29*math.sin(a)
    cyl("Feed_ring_fastener",(x,.221,z),.012,.012,"Steel","HTPitch","Y",8,0)
for k in range(12):
    a=k*math.pi/6
    box("Generator_vent",(.482*math.cos(a),.482*math.sin(a),.495),(.068,.014,.08),"Dark","HTHoverBase",.003,rot=(0,0,a-math.pi/2))
# Rebase all gun-cradle geometry upward along with its raised bearings.
pitchparts={"HTPitch","HTRecoil","HTBarrelSpin"}
for ob in parts:
    if ob.parent.name in pitchparts:
        ob.location.z+=.23
# Mechanical rest pose check: muzzle points remain parented to the spin rotor.
bpy.context.view_layer.update()
# Bevelled, split-normal mesh export, grouped into one shape per assembly/material.
bpy.context.view_layer.update()
meshes={}
bounds=[]
for ob in parts:
    mesh=ob.data
    mesh.calc_loop_triangles()
    parent=ob.parent

    matrix=parent.matrix_world.inverted()@ob.matrix_world
    normalmatrix=matrix.to_3x3().inverted().transposed()
    for tri in mesh.loop_triangles:
        matname=ob.material_slots[tri.material_index].material.name
        key=(parent.name,matname)
        vs,ns,uvs,tris=meshes.setdefault(key,[[],[],[],[]])
        mi=list(mats).index(matname);tx,ty=mi%4,mi//4
        ids=[]
        for li in tri.loops:
            vid=mesh.loops[li].vertex_index
            v=mesh.vertices[vid].co; p=matrix@v
            no=normalmatrix@mesh.corner_normals[li].vector;no.normalize()
            # Triplanar face UVs within an atlas tile, no seams between materials.
            a=max(range(3),key=lambda q:abs(no[q]))
            axes=[q for q in range(3) if q!=a]
            u=.15+(.5+.5*math.sin(v[axes[0]]*9))*.70
            vv=.15+(.5+.5*math.sin(v[axes[1]]*9))*.70
            ids.append(len(vs));vs.append(tuple(p));ns.append(tuple(no));uvs.append(((tx+u)/4,(ty+vv)/4))
            bounds.append(tuple(ob.matrix_world@v))
        tris.append(tuple(ids))
# Create a real SSE stream-100 asset using installed Nifly factories.
sys.path.insert(0,r"C:\Users\jhs31\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons\io_scene_nifly")
from pyn.pynifly import NifFile
from pyn.structs import TransformBuf
from pyn.nifconstants import ShaderFlags1,ShaderFlags2
nif=NifFile();nif.initialize("SKYRIMSE",str(OUT/"Data/meshes/HoverTurret/HT_HoverTurret_R6.nif"),"BSFadeNode","HTRoot")
nifnodes={"HTRoot":nif.root}
SCALE=70.0
for name,ob in groups.items():
    if name=="HTRoot":continue
    xf=TransformBuf();xf.set_identity();xf.translation=tuple(ob.location*SCALE)
    nifnodes[name]=nif.add_node(name,xf,nifnodes[ob.parent.name])
for (group,mat),(vs,ns,uvs,tris) in meshes.items():
    sh=nif.createShapeFromData(group+"_"+mat,[tuple(c*SCALE for c in v) for v in vs],tris,uvs,ns,parent=nifnodes[group])
    sh.set_texture("Diffuse",r"textures\HoverTurret\HT_Atlas_d.dds")
    sh.set_texture("Normal",r"textures\HoverTurret\HT_Atlas_n.dds")
    sp=sh.shader.properties
    sp.Shader_Flags_1=int(ShaderFlags1.SPECULAR|ShaderFlags1.ZBUFFER_TEST)
    sp.Shader_Flags_2=int(ShaderFlags2.ZBUFFER_WRITE)
    sp.Alpha=1;sp.Glossiness=22;sp.Spec_Str=.45;sp.Spec_Color=(.7,.7,.7)
    if mat=="Glow":
        sp.Shader_Type=2
        sp.Shader_Flags_1|=int(ShaderFlags1.OWN_EMIT)
        sp.Shader_Flags_2|=int(ShaderFlags2.GLOW_MAP)
        sp.Emissive_Color=(.05,.68,.61,1);sp.Emissive_Mult=2.2
        sh.set_texture("Glow",r"textures\HoverTurret\HT_Atlas_g.dds")
    sh.save_shader_attributes()
nif.save()
check=NifFile(str(OUT/"Data/meshes/HoverTurret/HT_HoverTurret_R6.nif"))
assert check.game=="SKYRIMSE"
assert len(check.shapes)==len(meshes)
assert all(len(s.verts)>0 and len(s.tris)>0 for s in check.shapes)
assert all(k in check.nodes for k in groups)
# Assign identical UVs to Blender geometry so preview uses the authored atlas too.
for ob in parts:
    layer=ob.data.uv_layers.new(name="HT_Atlas_UV");layer.active_render=True;ob.data.uv_layers.active_index=len(ob.data.uv_layers)-1
    for poly in ob.data.polygons:
        mi=list(mats).index(ob.material_slots[poly.material_index].material.name);tx,ty=mi%4,mi//4
        a=max(range(3),key=lambda q:abs(poly.normal[q]));axes=[q for q in range(3) if q!=a]
        for li in poly.loop_indices:
            v=ob.data.vertices[ob.data.loops[li].vertex_index].co
            u=.15+(.5+.5*math.sin(v[axes[0]]*9))*.70
            vv=.15+(.5+.5*math.sin(v[axes[1]]*9))*.70
            layer.data[li].uv=((tx+u)/4,(ty+vv)/4)
# Ground is preview-only, the lowest visible turret surface is 0.3125m above it.
bpy.ops.mesh.primitive_plane_add(size=200)
ground=bpy.context.object;ground.name="PREVIEW_Ground"
gm=bpy.data.materials.new("PREVIEW_Ground");gm.diffuse_color=(.055,.067,.07,1);gm.use_nodes=True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.055,.067,.07,1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.82;ground.data.materials.append(gm)
# Local glow bounce is studio-only: NIF contains no runtime light or particle object.
bpy.ops.object.light_add(type="POINT",location=(0,0,.29));bpy.context.object.data.energy=18;bpy.context.object.data.color=(.08,.8,.65)
def area(name,pos,power,color,size):
    bpy.ops.object.light_add(type="AREA",location=pos)
    light=bpy.context.object;light.name=name;light.data.energy=power;light.data.color=color;light.data.shape="DISK";light.data.size=size
    light.rotation_euler=(Vector((0,0,1))-light.location).to_track_quat("-Z","Y").to_euler()
area("Key",(3.5,4.5,6),950,(.78,.88,1),5)
area("Warm_rim",(-3,-2.5,4),1000,(1,.85,.67),3)
area("Fill",(-3,3,2.5),550,(.44,.7,.8),4)
scene=bpy.context.scene;scene.render.engine="CYCLES";scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=1200;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.world.color=(.12,.12,.12)
scene.view_settings.view_transform="AgX"
bpy.ops.object.camera_add();camera=bpy.context.object;camera.name="PREVIEW_Camera";scene.camera=camera
camera.data.type="ORTHO";camera.data.ortho_scale=3.45
def render(name,pos,target=(0,.18,1.0)):
    camera.location=pos;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=str(OUT/"Preview"/(name+".png"));bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Source/HT_HoverTurret_R6.blend"))
for name,pos in [("01_Front_ThreeQuarter",(3.5,5.5,3.5)),("02_Rear_ThreeQuarter",(-3.8,-5,3.2)),("03_Front",(0,6,2.0))]:
    render(name,pos)
groups["HTYaw"].rotation_euler.z=math.radians(-22)
groups["HTPitch"].rotation_euler.x=math.radians(70)
groups["HTBarrelSpin"].rotation_euler.y=math.radians(35)
render("04_Air_Target_70deg",(3.5,5.5,3.5),target=(0,.1,1.1))
groups["HTYaw"].rotation_euler.z=0;groups["HTPitch"].rotation_euler.x=0;groups["HTBarrelSpin"].rotation_euler.y=0
report={"model":"HT Hover Turret R6","authorship":"Procedurally authored geometry and textures; attached views used only as visual reference.",
        "game":"SKYRIMSE","nif_shapes":len(check.shapes),"triangles":sum(len(s.tris) for s in check.shapes),
        "nodes":list(groups),"lowest_vertex_units":min(v[2] for v in bounds)*SCALE,
        "highest_vertex_units":max(v[2] for v in bounds)*SCALE,
        "blender":"4.5.1","verification":"Nifly export/readback only; no independent engine validation; runtime NOT_RUN",
        "aim_demonstration":"Separate yaw, pitch and forward-axis barrel spin nodes. Preview pitch +70 deg, yaw -22 deg, barrel spin +35 deg. Runtime implementation not connected.",
        "mechanical_layout":"Three hover pods and generator; structural yaw ring; twin elevated trunnions; pitch-carried ammo cassette; nonspinning recoil rails; spinning barrel cage and three inherited muzzle markers; rear controller/cooling housing.",
        "scope":"Asset concept only. No ESP, DLL, scripts, collision or animation controllers. Ground and studio lights are preview-only."}
(OUT/"Source/asset_geometry.json").write_text(json.dumps({"groups":{k:{"parent":o.parent.name if o.parent else None,"position":list(o.location)} for k,o in groups.items()},
"shapes":[{"group":g,"material":m,"vertices":v,"normals":n,"uv":u,"triangles":t} for (g,m),(v,n,u,t) in meshes.items()]},separators=(",",":")))
(OUT/"RESULT.json").write_text(json.dumps(report,indent=2))
print("ASSET_GENERATION_OK",json.dumps(report))
