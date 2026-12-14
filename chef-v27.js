// Browser speech and external video search. Never generates guessed video IDs.
const v27locale=()=>chefLang==='ar'?'ar-PS':chefLang==='nl'?'nl-NL':'en-GB';
let v27recognition=null;
let massadSpeechRun=0,massadSpeechTimer=null,massadSpeechUtterance=null,massadAudio=null,massadAudioUrl=null,massadSpeechRequest=null;
function massadSpeechStop(){massadSpeechRun++;if(massadSpeechRequest){massadSpeechRequest.abort();massadSpeechRequest=null}if(massadAudio){massadAudio.pause();massadAudio.removeAttribute('src');massadAudio=null}if(massadAudioUrl){URL.revokeObjectURL(massadAudioUrl);massadAudioUrl=null}clearTimeout(massadSpeechTimer);massadSpeechTimer=null;massadSpeechUtterance=null;window.speechSynthesis?.cancel()}
function massadSpeechParts(text){
 return String(text).replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/https?:\/\/\S+/g,'').replace(/[*#`]/g,'').split(/\r?\n+/).flatMap(line=>{
  line=line.replace(/^\s*(?:[-•]|\d+[.)])\s+/,'').trim();
  return line.split(/(?<=[.!؟؛!?])\s+/).map(s=>s.trim()).filter(Boolean);
 });
}
function massadSpeechVoice(voices,lang){
 const matches=voices.filter(v=>String(v.lang).toLowerCase().startsWith(lang));
 const female=/female|zira|sara|salma|layla|leila|hoda|zeina|amira|fatima|mariam|maryam|naayf|samantha|susan|hazel|sonia|femke|claire|google uk english female/i;
 return matches.find(v=>female.test(v.name)&&!/naayf/i.test(v.name))||matches.find(v=>v.lang.toLowerCase()===(lang==='ar'?'ar-ps':lang==='nl'?'nl-nl':'en-gb'))||matches[0];
}
function massadSpeakNatural(text,preferred,done,failed){
 massadSpeechStop();const run=massadSpeechRun;
 const parts=massadSpeechParts(text);let i=0;
 const lang=/[\u0621-\u064a]/.test(text)?'ar':preferred==='nl'?'nl':'en';
 const synth=window.speechSynthesis;
 function fail(){if(run!==massadSpeechRun)return;const message=lang==='ar'?'تعذر تشغيل الصوت العربي. تأكد من تشغيل خدمة الصوت أو توفر صوت عربي في المتصفح.':'Speech playback unavailable.';if(failed)failed(message);else alert(message);done?.()}
 function browser(){if(run!==massadSpeechRun)return;if(!synth||!window.SpeechSynthesisUtterance){fail();return}if(lang==='ar'&&!massadSpeechVoice(synth.getVoices(),lang)){fail();return}next()}
 async function onlineArabic(){
  const ctl=new AbortController();massadSpeechRequest=ctl;
  const chunks=[];let pending='';
  for(const p of parts){
   const line=/[.!؟؛!?]$/.test(p)?p:p+'،';
   if(!chunks.length){chunks.push(line);continue}
   if(pending&&pending.length+line.length>420){chunks.push(pending);pending=''}
   pending+=(pending?' \n':'')+line;
  }
  if(pending)chunks.push(pending);
  if(!chunks.length){done?.();return}
  async function load(j){
   try{
    const response=await fetch('/api/arabic-speech',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:chunks[j]}),signal:ctl.signal});
    if(!response.ok)throw Error('Speech service unavailable');
    return {blob:await response.blob()};
   }catch(error){return {error}}
  }
  function play(blob){
   return new Promise((resolve,reject)=>{
    if(run!==massadSpeechRun){resolve();return}
    const url=URL.createObjectURL(blob),a=new Audio(url);
    massadAudioUrl=url;massadAudio=a;
    const finish=(error)=>{ctl.signal.removeEventListener('abort',abort);URL.revokeObjectURL(url);if(massadAudio===a){massadAudio=null;massadAudioUrl=null}error?reject(error):resolve()};
    const abort=()=>{a.pause();finish()};
    ctl.signal.addEventListener('abort',abort,{once:true});
    a.onended=()=>finish();a.onerror=()=>finish(Error('Audio playback failed'));a.play().catch(finish);
   })
  }
  let played=0;
  try{
   let upcoming=load(0);
   for(let j=0;j<chunks.length;j++){
    const result=await upcoming;if(run!==massadSpeechRun)return;
    if(result.error)throw result.error;
    if(j+1<chunks.length)upcoming=load(j+1);
    await play(result.blob);if(run!==massadSpeechRun)return;
    played++;
   }
   massadSpeechRequest=null;done?.();
  }catch(e){
   ctl.abort();if(run!==massadSpeechRun)return;massadSpeechRequest=null;
   if(!played)browser();else fail();
  }
 }
 function next(){
  if(run!==massadSpeechRun)return;
  if(i>=parts.length){massadSpeechUtterance=null;done?.();return}
  const u=new SpeechSynthesisUtterance(parts[i++]);massadSpeechUtterance=u;
  const voice=massadSpeechVoice(synth.getVoices(),lang);
  if(voice)u.voice=voice;
  u.lang=voice?.lang||(lang==='ar'?'ar-SA':lang==='nl'?'nl-NL':'en-GB');u.rate=lang==='ar'?.82:.9;u.pitch=1;
  u.onend=()=>{if(run===massadSpeechRun)massadSpeechTimer=setTimeout(next,420)};
  u.onerror=()=>{if(run===massadSpeechRun){massadSpeechUtterance=null;fail()}};
  try{synth.speak(u)}catch{u.onerror()}
 }
 if(lang==='ar')onlineArabic();else browser();
}

function v27stop(){if(v27recognition){try{v27recognition.abort()}catch{}v27recognition=null}massadSpeechStop()}
function v27speak(text,done){massadSpeakNatural(text,chefLang,done)}
function v27listen(result,status,ended){let R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R){status(C('Speech recognition unavailable. Use typing.','Spraakherkenning niet beschikbaar. Typ je tekst.'));return}if(v27recognition){try{v27recognition.abort()}catch{}}let r=new R();v27recognition=r;r.lang=v27locale();r.interimResults=true;r.continuous=false;r.onresult=e=>{let text=Array.from(e.results).map(x=>x[0].transcript).join(' ');result(text,e.results[e.results.length-1].isFinal)};r.onerror=e=>status(C('Microphone: ','Microfoon: ')+e.error);r.onend=()=>{if(v27recognition===r)v27recognition=null;ended?.()};try{r.start();status(C('Listening…','Luisteren…'))}catch(e){status(e.message)}}
function v27button(text,fn){let b=document.createElement('button');b.type='button';b.className='st-btn';b.textContent=text;b.onclick=fn;return b}
function v27video(query,lang=chefLang){let a=document.createElement('a');const suffix=lang==='ar'?'طريقة الطبخ وصفة':lang==='nl'?'Nederlands recept':'cooking recipe';a.href='https://www.youtube.com/results?search_query='+encodeURIComponent(String(query).trim()+' '+suffix);a.target='_blank';a.rel='noopener noreferrer';a.className='st-btn v27video';a.textContent=lang==='ar'?'▶ فيديوهات الطبخ':lang==='nl'?'▶ Zoek kookvideo’s':'▶ Find cooking videos';return a}
function v27composer(input){let row=input.closest('.chef-composer').querySelector('.st-inline');let status=document.createElement('small');status.className='v27status';status.setAttribute('role','status');row.before(status);let base='';let mic=v27button('🎙',()=>{if(v27recognition){v27recognition.stop();return}base=input.value;v27listen((t)=>{input.value=[base,t].filter(Boolean).join(' ')},s=>status.textContent=s,()=>{mic.setAttribute('aria-pressed','false');if(status.textContent===C('Listening…','Luisteren…'))status.textContent=C('Review your text before sending.','Controleer je tekst voor verzending.')});mic.setAttribute('aria-pressed','true')});mic.title=C('Dictate message','Dicteer bericht');mic.setAttribute('aria-label',mic.title);row.prepend(mic,v27button(C('Voice cooking','Koken met spraak'),()=>live51Open()));let send=E('stSend');send.textContent='↑';send.title=C('Send message','Verstuur bericht');send.setAttribute('aria-label',send.title);E('chefSettings').before(E('aiClear'));let label=input.parentElement;label.firstChild?.nodeType===3&&label.firstChild.remove();input.rows=2;input.placeholder=C('Ask about recipes, spices or your kitchen…','Vraag over recepten, kruiden of je keuken…');}
function v27answer(el,answer,question){let bar=document.createElement('div');bar.className='v27media';bar.append(v27button(C('🔊 Read aloud','🔊 Lees voor'),()=>v27speak(answer)),v27button(C('Stop audio','Stop audio'),v27stop));const lang=el.lang||chefLang;const recipe=/^\s*(?:#{1,6}\s*|\*\*)?(?:ingredients|ingrediënten|المكونات)(?:\*\*)?\s*:?\s*$/im.test(answer);if(recipe){const title=String(answer).match(/^\s*#{1,2}\s+(.+)$/m)?.[1]?.trim();const dish=title||String(question||'').trim().slice(0,120);if(dish)bar.append(v27video(dish,lang))}el.append(bar)}
function v27voice(ingredients,steps,ask){live51Open(ingredients,steps)}
