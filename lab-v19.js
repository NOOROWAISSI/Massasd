// Interactive visual mixing studio; catalog names from the supplied catalog transcription.
const L19CAT=MASSAD_CULINARY; const L28MIX=MASSAD_CULINARY.filter(p=>!['whole','leaf'].includes(p.form)&&p.category!=='food');
let l19lang=chefLang,l19items={},l19name='My signature blend',l19base='chicken',l19filter='',l19search='',l19page=0,l19undo=[],l19redo=[],l19mixed=false,l19weight=1000,l19saved=read('masad-lab-v19',[]),l19panel='',l19pour=null;
const L=(a,b)=>l19lang==='ar'?ar48(a):l19lang==='nl'?b:a;
const l19colors=['#33251c','#8d4b25','#ac6c24','#b38a42','#94723a','#a34624','#bc4825','#b32219','#9e6835','#dca221'];
const l19color=id=>V41_COLORS[id]||({sumac:'#8b263b','sweet-paprika':'#bb4020','hot-paprika':'#bf3219','garlic-powder':'#e1c58d','onion-powder':'#dcc498','ground-turmeric':'#dda615','ground-cumin':'#947039','black-pepper':'#49352a','bay-leaf':'#777e49','ground-cardamom':'#8d9758','ground-cinnamon':'#a46a36'}[id]||l19colors[L19CAT.findIndex(x=>x.id===id)%10]);
const l19product=id=>L19CAT.find(x=>x.id===id);const l19label=id=>l19product(id)?.[l19lang]||id;
const l19snapshot=()=>JSON.stringify({items:l19items,name:l19name,base:l19base,weight:l19weight,mixed:l19mixed});
function l19restore(s){let x=JSON.parse(s);l19items=Object.fromEntries(Object.entries(x.items||{}).filter(([id])=>L28MIX.some(p=>p.id===id))); l19name=x.name;l19base=x.base;l19weight=x.weight;l19mixed=x.mixed;labRender()}
function l19change(fn){l19undo.push(l19snapshot());l19redo=[];fn();l19mixed=false;labRender()}
function l19add(id){if(!L28MIX.some(p=>p.id===id))return;l23latest=id;l19change(()=>{l19items[id]=(l19items[id]||0)+.25;l19pour=id});setTimeout(()=>{l19pour=null},800)}
function l19jar(id,name,large=false){return `<div class="l19jar ${large?'large':''}" style="--powder:${l19color(id)}"><i></i><div class="l19glass"><div class="l19powder"></div><span>${esc(name)}</span></div></div>`}
const l19traits=['Smoky','Spicy','Sour','Herbal','Sweet','Earthy'];const l19traitsNL=['Rokerig','Pittig','Zuur','Kruidig','Zoet','Aards'];
function l19profile(){let v=[0,0,0,0,0,0],total=Object.values(l19items).reduce((a,b)=>a+b,0);const map={'hot-paprika':[10,95,0,0,10,15],'sweet-paprika':[15,10,0,0,65,35],sumac:[0,0,95,0,10,20],'black-pepper':[0,75,0,0,0,45],'bay-leaf':[0,0,0,95,0,25],'ground-cinnamon':[0,0,0,5,85,65],'ground-cumin':[10,5,0,5,0,95],'ground-turmeric':[0,0,0,0,5,85],'garlic-powder':[0,10,0,0,20,45],'onion-powder':[0,0,0,0,45,35],'ground-cardamom':[0,0,5,35,55,40]};let known=0;for(let [id,q] of Object.entries(l19items)){const key=({ 'black-pepper-coarse':'black-pepper','black-pepper-fine-crushed':'black-pepper','sumac-coarse':'sumac','sumac-turkish':'sumac','garlic-granulated':'garlic-powder','garlic-diced':'garlic-powder','onion-white-sliced':'onion-powder'})[id]||id;if(map[key]){known+=q;map[key].forEach((n,i)=>v[i]+=n*q)}}return v.map(x=>known?Math.round(x/known):0)}

function l19radar(v){let point=(i,r)=>`${90+Math.sin(i*Math.PI/3)*r},${77-Math.cos(i*Math.PI/3)*r}`;return `<svg viewBox="0 0 180 154" class="l19radar">${[20,40,60].map(r=>`<polygon points="${v.map((_,i)=>point(i,r)).join(' ')}" fill="none" stroke="#a78b50" opacity=".5"/>`).join('')}<polygon points="${v.map((n,i)=>point(i,n*.6)).join(' ')}" fill="#f1b84a66" stroke="#ffd279" stroke-width="2"/>${v.map((n,i)=>`<circle cx="${point(i,n*.6).split(',')[0]}" cy="${point(i,n*.6).split(',')[1]}" r="3" fill="#ffdb8b"/>`).join('')}</svg>`}
const L19RULES={
  'sweet-paprika':{fits:['chicken','meat','veg','custom'],role:'warm-sweet'},
  'hot-paprika':{fits:['chicken','meat','veg','custom'],role:'heat'},
  'sumac':{fits:['chicken','meat','rice','veg','custom'],role:'tangy'},
  'black-pepper':{fits:['chicken','meat','rice','veg','custom'],role:'heat'},
  'garlic-powder':{fits:['chicken','meat','veg','custom'],role:'savory'},
  'onion-powder':{fits:['chicken','meat','rice','veg','custom'],role:'savory'},
  'ground-cumin':{fits:['chicken','meat','rice','veg','custom'],role:'earthy'},
  'ground-turmeric':{fits:['rice','chicken','veg','custom'],role:'earthy'},
  'bay-leaf':{fits:['rice','meat','veg','custom'],role:'herbal'},
  'ground-cinnamon':{fits:['meat','rice','custom'],role:'sweet-warm'},
  'ground-cardamom':{fits:['rice','custom'],role:'perfumed'},
  'rice-spice':{fits:['rice','custom'],role:'blend'},
  'maqluba-spice':{fits:['rice','custom'],role:'blend'},
  'ouzi-spices':{fits:['rice','meat','custom'],role:'blend'},
  'shawarma-spice':{fits:['chicken','meat','custom'],role:'blend'},
  'barbecue-spices':{fits:['chicken','meat','veg','custom'],role:'smoky'},
  'fish-spices':{fits:['custom'],role:'light'},
  'cake-spice':{fits:['custom'],role:'dessert'},
  'cheese-flavor':{fits:['custom'],role:'snack'},
  'corn-flavoring':{fits:['custom'],role:'snack'},
  'potato-seasoning':{fits:['veg','custom'],role:'snack'},
  'cajun-spices':{fits:['chicken','meat','veg','custom'],role:'spicy'},
  'mixed-spices':{fits:['chicken','meat','rice','veg','custom'],role:'general'},
  'ground-ginger':{fits:['meat','rice','custom'],role:'warm'},
  'allspice':{fits:['meat','rice','custom'],role:'warm'},
  'clove':{fits:['meat','rice','custom'],role:'strong'},
  'lumi':{fits:['rice','meat','custom'],role:'sour'}
};
function l21sum(){return Object.values(l19items).reduce((a,b)=>a+b,0)}
function l21top(){let e=Object.entries(l19items);return e.sort((a,b)=>b[1]-a[1])}
function l21purpose(profile){
  if(l19base==='chicken') return profile[2]>45?L('Best for Musakhan, roast chicken and oven trays.','Beste voor musakhan, geroosterde kip en ovenschotels.'):L('Best for grilled or roasted chicken.','Beste voor gegrilde of geroosterde kip.');
  if(l19base==='meat') return profile[5]>45?L('Best for kofta, kebab and meat marinades.','Beste voor kofta, kebab en vleesmarinades.'):L('Best for meat rubs and grill seasoning.','Beste voor vleesrubs en grillkruiden.');
  if(l19base==='rice') return profile[5]>45?L('Best for rice, maqluba and ouzi-style dishes.','Beste voor rijst, maqluba en ouzi-gerechten.'):L('Best for aromatic rice dishes.','Beste voor aromatische rijstgerechten.');
  if(l19base==='veg') return profile[2]>45?L('Best for roasted vegetables and potatoes.','Beste voor geroosterde groenten en aardappelen.'):L('Best for vegetables, soups and trays.','Beste voor groenten, soepen en ovenschalen.');
  return L('A flexible all-purpose house blend.','Een flexibele huisblend voor allerlei gerechten.');
}
function l21oldAnalysis(){
  const total=l21sum(), profile=l19profile();
  if(!total){
    return {score:0,mood:'sleepy',title:L('Start building your blend','Begin met je blend'),summary:L('Add a few spices and I will help you balance the mix, spot odd choices and suggest the best use for it.','Voeg wat kruiden toe en ik help je de mix in balans te brengen, vreemde keuzes op te merken en het beste gebruik ervoor te vinden.'),purpose:'',fixes:[],issues:[],highlights:[]};
  }
  let score=82, fixes=[], issues=[], highlights=[];
  const top=l21top();
  const topId=top[0]?.[0], topQty=top[0]?.[1]||0;
  if(total<2){score-=8; issues.push(L('The total quantity is still light for 1 kg of food.','De totale hoeveelheid is nog licht voor 1 kg eten.')); highlights.push(L('Add one or two supporting spices so the flavor comes through better.','Voeg een of twee ondersteunende kruiden toe zodat de smaak beter doorkomt.'));}
  if(total>7){score-=15; issues.push(L('The blend is becoming heavy for 1 kg of food.','De mix wordt vrij zwaar voor 1 kg eten.')); highlights.push(L('Reduce one strong spice or use this amount for more food.','Verlaag een sterke specerij of gebruik deze hoeveelheid voor meer eten.'));}
  if(topQty/total>.55){score-=12; issues.push(L(`${l19label(topId)} is dominating the mix.`,`${l19label(topId)} overheerst de mix.`)); fixes.push({type:'reduce',id:topId,amt:0.25,text:L(`Reduce ${l19label(topId)}`,`Verlaag ${l19label(topId)}`)});}
  const badFits=Object.keys(l19items).filter(id=>L19RULES[id] && !L19RULES[id].fits.includes(l19base));
  if(badFits.length){score-=Math.min(15,badFits.length*5); issues.push(L(`Some choices feel unusual for a ${l19base} blend.`,`Sommige keuzes voelen ongebruikelijk voor een ${l19base}-mix.`)); highlights.push(L(`Check: ${badFits.slice(0,2).map(l19label).join(', ')}.`,`Controleer: ${badFits.slice(0,2).map(l19label).join(', ')}.`));}
  const has=id=>!!l19items[id];
  if((l19base==='chicken'||l19base==='meat') && !has('black-pepper')) fixes.push({type:'add',id:'black-pepper',amt:0.25,text:L('Add black pepper','Voeg zwarte peper toe')});
  if((l19base==='chicken'||l19base==='meat'||l19base==='veg') && !has('garlic-powder')) fixes.push({type:'add',id:'garlic-powder',amt:0.25,text:L('Add garlic powder','Voeg knoflookpoeder toe')});
  if(l19base==='chicken' && !has('sumac') && profile[2]>45) fixes.push({type:'add',id:'sumac',amt:0.5,text:L('Add sumac for brightness','Voeg sumak toe voor frisheid')});
  if(l19base==='rice' && !has('ground-cumin')) fixes.push({type:'add',id:'ground-cumin',amt:0.25,text:L('Add cumin for warmth','Voeg komijn toe voor warmte')});
  if(l19base==='veg' && !has('potato-seasoning') && !has('ground-turmeric')) fixes.push({type:'add',id:'ground-turmeric',amt:0.25,text:L('Add turmeric for depth','Voeg kurkuma toe voor diepte')});
  if(has('hot-paprika') && l19items['hot-paprika']>=1.5 && current().values && current().values.heat==='light'){score-=10; issues.push(L('This may end up hotter than your Flavor DNA preference.','Dit kan pittiger worden dan je Flavor DNA-voorkeur.')); fixes.push({type:'reduce',id:'hot-paprika',amt:0.25,text:L('Reduce hot paprika','Verlaag hete paprika')});}
  if(has('ground-cinnamon') && l19base==='veg'){score-=8; highlights.push(L('Cinnamon can work, but it may feel sweet for a vegetable blend.','Kaneel kan werken, maar kan zoet aanvoelen in een groentemix.'));}
  if(has('cake-spice') && l19base!=='custom'){score-=12; issues.push(L('Cake spice looks out of place for this savory blend.','Kaakkruiden lijken niet logisch voor deze hartige mix.')); fixes.push({type:'remove',id:'cake-spice',amt:l19items['cake-spice'],text:L('Remove cake spice','Verwijder kaakkruiden')});}
  if(has('corn-flavoring') && (l19base==='meat'||l19base==='rice')){score-=8; highlights.push(L('Corn flavoring is more of a specialty note here.','Maïssmaak is hier eerder een speciale toets.'));}
  if(fixes.length===0 && score>=82){highlights.push(L('This blend looks balanced and useful.','Deze blend ziet er gebalanceerd en bruikbaar uit.'));}
  if(fixes.length>3) fixes=fixes.slice(0,3);
  let mood='happy';
  if(score<55) mood='warning'; else if(score<75) mood='thinking';
  let title=score>=82?L('This blend makes sense','Deze blend klopt'):(score>=65?L('Almost there','Bijna in balans'):L('Needs a few tweaks','Heeft nog wat bijsturing nodig'));
  let summary=score>=82?L('Nice balance. I can already imagine what to cook with this.','Mooie balans. Ik zie hier al gerechten voor voor me.'):score>=65?L('The idea is good, but one or two changes would make it more useful.','Het idee is goed, maar één of twee aanpassingen maken het veel bruikbaarder.'):L('I would adjust this before calling it finished.','Ik zou dit nog aanpassen voordat ik het af noem.');
  return {score,mood,title,summary,purpose:l21purpose(profile),fixes,issues,highlights};
}

let l23cache=new Map(),l23pending=false,l23timer=null,l23failed='',l23latest='',l23error='';
const l23key=()=>JSON.stringify([l19lang,l19base,l19weight,Object.entries(l19items).sort(),current()?.values||null]);
function l54Warnings(){
 const tr=(en,nl,ar)=>l19lang==='ar'?ar:l19lang==='nl'?nl:en;
 const issues=[],fixes=[];let critical=false;
 function warn(id,limit,en,nl,ar,hard=false){const qty=l19items[id]||0;if(qty<=limit)return;const reason=tr(en,nl,ar);issues.push(reason);critical=critical||hard;fixes.push({type:'reduce',id,amt:qty-limit,text:tr('Reduce ','Verlaag ','قلّل ')+l19label(id),reason})}
 warn('nutmeg',.25,'Nutmeg is far too strong in this amount. Large amounts can be toxic. Do not use or taste this blend as prepared; reduce before mixing, or discard if already mixed.','Deze hoeveelheid nootmuskaat is te groot en kan giftig zijn. Gebruik of proef deze mix niet; verlaag vóór het mengen of gooi de gemengde mix weg.','كمية جوزة الطيب مبالغ فيها وقد تكون سامة بكميات كبيرة. لا تستخدم أو تتذوق الخلطة الحالية؛ قلّل الكمية قبل الخلط أو تخلّص منها إذا خلطتها بالفعل.',true);
 warn('clove',.5,'Cloves can dominate the blend; reduce to a small culinary amount.','Kruidnagel kan overheersen; verlaag tot een kleine culinaire hoeveelheid.','القرنفل قد يطغى على الخلطة؛ قلّل الكمية إلى مقدار صغير.');
 warn('hot-paprika',1.5,'This much hot paprika may make the food very spicy.','Deze hoeveelheid hete paprika kan het gerecht erg pittig maken.','هذه الكمية من البابريكا الحارة قد تجعل الطبق حاراً جداً.');
 if(l19base==='fish')warn('ground-cinnamon',.25,'Cinnamon can overwhelm delicate fish; use a small pinch if desired.','Kaneel kan delicate vis overheersen; gebruik hooguit een snufje.','القرفة قد تطغى على نكهة السمك؛ استخدم رشة صغيرة إن رغبت.');
 if(l19base==='rice'&&l19items['chicken-spices'])issues.push(tr('Chicken seasoning can suit chicken rice, but rice seasoning is a more direct choice for plain rice. Check the label.','Kipkruiden passen bij rijst met kip; kies voor gewone rijst liever rijstkruiden. Controleer het etiket.','بهارات الدجاج قد تناسب الأرز بالدجاج، لكن بهارات الأرز أنسب للأرز العادي. تحقق من الملصق.'));
 return {issues,fixes,critical};
}
function l21analysis(){
 const old=l21oldAnalysis(), total=l21sum(), has=id=>!!l19items[id], fixes=[], notes=[];
 const add=(id,amt,reason)=>fixes.push({type:'add',id,amt,text:L('Add ','Voeg toe ')+l19label(id),reason});
 const remove=(id,reason)=>fixes.push({type:'remove',id,amt:l19items[id],text:L('Remove ','Verwijder ')+l19label(id),reason});
 const pairs=[['ground-cumin','ground-turmeric','Cumin brings earthy depth; turmeric adds golden color and a gently bitter note, especially in rice or lentils.','Komijn geeft aardse diepte; kurkuma geeft kleur en een licht bittere toets, vooral bij rijst of linzen.'],['sumac','sweet-paprika','Sumac adds tang while sweet paprika brings warm fruitiness.','Sumak geeft fris zuur en zoete paprika een warme fruitigheid.'],['garlic-powder','onion-powder','Garlic and onion build a savory base for roasted food.','Knoflook en ui vormen een hartige basis voor geroosterde gerechten.'],['ground-cinnamon','allspice','Cinnamon and allspice give warm aromas to Levantine rice or meat; use sparingly.','Kaneel en piment geven warme aroma’s aan Levantijnse rijst of vlees; doseer voorzichtig.'],['sumac','black-pepper','Sumac brightens the peppery bite, useful for grilled meat or fish.','Sumak verfrist de pepersmaak, lekker bij gegrild vlees of vis.']];
 if(l19base==='rice'&&has('chicken-spices')){let n=L('Chicken seasoning can work in chicken rice, but for plain rice try rice spice or ouzi spice instead.','Kipkruiden kunnen bij rijst met kip, maar kies voor gewone rijst liever rijstkruiden of ouzikruiden.');notes.push(n);remove('chicken-spices',n);if(!has('rice-spice'))add('rice-spice',.25,n)}
 if(l19base!=='custom'&&has('cake-spice')){let n=L('Cake spice is an unusual choice for this savory base. Try a seasoning intended for the dish instead.','Kaakkruiden zijn ongebruikelijk voor deze hartige basis. Kies liever passende kruiden.');notes.push(n);remove('cake-spice',n)}
 const premixes=Object.keys(l19items).filter(id=>l19product(id)?.category==='blend');if(premixes.length>1)notes.push(L('Several ready-made blends may overlap. Check their labels before adding more; their formulas are unknown.','Meerdere kant-en-klare mixen kunnen overlappen. Controleer de etiketten; de samenstelling is onbekend.'));
 if(has('clove')&&l19items.clove>=.5)notes.push(L('Clove is very assertive; a little can dominate the other aromas.','Kruidnagel is krachtig en kan andere aroma’s overheersen.'));
 for(const [a,b,en,nl] of pairs){if(has(a)&&has(b))notes.push(L(en,nl));else if(has(a)&&!has(b)&&(!L19RULES[b]||L19RULES[b].fits.includes(l19base)))add(b,.25,L(en,nl));else if(has(b)&&!has(a)&&(!L19RULES[a]||L19RULES[a].fits.includes(l19base)))add(a,.25,L(en,nl))}
 const warning=l54Warnings();if(warning.critical)return {...old,mood:'warning',title:L('Adjust before cooking','Pas aan vóór het koken'),summary:warning.issues[0],issues:warning.issues,highlights:[],purpose:L('Correct the excessive seasoning before use.','Corrigeer de overmatige kruiding vóór gebruik.'),fixes:warning.fixes,source:L('Instant local warning','Directe lokale waarschuwing')};
 const ai=l23cache.get(l23key());if(ai)return {...old,title:ai.title,summary:ai.speech,issues:[...warning.issues,ai.speech],highlights:ai.details,purpose:ai.uses.join(' · '),fixes:[...warning.fixes,...ai.actions.filter(f=>!warning.fixes.some(w=>w.id===f.id)).map(f=>({...f,text:L(f.type==='add'?'Add ':f.type==='reduce'?'Reduce ':'Remove ',f.type==='add'?'Voeg toe ':f.type==='reduce'?'Verlaag ':'Verwijder ')+l19label(f.id)}))].slice(0,3),source:'AI · '+(ai.model||'Ollama')};
 if(!total)return {...old,source:''};
 return {...old,title:L('Let’s explore this blend','Ontdek deze mix'),summary:notes[0]||fixes[0]?.reason||L('I am considering how these spices work with your selected dish.','Ik bekijk hoe deze kruiden bij je gerecht passen.'),issues:warning.issues.length?[...warning.issues,...notes]:notes.length?notes:[fixes[0]?.reason||L('Check the intended dish and taste before adding more.','Controleer het gerecht en proef voordat je meer toevoegt.')],highlights:[...notes.slice(1),...fixes.map(f=>f.reason)],fixes:[...warning.fixes,...fixes].slice(0,3),source:l23failed===l23key()?L('Offline tips · ','Offline tips · ')+l23error:L((l19mixed?'Instant tips · AI analysis pending':'Instant tips · Mix Blend for AI analysis'),(l19mixed?'Directe tips · AI-analyse volgt':'Directe tips · Meng voor AI-analyse'))};
}
function l23schedule(){
 clearTimeout(l23timer);const key=l23key();if(l54Warnings().critical||!l19mixed||!l21sum()||l23cache.has(key)||l23failed===key||l23pending)return;
 l23timer=setTimeout(async()=>{if(key!==l23key()||labPage.hidden||!l19mixed)return;l23pending=true;try{const r=await fetch('/api/blend-analysis',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({language:l19lang,base:l19base,weight:l19weight,items:l19items,dna:current()?.values||null,latest:l23latest})});const a=await r.json();if(!r.ok)throw Error(a.code==='validation'?L('AI response rejected','AI-antwoord afgekeurd'):a.code==='timeout'?L('AI timeout','AI-time-out'):L('Connection error','Verbindingsfout'));if(typeof a.title!=='string'||typeof a.speech!=='string'||!Array.isArray(a.details)||!Array.isArray(a.uses)||!Array.isArray(a.actions))throw Error(L('Invalid AI response','Ongeldig AI-antwoord'));l23cache.set(key,a);if(l23failed===key){l23failed='';l23error='';}if(l23cache.size>40)l23cache.delete(l23cache.keys().next().value)}catch(e){l23failed=key;l23error=e.message||L('Connection error','Verbindingsfout')}finally{l23pending=false;if(!labPage.hidden){if(key===l23key())labRender();else l23schedule()}}},1200);
}

function l21buddyFace(mood){
  const eyes=mood==='sleepy'?'— —':mood==='warning'?'• •':'• •';
  const mouth=mood==='happy'?'◡':mood==='thinking'?'~':mood==='warning'?'︵':'◠';
  return `<div class="l21buddy ${mood}"><div class="l21cap"></div><div class="l21body"><div class="l21pow"></div><div class="l21label">MASSAD</div></div><div class="l21face"><span>${eyes}</span><b>${mouth}</b></div><div class="l21arm left"></div><div class="l21arm right"></div></div>`;
}
function l21applyFix(type,id,amt){
  if(!L28MIX.some(p=>p.id===id))return;
  l19change(()=>{
    if(type==='add'){l19items[id]=(l19items[id]||0)+amt;l19pour=id;setTimeout(()=>{l19pour=null;labRender()},700);}
    if(type==='reduce'){if(l19items[id]){l19items[id]=Math.max(0,+(l19items[id]-amt).toFixed(2));if(l19items[id]<=0)delete l19items[id];}}
    if(type==='remove'){delete l19items[id];}
  });
}
function labRender(){
  let products=L28MIX.filter(x=>[x.en,x.nl,x.ar].join(' ').toLowerCase().includes(l19search.toLowerCase()));
  l19page=Math.max(0,Math.min(l19page,Math.ceil(products.length/12)-1));
  let shown=products.slice(l19page*12,l19page*12+12),v=l19profile(),ids=Object.keys(l19items),sum=l21sum(),analysis=l21analysis();
  labPage.innerHTML=`<div class="l19"><header class="l19head"><div><small>MASSAD · ${L('THE MIXING STUDIO','DE KRUIDENSTUDIO')}</small><h1>${L("Create, Explore & Learn Spice Blends","Ontdek, leer & maak kruidenmixen")}</h1><p class="l37subtitle">${L("Discover which spices work together, why they work, and how to use them.","Ontdek welke kruiden samengaan, waarom en hoe je ze gebruikt.")}</p></div><div class="l19steps">① ${L('Choose base','Kies basis')}　 ›　 <b>② ${L('Add, analyze & mix','Voeg toe, analyseer & meng')}</b>　 ›　 ③ ${L('Save & use','Bewaar & gebruik')}</div><div><button data-lang="en">EN</button><button data-lang="ar">AR</button><button data-lang="nl">NL</button></div></header><div class="l19grid"><section class="l19pane l19library"><div class="l25libraryhead"><h2>${L('Spice Library','Kruidenbibliotheek')}</h2><button id="l26recreate">${L('Recreate','Maak na')}</button><button id="l25pair">✧ ${L('Pairings','Combinaties')}</button></div><p class="atlas-library-tip">${L('Select a jar to discover its flavor · + to mix','Kies een potje voor smaakadvies · + om te mengen')}</p><input id="l19search" placeholder="${L('Search spices…','Zoek kruiden…')}" value="${esc(l19search)}"><div class="l19shelf">${shown.map(x=>`<div class="atlas-shelf-item"><button draggable="true" data-add="${x.id}" title="${esc(L('Discover ','Ontdek ')+x[l19lang])}">${l19jar(x.id,x[l19lang])}<span class="l43productname">${esc(x[l19lang])}</span></button><button class="atlas-add" data-quickadd="${x.id}" aria-label="${esc(L('Add ','Voeg toe ')+x[l19lang])}">+</button></div>`).join('')}</div><div class="l19paging"><button id="l19prev" ${!l19page?'disabled':''}>‹</button>${l19page+1} / ${Math.max(1,Math.ceil(products.length/12))}<button id="l19next" ${(l19page+1)*12>=products.length?'disabled':''}>›</button></div><small>${products.length} / ${L28MIX.length} ${L('mixable products','mengbare producten')} ${l19search?`<button id="l35clear">${L('Clear search','Wis zoekopdracht')}</button>`:''}</small></section><section class="l19center"><div class="l19controls"><select id="l19base">${[['chicken','Chicken','Kip'],['meat','Meat','Vlees'],['rice','Rice & Maqluba','Rijst & Maqluba'],['veg','Vegetables','Groenten'],['fish','Fish','Vis'],['custom','Custom','Eigen']].map(([id,a,b])=>`<option value="${id}" ${id===l19base?'selected':''}>${L(a,b)}</option>`).join('')}</select><button id="l19dna">✧ ${L('Use my DNA','Gebruik mijn DNA')}</button></div><div id="l19drop" class="l19stage ${l19mixed?'mixed':''}"><div class="l20vessel"><div class="l20back"></div><canvas class="l20grain" width="900" height="600" aria-hidden="true"></canvas><div class="l20front"></div></div>${l19pour?`<div class="l19pour">${l19jar(l19pour,l19label(l19pour),true)}</div><div class="l19particles">${Array.from({length:45},(_,i)=>`<i style="--x:${(i*37)%100}px;--d:${i*12}ms;--c:${l19color(l19pour)}"></i>`).join('')}</div>`:''}<div class="l22actor ${analysis.mood}">${l21buddyFace(analysis.mood)}</div><div class="l22speech" role="status" aria-live="polite"><small>${L('FLAVOR MENTOR','SMAAKMENTOR')}</small><strong>${esc(analysis.title)}</strong><p>${esc(analysis.issues[0]||analysis.highlights[0]||analysis.summary)}</p><small>${esc(analysis.source||'')}</small>${analysis.fixes.length?`<div class="l22fix">${analysis.fixes.slice(0,2).map((f,i)=>`<button data-fix="${i}">${esc(f.text)}</button>`).join('')}</div>`:''}</div><span class="l19hint">${L('Drag a spice here or use + to add','Sleep een kruid hierheen of voeg toe met +')}</span></div><div class="l19ingredients">${ids.map(id=>`<div><i style="background:${l19color(id)}"></i><strong>${esc(l19label(id))}</strong><span><button data-minus="${id}">−</button> ${l19items[id]} tsp <button data-plus="${id}">+</button></span></div>`).join('')||`<small>${L('Your mixing bowl is empty','Je mengkom is leeg')}</small>`}</div><div class="l19actions"><button id="l19undo" ${!l19undo.length?'disabled':''}>↶</button><button id="l19redo" ${!l19redo.length?'disabled':''}>↷</button><button id="l19mix" class="l19gold" ${!sum?'disabled':''}>✧ ${L('Refine with AI','Verfijn met AI')}</button><button id="l19reset">${L('Reset','Wissen')}</button></div></section>${l37education(analysis,ids)}<section class="l19right"><div class="l19pane l19profile"><h2>${L('Flavor Profile','Smaakprofiel')}</h2><div class="l19stats">${l19radar(v)}<div>${v.map((n,i)=>`<label>${(l19lang==='ar'?l19traits.map(ar48):l19lang==='nl'?l19traitsNL:l19traits)[i]}<span>${n}%</span><i><b style="width:${n}%;background:${['#a86d43','#db6233','#e3b63f','#9ca84d','#e1bb87','#b78245'][i]}"></b></i></label>`).join('')}</div></div><small>${L('Illustrative estimates; unknown blend compositions excluded','Indicatieve schattingen; onbekende samenstellingen uitgesloten')}</small></div><div class="l19pane l19creation"><h2>${L('Your Blend','Jouw mix')}</h2><div class="l19result">${l19jar(ids.at(-1)||'sweet-paprika',l19name,true)}<div><input id="l19name" maxlength="60" value="${esc(l19name)}" aria-label="Blend name"><label>${L('Food weight','Gewicht')} <select id="l19weight">${[250,500,1000,1500,2000].map(w=>`<option value="${w}" ${w===l19weight?'selected':''}>${w/1000} kg</option>`).join('')}</select></label><p>${sum} tsp / 1 kg · <strong>${L('Taste guidance','Smaakadvies')}</strong></p><button id="l19details">${L('Quantities','Hoeveelheden')} ↗</button></div></div><div class="l19save"><button id="l19save" ${!sum?'disabled':''}>♡ ${L('Save','Bewaar')}</button><button id="l19chef" class="l19gold" ${!sum?'disabled':''}>${L('Ask AI Chef','Vraag AI-chef')} ↗</button></div><div class="l24secondary"><button id="l19saved">${L('My blends','Mijn mixen')} (${l19saved.length})</button><button id="l22advice">${L('All advice','Alle adviezen')} ↗</button></div><div class="l22recommend"><b>${L('Best use','Beste gebruik')}</b><p>${esc(analysis.purpose||L('Add spices to discover uses.','Voeg kruiden toe om toepassingen te ontdekken.'))}</p></div><small>${L('Suggested recipe, not a tested formulation.','Suggestie, geen geteste formule.')}</small></div></section></div>${l19panel?`<div class="l19overlay"><section class="l19pane"><header class="l43drawerhead"><button id="l19close" aria-label="${L('Close','Sluiten')}">×</button><h2>${l19panel==='dna-ai'?L('Your personalized AI blend','Jouw persoonlijke AI-mix'):l19panel==='recreate'?L('Recreate a flavor','Maak een smaak na'):l19panel==='pairing'?L('Discover pairings','Ontdek combinaties'):l19panel==='saved'?L('My blends','Mijn mixen'):l19panel==='advice'?L('Spice Buddy advice','Advies van kruidenmaatje'):L('Recipe quantities','Hoeveelheden')}</h2></header><div class="l43drawerbody">${l19panel==='dna-ai'?v29DNAPanel():l19panel==='recreate'?v26RecreatePanel():l19panel==='pairing'?l25panel():l19panel==='saved'?l19saved.map((s,i)=>`<p><button data-load="${i}">${esc(JSON.parse(s).name)}</button> <button data-delete="${i}">×</button></p>`).join(''):l19panel==='advice'?`<p>${esc(analysis.summary)}</p><p>${esc(analysis.purpose)}</p>${[...analysis.issues,...analysis.highlights].map(t=>`<p>• ${esc(t)}</p>`).join('')}${analysis.fixes.map((f,i)=>`<button data-fix="${i}">${esc(f.text)}</button><p>${esc(f.reason||'')}</p>`).join('')}`:ids.map(id=>`<p>${esc(l19label(id))} · ${+(l19items[id]*l19weight/1000).toFixed(3)} tsp</p>`).join('')}</div></section></div>`:''}</div>`;
  l20draw();l23schedule();l25bind();v26BindLab();
  let $=id=>document.getElementById(id);
  labPage.querySelectorAll('[data-lang]').forEach(b=>b.onclick=()=>{l19lang=b.dataset.lang;chefLang=l19lang;save('massad-lang',chefLang);locale48();studioNav();labRender()});
  $('l19search').oninput=e=>{l19search=e.target.value;l19page=0;let pos=e.target.selectionStart;labRender();$('l19search').focus();$('l19search').setSelectionRange(pos,pos)};
  if($('l35clear'))$('l35clear').onclick=()=>{l19search='';l19page=0;labRender()};
  $('l19prev').onclick=()=>{l19page--;labRender()};$('l19next').onclick=()=>{l19page++;labRender()};
  labPage.querySelectorAll('[data-add]').forEach(b=>{b.onclick=()=>atlasOpen(b.dataset.add);b.ondragstart=e=>e.dataTransfer.setData('text/plain',b.dataset.add)});
  labPage.querySelectorAll('[data-quickadd]').forEach(b=>b.onclick=()=>l19add(b.dataset.quickadd));
  $('l19drop').ondragover=e=>e.preventDefault();$('l19drop').ondrop=e=>{e.preventDefault();l19add(e.dataTransfer.getData('text/plain'))};
  labPage.querySelectorAll('[data-plus]').forEach(b=>b.onclick=()=>l19add(b.dataset.plus));
  labPage.querySelectorAll('[data-minus]').forEach(b=>b.onclick=()=>l19change(()=>{let id=b.dataset.minus;l19items[id]-=.25;if(l19items[id]<=0)delete l19items[id]}));
  labPage.querySelectorAll('[data-fix]').forEach(b=>b.onclick=()=>{const f=analysis.fixes[+b.dataset.fix];if(f)l21applyFix(f.type,f.id,f.amt)});
  $('l19base').onchange=e=>l19change(()=>l19base=e.target.value);
  $('l19name').oninput=e=>{l19name=e.target.value;labPage.querySelector('.l19creation .l19glass span').textContent=l19name};
  $('l19weight').onchange=e=>{l19weight=+e.target.value;labRender()};
  $('l19undo').onclick=()=>{l19redo.push(l19snapshot());l19restore(l19undo.pop())};
  $('l19redo').onclick=()=>{l19undo.push(l19snapshot());l19restore(l19redo.pop())};
  $('l19reset').onclick=()=>l19change(()=>l19items={});
  $('l19mix').onclick=()=>{if(l23failed===l23key()){l23failed='';l23error='';}l19mixed=true;labRender();$('l19drop').classList.add('mixing');l20draw();setTimeout(()=>$('l19drop')?.classList.remove('mixing'),1100)};
  $('l19save').onclick=()=>{l19saved.push(l19snapshot());save('masad-lab-v19',l19saved);labRender()};
  $('l19chef').onclick=()=>studioAsk(L('Suggest a recipe for ','Stel een recept voor voor ')+l19base+L(' using my blend: ',' met mijn kruidenmix: ')+ids.map(id=>`${l19label(id)} ${l19items[id]*l19weight/1000} tsp`).join(', ')+`. `+analysis.purpose);
  $('l19dna').onclick=()=>{if(!current()?.values){open('dna');return}l19panel='dna-ai';v29DNAResult=null;v29DNAError=false;labRender()};v29BindDNA();
  $('l22advice').onclick=()=>{l19panel='advice';labRender()};$('l19details').onclick=()=>{l19panel='details';labRender()};$('l19saved').onclick=()=>{l19panel='saved';labRender()};if($('l19close')){const overlay=labPage.querySelector('.l19overlay');const close=()=>{l19panel='';labRender()};$('l19close').onclick=close;overlay.onclick=e=>{if(e.target===overlay)close()};$('l19close').focus({preventScroll:true});overlay.onkeydown=e=>{if(e.key==='Escape'){e.preventDefault();close()}};}
  labPage.querySelectorAll('[data-load]').forEach(b=>b.onclick=()=>{l19panel='';l19restore(l19saved[+b.dataset.load])});
  labPage.querySelectorAll('[data-delete]').forEach(b=>b.onclick=()=>{l19saved.splice(+b.dataset.delete,1);save('masad-lab-v19',l19saved);labRender()});
}
labShow=function(){dnaPage.hidden=true;homeMain.hidden=true;labPage.hidden=false;labRender();window.scrollTo(0,0)};

function l20draw(){
  const canvas=labPage.querySelector('.l20grain');if(!canvas)return;const ctx=canvas.getContext('2d');
  const entries=Object.entries(l19items).filter(([id,q])=>q>0);const total=entries.reduce((s,[id,q])=>s+q,0);ctx.clearRect(0,0,canvas.width,canvas.height);if(!total)return;
  let seed=731;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const fullness=Math.min(1,Math.sqrt(total/5));const rx=125+195*fullness,ry=25+55*fullness,cy=305-37*fullness;
  ctx.save();ctx.beginPath();ctx.ellipse(450,235,350,112,0,0,Math.PI*2);ctx.clip();
  const count=Math.round(8000+16000*fullness);const palette=entries.map(([id,q])=>[l19color(id),q/total]);
  for(let i=0;i<count;i++){
    const a=rand()*Math.PI*2,r=Math.sqrt(rand());const x=450+Math.cos(a)*rx*r,y=cy+Math.sin(a)*ry*r;let color=palette[0][0];
    if(l19mixed){let n=rand();for(const [c,w] of palette){color=c;n-=w;if(n<=0)break}}
    else{let n=(a/(Math.PI*2)+.08*rand())%1;for(const [c,w] of palette){color=c;n-=w;if(n<=0)break}}
    ctx.fillStyle=color;ctx.globalAlpha=.75+rand()*.25;const size=.9+rand()*3.4;ctx.beginPath();ctx.ellipse(x,y,size,size*(.35+rand()*.65),rand()*Math.PI,0,Math.PI*2);ctx.fill();
    if(rand()<.32){ctx.fillStyle=rand()<.55?'#fff1b0':'#251309';ctx.globalAlpha=.13+rand()*.24;ctx.fillRect(x,y,1.4,1)}
  }
  ctx.restore();
}


// V25: independent, non-destructive pairing exploration inside the lab.
let l25selected='sumac',l25results=new Map(),l25busy=new Set();
const l25pairs=[['sumac','black-pepper','Bright acidity complements peppery heat; try grilled fish or chicken.','Fris zuur past bij peperige scherpte; probeer gegrilde vis of kip.'],['sumac','sweet-paprika','Tangy and warm; try roasted chicken or vegetables.','Fris en warm; probeer geroosterde kip of groenten.'],['sweet-paprika','garlic-powder','Warm pepper and savory garlic suit potatoes and chicken.','Warme paprika en hartige knoflook passen bij aardappelen en kip.'],['ground-cumin','ground-turmeric','Earthy warmth and golden color suit rice and lentils.','Aardse warmte en gouden kleur passen bij rijst en linzen.'],['garlic-powder','onion-powder','A savory foundation for roasted vegetables and meat.','Een hartige basis voor geroosterde groenten en vlees.'],['ground-cinnamon','allspice','Warm aromatic notes suit Levantine rice and meat; use sparingly.','Warme aroma’s passen bij Levantijnse rijst en vlees; gebruik weinig.'],['ground-cardamom','ground-cinnamon','Fragrant warmth for sweet dishes or aromatic rice.','Geurige warmte voor zoete gerechten of aromatische rijst.'],['ground-cumin','black-pepper','Earthy depth and sharpness for lentils or meat.','Aardse diepte en scherpte voor linzen of vlees.'],['ground-ginger','ground-cinnamon','Warming notes for baking or selected savory stews.','Warme tonen voor gebak of bepaalde stoofgerechten.']];
function l25key(){return JSON.stringify([l25selected,l19lang,l19base,l19weight,current()?.values||null])}
function l25panel(){const key=l25key(),a=l25results.get(key),local=l25pairs.filter(p=>p[0]===l25selected||p[1]===l25selected).map(p=>({id:p[0]===l25selected?p[1]:p[0],amt:.25,reason:L(p[2],p[3])}));const fixes=a?.actions?.filter(f=>f.type==='add'&&f.id!==l25selected)||[];return `<p>${L('Explore a spice before adding it to your bowl. Suggestions consider your chosen food.','Ontdek een kruid voordat je het toevoegt. Suggesties houden rekening met je gerecht.')}</p><label>${L('Start with a spice','Begin met een kruid')}<select id="l25select">${L28MIX.map(x=>`<option value="${x.id}" ${x.id===l25selected?'selected':''}>${esc(x[l19lang])}</option>`).join('')}</select></label><p><button id="l25start">+ ${L('Add selected spice','Voeg gekozen kruid toe')}</button></p><button id="l25ai" class="l19gold" ${l25busy.has(key)?'disabled':''}>${l25busy.has(key)?L('Analyzing…','Analyseren…'):L('Explore with AI','Ontdek met AI')}</button><div class="l25cards">${a?.error?`<p>${L('Local AI unavailable. Reference pairings are shown below.','Lokale AI niet beschikbaar. Voorbeeldcombinaties staan hieronder.')}</p>`:''}${a&&!a.error?`<h3>${esc(a.title)}</h3><p>${esc(a.speech)}</p>${a.details.map(t=>`<p>${esc(t)}</p>`).join('')}<p>${esc(a.uses.join(' · '))}</p>`:''}${(fixes.length?fixes:local).map(f=>`<article><strong>${esc(l19label(f.id))}</strong><p>${esc(f.reason)}</p><button data-pairadd="${f.id}" data-qty="${f.amt}">+ ${L('Add','Voeg toe')} ${f.amt} ${L('tsp/kg','tl/kg')}</button></article>`).join('')}${!local.length&&!fixes.length?`<p>${L('Use AI to explore additional combinations for this product.','Gebruik AI om meer combinaties voor dit product te ontdekken.')}</p>`:''}</div><small>${L('Culinary suggestions, not verified product formulas.','Culinaire suggesties, geen geverifieerde productsamenstellingen.')}</small>`}
function l25bind(){const $=id=>document.getElementById(id);$('l25pair').onclick=()=>{l25selected=Object.keys(l19items).at(-1)||l25selected;l19panel='pairing';labRender()};if(!$('l25select'))return;$('l25select').onchange=e=>{l25selected=e.target.value;labRender()};$('l25start').onclick=()=>l19add(l25selected);labPage.querySelectorAll('[data-pairadd]').forEach(b=>b.onclick=()=>l21applyFix('add',b.dataset.pairadd,+b.dataset.qty));$('l25ai').onclick=async()=>{const key=l25key(),id=l25selected;if(l25busy.has(key))return;l25busy.add(key);labRender();try{const r=await fetch('/api/blend-analysis',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({language:l19lang,base:l19base,weight:l19weight,items:{[id]:.5},dna:current()?.values||null,latest:id,mode:'pairing'})});if(!r.ok)throw Error();l25results.set(key,await r.json())}catch(e){l25results.set(key,{error:true})}finally{l25busy.delete(key);if(!labPage.hidden&&l19panel==='pairing')labRender()}}}

function l37education(a,ids){
 const ai=l23cache.get(l23key()), adds=a.fixes.filter(f=>f.type==='add'), cautions=a.fixes.filter(f=>f.type!=='add');
 const premixes=ids.filter(id=>l19product(id)?.category==='blend');
 const status=!ids.length?L('Choose a spice','Kies een kruid'):ids.length===1?L('Explore a partner','Ontdek een combinatie'):ai?L('AI review complete','AI-beoordeling voltooid'):L('Ready to explore','Klaar om te ontdekken');
 return `<section class="l19pane l37learn"><small>${L('FLAVOR MENTOR','SMAAKMENTOR')}</small><h2>${L('Pairing guidance','Combinatieadvies')}</h2><div class="l37status">${esc(status)}</div><small>${L('Culinary guidance, not a measured score.','Culinair advies, geen gemeten score.')}</small><article><h3>◇ ${L('Best for','Geschikt voor')}</h3><p>${esc(ids.length?a.purpose:L('Choose your ingredients first.','Kies eerst je ingrediënten.'))}</p></article><article><h3>♧ ${L('Why it works','Waarom het werkt')}</h3><p>${esc(ids.length?a.summary:L('Learn how aromas complement or contrast each other.','Leer hoe aroma’s elkaar aanvullen of contrasteren.'))}</p>${ai?ai.details.slice(0,2).map(t=>`<p>${esc(t)}</p>`).join(''):''}</article><article><h3>＋ ${L('Add next','Voeg eventueel toe')}</h3>${adds.length?adds.map(f=>`<p><b>${esc(l19label(f.id))}</b> — ${esc(f.reason||f.text)}</p>`).join(''):`<p>${L('No addition suggested yet.','Nog geen toevoeging voorgesteld.')}</p>`}</article><article><h3>△ ${L('Use with care','Let hierop')}</h3>${cautions.map(f=>`<p>${esc(f.reason||f.text)}</p>`).join('')}${premixes.length>1?`<p>${L('Ready-made blends may overlap. Check their labels.','Kant-en-klare mixen kunnen overlappen. Controleer de etiketten.')}</p>`:''}${!cautions.length&&premixes.length<=1?`<p>${L('Strong spices can dominate; start small. No combination is universally forbidden.','Sterke kruiden kunnen overheersen; begin met weinig. Geen combinatie is altijd verboden.')}</p>`:''}</article></section>`;
}
