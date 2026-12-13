"""Intent-specific local AI generation. Product identity is resolved by the server."""
import re, json, math
from culinary_v30 import issues, is_discovery
from spice_knowledge_v30 import PROFILES
from fractions import Fraction

def intent(q):
    q=q.lower()
    if re.search(r'\b(?:difference|compare|verschil|vergelijk)\b',q): return 'comparison'
    if re.search(r'\b(?:combination|compatible|pair|combining|change and why|combinatie|passen.*samen)\b',q): return 'compatibility'
    if re.search(r'\b(?:substitute|replace|alternative|vervang\w*|alternatie\w*)\b',q): return 'substitution'
    if re.search(r'\b(?:recipe|recept|teach me to cook|leer me koken|cook traditional|make it for|adjust the recipe)\b',q): return 'recipe'
    if re.search(r'\b(?:which|what|recommend|suggest|best|welke|adviseer|beste)\b',q) and re.search(r'\b(?:spices?|seasoning|kruiden|specerijen|kruid)\b',q): return 'spice_advice'
    if is_discovery(q): return 'discovery'
    if re.search(r'\b(?:too salty|too spicy|burnt|rescue|fix|te zout|te pittig|aangebrand|redden)\b',q): return 'rescue'
    return 'general'

RULES={
'comparison':'Compare only the requested products, including texture, typical uses and limitations. Pepper particles disperse, not dissolve; whole pepper need not be roasted. No recipe or portion controls.',
'compatibility':'Critically evaluate each proposed ingredient and its quantity for the target food. Explain when an unconventional spice may work, and propose a practical alternative. Do not assume premix ingredients. Do not write a full recipe.',
'substitution':'Provide targeted substitutions and explain differences. Do not write a full recipe.',
'recipe':'Provide a complete consistent recipe with title, servings, time, ingredient bullets, numbered steps. Check duplicate ingredients and quantities. Use a single premix as a label-directed alternative to separate spices.',
'rescue':'Give targeted rescue advice; do not suggest salvaging spoiled food.',
'general':'Answer the actual question directly. Do not default to a full recipe; ask one brief clarification if necessary.',
'discovery':'Offer varied dishes using distinct cooking methods. Clearly label adaptations as inspired.'}

def fmt(q):
    # Round to the nearest eighth teaspoon, retaining a small nonzero amount.
    q=max(.125,round(q*8)/8)
    n=int(q); f=Fraction(q-n).limit_denominator(8)
    return str(n) if not f else (str(n)+' ' if n else '')+{Fraction(1,8):'⅛',Fraction(1,4):'¼',Fraction(1,2):'½',Fraction(3,4):'¾'}.get(f,str(f))

def advice_answer(obj,catalog,lang):
    nl=lang=='nl'; ar=lang=='ar'; products={p['id']:p for p in catalog}; rows=obj.get('spices'); intro=obj.get('intro'); tip=obj.get('tip','')
    if not isinstance(rows,list) or not 2<=len(rows)<=6 or not isinstance(intro,str) or not intro.strip() or not isinstance(tip,str): raise ValueError('Invalid spice advice')
    lines=[]; families=set()
    for r in rows:
        p=products.get(r.get('id')); amount=r.get('tsp_per_kg'); why=r.get('reason'); when=r.get('when')
        if not p or p['category'] not in ('spice','herb') or p['family'] in families or type(amount) not in (float,int) or not math.isfinite(amount) or not .125<=amount<=3 or not all(isinstance(x,str) and x.strip() and '\n' not in x for x in (why,when)):raise ValueError('Invalid product, quantity or explanation')
        cap=.25 if p['id'] in ('nutmeg','clove','ground-cardamom','ground-cinnamon') else 3
        if amount>cap:raise ValueError('Strong spice quantity')
        families.add(p['family']); lines.append(f"- **MASSAD {p[lang]} — {fmt(amount)} {'ملعقة صغيرة' if ar else 'tl' if nl else 'tsp'}**: {why} {when}")
    blend=obj.get('alternative_blend_id'); tail=''
    if blend:
        p=products.get(blend)
        if not p or p['category']!='blend':raise ValueError('Invalid premix')
        tail=('\n\n**بديل:** مسّاد '+p[lang]+'. اتبع تعليمات العبوة؛ التركيبة غير متحقق منها. استخدمه بدل البهارات المنفردة.' if ar else '\n\n**Alternatief:** MASSAD '+p[lang]+'. Volg het etiket; de samenstelling is niet geverifieerd. Gebruik dit in plaats van de losse specerijen.' if nl else '\n\n**Alternative:** MASSAD '+p[lang]+'. Follow the label; its composition is not verified. Use it instead of the individual spices.')
    result=intro+'\n\n### '+('نصيحة البهارات لكل كيلوغرام' if ar else 'Kruidenadvies per 1 kg' if nl else 'Spice advice per 1 kg')+'\n'+'\n'.join(lines)+tail+('\n\n'+tip if tip else '')
    if nl:
        for a,b in {'pungent':'scherp','earthy':'aards','sweet-warm':'zoet en warm','herbal':'kruidig','smoky':'rokerig','tangy':'friszuur'}.items():
            result=re.sub(r'(?i)\b'+a+r'\b',b,result)
    if advice_faults(result,lang):raise ValueError('Invalid advice text')
    return result

def advice_faults(text,lang):
    return issues(text,lang)+(['Unsafe tasting advice'] if re.search(r'(?:تذوق|ذوقي|تذوقي)\s+(?:الدجاج|اللحم)\s+الني|(?:اغسل|اغسلي)\s+الدجاج\s+الني',text) else [])+(['Unsafe tasting advice'] if re.search(r'(?i)proef na elke stap|taste after each step|taste raw|proef rauw',text) else [])+(['Unrequested recipe or dessert'] if re.search(r'(?im)^\s*#{0,6}\s*(?:ingredients|ingrediënten|bereiding|steps)\s*:?\s*$|\bdessert\b',text) else [])

def generate_advice(ollama,payload,catalog,lang,review_model):
    facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'profile':PROFILES.get(p['id'],'general culinary use; composition unknown' if p['category']=='blend' else 'no curated profile')} for p in catalog if p['category'] in ('spice','herb','blend')]
    schema='Return JSON only: {"intro":"brief direct answer", "spices":[{"id":"exact individual spice or herb ID","tsp_per_kg":0.5,"reason":"why it fits taste and dish","when":"when to add"}],"alternative_blend_id":null,"tip":"one concise practical tip"}. 2–6 distinct individual spices. Amounts per 1 kg as starting estimates. Strong spices max 0.25 tsp. A relevant premix is optional, only as alternative. No recipe, no cooking steps, no other headings, no claims about premix composition. Never recommend tasting raw meat or marinade that touched it. All prose natural '+('Arabic only, clear natural Arabic; use ملعقة صغيرة.' if lang=='ar' else 'Dutch; use tl, not tsp.' if lang=='nl' else 'English.')
    system='You are the MASSAD spice advisor. Answer the latest question, not earlier requests. '+schema+' Catalog: '+json.dumps(facts,ensure_ascii=False)
    req={**payload,'format':'json','messages':[{'role':'system','content':system+'\n'+payload['messages'][0]['content'].split('Local context: ')[-1].split('\nCulinary products')[0]}]+payload['messages'][1:][-4:],'options':{'temperature':.35,'num_ctx':8192,'num_predict':1400}}
    draft=ollama('/api/chat',req)['message']['content']
    # Independent review turn, with the same local model by default, or an explicitly chosen local reviewer.
    review={**req,'model':review_model,'messages':[{'role':'system','content':system+'\nYou are reviewing a draft. Correct unnatural language, unsuitable combinations, duplicate variants, excessive quantities and unsupported claims. Return a complete corrected JSON object.'}, {'role':'user','content':json.dumps({'request':req['messages'][-1]['content'],'draft':draft},ensure_ascii=False)}], 'options':{**req['options'],'temperature':.15}}
    revised=ollama('/api/chat',review)['message']['content']
    return advice_answer(json.loads(revised),catalog,lang)
