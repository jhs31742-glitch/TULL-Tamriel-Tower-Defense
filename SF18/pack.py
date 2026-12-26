"""Build a fresh SF18 FOMOD from the editable tree and a Release DLL."""
from pathlib import Path
import argparse, hashlib, itertools, json, zipfile, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
base=root/'Package'
dll='00 Core/SKSE/Plugins/TTTDNative.dll'
def check(ok,why):
    if not ok: raise ValueError(why)
def digest(b): return hashlib.sha256(b).hexdigest()
def validate(z):
    names=set(z.namelist())
    check(len(names)==len(z.namelist()),'duplicate paths')
    cfg=ET.fromstring(z.read('fomod/ModuleConfig.xml'))
    check(ET.fromstring(z.read('fomod/info.xml')).findtext('Version')=='1.0','release version')
    check({i.get('path') for i in cfg.iter() if i.tag in ('moduleImage','image')}==
          {n for n in names if n.startswith('fomod/images/')},'FOMOD images')
    for lang,theme in itertools.product(('ko','en'),('dwemer','navy','red')):
        flags=dict(tttd_lang=lang,tttd_family='dwemer' if theme=='dwemer' else 'sf',tttd_color=theme)
        pat,=[p for p in cfg.findall('.//pattern') if all(flags.get(d.get('flag'))==d.get('value') for d in p.findall('.//flagDependency'))]
        files={}
        for d in sorted(cfg.findall('.//requiredInstallFiles/folder')+pat.findall('files/folder'),key=lambda x:int(x.get('priority'))):
            prefix=d.get('source').replace('\\','/')+'/'
            files.update({n[len(prefix):]:n for n in names if n.startswith(prefix)})
        check(sum(n.endswith('.esp') for n in files)==1 and files['SKSE/Plugins/TTTDNative.dll']==dll,'plugin')
        check(sum(n.endswith('.pex') for n in files)==6,'Papyrus')
        check(any(n.startswith('PrismaUI/views/TTTD/') and n.endswith('.html') for n in files),'PrismaUI')
        for n,path in files.items():
            if n.endswith(('.js','.html')):
                data=z.read(path)
                check(not any(k in data for k in (b'debug:ex_',b'debug:materials',b'boot:replay',b'data-tab="debug"',b'build-version',b'settings:dev:')),path)
        print(lang,theme,len(files),'overlay OK')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('dll',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--edited',action='store_true',help='Allow deliberate changes to package inputs')
    a=ap.parse_args()
    baseline=json.loads((root/'sha256.json').read_text())
    overrides=json.loads((root/'metadata-only.json').read_text())
    baseline.update(overrides)
    binary=a.dll.read_bytes()
    check(b'1.0-SF18' in binary and not any(k in binary for k in (b'debug:ex_unlock',b'debug:materials',b'debug:complete_all')),'Expected SF18 release DLL')
    files={p.relative_to(base).as_posix():p for p in base.rglob('*') if p.is_file()}
    check(dll not in files,'DLL must come from build')
    if not a.edited: check(set(files)|{dll}==set(baseline),'Unexpected package tree')
    check(not a.output.exists(),'Choose a new output path')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    tmp=a.output.with_suffix('.zip.partial')
    hashes={}
    with zipfile.ZipFile(tmp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for n in sorted(set(files)|{dll}):
            b=binary if n==dll else files[n].read_bytes()
            hashes[n]=digest(b)
            if n!=dll and not a.edited: check(hashes[n]==baseline[n],n)
            z.writestr(n,b)
    with zipfile.ZipFile(tmp) as z:
        check({n:digest(z.read(n)) for n in z.namelist()}==hashes,'Readback mismatch')
        validate(z)
    tmp.rename(a.output)
    print(len(hashes),'verified entries, DLL SHA256',hashes[dll])
if __name__=='__main__': main()
