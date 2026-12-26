(()=>{'use strict';
const normalize=v=>v===1||v==='1'||v==='en'?'en':v===0||v==='0'||v==='ko'?'ko':null;
let current=normalize(window.TTTDDefaultLanguage)||'ko';
window.TTTDUILocale={normalize,resolve(...values){return values.map(normalize).find(Boolean)||current;},set(v){current=normalize(v)||current;document.documentElement.lang=current;return current;},get(){return current;},strings(v){return window.TTTDLocales[this.resolve(v)];},editor(v){const lang=this.set(v),dict=this.strings(lang);for(const [id,text]of Object.entries(dict.editor)){const node=document.getElementById(id);if(node)node.textContent=text;}for(const [id,labels]of Object.entries(dict.segments)){const node=document.getElementById(id);if(node){node.setAttribute('aria-label',labels.join(' / '));node.querySelectorAll('button').forEach((button,i)=>button.textContent=labels[i]);}}return lang;}};
window.TTTDUILocale.set(current);
})();
