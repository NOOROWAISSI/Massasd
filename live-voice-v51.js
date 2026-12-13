/* A persistent, turn-taking voice session. Browser STT/TTS; local culinary AI. */
let live51Session=null;
function live51Open(ingredients=[],steps=[]){
 if(live51Session){live51Session.close();}
 v27stop();
 const lang=chefLang, L=(en,nl,ar)=>lang==='ar'?ar:lang==='nl'?nl:en;
 const R=window.SpeechRecognition||window.webkitSpeechRecognition;
 const recipe=[...ingredients,...steps.map(s=>s.text||s)].join('\n').slice(0,6500);
 const history=chefHistory.slice(-6).map(m=>({role:m.role,content:String(m.content).slice(0,1800)}));
 const dialog=document.createElement('dialog');dialog.className='live51';dialog.dir=lang==='ar'?'rtl':'ltr';
 const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text)e.textContent=text;return e};
 const header=el('header','live51header'),brand=el('div','live51brand');brand.append(el('small','','MASSAD · LIVE CHEF'),el('h2','',L('Cook together','Samen koken','اطبخ معي')));
 const closeBtn=el('button','live51close','×');closeBtn.type='button';closeBtn.setAttribute('aria-label',L('End session','Gesprek beëindigen','إنهاء المحادثة'));header.append(brand,closeBtn);
 const stage=el('section','live51stage'),orb=el('div','live51orb');for(let i=0;i<9;i++){let b=el('i');b.style.setProperty('--i',i);orb.append(b)}
 const status=el('strong','live51status'),interim=el('p','live51interim');status.setAttribute('role','status');stage.append(orb,status,interim);
 const log=el('div','live51log');log.setAttribute('role','log');log.setAttribute('aria-live','polite');
 const form=el('form','live51form'),input=el('input');input.placeholder=L('Type if needed…','Typ indien nodig…','اكتب عند الحاجة…');input.setAttribute('aria-label',input.placeholder);const send=el('button','live51send','↑');send.type='submit';form.append(input,send);
 const actions=el('div','live51actions');const pause=el('button','live51pause'),interrupt=el('button','live51interrupt',L('Interrupt / speak','Onderbreken / spreken','قاطع وتحدث')),end=el('button','live51end',L('End call','Gesprek stoppen','إنهاء المكالمة'));for(const b of [pause,interrupt,end])b.type='button';actions.append(pause,interrupt,end);
 const note=el('small','live51note',L('Microphone and speech use your browser; internet may be required for recognition. AI runs locally.','Microfoon en spraak gebruiken je browser; herkenning kan internet vereisen. AI draait lokaal.','التعرف على الكلام والنطق عبر المتصفح؛ قد يحتاج التعرف إلى الإنترنت. الذكاء الاصطناعي محلي.'));
 dialog.append(header,stage,log,form,actions,note);document.body.append(dialog);dialog.showModal();
 let active=true,paused=false,epoch=0,rec=null,request=null,restart=null,phase='idle',lastAnswer='',fails=0;
 function state(p,t){phase=p;dialog.dataset.phase=p;status.textContent=t;pause.textContent=paused?L('Resume','Hervatten','استئناف'):L('Pause microphone','Microfoon pauzeren','إيقاف مؤقت');send.disabled=p==='thinking';interrupt.disabled=paused||p==='listening';}
 function line(role,text){let row=el('div','live51turn '+role);row.append(el('small','',role==='user'?L('You','Jij','أنت'):'MASSAD Chef'),el('p','',text));log.append(row);log.scrollTop=log.scrollHeight;}
 function clear(){epoch++;clearTimeout(restart);restart=null;if(rec){const r=rec;rec=null;r.onend=r.onerror=r.onresult=null;try{r.abort()}catch{}}if(request){request.abort();request=null}window.speechSynthesis?.cancel();interim.textContent='';}
 function close(){if(!active)return;active=false;clear();if(dialog.open)dialog.close();dialog.remove();if(live51Session?.close===close)live51Session=null;window.removeEventListener('pagehide',close);}
 function again(delay=250){clearTimeout(restart);const k=epoch;restart=setTimeout(()=>{if(active&&!paused&&k===epoch)listen()},delay)}
 function listen(){if(!active||paused||rec||phase==='thinking')return;if(!R){state('manual',L('Speech recognition not supported. Type below.','Spraakherkenning niet ondersteund. Typ hieronder.','المتصفح لا يدعم التعرف الصوتي. استخدم الكتابة.'));return}
  const k=++epoch,r=new R();rec=r;r.lang=lang==='ar'?'ar-PS':lang==='nl'?'nl-NL':'en-GB';r.continuous=false;r.interimResults=true;r.maxAlternatives=1;let final=false,blocked=false;
  state('listening',L('Listening to you…','Ik luister…','أسمعك الآن…'));
  r.onresult=e=>{if(!active||k!==epoch||final)return;let text=Array.from(e.results).map(x=>x[0].transcript).join(' ').trim();interim.textContent=text;if(e.results[e.results.length-1].isFinal&&text){final=true;fails=0;turn(text)}};
  r.onerror=e=>{if(!active||k!==epoch)return; if(['not-allowed','service-not-allowed','audio-capture','network','language-not-supported'].includes(e.error)){blocked=true;paused=true;state('manual',L('Microphone unavailable: ','Microfoon niet beschikbaar: ','الميكروفون غير متاح: ')+e.error)}else if(e.error!=='no-speech'&&e.error!=='aborted'){fails++;if(fails>=3){blocked=true;paused=true;state('manual',L('Microphone paused. Resume or type.','Microfoon gepauzeerd. Hervat of typ.','توقف الميكروفون مؤقتاً. استأنف أو اكتب.'))}}};
  r.onend=()=>{if(rec===r)rec=null;if(active&&k===epoch&&!final&&!blocked&&!paused)again(350)};
  try{r.start()}catch(e){rec=null;paused=true;state('manual',L('Could not start microphone. Resume or type.','Microfoon kon niet starten. Hervat of typ.','تعذر تشغيل الميكروفون. استأنف أو اكتب.'))}
 }
 function speak(text){if(!active)return;const k=epoch;lastAnswer=text;state('speaking',L('Chef is speaking…','Chef spreekt…','الشيف يتحدث…'));if(!window.speechSynthesis||!window.SpeechSynthesisUtterance){state('idle',L('Reply shown below','Antwoord hieronder','الرد ظاهر أدناه'));again();return}const u=new SpeechSynthesisUtterance(text.replace(/[*#`]/g,''));u.lang=lang==='ar'?'ar-PS':lang==='nl'?'nl-NL':'en-GB';u.rate=.95;const voices=speechSynthesis.getVoices();const voice=voices.find(v=>v.lang.toLowerCase()===u.lang.toLowerCase())||voices.find(v=>v.lang.toLowerCase().startsWith(lang));if(voice)u.voice=voice;let finished=false;const done=()=>{if(finished)return;finished=true;if(active&&k===epoch){state('idle',L('Ready','Gereed','جاهز'));again()}};u.onend=done;u.onerror=done;try{speechSynthesis.speak(u)}catch{done()}}
 async function turn(text){text=text.trim();if(!active||!text||phase==='thinking')return;clear();const k=epoch;input.value='';line('user',text);
  if(/^(?:end (?:the )?(?:call|conversation)|stop (?:the )?voice|be[eë]indig (?:het )?gesprek|stop gesprek|(?:انهي|أنهي|انهاء|إنهاء|سكر|سكري|وقف|وقفي) (?:المكالمة|المحادثة|الصوت))\s*[.!؟?]*$/i.test(text)){close();return}
  if(/^(?:repeat(?: that)?|herhaal(?: dat)?|عيد|عيدي|اعد|أعد|كرر|كرري)(?: الخطوة)?\s*[.!؟?]*$/i.test(text)&&lastAnswer){line('assistant',lastAnswer);speak(lastAnswer);return}
  state('thinking',L('Chef is thinking…','Chef denkt na…','الشيف يفكر…'));const ctl=new AbortController();request=ctl;
  try{const options={method:'POST',signal:ctl.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({language:lang,messages:[...history.slice(-12),{role:'user',content:text}],recipe,context:aiContext()})};let r=await fetch('/api/live-voice',options);let data=await r.json();if(data.code==='busy'&&active&&k===epoch){await new Promise(resolve=>setTimeout(resolve,1200));if(!active||k!==epoch)return;r=await fetch('/api/live-voice',options);data=await r.json()}if(!r.ok||!data.answer){let e=Error(data.error||'AI');e.code=data.code;throw e;}if(!active||k!==epoch)return;history.push({role:'user',content:text},{role:'assistant',content:data.answer});line('assistant',data.answer);request=null;speak(data.answer)}catch(e){if(!active||k!==epoch)return;request=null;const msg=e.code==='busy'?L('The chef is busy. Please ask again in a moment.','De chef is bezig. Vraag het zo opnieuw.','الشيف مشغول الآن. اسألني مرة أخرى بعد قليل.'):L('I could not get a reliable answer. Please repeat your question.','Ik kon geen betrouwbaar antwoord krijgen. Herhaal je vraag.','لم أتمكن من الحصول على إجابة موثوقة. أعد سؤالك من فضلك.');line('assistant',msg);speak(msg)}
 }
 pause.onclick=()=>{if(!active)return;paused=!paused;clear();if(paused)state('paused',L('Paused','Gepauzeerd','متوقف مؤقتاً'));else{state('idle',L('Ready','Gereed','جاهز'));listen()}};
 interrupt.onclick=()=>{if(!active)return;paused=false;clear();state('idle',L('Ready','Gereed','جاهز'));again(350)};end.onclick=close;closeBtn.onclick=close;form.onsubmit=e=>{e.preventDefault();turn(input.value)};dialog.addEventListener('cancel',e=>{e.preventDefault();close()});dialog.addEventListener('close',close);window.addEventListener('pagehide',close);live51Session={close};
 const greeting=recipe?L('I have your recipe. Tell me when you are ready, or ask me a question.','Ik heb je recept. Zeg wanneer je klaar bent, of stel een vraag.','الوصفة معي. احكيلي لما تكون جاهز، أو اسألني أي سؤال عنها.'):L('I am here. What are we cooking today?','Ik ben er. Wat koken we vandaag?','أنا معك. شو بدنا نطبخ اليوم؟');line('assistant',greeting);speak(greeting);
}
