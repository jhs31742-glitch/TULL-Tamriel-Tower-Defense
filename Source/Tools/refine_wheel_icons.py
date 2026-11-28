from pathlib import Path
p=Path(r'G:/SkyrimDev/TTTD/assets/Data/PrismaUI/views/TTTD/wheel.html');s=p.read_text(encoding='utf-8')
boxes={'Rapid':(187,192,447,515),'Heavy':(187,200,477,507),'LongRange':(187,165,557,542),'Howitzer':(187,115,439,592),'Wrench':(401,94,318,939)}
def svg(name):
 x,y,w,h=boxes[name];size=1100 if name=='Wrench' else 900
 return f'<svg class="icon" viewBox="{x} {y} {w} {h}" aria-hidden="true"><image href="images/{name}.png" xlink:href="images/{name}.png" xmlns:xlink="http://www.w3.org/1999/xlink" width="{size}" height="{size}"/></svg>'
for name in ['Rapid','Heavy','LongRange','Howitzer']:s=s.replace(f'<img src="images/{name}.png">',svg(name))
s=s.replace('<kbd>Z</kbd><b>전체 포탑 정비</b>','<kbd>Z</kbd>'+svg('Wrench')+'<b>전체 포탑 정비</b>')
s=s.replace('data-kind="0"','data-kind="0" aria-label="W 연사형"').replace('data-kind="1"','data-kind="1" aria-label="S 방사형"').replace('data-kind="2"','data-kind="2" aria-label="A 장거리형"').replace('data-kind="3"','data-kind="3" aria-label="D 박격포형"').replace('data-kind="z"','data-kind="z" aria-label="Z 전체 포탑 정비"')
p.write_text(s,encoding='utf-8')
p=p.with_name('wheel.css');s=p.read_text(encoding='utf-8');s+='''
/* Crop transparent margins through an SVG viewBox; original bitmap assets are unchanged. */
.petal{overflow:hidden}.petal b,.center b{display:none}.petal .icon{width:142px;height:142px;margin-top:13px;filter:drop-shadow(0 3px 5px #000a);pointer-events:none}.petal kbd{position:absolute;top:-13px;z-index:1;text-shadow:0 2px 4px #000}.center{gap:0}.center kbd{position:absolute;top:5px;font-size:19px}.center .icon{position:absolute;top:30px;width:48px;height:54px;pointer-events:none;transform:rotate(-35deg);filter:drop-shadow(0 2px 3px #000)}.center small{position:absolute;bottom:7px;font-size:12px;font-weight:bold;color:#b9edb9}.center.cooling{border-color:#81734d}.center.cooling small{color:#e5c47c}
''';p.write_text(s,encoding='utf-8')
p=p.with_name('wheel.js');s=p.read_text(encoding='utf-8');s=s.replace("Math.ceil(s.cooldown)+'s'","Math.ceil(s.cooldown)+(s.language?'s':'초')")
s=s.replace(" $('cooldown').textContent=", " document.querySelector('.center').classList.toggle('cooling',s.cooldown>0);\n $('cooldown').textContent=")
s=s.replace("if(e.code==='KeyZ')","if((e.code||e.key)==='KeyZ'||e.keyCode===90||e.key?.toLowerCase()==='z')")
s=s.replace("if(e.code==='Escape')", "const code=e.code||(e.keyCode===27?'Escape':e.keyCode?'Key'+String.fromCharCode(e.keyCode):e.key==='Escape'?'Escape':'Key'+(e.key||'').toUpperCase());if(code==='Escape')")
s=s.replace("}[e.code];if(key)","}[code];if(key)")
p.write_text(s,encoding='utf-8')
