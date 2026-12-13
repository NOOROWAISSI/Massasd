"""Structured blend suggestions with grounded pantry constraints."""
import json,re,math
from culinary_v31 import fmt
from culinary_v33 import localize, timing_text, parse_object
from culinary_v30 import issues
from spice_knowledge_v30 import PROFILES

def blend_intent(q):
    return bool(re.search(r'\b(?:kruidenmix\w*|spice mix\w*|spice blend\w*|seasoning blend\w*|kruidenmengsel\w*|kruidenmengsels)\b',q,re.I) and re.search(r'\b(?:three|two|four|different|suggest|propose|create|make|generate|drie|twee|vier|verschillende|voorstellen|maken|genereer|mixen)\b',q,re.I))

def allowed_products(q,catalog):
    products=[p for p in catalog if p['category'] in ('spice','herb') and p['form'] not in ('whole','leaf')]
    # Restrict only an explicitly stated pantry, never merely a flavor preference.
    m=re.search(r'\b(?:i have|ik heb|available spices are|ik heb alleen|using only|gebruik alleen|only have)\b([^?\n]*)',q,re.I)
    if not m:return products
    part=re.split(r'(?i)\.\s|;|\b(?:can you|kun je|could you|please|suggest|stel)\b',m.group(1))[0].lower()
    hits=[]
    for p in products:
        names=[p['en'],p['nl']]
        if p['id']=='sumac':names+=['sumac','sumak']
        if p['id']=='ground-cumin':names+=['cumin','komijn']
        if p['id']=='coriander-ground':names+=['coriander','koriander']
        if any(re.search(r'(?<!\w)'+re.escape(n.lower())+r'(?!\w)',part) for n in names):hits.append(p)
    # Prefer explicitly named variants over generic family defaults.
    return hits or products

def count(q):
    for n,pattern in [(2,r'two|twee|2'),(3,r'three|drie|3'),(4,r'four|vier|4')]:
        if re.search(r'\b(?:'+pattern+r')\b',q,re.I):return n
    return 1

def validate(obj,allowed,n,lang):
    rows=obj.get('blends'); products={p['id']:p for p in allowed}
    if not isinstance(rows,list) or len(rows)!=n:raise ValueError('Wrong blend count')
    out=[]; names=set(); ratios=[]
    for b in rows:
        if not isinstance(b,dict):raise ValueError('Invalid blend')
        title=b.get('title'); flavor=b.get('flavor'); timing=b.get('timing'); spices=b.get('spices')
        if not all(isinstance(s,str) and 0<len(s.strip())<=350 and '\n' not in s for s in (title,flavor,timing)):raise ValueError('Invalid text')
        title,flavor,timing=localize(title,lang),localize(flavor,lang),timing_text(timing,lang)
        if title.casefold() in names or issues(' '.join([title,flavor,timing]),lang):raise ValueError('Invalid wording')
        if not isinstance(spices,list) or not 2<=len(spices)<=6:raise ValueError('Invalid spices')
        amounts={}; families=set()
        for s in spices:
            p=products.get(s.get('id')); a=s.get('tsp_per_kg')
            if not p or p['family'] in families or type(a) not in (int,float) or not math.isfinite(a) or not .125<=a<=3:raise ValueError('Unavailable product or quantity')
            if p['id'] in ('nutmeg','clove','ground-cardamom','ground-cinnamon') and a>.25:raise ValueError('Strong spice')
            amounts[p['id']]=round(a*8)/8; families.add(p['family'])
        total=sum(amounts.values()); ratio={k:v/total for k,v in amounts.items()}
        if total>8 or any(sum(abs(ratio.get(k,0)-r.get(k,0)) for k in ratio.keys()|r.keys())<.30 for r in ratios):raise ValueError('Blends too similar or excessive')
        ratios.append(ratio);names.add(title.casefold());out.append({'title':title,'flavor':flavor,'timing':timing,'items':amounts})
    return out

def generate_blends(ollama,payload,catalog,lang,review_model,q):
    allowed=allowed_products(q,catalog); n=count(q)
    facts=[{'id':p['id'],'name':p[lang],'profile':PROFILES.get(p['id'],'')} for p in allowed]
    system=('Generate exactly '+str(n)+' distinct spice BLENDS, not recipes. Use ONLY listed IDs, no additional or optional spices. Quantities in tsp per kg, 0.125 to 3 each, total <=8, strong spices <=0.25. Each blend must contain at least two distinct spices. Vary relative proportions substantially, not just names. Explain flavor and timing; never repeat measurements in timing; all amounts belong only in spices. never suggest tasting raw meat. No URLs. Natural '+('Dutch, no English flavor words' if lang=='nl' else 'English')+'. JSON only: {"blends":[{"title":"...","flavor":"...","timing":"...","spices":[{"id":"...","tsp_per_kg":1}]}]}. Allowed: '+json.dumps(facts,ensure_ascii=False))
    req={**payload,'format':'json','messages':[{'role':'system','content':system},{'role':'user','content':q}], 'options':{'temperature':.4,'num_ctx':8192,'num_predict':1800}}
    draft=ollama('/api/chat',req)['message']['content']
    feedback=''
    for i in range(3):
        review={**req,'model':review_model,'messages':[{'role':'system','content':system+' Review and correct the draft. Return complete JSON. '+feedback},{'role':'user','content':json.dumps({'request':q,'draft':draft},ensure_ascii=False)}]}
        draft=ollama('/api/chat',review)['message']['content']
        try: return validate(parse_object(draft),allowed,n,lang)
        except (ValueError,TypeError,AttributeError,KeyError) as e:feedback='Previous validation error: '+str(e)
    raise ValueError('Blend validation failed')
