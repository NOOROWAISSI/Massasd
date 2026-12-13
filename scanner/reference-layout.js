(()=>{
'use strict';
const base=new URL('assets/reference/',document.currentScript.src).href;
const grid=document.querySelector('#grid'),stage=document.querySelector('#stage'),pid=document.querySelector('#pid');
if(!grid||!stage||!pid)return;
const logo=document.querySelector('.brand img');if(logo)logo.src=base+'logo.webp';
let flippedId=null;
function palette(p,el){
 const a=p.colors?.[0]||'#8b6942',b=p.colors?.[1]||a;
 const rgb=/^#([0-9a-f]{6})$/i.exec(a)?.[1];
 const v=rgb?[0,2,4].map(i=>parseInt(rgb.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4):[.2,.2,.2];
 const lum=.2126*v[0]+.7152*v[1]+.0722*v[2];
 el.style.setProperty('--spice-color',a);el.style.setProperty('--spice-light',b);el.style.setProperty('--spice-ink',lum>.179?'#17170e':'#fff9e9');
}
function specimen(p){const img=document.createElement('img');img.className='flip-specimen';img.src='/assets/atlas-specimen-'+encodeURIComponent(p.catalogId)+'.webp';img.alt='';img.loading='lazy';img.onerror=()=>{img.hidden=true;img.parentElement?.classList.add('specimen-fallback')};return img}
function refresh(){
 for(const c of grid.querySelectorAll('.product-card')){
  const p=products.find(x=>x.id===c.querySelector('.code')?.textContent);if(!p)continue;
  palette(p,c);c.classList.toggle('touch-flipped',flippedId===p.id);
  if(c.querySelector('.spice-flip'))continue;
  const old=c.querySelector('.jar-preview');if(!old)continue;
  const wrap=document.createElement('span');wrap.className='spice-flip';
  const inner=document.createElement('span');inner.className='flip-inner';
  const front=document.createElement('span');front.className='flip-face flip-front';
  const back=document.createElement('span');back.className='flip-face flip-back';
  const jar=old.cloneNode(true);front.append(jar);
  back.append(specimen(p));inner.append(front,back);wrap.append(inner);old.replaceWith(wrap);
  c.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'){flippedId=flippedId===p.id?null:p.id;c.classList.toggle('touch-flipped',flippedId===p.id)}});
 }
 const p=products.find(x=>x.id===pid.textContent);if(p){palette(p,stage);stage.classList.remove('reference-first');stage.querySelector('.reference-detail')?.remove();}
}
let pending=false;function schedule(){if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;refresh()})}
new MutationObserver(schedule).observe(grid,{childList:true,subtree:true});new MutationObserver(schedule).observe(pid,{childList:true,subtree:true});refresh();
})();
