(function(){'use strict';let tab='towers',layout;
try{layout=window.TTTDLayoutCore.normalize(window.TTTD_LAYOUT_PRESETS[TTTD_LAYOUT_PRESETS.length-1]);}catch{return;}
function apply(){if(window.TTTD_EDITOR_MANAGED)return;let style=document.getElementById('tttd-runtime-layout');if(!style){style=document.createElement('style');style.id='tttd-runtime-layout';document.head.append(style);}const blocks=TTTDLayoutCore.effective(layout,tab),r=blocks.root,scale=Math.min(innerWidth/layout.viewport.width,innerHeight/layout.viewport.height),x=(innerWidth-layout.viewport.width*scale)/2,y=(innerHeight-layout.viewport.height*scale)/2;style.textContent=TTTDLayoutCore.css(layout,tab)+`.tablet{transform:scale(${scale})!important;transform-origin:top left!important;left:${x+r.x*scale}px!important;top:${y+r.y*scale}px!important}`;}
window.TTTDPanelLayout={apply,setTab(value){tab=value==='tactics'?'global':value;apply();}};window.addEventListener('resize',apply);apply();
})();
