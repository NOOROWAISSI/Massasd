// Compact portrait and on-demand native dialogs. Move existing controls, preserving handlers.
const renderPortrait17=renderDNA;
renderDNA=function(){
 renderPortrait17();const root=dnaPage, $=s=>root.querySelector(s), t=C, ready=!!current().values;
 const wrap=$('.dna16-wrap'), hero=$('.dna16-hero'), profile=$('.dna16-profile'), result=$('.dna16-result'), quiz=$('#quizPanel');
 root.classList.add('dna18');hero.append(profile);hero.querySelector('p')?.remove();hero.querySelector('.dna16-kicker')?.remove();
 const lang=$('.dna16-lang');hero.append(lang);const note=wrap.querySelector(':scope > .dna-note');
 const toolbar=document.createElement('div');toolbar.className='dna18-toolbar';wrap.append(toolbar);
 function drawer(title,content,show=false){const d=document.createElement('dialog');d.className='dna18-drawer';d.innerHTML=`<header><div><small>MASSAD / FLAVOR DNA</small><h2>${title}</h2></div><button type="button" aria-label="${t('Close','Sluiten')}">×</button></header>`;const body=document.createElement('div');body.className='dna18-drawer-body';d.append(body);content.forEach(e=>{e.hidden=false;body.append(e)});root.append(d);d.querySelector('header button').onclick=()=>d.close();if(show) d.showModal();return d;}
 function trigger(label,action){const b=document.createElement('button');b.className='dna-small';b.textContent=label;b.onclick=action;toolbar.append(b);return b;}
 const quizDialog=drawer(t('Your taste journey','Jouw smaakreis'),[quiz]);
 const showQuiz=()=>{quizDialog.showModal();}; // original listeners reset wizard step
 $('#startQuiz').onclick=showQuiz; if($('#refineTaste'))$('#refineTaste').onclick=showQuiz;
 if(ready){const extras=wrap.querySelector(':scope > .dna16-recs.dna-section');if(extras){const [blendCard,evolution]=[...extras.children];const history=evolution.querySelector('.dna-history');const histTitle=history.previousElementSibling;const histCard=document.createElement('article');histCard.className='dna-card';histCard.append(histTitle,history);const blendDialog=drawer(t('Your signature blend','Jouw kruidenmix'),[blendCard]);const feedbackDialog=drawer(t('Meal feedback','Maaltijdfeedback'),[evolution]);const historyDialog=drawer(t('Taste history','Smaakgeschiedenis'),[histCard]);historyDialog.classList.add('l43history');extras.remove();trigger(t('My blend ↗','Mijn mix ↗'),()=>blendDialog.showModal());trigger(t('Meal feedback ↗','Maaltijdfeedback ↗'),()=>feedbackDialog.showModal());trigger(t('Taste history ↗','Smaakgeschiedenis ↗'),()=>historyDialog.showModal());}
 const go=$('#dnaContinue');toolbar.append(go);const title=result.querySelector('.portrait-heading');title?.remove(); // use hero title, keep retake button above
 }else{const empty=document.createElement('div');empty.className='dna18-empty';empty.innerHTML=`<small>THE ART OF TASTE</small><h2>${t('Every palate tells a story.','Elke smaak vertelt een verhaal.')}</h2><p>${t('Discover your personal flavor signature in eight short questions.','Ontdek je persoonlijke smaaksignatuur in acht korte vragen.')}</p>`;wrap.prepend(empty);const start=trigger(t('Begin your taste journey →','Begin je smaakreis →'),showQuiz);start.className='action';}
 const profileDialog=drawer(t('Family profiles','Familieprofielen'),[profile]); const familyButton=trigger(t('Family profiles ↗','Familieprofielen ↗'),()=>profileDialog.showModal());toolbar.prepend(familyButton);if(note)toolbar.after(note);
 // Keep language changes inside an open quiz, without losing the current draft.
 root.querySelectorAll('[data-dna-lang]').forEach(b=>b.onclick=()=>{const wasOpen=quizDialog.open;chefLang=b.dataset.dnaLang;save('massad-lang',chefLang);renderDNA();if(typeof studioNav==='function')studioNav();if(wasOpen)root.querySelector('.dna18-drawer').showModal();});
};
