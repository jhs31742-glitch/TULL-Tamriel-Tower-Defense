"""Sequential, fail-closed module build/validate/render pipeline."""
from pathlib import Path
import subprocess,sys,shutil,json,hashlib
ROOT=Path(r'G:\SkyrimDev\TTTD');S=ROOT/'Source/Dwemer';E=ROOT/'evidence/CP006_DWEMER_VARIANTS'
BLENDER=r'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
kind=sys.argv[1];assert kind in ('Rapid','Heavy','LongRange','Howitzer')
def run(label,script,*args,blender=True):
    command=([BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',str(S/script),'--',*args]if blender else [sys.executable,str(S/script),*args])
    with (E/(kind+'_'+label+'.log')).open('w',encoding='utf-8')as log:subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
    print(kind,label,'PASS',flush=True)
if '--source'in sys.argv:run('EXPORT','export_reviewed_variant.py',kind)
elif '--skip-build'not in sys.argv:run('BUILD','build_variant.py',kind)
model=ROOT/'assets/Data/meshes/TTTD/Towers'/('TTTD_'+kind+'.nif')
shutil.copy2(ROOT/'assets/Data/meshes/TTTD'/('DW_'+kind+'.nif'),model)
run('AO','bake_rapid_ao.py',kind)
run('GEOMETRY','verify_dwemer.py',kind,blender=False)
run('MOTION','check_rapid_nif_motion.py',kind)
motion=json.loads(((ROOT/'evidence/CP005_ART_FIDELITY/RAPID_NIF_MOTION.json')if kind=='Rapid'else E/(kind+'_NIF_MOTION.json')).read_text())
assert motion['status']=='PASS'and motion['sha256']==hashlib.sha256(model.read_bytes()).hexdigest()
run('RENDER','render_dwemer.py',kind,'--poses')
dest=E/'PREVIEW';dest.mkdir(exist_ok=True)
for p in (ROOT/'evidence/CP004_DWEMER_DEPLOY/PREVIEW').glob(kind+'*_NIF.png'):shutil.copy2(p,dest/p.name)
print(kind,'PIPELINE_COMPLETE',flush=True)
