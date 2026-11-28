from pathlib import Path
import json,hashlib,re,shutil
r=Path('G:/SkyrimDev/TTTD');e=Path(__file__).parent;src=Path('G:/SkyrimDev/BasicAttackMagic/tools/formation_editor');out=r/'Source/Tools/HologramEditor';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not (e/'ORIGINAL_EDITOR_PRE_HASHES.json').exists():(e/'ORIGINAL_EDITOR_PRE_HASHES.json').write_text(json.dumps({str(p):sha(p) for p in src.rglob('*') if p.is_file()},indent=2))
mod=Path('H:/Modding 2/File Mod Skyrim SE/mods/TULL Tamriel Tower Defense - DEV')
if not (e/'PROTECTED_PRE_HASHES.json').exists():(e/'PROTECTED_PRE_HASHES.json').write_text(json.dumps({str(p):sha(p) for p in list((r/'Source/Native').iterdir())+list(mod.rglob('*')) if p.is_file()},indent=2))
shutil.copy2(src/'engine.js',out/'engine.js');app=(src/'app.js').read_text(encoding='utf-8').replace('tullFormation','tttdHologram').replace("||'en',lib=","||'kr',lib=")
needle="ctx.strokeStyle=color;ctx.fillStyle=color+'22';";assert app.count(needle)==1
app=app.replace(needle,"if(a.group==='TTTD_HOLOGRAM'&&globalThis.TTTDHologramDraw){TTTDHologramDraw(ctx,c,a,point,v=>projection(c,v));continue;}"+needle);(out/'app.js').write_text(app,encoding='utf-8')
app=app.replace("for(const key of ['actor','target'])","for(const key of ['actor'])").replace("...['actor','target'].flatMap","...['actor'].flatMap");(out/'app.js').write_text(app,encoding='utf-8')
app=app.replace("sample:'Reviewed sample set'","sample:'TTTD default preset'").replace("sample:'검증 좌표 예제 세트'","sample:'TTTD 기본 프리셋'").replace("variants:'Casting variants'","variants:'View layouts'").replace("variants:'단독·양손 시전 변형'","variants:'시점별 배치'").replace("tagline:'Reusable actor / target / world formation authoring'","tagline:'TTTD blueprint position, rotation and scale'").replace("tagline:'캐릭터·적·월드 중심 배치 공용 편집기'","tagline:'TTTD 청사진 위치·회전·크기 편집'");(out/'app.js').write_text(app,encoding='utf-8')
index=(src/'index.html').read_text(encoding='utf-8').replace('TULL Formation Editor','TTTD Hologram Layout Editor').replace('TULL FORMATION EDITOR','TTTD HOLOGRAM EDITOR');index=index.replace('<script src="presets.js"></script>','<script src="adapter.js"></script><script src="presets.js"></script>').replace('<script src="app.js"></script>','<script src="app.js"></script><script src="hologram.js"></script>');(out/'index.html').write_text(index,encoding='utf-8');(out/'presets.js').write_text('const FormationPresets=TTTDHologramAdapter.preset();\n',encoding='utf-8')
blueprints=out/'blueprints';blueprints.mkdir(exist_ok=True)
for kind in ['Rapid','Heavy','LongRange','Howitzer']:shutil.copy2(r/f'evidence/CP042_HOLOGRAM_REVIEW/{kind}_Blueprint.svg',blueprints/(kind+'.svg'))
for name in ['README_KR.md','README_EN.md','SCHEMA.md']:shutil.copy2(src/name,out/('FORMATION_'+name))
(out/'PROVENANCE.json').write_text(json.dumps(dict(source=str(src),engineSHA256=sha(src/'engine.js'),originalUntouched=True,adaptations=['isolated localStorage namespace','TTTD preset','rectangular blueprint marker drawing','TTTD JSON adapter']),indent=2));print('TTTD_EDITOR_REUSED_SOURCE_PREPARED')
