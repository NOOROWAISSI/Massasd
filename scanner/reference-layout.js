(()=>{
'use strict';
const base=new URL('assets/reference/',document.currentScript.src).href;
const photos=new Set(['001','002','003','004','005','006','008','014','013','019','017','009']);
const byName=[[/whole black pepper/i,'003'],[/fine crushed black pepper/i,'002'],[/coarse crushed black pepper/i,'001'],[/black pepper powder/i,'004'],[/ground white pepper/i,'005'],[/ground cumin/i,'006'],[/potato seasoning/i,'008'],[/fish seasoning/i,'014'],[/biryani seasoning/i,'013'],[/maqluba seasoning/i,'019'],[/shawarma seasoning/i,'017'],[/ground nutmeg/i,'009']];
function photo(text){return byName.find(([re])=>re.test(text))?.[1]||'generic'}
function image(key,cls){const i=document.createElement('img');i.className=cls;i.src=base+(photos.has(key)?'p'+key:'generic')+'.webp';i.alt='Illustrative MASSAD packaging';i.decoding='async';return i}
function start(){
 const grid=document.querySelector('#grid'),stage=document.querySelector('#stage'),pid=document.querySelector('#pid');if(!grid||!stage||!pid)return;
 const logo=document.querySelector('.brand img');if(logo)logo.src=base+'logo.webp';
 const nav=document.querySelector('.topbar nav');if(nav&&!nav.querySelector('.reference-home')){const home=document.createElement('a');home.href='#home';home.className='reference-home';home.innerHTML='الرئيسية<small>Home</small>';nav.prepend(home);}
 const how=document.querySelector('.hero-ctas .text-button');if(how){how.textContent='رمز المنتج · Product QR';how.href='#collection';how.addEventListener('click',e=>{e.preventDefault();document.querySelector('#qrButton')?.click()});}
 const toolbar=document.querySelector('#activeCategory');if(toolbar&&toolbar.textContent==='كل المنتجات')toolbar.textContent='كتالوج المنتجات';
 function refresh(){for(const c of grid.querySelectorAll('.product-card')){const key=photo(c.textContent);let img=c.querySelector('.reference-photo');if(!img){img=image(key,'reference-photo');const sw=c.querySelector('.swatch');if(sw)sw.replaceWith(img);else c.insertBefore(img,c.querySelector('b'));} }
 const key=photo((document.querySelector('#nameEn')?.textContent||'')+' '+(document.querySelector('#nameAr')?.textContent||''));stage.classList.toggle('reference-first',key==='001');let d=stage.querySelector('.reference-detail');const src=base+(photos.has(key)?'p'+key:'generic')+'.webp';if(!d){d=image(key,'reference-detail');stage.append(d)}else if(d.src!==src)d.src=src;
 }
 let pending=false;function schedule(){if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;refresh()})}new MutationObserver(schedule).observe(grid,{childList:true,subtree:true});new MutationObserver(schedule).observe(pid,{childList:true,subtree:true});const name=document.querySelector('#nameEn');if(name)new MutationObserver(schedule).observe(name,{childList:true,subtree:true});refresh();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
