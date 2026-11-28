from pathlib import Path
import json,re,argparse
r=Path(r'G:\SkyrimDev\TTTD');parser=argparse.ArgumentParser();parser.add_argument('--source',default='assets/Data/PrismaUI/views/TTTD');args=parser.parse_args();src=r/args.source;out=r/'Source/Tools/LayoutEditor'
html=(src/'panel.html').read_text(encoding='utf-8-sig')
html=re.sub(r'<link rel="stylesheet" href="([^"?]+)[^"]*">',lambda m:'<style>'+ (src/m[1]).read_text(encoding='utf-8-sig')+'</style>',html)
js=(src/'panel.js').read_text(encoding='utf-8-sig').replace("preview=params.get('preview')==='1'","preview=true")
js=js.replace("if(preview){const script=document.createElement('script');script.src='panel-preview.js';document.head.append(script)}","if(preview){}")
fixture=(src/'panel-preview.js').read_text(encoding='utf-8-sig').replace("if(new URLSearchParams(location.search).get('preview')!=='1')return;",'')
# Layout review fixture follows the newly requested UI list; no gameplay source is changed.
fixture=fixture.replace("['life','추가 지속시간','공용 수명에 더해 해당 종류만 3초 늘립니다.',35,0,15,{dwemer:1,cog:1}]",'')
# A trailing comma after removal is legal in JS arrays.
fixture=fixture.replace('function update(message){last=snapshot(message);window.TTTDPanelUpdate(last)}', '''function update(message){last=snapshot(message);window.TTTDPanelUpdate(last)}
window.TTTDEditorFixture=function(mode){p.starter=mode!=='locked';p.wrenchClaimed=mode==='max';p.mask=mode==='locked'?0:15;p.devMask=0;p.smith=mode==='max'?100:60;p.enchant=mode==='max'?100:45;p.power=mode==='max';p.rank={};
if(mode==='max'){p.rank.capacity=2;p.rank.all_life=4;for(let k=0;k<4;k++)for(const field of ['damage','rate','range'])p.rank['t'+k+'_'+field]=2;for(const f of ['wrench_strength','wrench_time','power_strength','power_time'])p.rank[f]=2;}
update();};
''')
def script(m):
 name=m[1]
 if name=='panel.js':return '<script>'+js+'</script><script>'+fixture+'</script>'
 return '<script>'+ (src/name).read_text(encoding='utf-8-sig')+'</script>'
html=re.sub(r'<script src="([^"?]+)[^"]*"></script>',script,html)
html=html.replace('<head>','<head><script>window.TTTD_EDITOR_MANAGED=true;</script>')
for name in ['layout-core.js','layout-presets.js']:(out/name).write_bytes((src/name).read_bytes())
html=html.replace('<body>','<body style="background:transparent!important">')
(out/'panel-source.js').write_text('window.TTTD_LAYOUT_SOURCE='+json.dumps(html,ensure_ascii=False).replace('<','\\u003c')+';\n',encoding='utf-8')
print('Generated actual-panel source fixture; runtime files unchanged')
