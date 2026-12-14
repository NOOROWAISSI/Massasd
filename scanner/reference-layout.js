(()=>{
'use strict';
const base=new URL('assets/reference/',document.currentScript.src).href;
const grid=document.querySelector('#grid'),stage=document.querySelector('#stage'),pid=document.querySelector('#pid');
if(!grid||!stage||!pid)return;
const logo=document.querySelector('.brand img');if(logo)logo.src=base+'logo.webp';
let flippedId=null,page=0,lastKey='',lastGridSize=0; const pageSize=12;
const pager=document.createElement('div');pager.className='catalog-pager';grid.after(pager);
function paginate(){const cards=[...grid.querySelectorAll('.product-card')];const key=category+'|'+document.querySelector('#search').value+'|'+document.querySelector('#sort').value;if(key!==lastKey){page=0;lastKey=key}const pages=Math.max(1,Math.ceil(cards.length/pageSize));page=Math.min(page,pages-1);cards.forEach((c,i)=>c.hidden=i<page*pageSize||i>=(page+1)*pageSize);pager.replaceChildren();pager.hidden=pages<=1;if(pages<=1)return;const button=(label,delta)=>{const b=document.createElement('button');b.type='button';b.textContent=label;b.disabled=delta<0?page===0:page===pages-1;b.onclick=()=>{page+=delta;flippedId=null;paginate();};return b};const label=document.createElement('span');label.textContent=(page+1)+' / '+pages;pager.append(button(lang==='ar'?'السابق':lang==='nl'?'Vorige':'Previous',-1),label,button(lang==='ar'?'التالي':lang==='nl'?'Volgende':'Next',1));}
function qrFace(p,back){const img=document.createElement('img');img.className='flip-qr';img.alt='QR · '+p.id;const label=document.createElement('small');label.className='flip-qr-label';const load=()=>{const weight=size||100;const url='/api/qr/'+p.id+'?size='+weight;if(img.dataset.url===url)return;img.dataset.url=url;img.hidden=false;label.textContent=weight+' g · '+p.id;img.src=url};img.onerror=()=>{img.hidden=true;label.textContent=lang==='ar'?'اضبط عنوان الموقع لتوليد QR':lang==='nl'?'QR vereist een websiteadres':'QR requires site URL'};back.append(img,label);img.hidden=true;return load;}
function palette(p,el){
 const a=p.colors?.[0]||'#8b6942',b=p.colors?.[1]||a;
 const rgb=/^#([0-9a-f]{6})$/i.exec(a)?.[1];
 const v=rgb?[0,2,4].map(i=>parseInt(rgb.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4):[.2,.2,.2];
 const lum=.2126*v[0]+.7152*v[1]+.0722*v[2];
 el.style.setProperty('--spice-color',a);el.style.setProperty('--spice-light',b);el.style.setProperty('--spice-ink',lum>.179?'#17170e':'#fff9e9');
}
function specimen(p){const img=document.createElement('img');img.className='flip-specimen';img.src='/assets/atlas-specimen-'+encodeURIComponent(p.catalogId)+'.webp';img.alt='';img.loading='lazy';img.onerror=()=>{img.hidden=true;img.parentElement?.classList.add('specimen-fallback')};return img}
function printJarName(p,parent){
 const ns='http://www.w3.org/2000/svg',name=String(p[lang]||p.en||p.ar||'').trim();
 if(!name)return;
 const add=(tag,attrs)=>{const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);parent.append(n);return n};
 const family='Arial, sans-serif',ctx=document.createElement('canvas').getContext('2d');
 const measure=(s,f)=>{if(!ctx)return s.length*f*.58;ctx.font='bold '+f+'px Arial';return ctx.measureText(s).width};
 let lines=[name],font=9;
 if(measure(name,font)>78){
  const words=name.split(/\s+/);let best=Infinity;
  for(let i=1;i<words.length;i++){const a=words.slice(0,i).join(' '),b=words.slice(i).join(' '),score=Math.max(measure(a,8.5),measure(b,8.5));if(score<best){best=score;lines=[a,b]}}
  font=8.5;
 }
 // Use the existing green nameplate; extend it only enough for two lines.
 add('rect',{x:20,y:76,width:84,height:lines.length===1?13:22,rx:4,fill:'#19471e',stroke:'#d4b35f','stroke-width':.7});
 lines.forEach((line,i)=>{
  const attrs={x:62,y:lines.length===1?85.5:85+i*9.5,'text-anchor':'middle',fill:'#fff8e3','font-family':family,'font-size':font,'font-weight':700,direction:lang==='ar'?'rtl':'ltr'};
  if(measure(line,font)>77){attrs.textLength=77;attrs.lengthAdjust='spacingAndGlyphs'}
  add('text',attrs).textContent=line;
 });
}
function filledJar(p){
 const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');
 svg.setAttribute('viewBox','0 0 124 156');svg.setAttribute('class','filled-jar');svg.setAttribute('aria-hidden','true');
 const add=(tag,attrs,parent=svg)=>{const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);parent.append(n);return n};
 const id='fill-'+p.id+'-'+(++jarSerial),a=p.colors?.[0]||'#8b6942',b=p.colors?.[1]||a;
 const defs=add('defs',{}),pattern=add('pattern',{id,width:7,height:7,patternUnits:'userSpaceOnUse'},defs);
 add('rect',{width:7,height:7,fill:a},pattern);
 for(const [cx,cy,r] of [[1,2,.7],[5,1,.9],[3,5,.8],[6,6,.5]])add('circle',{cx,cy,r,fill:b,opacity:.8},pattern);
 add('image',{href:'/scanner/assets/reference-jar.png',width:124,height:156});
 // Tint only the exposed glass, preserving the original cap and printed label.
 add('path',{d:'M7 43 Q62 48 117 43 L119 51 Q62 47 5 51 Z M4 55 L8 55 L8 140 L4 139 Z M116 55 L120 55 L120 139 L116 140 Z M8 146 Q62 151 116 146 L114 151 Q62 157 10 151 Z',fill:'url(#'+id+')',opacity:.92});
 add('path',{d:'M8 44 Q62 49 116 44 M7 57 L7 138 M117 57 L117 138',fill:'none',stroke:'#fff', 'stroke-width':1,opacity:.4});
 printJarName(p,svg);
 return svg;
}
let jarSerial=0;
function sizedDetailJar(p,weight){
 const svg=filledJar(p),ns='http://www.w3.org/2000/svg';
 const add=(parent,tag,attrs)=>{const n=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);parent.append(n);return n};
 const cylinder=weight<200;
 svg.dataset.weight=weight;svg.dataset.shape=cylinder?'cylinder':'square';
 if(!cylinder){
  add(svg,'rect',{x:48,y:135,width:30,height:9,rx:2,fill:'#174417'});
  const t=add(svg,'text',{x:63,y:142,'text-anchor':'middle',fill:'#fff5d8','font-size':7,'font-family':'Arial,sans-serif','font-weight':700});t.textContent=weight+' g';
  return svg;
 }
 svg.replaceChildren();svg.setAttribute('viewBox','0 0 150 320');
 const defs=add(svg,'defs',{}),id='cylinder-'+(++jarSerial),clip=add(defs,'clipPath',{id});
 add(clip,'path',{d:'M9 13 Q12 2 75 2 Q138 2 141 13 L141 55 Q141 61 135 64 Q149 69 148 82 Q148 89 140 94 L140 290 Q149 297 148 306 Q146 318 75 319 Q4 318 2 306 Q1 297 10 290 L10 94 Q2 89 2 82 Q1 69 15 64 Q9 61 9 55 Z'});
 const g=add(svg,'g',{'clip-path':'url(#'+id+')'});
 const photo=add(g,'svg',{x:0,y:0,width:150,height:320,viewBox:'245 0 300 730',preserveAspectRatio:'none'});
 add(photo,'image',{href:'/scanner/assets/massad-cylinder-reference.jpg',width:1100,height:733});
 const a=p.colors?.[0]||'#8b6942',b=p.colors?.[1]||a;
 const pat=add(defs,'pattern',{id:id+'-fill',width:6,height:6,patternUnits:'userSpaceOnUse'});add(pat,'rect',{width:6,height:6,fill:a});add(pat,'circle',{cx:2,cy:2,r:1,fill:b});add(pat,'circle',{cx:5,cy:5,r:.7,fill:b});
 add(g,'path',{d:'M15 62 Q75 68 135 62 L143 76 Q75 84 7 76 Z M12 85 L138 85 L138 292 L12 292 Z M9 296 Q75 304 141 296 L143 308 Q75 319 7 308 Z',fill:'url(#'+id+'-fill)',opacity:.95});
 const label=add(g,'svg',{x:10,y:79,width:130,height:213,viewBox:'4 43 116 101',preserveAspectRatio:'none'});
 add(label,'image',{href:'/scanner/assets/reference-jar.png',width:124,height:156});
 printJarName(p,label);
 add(g,'rect',{x:54,y:272,width:44,height:13,rx:3,fill:'#174417'});
 const t=add(g,'text',{x:76,y:282,'text-anchor':'middle',fill:'#fff5d8','font-size':10,'font-family':'Arial,sans-serif','font-weight':700});t.textContent=weight+' g';
 return svg;
}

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
  front.append(filledJar(p),specimen(p));
  const loadQR=qrFace(p,back);c.addEventListener('pointerenter',loadQR);c.addEventListener('focus',loadQR);if(flippedId===p.id)loadQR();inner.append(front,back);wrap.append(inner);old.replaceWith(wrap);
  c.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'){flippedId=flippedId===p.id?null:p.id;if(flippedId===p.id)loadQR();c.classList.toggle('touch-flipped',flippedId===p.id)}});
 }
 paginate();
 const p=products.find(x=>x.id===pid.textContent);if(p){palette(p,stage);stage.classList.remove('reference-first');stage.querySelector('.reference-detail')?.remove();const texture=stage.querySelector('#texture');if(texture&&texture.querySelector('.filled-jar')?.dataset.weight!==String(size)){texture.querySelector('.detail-jar')?.remove();texture.querySelector('.filled-jar')?.remove();texture.prepend(sizedDetailJar(p,size));}}
}
let pending=false;function schedule(){if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;refresh()})}
new MutationObserver(schedule).observe(grid,{childList:true,subtree:true});new MutationObserver(schedule).observe(pid,{childList:true,subtree:true});new MutationObserver(schedule).observe(document.querySelector('#texture'),{childList:true});refresh();
})();
