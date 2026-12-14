// Browser speech and external video search. Never generates guessed video IDs.
const v27locale=()=>chefLang==='ar'?'ar-PS':chefLang==='nl'?'nl-NL':'en-GB';
let v27recognition=null;
let v27audio=null,v27audioUrl=null,v27audioRequest=null,v27audioEpoch=0;
function v27audioStop(){
 v27audioEpoch++;v27audioRequest?.abort();v27audioRequest=null;
 if(v27audio){v27audio.pause();v27audio.remove();v27audio=null}
 if(v27audioUrl){URL.revokeObjectURL(v27audioUrl);v27audioUrl=null}
}
async function v27arabicSpeak(text,done,onError){
 v27audioStop();window.speechSynthesis?.cancel();
 const k=v27audioEpoch,ctl=new AbortController();v27audioRequest=ctl;
 const fail=msg=>{if(k!==v27audioEpoch)return;v27audioStop();if(onError)onError(msg);else window.alert(msg);done?.()};
 try{
  const response=await fetch('/api/tts/ar',{method:'POST',headers:{'Content-Type':'application/json'},signal:ctl.signal,body:JSON.stringify({text:String(text).replace(/[*#`]/g,'').slice(0,8000)})});
  if(!response.ok)throw Error('HTTP '+response.status);
  const blob=await response.blob();if(k!==v27audioEpoch)return;
  v27audioRequest=null;v27audioUrl=URL.createObjectURL(blob);const audio=new Audio(v27audioUrl);v27audio=audio;
  audio.onended=()=>{if(k===v27audioEpoch){v27audioStop();done?.()}};
  audio.onerror=()=>fail('تعذر تشغيل ملف الصوت العربي.');
  try{await audio.play()}catch(e){if(k!==v27audioEpoch)return;if(e.name!=='NotAllowedError')throw e;audio.controls=true;audio.style.cssText='position:fixed;bottom:20px;left:20px;z-index:99999;max-width:90vw';(document.querySelector('dialog[open]')||document.body).append(audio);if(onError)onError('اضغط تشغيل على مشغل الصوت.');}
 }catch(e){if(k===v27audioEpoch)fail('تعذر توليد الصوت العربي المحلي. تأكد من تثبيت Piper وراجع سجل السيرفر.')}
}
function v27stop(){v27audioStop();if(v27recognition){try{v27recognition.abort()}catch{}v27recognition=null}window.speechSynthesis?.cancel()}
// Select an actual voice in the requested language, never read Arabic with an English voice.
function v27voiceFor(lang){
 const voices=window.speechSynthesis?.getVoices()||[];
 const preferred=lang==='ar'?['ar-PS','ar-SA','ar-EG','ar-JO','ar-AE']:lang==='nl'?['nl-NL','nl-BE']:['en-GB','en-US'];
 return preferred.map(code=>voices.find(v=>v.lang.replace(/_/g,'-').toLowerCase()===code.toLowerCase())).find(Boolean)||voices.find(v=>v.lang.toLowerCase().split(/[-_]/)[0]===lang)||null;
}
window.speechSynthesis?.getVoices();
function v27speak(text,done,lang=chefLang,onError){
 if(lang==='ar'){v27arabicSpeak(text,done,onError);return}
 v27audioStop();
 const synth=window.speechSynthesis;
 const fail=msg=>{if(onError)onError(msg);else if(lang==='ar')window.alert(msg);done?.()};
 const msg=lang==='ar'?'لا يوجد صوت عربي متاح أو تعذر تشغيله. ثبّت صوت العربية من إعدادات Windows أو جرّب Microsoft Edge.':lang==='nl'?'Geen bruikbare Nederlandse stem beschikbaar.':'No usable English speech voice available.';
 if(!synth||!window.SpeechSynthesisUtterance){fail(msg);return}
 synth.cancel();
 const voice=v27voiceFor(lang);
 if(lang==='ar'&&!voice){fail(msg);return}
 const u=new SpeechSynthesisUtterance(String(text).replace(/[*#`]/g,''));
 u.lang=voice?.lang||(lang==='nl'?'nl-NL':'en-GB');if(voice)u.voice=voice;u.rate=.9;
 let finished=false;const finish=()=>{if(!finished){finished=true;done?.()}};
 u.onend=finish;u.onerror=e=>{if(finished)return;finished=true;if(e.error==='canceled'||e.error==='interrupted'){done?.();return}fail(msg)};
 try{synth.speak(u)}catch{if(!finished){finished=true;fail(msg)}}
}
function v27listen(result,status,ended){let R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R){status(C('Speech recognition unavailable. Use typing.','Spraakherkenning niet beschikbaar. Typ je tekst.'));return}if(v27recognition){try{v27recognition.abort()}catch{}}let r=new R();v27recognition=r;r.lang=v27locale();r.interimResults=true;r.continuous=false;r.onresult=e=>{let text=Array.from(e.results).map(x=>x[0].transcript).join(' ');result(text,e.results[e.results.length-1].isFinal)};r.onerror=e=>status(C('Microphone: ','Microfoon: ')+e.error);r.onend=()=>{if(v27recognition===r)v27recognition=null;ended?.()};try{r.start();status(C('Listening…','Luisteren…'))}catch(e){status(e.message)}}
function v27button(text,fn){let b=document.createElement('button');b.type='button';b.className='st-btn';b.textContent=text;b.onclick=fn;return b}
function v27video(query,lang=chefLang){let a=document.createElement('a');const suffix=lang==='ar'?'طريقة الطبخ وصفة':lang==='nl'?'Nederlands recept':'cooking recipe';a.href='https://www.youtube.com/results?search_query='+encodeURIComponent(String(query).trim()+' '+suffix);a.target='_blank';a.rel='noopener noreferrer';a.className='st-btn v27video';a.textContent=lang==='ar'?'▶ فيديوهات الطبخ':lang==='nl'?'▶ Zoek kookvideo’s':'▶ Find cooking videos';return a}
function v27composer(input){let row=input.closest('.chef-composer').querySelector('.st-inline');let status=document.createElement('small');status.className='v27status';status.setAttribute('role','status');row.before(status);let base='';let mic=v27button('🎙',()=>{if(v27recognition){v27recognition.stop();return}base=input.value;v27listen((t)=>{input.value=[base,t].filter(Boolean).join(' ')},s=>status.textContent=s,()=>{mic.setAttribute('aria-pressed','false');if(status.textContent===C('Listening…','Luisteren…'))status.textContent=C('Review your text before sending.','Controleer je tekst voor verzending.')});mic.setAttribute('aria-pressed','true')});mic.title=C('Dictate message','Dicteer bericht');mic.setAttribute('aria-label',mic.title);row.prepend(mic,v27button(C('Voice cooking','Koken met spraak'),()=>live51Open()));let send=E('stSend');send.textContent='↑';send.title=C('Send message','Verstuur bericht');send.setAttribute('aria-label',send.title);E('chefSettings').before(E('aiClear'));let label=input.parentElement;label.firstChild?.nodeType===3&&label.firstChild.remove();input.rows=2;input.placeholder=C('Ask about recipes, spices or your kitchen…','Vraag over recepten, kruiden of je keuken…');}
function v27answer(el,answer,question){let bar=document.createElement('div');bar.className='v27media';bar.append(v27button(C('🔊 Read aloud','🔊 Lees voor'),()=>v27speak(answer,undefined,/[\u0600-\u06ff]/.test(answer)?'ar':(el.lang||chefLang))),v27button(C('Stop audio','Stop audio'),v27stop));const lang=el.lang||chefLang;const recipe=/^\s*(?:#{1,6}\s*|\*\*)?(?:ingredients|ingrediënten|المكونات)(?:\*\*)?\s*:?\s*$/im.test(answer);if(recipe){const title=String(answer).match(/^\s*#{1,2}\s+(.+)$/m)?.[1]?.trim();const dish=title||String(question||'').trim().slice(0,120);if(dish)bar.append(v27video(dish,lang))}el.append(bar)}
function v27voice(ingredients,steps,ask){live51Open(ingredients,steps)}
