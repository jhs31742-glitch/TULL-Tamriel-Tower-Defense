"""Blender numerical tangent-space normal / specular-alpha atlas generation.
Run with Blender --background --factory-startup --python this_file.
No reference image is modified. Material tiles match the authored model UV atlas.
"""
import bpy,numpy as np,json
from pathlib import Path
ROOT=Path(r'G:\SkyrimDev\TTTD');OUT=ROOT/'evidence/CP003_HF1_SPAWN_CTD/SURFACE'
OUT.mkdir(parents=True,exist_ok=True)
size=1024;tile=256
normal=np.zeros((size,size,4),dtype=np.float32);normal[:,:,:3]=(.5,.5,1);normal[:,:,3]=.35
heightAtlas=np.zeros_like(normal);heightAtlas[:,:,3]=1
yy,xx=np.mgrid[0:tile,0:tile].astype(float)
rng=np.random.default_rng(193117)
names=['Armor','Steel','Dark','Brass','Light','Glow','Rubber','Hot']
records=[]
for index,name in enumerate(names):
    height=np.zeros((tile,tile),dtype=float)
    hnoise=rng.normal(0,1,(tile,tile))
    # Smooth micrograin instead of a random normal direction at each pixel.
    grain=(hnoise+np.roll(hnoise,1,0)+np.roll(hnoise,-1,0)+np.roll(hnoise,1,1)+np.roll(hnoise,-1,1))/5
    spec=np.full((tile,tile),{'Armor':.34,'Steel':.66,'Dark':.40,'Brass':.56,'Light':.60,'Glow':.12,'Rubber':.08,'Hot':.48}[name])
    if name=='Glow':
        pass
    elif name=='Rubber':
        height=.25*np.sin(xx*.65)+grain*.12
        spec+=grain*.008
    else:
        height=grain*({'Steel':.09,'Brass':.12,'Armor':.18}.get(name,.14))
        # Steel/hot: machining; armour/dark: faint rolled/cast surface.
        if name in ('Steel','Light','Hot'):
            height+=.13*np.sin(yy*.65)+.045*np.sin(yy*1.7+np.sin(xx*.03))
        else:height+=.055*np.sin(xx*.11+np.sin(yy*.07))
        for j in range(32 if name=='Armor' else 20):
            sx,sy=rng.uniform(12,244,2);angle=rng.uniform(-1.0,1.0)
            dx=xx-sx;dy=yy-sy
            along=dx*np.cos(angle)+dy*np.sin(angle);across=-dx*np.sin(angle)+dy*np.cos(angle)
            length=rng.uniform(7,40);width=rng.uniform(.65,1.4)
            cut=np.exp(-.5*(across/width)**2)*np.clip((length/2-np.abs(along))/3,0,1)
            height-=cut*rng.uniform(.35,.85);spec-=cut*.12
        for j in range(18):
            cx,cy=rng.uniform(8,248,2);r=rng.uniform(1.5,3.8)
            pit=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r*r))
            height-=pit*rng.uniform(.15,.6);spec-=pit*.06
        spec+=grain*.045
    dy,dx=np.gradient(height)
    # DirectX-style map used by this Skyrim NIF pipeline: +G for +image-bottom V derivative.
    vectors=np.stack((-dx,dy,np.ones_like(dx)),axis=-1)
    vectors/=np.linalg.norm(vectors,axis=-1,keepdims=True)
    rgb=vectors*.5+.5
    tx,ty=index%4,index//4;sl=np.s_[ty*tile:(ty+1)*tile,tx*tile:(tx+1)*tile]
    region=normal[sl];region[:,:,:3]=rgb;region[:,:,3]=np.clip(spec,.04,.9)
    h=np.clip(.5+height*.18,0,1);heightAtlas[sl][:,:,:3]=h[:,:,None]
    records.append({'material':name,'tile':[tx,ty],'normal_xy_rms':float(np.sqrt(np.mean(vectors[:,:,:2]**2))),'spec_alpha_mean':float(spec.mean())})
assert np.isfinite(normal).all() and normal.min()>=0 and normal.max()<=1
for name,pixels in [('HT_Atlas_n',normal),('HT_Surface_height_preview',heightAtlas)]:
    img=bpy.data.images.new(name,width=size,height=size,alpha=True)
    img.colorspace_settings.name='Non-Color';img.pixels.foreach_set(pixels.ravel())
    img.filepath_raw=str(OUT/(name+'.png'));img.file_format='PNG';img.save()
(OUT/'NORMAL_GENERATION.json').write_text(json.dumps({'resolution':size,'materials':records,'alpha':'material-specific specular mask','method':'unit tangent-space normals derived from procedural height gradients; DirectX green convention','silhouette_changes':False,'game_validation':'PENDING'},indent=2))
print('TTTD_SURFACE_NORMALS_GENERATED')
