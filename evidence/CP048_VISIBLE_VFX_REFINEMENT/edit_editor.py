from pathlib import Path
import json
r=Path('G:/SkyrimDev/TTTD');e=r/'evidence/CP048_VISIBLE_VFX_REFINEMENT';d=r/'Source/Tools/HologramEditor'
f=d/'adapter.js';s=f.read_text(encoding='utf-8');assert 'position:[-28,45,105]' in s;s=s.replace('position:[-28,45,105]','position:key===\'firstPerson\'?[-28,45,105]:[-4,26,87]');f.write_text(s,encoding='utf-8')
layout=json.loads((e/'LAYOUT_BEFORE.json').read_text(encoding='utf-8-sig'));(d/'TTTD_Hologram_Layout.json').write_text(json.dumps(layout,indent=2),encoding='utf-8');(d/'presets.js').write_text('const TTTDInstalledLayout='+json.dumps(layout)+';\nconst FormationPresets=TTTDHologramAdapter.importLayout(TTTDInstalledLayout);\n',encoding='utf-8')
f=d/'index.html';s=f.read_text(encoding='utf-8');assert '<script src="hologram.js"></script>' in s;s=s.replace('<script src="hologram.js"></script>','<script src="hologram.js"></script><script src="controls.js"></script>');f.write_text(s,encoding='utf-8')
print('EDITOR_BASELINE_SYNCED; INSTALLED_GAME_LAYOUT_UNCHANGED')
