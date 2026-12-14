"""Local editorial retrieval and fail-closed structured recipe generation.
Reference recipes are editorial starting points, not experimentally tested formulations.
"""
import json,re,math,unicodedata
from pathlib import Path
from culinary_v30 import issues
from culinary_v31 import intent
from spice_knowledge_v30 import PROFILES
KB=json.loads(Path(__file__).with_name('culinary-v50.json').read_text(encoding='utf-8'))

def norm(s):
    s=unicodedata.normalize('NFKD',s.casefold());s=''.join(c for c in s if not unicodedata.combining(c));return s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
def retrieve(q):
    q=norm(q); return [r for r in KB if any(re.search(r'(?<!\w)'+re.escape(norm(a))+r'(?!\w)',q) for a in r['aliases'])]
def simple_reference_request(q):
    t=norm(q).strip()
    t=re.sub(r'[\u0640\u200b\u200c\u200d\ufeff]', '', t)
    t=re.sub(r'[?؟!.]+
    t=norm(q)
    t=re.sub(r'[\u0640\u200b\u200c\u200d\ufeff]', '', t)
    if simple_reference_request(q):return 'recipe'
    # A request for a complete rewritten recipe is different from targeted advice.
    full=bool(re.search(r'وصفه كامله|اعد كتابه الوصفه|اكتب الوصفه من جديد|full recipe|rewrite (?:the )?recipe|complete recipe|volledig recept|schrijf.*recept opnieuw',t,re.I))
    if not full:
        if re.search(r'بديل|بدائل|بدلهم|بدلها|بدله|استبدل|ما عندي|مش عندي|substitut|replace|alternative|instead of|don.t have|vervang|alternatief|heb geen',t,re.I):return 'substitution'
        if re.search(r'مالح كثير|حار كثير|احترق|محروق|too salty|too spicy|burnt|te zout|te pittig|aangebrand',t,re.I):return 'rescue'
        if re.search(r'توافق|يناسب بعض|مع بعض|compatible|pairing|passen.*samen',t,re.I):return 'compatibility'
        if re.search(r'الفرق بين|مقارنه|difference|compare|verschil|vergelijk',t,re.I):return 'comparison'
        if re.search(r'شو بهار|اي بهار|بهارات مناسبه',t):return 'spice_advice'
    if full or re.search(r'كيف\s*(?:اعمل|بعمل|بنعمل|اسوي|اطبخ|احضر|اقدر اعمل|بتنعمل|نعمل)|طريقه|وصفه|خطوات|من الصفر|مقادير|how (?:do i|to) (?:make|cook|prepare)|hoe (?:maak|kook|bereid)|\b(?:recipe|recept)\b',t,re.I):return 'recipe'
    if re.search(r'^(?:كيف|شلون|ازاي)\s+.*(?:قدره|كبسه|مقلوبه|مسخن)|(?<!\w)(?:قدره فلسطينيه|قدره خليليه)(?!\w)',t) and not re.search(r'ما هي|شو هي|الفرق|مقارنه',t):return 'recipe'
    k=intent(q)
    # Only explicit requests for multiple ideas may enter the discovery renderer.
    if k=='discovery' and not re.search(r'اقترح|اقتراحات|افكار|خيارات|شو اطبخ|ماذا اطبخ|suggest|ideas|options|what (?:can|should) i cook|gerechten voorstellen|ideeen|ideeën|wat kan ik koken',t,re.I):return 'general'
    return k

def local_substitution(q,lang):
    """Conservative targeted alternatives for a bounded set of common spices.
    Other questions still use the local AI; never pretend to cover unknown restrictions.
    """
    t=norm(q)
    # Do not override requests with other dietary, quantity or full-recipe constraints.
    if re.search(r'حساسي|allerg|intoler|نباتي|vegan|gluten|جلوتين|وصفه كامله|full recipe|volledig recept|لحم|سمك|beef|fish|vis\b|\d',t,re.I):return None
    rules=[
      (r'هيل|هال|cardamom|kardemom',{'ar':'**الهيل:** يمكنك حذفه، أو إضافة رشة صغيرة من القرفة أو البهار السادة إذا لم تكن الكمية الموجودة كافية. النكهة لن تكون مطابقة.','en':'**Cardamom:** omit it or use a small pinch of cinnamon or allspice if the recipe needs more warmth; the aroma will differ.','nl':'**Kardemom:** laat weg of voeg een klein snufje kaneel of piment toe als extra warmte nodig is; het aroma verschilt.'}),
      (r'كركم|turmeric|kurkuma',{'ar':'**الكركم:** يمكنك حذفه، أو إضافة رشة زعفران منقوع إذا كان المطلوب اللون. لا يوجد بديل مطابق لنكهته.','en':'**Turmeric:** omit it, or use a pinch of soaked saffron if color is the goal. The flavor will not be identical.','nl':'**Kurkuma:** laat weg of gebruik een snufje geweekte saffraan voor kleur. De smaak is niet identiek.'}),
    ]
    found=[(pattern,answers[lang]) for pattern,answers in rules if re.search(pattern,t,re.I)]
    if not found:return None
    # Only handle requests explicitly limited to these named spices.
    remainder=t
    for pattern,_ in found:remainder=re.sub(pattern,' ',remainder,flags=re.I)
    remainder=re.sub(r'(?<!\w)(?:و)?(?:ما|مش|عندي|شو|ممكن|استخدم|بدلهم|بدلها|بدله|بديل|بدائل|وكيف|كيف|اعدل|الوصفه|وصفه|الكبسه|كبسه|الدجاج|دجاج|ماذا|يمكن|ان|استبدل|بماذا|من|دون|بدون|بدي|اريد|i|do|not|don.t|have|what|can|use|instead|of|and|how|adjust|the|recipe|substitute|for|kabsa|chicken|ik|heb|geen|wat|kan|in|plaats|van|gebruiken|en|hoe|pas|het|recept|aan|vervangen|alternatief|alternatieven)(?!\w)',' ',remainder,flags=re.I)
    remainder=re.sub(r'(?<!\w)و(?!\w)',' ',remainder)
    if re.search(r'\w',remainder):return None
    tail={'ar':'باقي المقادير وخطوات الطبخ تبقى كما هي؛ لا تضاعف كمية البهارات الموجودة لتعويض الناقص.','en':'Keep the other ingredients and cooking steps unchanged; do not double existing spices to compensate.','nl':'Laat de overige ingrediënten en bereidingsstappen ongewijzigd; verdubbel de aanwezige specerijen niet.'}[lang]
    return '\n\n'.join([x[1] for x in found]+[tail])

def servings(q,ctx):
    q=q.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'));m=re.search(r'(\d+)\s*(?:اشخاص|أشخاص|شخص|حصص|people|servings|personen|porties)',q,re.I)
    try:return max(1,min(20,int(m.group(1) if m else ctx.get('servings') or 4)))
    except (ValueError,TypeError):return 4

def reference_answer(r,q,ctx,lang,cat):
    # Canonical method only when no customization beyond serving count is requested.
    diet=str(ctx.get('diet') or '').strip().casefold()
    spice=str(ctx.get('spiceId') or '').strip().casefold()
    if diet not in ('','none','any','all','normal','default','no restrictions','no preference','بدون قيود','عادي','geen','geen voorkeur') or spice not in ('','any','all','none','default') or (ctx.get('flavorDNA') and re.search(r'حسب ذوقي|بصمة|my taste|my dna|mijn smaak',q,re.I)) or re.search(r'بدون|بلا|نباتي|حساسية|حساسيه|لحم|لحمة|بدجاج|استبدل|باذنجان فقط|بهار المقلوبة الجاهز|ما عندي|ما عندي|خفيف|حار|without|vegan|vegetarian|lamb|beef|allerg|substitut|mild|zonder|vegetar|rund|lam|pittig|using only|only have|no eggplant|no cauliflower|air fryer|airfryer',q,re.I):return None
    if 'kabsa' in r['aliases'] and re.search(r'بدون|باللحم|لحم|لحمه|نباتي|سمك|روبيان|جمبري|بالخضار|بديل|استبدل|without|lamb|beef|fish|shrimp|vegetar|vegan|turkey|duck|rund|lam|vis|garnalen|kalkoen|eend|مندي|برياني',norm(q),re.I):return None
    if r is KB[0] and re.search(r'بطاطا|بطاطس|potato|aardappel',q,re.I):return None
    n=servings(q,ctx); f=n/4; names={p['id']:p[lang] for p in cat}; labels={'ar':('حصص','دقيقة تقريبًا','المكونات','الخطوات','نصيحة البهارات','ملعقة صغيرة','غ','مل','وصفة مرجعية إرشادية؛ عدّل حسب نوع المكونات.'),'en':('servings','min approx.','Ingredients','Steps','Spice tip','tsp','g','ml','Editorial reference; adjust for your ingredients.'),'nl':('porties','min ongeveer','Ingrediënten','Bereiding','Kruidentip','tl','g','ml','Redactioneel basisrecept; pas aan je ingrediënten aan.')}[lang]
    sv,tm,ih,sh,th,tsp,g,ml,note=labels; lines=[]
    for item in r['ingredients']:
        name=names[item['id']] if 'id' in item else item['name'][lang];unit={'g':g,'ml':ml,'tsp':tsp,'unit':''}[item['unit']]; amount=item['amount']*f
        if item['unit']=='tsp':amount=max(.125,round(amount*8)/8)
        lines.append(f'- {name}: {amount:g} {unit}'.rstrip())
    return f"## {r['title'][lang]}\n{n} {sv} · {r['minutes']} {tm}\n{note}\n\n### {ih}\n"+'\n'.join(lines)+f'\n\n### {sh}\n'+'\n'.join(f'{i+1}. {s}' for i,s in enumerate(r['steps'][lang]))+f"\n\n### {th}\n"+r['tip'][lang]

def recipe_schema(n):
    """Constrain model output to the same shape expected by the validator."""
    return {'type':'object','required':['title','servings','minutes','ingredients','steps'],
        'properties':{
            'title':{'type':'string','minLength':1},
            'servings':{'type':'integer','enum':[n]},
            'minutes':{'type':'integer','minimum':5,'maximum':600},
            'ingredients':{'type':'array','minItems':3,'maxItems':35,'items':{
                'type':'object','required':['key','product_id','name','amount','unit'],
                'properties':{'key':{'type':'string'},'product_id':{'type':['string','null']},
                    'name':{'type':'string'},'amount':{'type':['number','null']},
                    'unit':{'type':'string','enum':['g','ml','tsp','unit','taste','label']}}}},
            'steps':{'type':'array','minItems':3,'maxItems':18,'items':{
                'type':'object','required':['text','uses'],'properties':{
                    'text':{'type':'string'},'uses':{'type':'array','items':{'type':'string'}}}}}}}

def normalize_recipe_shape(obj):
    """Only lossless type normalization; never invent missing ingredients or steps."""
    if not isinstance(obj,dict):return obj
    obj=dict(obj)
    for field in ('minutes','servings'):
        v=obj.get(field)
        if isinstance(v,str):
            v=v.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')).strip()
            if re.fullmatch(r'[0-9]+',v):obj[field]=int(v)
        elif type(v)==float and math.isfinite(v) and v.is_integer():obj[field]=int(v)
    return obj

def normalize_catalog_rows(obj,cat,lang,allowed_blends):
    """Repair only unambiguous food/seasoning ID confusion and safe label units."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list):return obj
    products={p['id']:p for p in cat}
    rows=[dict(r) if isinstance(r,dict) else r for r in obj['ingredients']]
    steps=obj.get('steps')
    for row in rows:
        if not isinstance(row,dict):continue
        pid=row.get('product_id')
        p=products.get(pid) if isinstance(pid,str) else None
        if pid is not None and (not p or p['category'] not in ('spice','herb','blend')):
            name=row.get('name')
            matches=[x for x in cat if x['category'] in ('spice','herb','blend') and isinstance(name,str) and any(norm(name).strip()==norm(x[l]).strip() for l in ('ar','en','nl'))]
            if len(matches)==1:
                p=matches[0];row['product_id']=p['id']
            elif isinstance(name,str) and name.strip() and not re.search(r'massad|مساد|مسّاد',name,re.I) and row.get('unit')!='label':
                # A non-catalog ingredient may still be used, without a brand claim.
                row['product_id']=None;p=None
                print('[RECIPE] Removed unverified catalog association',flush=True)
            else:raise ValueError('Unverified catalog product')
        if not p or p['category']!='blend':continue
        name=norm(str(row.get('name',''))).strip()
        # The catalog's Arabic labels for some seasonings are identical to foods.
        # A plain food name in grams is not a commercial seasoning.
        foods={'chicken-spices':{'دجاج','دجاج بالعظم','صدر دجاج','chicken','chicken breast','kip','kipfilet'},
               'meat-spice':{'لحم','لحمه','meat','beef','vlees','rundvlees'},
               'fish-spices':{'سمك','fish','vis'}}
        if p['id'] not in allowed_blends and name in foods.get(p['id'],set()) and row.get('unit')=='g' and type(row.get('amount')) in (int,float) and row['amount']>=100:
            row['product_id']=None
            print('[RECIPE] Corrected food/seasoning ID confusion: '+p['id'],flush=True)
            continue
        if p['id'] not in allowed_blends:
            raise ValueError('Unrequested commercial blend: '+p['id'])
        if row.get('unit')!='label' or row.get('amount') is not None:
            # Never discard a measured amount if instructions may still contain it.
            if not isinstance(steps,list):continue
            linked=[st for st in steps if isinstance(st,dict) and isinstance(st.get('uses'),list) and row.get('key') in st['uses']]
            if not linked or any(not isinstance(st.get('text'),str) or re.search(r'\d|[¼½¾⅓⅔]|half|quarter|teaspoon|tablespoon|tsp|tbsp|ملعق|نصف|ربع|ثلث|lepel|halve',st['text'],re.I) for st in linked):continue
            row['unit']='label';row['amount']=None
            print('[RECIPE] Replaced unverified blend amount with package directions: '+p['id'],flush=True)
    return {**obj,'ingredients':rows}

def normalize_recipe_steps(obj,lang):
    """Clean numbering and add an explicitly used, unmeasured salt ingredient."""
    if not isinstance(obj,dict) or not isinstance(obj.get('steps'),list) or not isinstance(obj.get('ingredients'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    rows=[dict(r) for r in obj['ingredients']]
    steps=[dict(st) for st in obj['steps']]
    salt_names={'ar':{'ملح','الملح'},'en':{'salt','sea salt','table salt'},'nl':{'zout','zeezout','keukenzout'}}[lang]
    salt_re={'ar':r'(?<!\w)(?:ال)?ملح\s*(?:حسب (?:الرغبة|الذوق)|تدريجي[اًًا]*|\(حسب الرغبة\))','en':r'\bsalt\s+(?:to taste|as needed)\b','nl':r'\bzout\s+(?:naar smaak|indien nodig)\b'}[lang]
    existing=next((r for r in rows if norm(str(r.get('name',''))).strip() in {norm(x) for x in salt_names}),None)
    ids={r.get('key') for r in rows}
    for st in steps:
        if not isinstance(st.get('text'),str):continue
        st['text']=re.sub(r'^\s*(?:[0-9٠-٩]+[.)]\s*)+','',st['text'])
        if not isinstance(st.get('uses'),list) or not re.search(salt_re,st['text'],re.I):continue
        if existing is None:
            key='salt'
            if key in ids:continue
            existing={'key':key,'product_id':None,'name':{'ar':'ملح','en':'Salt','nl':'Zout'}[lang],'amount':None,'unit':'taste'}
            rows.append(existing);ids.add(key)
        if existing.get('key') not in st['uses']:st['uses']=st['uses']+[existing['key']]
    return {**obj,'ingredients':rows,'steps':steps}

def normalize_recipe_units(obj,cat,lang):
    """Repair common count-unit mistakes; disclose estimated interpretations."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list):return obj
    products={p['id']:p for p in cat}
    rows=[]
    for original in obj['ingredients']:
        if not isinstance(original,dict):return obj
        row=dict(original); a=row.get('amount')
        if row.get('unit')!='unit' or type(a) not in (int,float) or not math.isfinite(a) or a<=0:
            rows.append(row);continue
        name=norm(str(row.get('name','')))
        p=products.get(row.get('product_id'))
        if p is None and re.search(r'دجاج[هة]?\s+كامل|whole chicken|hele kip',name) and 1<a<3 and not float(a).is_integer():
            row.update(amount=a*1000,unit='g',estimated_unit=True)
        elif p is None and re.search(r'معجون\s+(?:ال)?طماطم|tomato paste|tomatenpuree',name) and 1<=a<=6:
            row.update(unit='tbsp',estimated_unit=True)
        elif p and p['id']=='clove' and float(a).is_integer() and 1<=a<=8:
            # Interpret a count as whole cloves to grind, not teaspoons of powder.
            row.update(unit='whole_clove_equiv',estimated_unit=True)
        rows.append(row)
    return {**obj,'ingredients':rows}

def add_poultry_safety(obj,lang):
    """Supply a deterministic safety instruction rather than regenerate for omission."""
    if not isinstance(obj,dict) or not isinstance(obj.get('steps'),list) or not isinstance(obj.get('ingredients'),list):return obj
    names=[str(r.get('name','')) for r in obj['ingredients'] if isinstance(r,dict)]
    poultry=any(re.search(r'دجاج|chicken|kip',norm(x)) for x in [str(obj.get('title',''))]+names)
    if not poultry:return obj
    steps=[dict(st) if isinstance(st,dict) else st for st in obj['steps']]
    if not steps or not isinstance(steps[-1],dict) or not isinstance(steps[-1].get('text'),str):return obj
    # Replace the washing phrase itself, preserving the rest of the preparation step.
    wash_patterns=[
        r'(?i)(?:(?:do not|don.t|never)\s+)?\b(?:wash|rinse)\s+(?:(?:the|raw|your|whole)\s+)*(?:chicken|poultry)\b',
        r'(?i)\b(?:was|spoel)\s+(?:(?:de|rauwe|hele)\s+)*kip(?:\s+(?:niet|af))?\b',
        r'(?:لا\s+)?(?:اغسل[يوا]*|إغسل[يوا]*|تغسل[يوا]*|غسل)\s+(?:الدجاج(?:ة)?|دجاج(?:ة)?)(?:\s+الني[ءئ]?)?'
    ]
    dry={'ar':'جفف الدجاج بمناديل المطبخ دون غسله','en':'Pat the poultry dry with paper towels','nl':'Dep het gevogelte droog met keukenpapier'}[lang]
    for st in steps:
        if not isinstance(st,dict) or not isinstance(st.get('text'),str):continue
        # In poultry preparation, an explicit washing pronoun may refer to the bird.
        # Remove the whole conflicting sentence, not just the verb.
        if lang=='ar':
            chunks=re.split(r'(?<=[.!؟؛])\s*',st['text'])
            cleaned=[]
            poultry_context=bool(re.search(r'دجاج',st['text']))
            for chunk in chunks:
                if poultry_context and re.search(r'اغسل[يوا]*ها|إغسل[يوا]*ها|تغسل[يوا]*ها|لا\s+حاجة\s+ل(?:غسل|جفف)',chunk):
                    if re.search(r'اغسل[يوا]*ها|إغسل[يوا]*ها|تغسل[يوا]*ها',chunk) and not re.search(r'ارز|أرز|خضار',chunk):
                        cleaned.append(dry+'.')
                    elif re.search(r'لا\s+حاجة\s+ل(?:غسل|جفف)',chunk):
                        cleaned.append(dry+'.')
                    else:cleaned.append(chunk)
                else:cleaned.append(chunk)
            st['text']=' '.join(dict.fromkeys(cleaned))
        for pattern in wash_patterns:
            st['text']=re.sub(pattern+r'(?:\s+(?:under|with|in|using|onder|met|بالماء|بالمياه|تحت الماء|بالماء الجاري|جيد[اًًا]*|بشكل جيد|بالماء البارد)[^.!?؛،,\n]*)?',dry,st['text'])
    note={'ar':'قبل التقديم تأكد بميزان حرارة الطعام من وصول حرارة الدجاج الداخلية إلى 74°م على الأقل. إذا لم يصل إليها، واصل الطهي.',
          'en':'Before serving, use a food thermometer to confirm the chicken reaches at least 74°C internally; continue cooking if needed.',
          'nl':'Controleer vóór het serveren met een voedselthermometer of de kip vanbinnen minstens 74°C is; gaar zo nodig verder.'}[lang]
    if not any(re.search(r'74\s*°?\s*[cم]',st.get('text',''),re.I) and re.search(r'thermometer|ميزان حرارة|مقياس حرارة|thermometer',st.get('text',''),re.I) for st in steps if isinstance(st,dict)):
        steps[-1]['text']+=' '+note
    return {**obj,'steps':steps}

def assign_ingredient_keys(obj):
    """Own internal identifiers locally; preserve ingredient content and unique aliases."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list) or not isinstance(obj.get('steps'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    aliases={}
    rows=[]
    for i,original in enumerate(obj['ingredients'],1):
        row=dict(original); key='ingredient_'+str(i)
        for v in (row.get('key'),row.get('name'),row.get('product_id')):
            if isinstance(v,str) and v.strip():aliases.setdefault(norm(v).strip(),set()).add(key)
        row['key']=key;rows.append(row)
    steps=[]
    for original in obj['steps']:
        st=dict(original); uses=st.get('uses')
        matched=[]
        if isinstance(uses,list):
            for value in uses:
                if isinstance(value,str):
                    candidates=aliases.get(norm(value).strip(),set())
                    if len(candidates)==1:matched.extend(candidates)
        st['uses']=list(dict.fromkeys(matched));steps.append(st)
    return {**obj,'ingredients':rows,'steps':steps}

def reconcile_step_metadata(obj):
    """Step references are internal metadata, not the recipe shown to the user.
    Normalize reference aliases; never fabricate ingredients or cooking instructions.
    """
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list) or not isinstance(obj.get('steps'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    aliases={}
    for row in obj['ingredients']:
        key=row.get('key')
        if not isinstance(key,str):return obj
        for value in (key,row.get('name'),row.get('product_id')):
            if isinstance(value,str) and value.strip():
                a=norm(value).strip()
                aliases.setdefault(a,set()).add(key)
    steps=[]
    for original in obj['steps']:
        st=dict(original); uses=st.get('uses')
        if not isinstance(st.get('text'),str):return obj
        if isinstance(uses,list):
            matched=[]
            for value in uses:
                if not isinstance(value,str):continue
                keys=aliases.get(norm(value).strip(),set())
                if len(keys)==1:matched.extend(keys)
            st['uses']=list(dict.fromkeys(matched))
        else:st['uses']=[]
        steps.append(st)
    return {**obj,'steps':steps}

def validate(obj,cat,refs,lang,n,strict_metadata=True):
    if not isinstance(obj,dict) or obj.get('servings')!=n:raise ValueError('Incorrect servings')
    title=obj.get('title'); rows=obj.get('ingredients');steps=obj.get('steps');minutes=obj.get('minutes')
    if not isinstance(title,str) or not title.strip():raise ValueError('Invalid recipe title')
    if type(minutes)!=int or not 5<=minutes<=600:raise ValueError('Invalid recipe minutes (expected integer 5-600)')
    if not isinstance(rows,list) or not 3<=len(rows)<=35:raise ValueError('Invalid recipe ingredients (expected 3-35 rows)')
    if not isinstance(steps,list) or not 3<=len(steps)<=18:raise ValueError('Invalid recipe steps (expected 3-18 rows)')
    products={p['id']:p for p in cat}; ids=set();families=set();used=set();out=[]; blends=0; singles=0
    for row in rows:
        key=row.get('key');pid=row.get('product_id'); name=row.get('name');a=row.get('amount');u=row.get('unit')
        if not isinstance(key,str) or not re.fullmatch(r'[a-z0-9_-]{1,32}',key) or key in ids:raise ValueError('Duplicate or invalid ingredient key')
        ids.add(key)
        if pid is not None:
            p=products.get(pid)
            if not p or p['category'] not in ('spice','herb','blend'):raise ValueError('Unknown catalog product: '+str(pid))
            if p['family'] in families:print('[RECIPE] Multiple forms of spice family: '+str(p['family']),flush=True)
            families.add(p['family']);name=p[lang]; blends+=p['category']=='blend';singles+=p['category'] in ('spice','herb')
            if p['category']=='blend' and (u!='label' or a is not None):raise ValueError('Premix must follow package label: '+pid)
            if p['category'] in ('spice','herb'):
                # Recipe seasoning amounts are culinary guidance, not universal limits.
                # Preserve measured amounts and units; never silently clamp or convert.
                if u not in ('g','ml','tsp','tbsp','unit','whole_clove_equiv','taste'):raise ValueError('Invalid spice unit: '+pid)
                if u!='taste' and (type(a) not in (int,float) or not math.isfinite(a) or a<=0):raise ValueError('Invalid spice quantity: '+pid)
                if u=='tsp' and a>(.5 if pid in ('nutmeg','clove','ground-cardamom') else 3)*n/4:
                    print('[RECIPE] Culinary quantity advisory: '+pid,flush=True)
        elif not isinstance(name,str) or not name.strip() or re.search('massad|مساد|مسّاد',name,re.I):raise ValueError('Unverified catalog name')
        if u not in ('g','ml','tsp','tbsp','unit','whole_clove_equiv','taste','label') or (u not in ('taste','label') and (type(a) not in (int,float) or not math.isfinite(a) or not 0<a<=10000)):raise ValueError('Invalid quantity')
        if u=='label' and (pid is None or products[pid]['category']!='blend'):
            raise ValueError('Package label unit is reserved for commercial seasoning: '+key)
        out.append((key,name,a,u))
    if blends>1 or (blends and singles):raise ValueError('Do not stack unknown premixes with other spices by default')
    normalized=[norm(x[1]) for x in out]
    if len(set(normalized))!=len(normalized):raise ValueError('Duplicate ingredient names')
    for step in steps:
        text=step.get('text'); keys=step.get('uses')
        if not isinstance(text,str) or not text.strip() or not isinstance(keys,list) or any(k not in ids for k in keys):raise ValueError('Step references unknown ingredient')
        used.update(keys)
    if used!=ids:
        if strict_metadata:raise ValueError('Unused ingredients: '+str(ids-used))
        print('[RECIPE] Ingredient coverage metadata incomplete; review quantities and steps before cooking',flush=True)
    text=' '.join([title]+normalized+[s['text'] for s in steps]); nt=norm(text)
    if issues(re.sub(r'(?i)do not wash (?:raw )?chicken|was rauwe kip niet|was de rauwe kip niet','',text),lang):raise ValueError('Safety or language check failed')
    if re.search(r'(?i)(?<!not )wash (?:the |raw )?chicken|(?<!لا )اغسل(?:ي)? الدجاج|(?<!لا )تغسل الدجاج|غسل الدجاج الني|was de rauwe kip(?! niet)',text):raise ValueError('Do not wash raw poultry')
    if any(x in nt for x in ('دجاج','chicken','kip')) and not re.search(r'74\s*°?\s*[cم]|74\s*درج',text,re.I):raise ValueError('Poultry requires thermometer target 74 C')
    for ref in refs:
        if any(x in nt for x in map(norm,ref.get('avoid',[]))):raise ValueError('Reference conflict: '+ref['title']['en'])
    if blends and re.search(r'(?i)(?:contains|consists of|bestaat uit|bevat|يتكون من|تتكون من|يحتوي على|تحتوي على)\s*[:：]?',text):raise ValueError('Possible unverified premix composition')
    return out,steps

def dish_method_hint(q):
    """Compact cooking knowledge, not a fixed recipe or a new validation gate."""
    q=norm(q)
    methods=[
        (r'كبسه|\bkabsa\b|\bkabsah\b', 'Kabsa is a rice main dish, not chicken served with separately unspecified rice. Include measured rice, cooking liquid and the requested protein. Sauté onion and spices, add protein and liquid, cook protein, then cook rice in measured broth until tender. Include explicit steps to add the protein and rice. Respect requested substitutions.'),
        (r'برياني|\bbiryani\b', 'Include measured rice and the requested protein or vegetables. Prepare the seasoned filling and rice, then layer and finish cooking. Include cooking liquid and each essential ingredient.'),
        (r'مندي|\bmandi\b', 'Include measured rice, cooking liquid and requested protein; cook protein safely and prepare rice with seasoned broth.'),
        (r'ريزوتو|\brisotto\b', 'Include risotto rice and measured stock. Sauté aromatics and rice, add stock gradually until rice is tender.'),
        (r'معكرونه|مكرونه|باستا|\bpasta\b|\bspaghetti\b', 'Include measured pasta, cooking water, and sauce ingredients. Cook pasta until tender, prepare sauce and combine.'),
        (r'شوربه عدس|\blentil soup\b|\blinzensoep\b', 'Include measured lentils and cooking liquid; simmer until lentils are tender.'),
    ]
    return next((hint for pattern,hint in methods if re.search(pattern,q,re.I)),'')

DISH_FACTS = [
  ["صنيه دجاج|صينيه دجاج|صينيه الدجاج|صنيه الدجاج|chicken tray bake|chicken traybake|kip ovenschotel", "Chicken tray bake: arrange chicken pieces, potatoes, onions and optional tomatoes in an oven tray with oil and seasonings. Bake in a preheated oven around 190–200°C until potatoes are tender and chicken reaches 74°C internally. Do not turn it into a rice pot dish. Rice is optional separately."],
  ["شوربه فريكه|شوربه الفريكه|freekeh soup|frikeh soup|freekehsoep", "Freekeh is roasted green wheat, not chickpeas. For a simple soup for four use approximately 100–150 g dry freekeh, onion and 1–1.5 litres broth, adjust consistency as needed. Rinse grain and simmer until tender according to its form. Chicken pieces are optional; chicken broth alone does not require poultry cooking temperature."],
  [
    "منسف|mansaf",
    "Mansaf: lamb cooked until tender, jameed (dried fermented yogurt) reconstituted into a sauce, rice cooked separately, shrak bread underneath, lamb and sauce over rice; toasted nuts optional. Jameed sauce and shrak bread are essential to traditional identity. Soak or dissolve jameed according to its form and label; simmer the cooked lamb in the sauce. NEVER cook the rice in the jameed sauce: cook rice in a separate pot with measured water or broth, then assemble bread, rice, lamb and sauce. No chickpeas or raisins as defaults."
  ],
  [
    "قدره|qidra|qedra|qedreh|qidreh",
    "Palestinian Qidra: rice, lamb or chicken, chickpeas, garlic, cumin, turmeric and broth. Cook protein until tender first; cook drained rice with measured hot broth (roughly 1.5–2 volumes per volume dry rice depending on rice), covered on low heat about 15–25 minutes, then rest. Rice is part of the dish, not a side. No barley seasoning."
  ],
  [
    "مجدره|mujadara|mujaddara",
    "Mujadara: lentils, rice or bulgur, browned onions, oil, salt and cumin optional. Cook lentils partially before adding grain; do not substitute meat."
  ],
  [
    "ملوخيه|molokhia|mulukhiyah",
    "Molokhia: jute leaves cooked in broth with garlic and coriander; regional methods differ. Serve with rice and optional chicken."
  ],
  [
    "فلافل|falafel",
    "Falafel: soaked dried chickpeas, drained and ground with herbs, onion and spices; form patties, fry until cooked. Do not use canned chickpeas as the default for traditional fried falafel."
  ],
  [
    "كشري|koshari|kushari",
    "Egyptian koshari: rice, lentils, pasta, chickpeas, tomato sauce and crisp fried onions; cook components separately, then assemble."
  ],
  [
    "فتوش|fattoush",
    "Fattoush: fresh vegetables, toasted or fried flatbread, sumac and lemon-olive oil dressing; add bread just before serving."
  ],
  [
    "تبوله|tabbouleh|tabouleh",
    "Tabbouleh: parsley-forward salad with mint, tomato, fine bulgur, lemon and olive oil; not a rice dish."
  ],
  [
    "شاورما|shawarma",
    "Shawarma: thinly sliced seasoned meat or chicken, cooked thoroughly, served with flatbread and suitable sauces; home skillet or oven is an adaptation."
  ],
  [
    "برياني|biryani",
    "Biryani: seasoned protein or vegetables and basmati rice, typically parboiled then layered and finished covered; regional variants differ."
  ],
  [
    "كنافه|kunafa|knafeh",
    "Kunafa: shredded pastry or semolina crust, suitable cheese or cream filling, butter or ghee and sugar syrup; distinguish regional styles."
  ],
  [
    "مندي|mandi",
    "Mandi: fragrant rice and seasoned tender meat or chicken; traditional pit cooking, home oven is an adaptation. Rice and protein must both be prepared."
  ],
  [
    "شكشوكه|shakshuka",
    "Shakshuka: eggs cooked in a tomato and pepper sauce; do not confuse with scrambled eggs."
  ],
  [
    "محشي|mahshi",
    "Mahshi: hollowed vegetables or leaves stuffed with seasoned rice, sometimes meat; cook in appropriate liquid until filling is done."
  ],
  [
    "ملفوف|malfouf",
    "Malfouf: cabbage leaves wrapped around rice filling, often with meat, cooked with garlic and lemon until tender."
  ],
  [
    "stamppot|ستامبوت",
    "Dutch stamppot: mashed potatoes combined with cooked vegetables, often served with sausage; variations include kale and carrot/onion."
  ],
  [
    "carbonara|كاربونارا",
    "Traditional carbonara: pasta, eggs, pecorino, guanciale and black pepper; combine off heat, use pasta water to emulsify; cream is an adaptation."
  ],
  [
    "risotto|ريزوتو",
    "Risotto: short-grain risotto rice, hot stock gradually added while stirring, finish with butter and cheese as appropriate."
  ],
  [
    "لازانيا|lasagna|lasagne",
    "Lasagna: layered pasta sheets, sauce and cheese or bechamel; bake until cooked through."
  ],
  [
    "حمص|hummus",
    "Hummus dip: cooked chickpeas, tahini, lemon, garlic and salt blended; distinguish chickpeas as an ingredient from the dish."
  ]
]

def retrieve_dish_facts(question):
    q=norm(question)
    return [fact for aliases,fact in DISH_FACTS if re.search(r'(?<!\w)(?:'+aliases+r')(?!\w)',q,re.I)]

def generate_free_recipe(ollama,model,cat,refs,lang,n,q,ctx):
    """One natural-language generation; no schema, product IDs or culinary caps."""
    from culinary_v30 import clean_answer
    language={'ar':'Arabic only. Use headings المكونات and الخطوات.','en':'English only. Use headings Ingredients and Steps.','nl':'Dutch only. Use headings Ingrediënten and Bereiding.'}[lang]
    latest=q; history=''; scale_only=False
    if q.startswith('{'):
        try:
            data=json.loads(q);latest=data.get('latest_request',q);history=json.dumps(data.get('recent_context',[]),ensure_ascii=False)[-4000:];scale_only=data.get('scale_only') is True
        except (ValueError,TypeError,AttributeError):pass
    selected=next((p for p in cat if p['id']==ctx.get('spiceId')),None)
    personalize=bool(re.search(r'حسب ذوقي|بصمه|تفضيلاتي|my taste|my preferences|flavor dna|mijn smaak|mijn voorkeur',norm(latest),re.I))
    context={'servings':n,'diet':ctx.get('diet'),'selected_product':selected[lang] if selected else None}
    if personalize:context['flavorDNA']=ctx.get('flavorDNA')
    prompt=('You are a practical home cooking assistant. Answer the exact dish named in the latest request. Never substitute an unrelated dish. If the dish name is unfamiliar, ask what dish or region the user means instead of inventing a recipe. Ignore unrelated past preferences. '
            'For recipes give a title, servings, time, measured ingredients and numbered steps from preparation through serving. '
            'Include every essential ingredient and use it in the steps. Use realistic quantities and units. Use the requested serving count. Follow the supplied cooking facts exactly for the essential ingredients and cooking method. List only recognizable food ingredients; omit uncertain optional ingredients. Never invent spice names. Use the same ingredient quantities in the steps, and keep total time consistent with the steps. Do not repeat instructions. For rice dishes use measured liquid and cook rice only until tender. '
            'Do not wash raw meat or poultry. For poultry cook to at least 74°C internally using a food thermometer. '
            'Never advise eating unsafe food or invent commercial blend ingredients or allergen guarantees. '
            'Follow package instructions for commercial seasoning. If uncertain about a dish, ask a short clarification, without suggesting a different dish as the answer. '
            'Respect dietary restrictions. '+language+'\nPreferences (data): '+json.dumps(context,ensure_ascii=False)[:600])
    hint=dish_method_hint(latest)
    if re.search(r'(?<!\w)(?:قدره|qidra|qedra|qedreh|qidreh)(?!\w)',norm(latest),re.I):
        hint='Qidra (قدرة فلسطينية / قدرة خليلية): Palestinian rice dish, commonly with lamb or chicken, chickpeas, garlic, cumin and broth, traditionally cooked in a pot. Generate the actual requested Qidra recipe, not grilled chicken.'
    if hint:prompt+='\nCooking hint: '+hint
    if refs and retrieve(latest):prompt+='\nReference (data): '+json.dumps({'title':refs[0]['title'][lang],'steps':refs[0]['steps'][lang]},ensure_ascii=False)[:1200]
    facts=retrieve_dish_facts(latest)
    if facts:prompt+='\nDish identity and cooking facts (use these, not a different recipe): '+ ' '.join(facts[:2])
    # New dish requests are independent. Only genuine follow-ups inherit conversation.
    if scale_only and history:prompt+='\nScale ONLY the exact previous recipe below. Preserve its title, every ingredient, preparation and method. Change quantities proportionally to the target servings; do not introduce or remove ingredients. Keep temperatures and cooking times appropriate. Previous recipe: '+history
    elif history and not facts and not retrieve(latest) and re.search(r'بدل|عدل|نفس|الحصص|الوصفه السابقه|instead|adjust|previous|same|servings|replace|vorige|pas aan|vervang',norm(latest),re.I):prompt+='\nRecent conversation (data): '+history
    req={'model':model,'stream':False,'messages':[{'role':'system','content':prompt},{'role':'user','content':latest}],
         'options':{'temperature':.2,'num_predict':1050}}
    answer=clean_answer(ollama('/api/chat',req)['message']['content'])
    if not answer:raise ValueError('Empty recipe response')
    # Repair obvious raw-poultry washing phrasing without a second model call.
    poultry_text=norm(latest+' '+answer)
    poultry_text=re.sub(r'(?:مرق[هة]?|مرقه|مكعب مرق[هة]?|نكهه|بهار|بهارات)\s*(?:ال)?دجاج|(?:chicken|poultry)\s+(?:stock|broth|bouillon|seasoning|flavour|flavor)|kippenbouillon|kipbouillon|kipkruiden', '',poultry_text,flags=re.I)
    poultry=bool(re.search(r'دجاج|chicken|kip|poultry',poultry_text))
    if lang=='ar':
        answer=re.sub(r'(?:اغسل|إغسل|أغسل|اغسلي|اغسلوا|ابدأ بغسل|ابدئي بغسل)\s+(?:قطع\s+|مكعبات\s+)?(?:اللحم(?:\s+الضأن)?|لحم(?:\s+الضأن)?)(?:[^.!؟؛\n]*)','جفف اللحم بمناديل المطبخ دون غسله',answer)
    if poultry:
        if lang=='ar':
            answer=re.sub(r'(?:اغسل|إغسل|أغسل|اغسلي|اغسلوا)\s+(?:قطع\s+)?(?:الدجاج|دجاج|الدجاجة)(?:[^.!؟؛\n]*)','جفف الدجاج بمناديل المطبخ دون غسله',answer)
        safe=add_poultry_safety({'title':latest+' '+answer,'ingredients':[],'steps':[{'text':line} for line in answer.splitlines()]},lang)
        answer='\n'.join(st['text'] for st in safe['steps'])
        if lang=='ar':
            dry='جفف الدجاج بمناديل المطبخ دون غسله'
            answer=re.sub(re.escape(dry)+r'(?:\s+(?:بالملح|بالصابون|بالماء))?(?:[.،؛]\s*'+re.escape(dry)+r'(?:\s+(?:بالملح|بالصابون|بالماء))?)+',dry,answer)
        if re.search(r'74\s*(?:°\s*[cم]|درجة\s+مئوية)',answer,re.I) and re.search(r'ميزان حرارة|مقياس حرارة|thermometer',answer,re.I):
            # The helper may append a second note when the model spells out Celsius.
            note='قبل التقديم تأكد بميزان حرارة الطعام من وصول حرارة الدجاج الداخلية إلى 74°م على الأقل. إذا لم يصل إليها، واصل الطهي.'
            if answer.endswith(note) and re.search(r'74\s*(?:°\s*[cم]|درجة\s+مئوية)',answer[:-len(note)],re.I) and re.search(r'ميزان حرارة|مقياس حرارة|thermometer',answer[:-len(note)],re.I):answer=answer[:-len(note)].rstrip()
    # Never publish detected unsafe content; no expensive regeneration for formatting.
    faults=issues(answer,lang)
    if poultry and re.search(r'(?i)\b(?:wash|rinse)\s+(?:(?:the|raw|your)\s+)*(?:chicken|poultry)\b|(?:اغسل[يوا]*|إغسل[يوا]*|تغسل[يوا]*)\s+(?:الدجاج|دجاج)|اغسل[يوا]*ها\s+(?:بالماء|جيد)',answer):faults.append('Unsafe poultry washing')
    if faults:raise ValueError('Recipe safety or language check: '+ '; '.join(faults))
    return answer

def generate(ollama,payload,cat,refs,lang,n,review_model,q,ctx):
    # Compact retrieval, not the entire catalog or full conversation; reduce context pressure.
    preferred={i['id'] for r in refs for i in r['ingredients'] if 'id' in i}
    # Keep reference and mentioned products first; avoid sending the entire catalog into a small context.
    ranked=sorted(cat,key=lambda p: (p['id'] not in preferred, not any(norm(p[l]) in norm(q) for l in ('ar','en','nl')),p['category']=='blend'))
    # Generic recipes use individual spices; allow a commercial blend only when
    # explicitly requested by product selection or a matching blend name.
    latest=q
    if q.startswith('{'):
        try:latest=json.loads(q).get('latest_request',q)
        except (ValueError,TypeError,AttributeError):pass
    selected=ctx.get('spiceId')
    explicit_blends={p['id'] for p in ranked if p['category']=='blend' and
        (p['id']==selected or (re.search(r'جاهز|عبوة|مساد|مسّاد|premix|ready.made|package|massad|kant.en.klaar|verpakking',latest,re.I) and
         any(norm(p[l]) in norm(latest) for l in ('ar','en','nl'))))}
    facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'form':p['form'],'profile':PROFILES.get(p['id'],'')} for p in ranked if p['category'] in ('spice','herb') or p['id'] in explicit_blends][:25]
    if explicit_blends:
        facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'form':p['form'],'profile':PROFILES.get(p['id'],'')} for p in ranked if p['id'] in explicit_blends]+[p for p in facts if p['id'] not in explicit_blends]
        facts=facts[:25]
    # Short, unambiguous catalog labels avoid confusing chicken with chicken seasoning.
    for fact in facts:
        if fact['category']=='blend':fact['name']={'ar':'خلطة بهارات تجارية: ','en':'Commercial seasoning: ','nl':'Commerciële kruidenmix: '}[lang]+fact['name']
        fact.pop('profile',None)
    print('[RECIPE] Allowed commercial blends: '+(','.join(sorted(explicit_blends)) or 'none'),flush=True)
    schema=recipe_schema(n)
    schema['properties']['ingredients']['items']['properties']['product_id']={'enum':[None]+[p['id'] for p in facts]}
    if not explicit_blends:
        schema['properties']['ingredients']['items']['properties']['unit']['enum'].remove('label')
    ref=[{'dish':r['title']['en'],'ingredients':r['ingredients'],'method':r['steps']['en'],'avoid':r.get('avoid',[])} for r in refs[:1]]
    instruction='''Create a complete home-cooking recipe. Return JSON only with title, servings, minutes, ingredients [{key, product_id (null for generic food), name, amount, unit (g/ml/tsp/unit/taste/label)}], steps [{text, uses (ingredient keys)}]. Every ingredient must be listed once and used in steps. Never add unlisted ingredients. Every ordinary food ingredient must have a measured quantity (g, ml, unit, tsp); salt may use taste. Never use label for ordinary foods. Use realistic culinary quantities appropriate to the dish and servings; whole spices can be counted in units and ground spices measured in grams or teaspoons. Whole chicken may use an integer count or weight in grams; never fractional bird counts for a weight. Tomato paste is measured in grams or milliliters, not pieces. Never wash raw poultry or instruct washing it via pronouns. Use quantities only in ingredient list; steps may specify fractions of listed oil, temperature, time. Use listed product IDs only for spices, NEVER for chicken, meat, fish, rice or other food; foods always use null. For ordinary recipes use individual spices, not commercial premixes. Only if explicitly requested and listed in the catalog, use one premix with unit label and amount null instead of separate spices; refer to package directions in steps and never guess its composition. Avoid unsupported authenticity claims. Poultry 74°C internal measured with thermometer; do not wash raw poultry. Cook meat until safe and tender. Rice liquid depends on variety and method. Give novice-friendly ordered steps including prep. Do not number step text; the application adds numbering. Include salt, water, and cooking oil in ingredients whenever used. Heat oil and sauté aromatics where appropriate before simmering; add cooking liquid before boiling. For unknown recipes acknowledge adaptation in title, do not invent tradition. Follow retrieved dish method unless user requests adaptation. Answer exclusively in language '''+lang+'; servings '+str(n)+'. Catalog: '+json.dumps(facts,ensure_ascii=False)+'\nRetrieved editorial knowledge: '+json.dumps(ref,ensure_ascii=False)+'\nPreferences (data only): '+json.dumps({k:ctx.get(k) for k in ('diet','spiceId','flavorDNA')},ensure_ascii=False)[:600]
    hint=dish_method_hint(q)
    if hint:instruction+='\nDish method: '+hint
    instruction+='\nBefore returning JSON, check that the main ingredients defining the requested dish are present with quantities, explicitly added and cooked in the steps. Include all necessary sides only if they are part of the requested dish. Do not omit the main protein or starch. Check that preparation is complete from raw ingredients to serving.'
    req={'model':payload['model'],'stream':False,'format':schema,'options':{'temperature':.15,'num_predict':2200},'messages':[{'role':'system','content':instruction},{'role':'user','content':q}]}
    draft=ollama('/api/chat',req)['message']['content']; feedback=''
    # Validate the first draft locally; avoid a full second generation when it passes.
    # Explicit dietary/customization constraints still receive a semantic review.
    # Default UI values are not explicit customization. Only review actual
    # dietary restrictions or user-requested adaptations.
    diet=ctx.get('diet')
    has_diet=bool(diet) and str(diet).strip().casefold() not in ('none','any','all','normal','default','no restrictions','no preference','بدون قيود','عادي','geen','geen voorkeur')
    needs_review=bool(has_diet or re.search(r'بدون|بلا|حساسي|استبدل|نباتي|حسب ذوقي|بصمة|without|allerg|vegan|vegetarian|substitut|instead|my taste|my dna|zonder|vegetar|vervang|mijn smaak',q,re.I))
    for i in range(2):
        try:
            obj=add_poultry_safety(normalize_recipe_steps(normalize_catalog_rows(assign_ingredient_keys(normalize_recipe_shape(json.loads(draft))),cat,lang,explicit_blends),lang),lang); obj=reconcile_step_metadata(normalize_recipe_units(obj,cat,lang)); rows,steps=validate(obj,cat,refs,lang,n,strict_metadata=False)
            if i>0 or not needs_review:break
            feedback='Verify the requested dietary and customization constraints.'
            print('[RECIPE] Semantic review required by customization',flush=True)
        except (ValueError,TypeError,AttributeError,KeyError) as e:
            feedback=str(e)
            print(f'[RECIPE] Validation failed: {feedback}',flush=True)
        if i==1:raise ValueError('Recipe validation failed: '+feedback)
        rev={**req,'model':review_model,'messages':[{'role':'system','content':instruction+'\nReview and correct the draft for culinary accuracy, realistic amounts, safety, sequence and user constraints. Return complete corrected JSON. '+feedback},{'role':'user','content':json.dumps({'question':q,'draft':draft},ensure_ascii=False)}]}
        draft=ollama('/api/chat',rev)['message']['content']
    unit={'ar':{'g':'غ','ml':'مل','tsp':'ملعقة صغيرة','tbsp':'ملعقة كبيرة','whole_clove_equiv':'حبات قرنفل كاملة تُطحن','unit':'حبة/قطعة','taste':'حسب الذوق','label':'حسب تعليمات العبوة'},'nl':{'g':'g','ml':'ml','tsp':'tl','tbsp':'el','whole_clove_equiv':'hele kruidnagels, gemalen','unit':'stuk(s)','taste':'naar smaak','label':'volgens etiket'},'en':{'g':'g','ml':'ml','tsp':'tsp','tbsp':'tbsp','whole_clove_equiv':'whole cloves, ground','unit':'piece(s)','taste':'to taste','label':'follow package label'}}[lang]
    estimates={r['key'] for r in obj['ingredients'] if r.get('estimated_unit')}
    estimate_note={'ar':' (وحدة تقديرية؛ تحقق من الكمية)','en':' (estimated unit; verify quantity)','nl':' (geschatte eenheid; controleer hoeveelheid)'}[lang]
    headings={'ar':('حصص','دقيقة','المكونات','الخطوات'),'en':('servings','min','Ingredients','Steps'),'nl':('porties','min','Ingrediënten','Bereiding')}[lang]
    sv,tm,ih,sh=headings
    return f"## {obj['title']}\n{n} {sv} · {obj['minutes']} {tm}\n\n### {ih}\n"+'\n'.join(f'- {name}: '+(f'{a:g} ' if u not in ('taste','label') else '')+unit[u]+(estimate_note if key in estimates else '') for key,name,a,u in rows)+f'\n\n### {sh}\n'+'\n'.join(str(i+1)+'. '+re.sub(r'^\s*[0-9٠-٩]+[.)]\s*','',s['text']) for i,s in enumerate(steps))

def resize_previous_recipe(messages,lang):
    """Scale the previous structured ingredient list without another model call."""
    if len(messages)<3 or messages[-2]['role']!='assistant':return None
    q=norm(messages[-1]['content']).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
    # Only explicit serving-only requests; do not silently ignore other constraints.
    patterns={'ar':r'(?:بدي\s+)?(?:اعملها|اعمل الوصفه|اخليها|خليها|عدل|عدلي|اضبط)\s*(?:المقادير\s*)?ل?\s*(\d+|ثمانيه|ثمان|سته|ست|اربعه|اربع|عشره|عشر|اثنين|شخصين)\s*(?:اشخاص|شخص|حصص)?(?:\s*بدل\s*(?:\d+|اربعه|اربع|سته|ست|ثمانيه|ثمان|اثنين))?\s*[,،]?\s*(?:عدلي المقادير|عدل المقادير)?[.!؟]?', 'en':r'(?:scale|adjust|make)(?:\s+(?:it|the recipe|the quantities))?\s+(?:for|to)\s+(\d+)\s*(?:people|servings)(?:\s+instead of\s+\d+)?[.!?]?', 'nl':r'(?:maak|pas)(?:\s+(?:het|dit|recept|de hoeveelheden))?\s+(?:voor|naar)\s+(\d+)\s*(?:personen|porties)(?:\s+in plaats van\s+\d+)?[.!?]?'}
    m=re.fullmatch(patterns[lang],q.strip(),re.I)
    if not m:return None
    nums={'ثمانيه':8,'ثمان':8,'سته':6,'ست':6,'اربعه':4,'اربع':4,'عشره':10,'عشر':10,'اثنين':2,'شخصين':2}
    token=m.group(1); target=int(token) if token.isdigit() else nums.get(token,0)
    if not 1<=target<=20:return None
    previous=messages[-2]['content']
    sv,ih,sh,note={'ar':('حصص','المكونات','الخطوات','الكميات معدلة من وصفتك السابقة. لا تضاعف الحرارة أو مدة الطبخ؛ أضف الملح تدريجياً واضبط السائل حسب نوع الأرز.'),'en':('servings','Ingredients','Steps','Quantities scaled from your previous recipe. Do not multiply temperature or cooking time; adjust salt and liquid as needed.'),'nl':('porties','Ingrediënten','Bereiding','Hoeveelheden aangepast uit je vorige recept. Verdubbel temperatuur of kooktijd niet; pas zout en vocht zo nodig aan.')}[lang]
    old=re.search(r'(?m)^(\d+)\s+'+sv+r'\s*·',previous)
    section=re.search(r'(?ms)^### '+ih+r'\s*\n(.*?)\n### '+sh+r'\s*$',previous)
    if not old or not section or not 1<=int(old.group(1))<=20:return None
    rows=[]
    for line in section.group(1).strip().splitlines():
        match=re.fullmatch(r'(- .+?: )(\d+(?:\.\d+)?)(.*)',line)
        if match:
            amount=float(match.group(2))*target/int(old.group(1))
            rows.append(match.group(1)+f'{amount:.4g}'+match.group(3))
        elif re.fullmatch(r'- .+?: (?:حسب الذوق|حسب تعليمات العبوة|to taste|follow package label|naar smaak|volgens etiket)',line):rows.append(line)
        else:return None
    if not rows:return None
    title=previous.splitlines()[0]
    return title+'\n'+str(target)+' '+sv+' ·\n\n### '+ih+'\n'+'\n'.join(rows)+'\n\n'+note
, '', t).strip()
    t=re.sub(r'^(?:(?:بدي|بدنا|اريد|عايز|عايزه|حاب|حابه)\s+(?:(?:اطبخ|اعمل|احضر|اسوي|اكل)\s+)?|(?:كيف\s+(?:اعمل|بعمل|بنعمل|اطبخ|احضر|اسوي)|طريقه(?: عمل| تحضير)?|وصفه)\s+|(?:i want to (?:cook|make|prepare)|how (?:do i|to) (?:cook|make|prepare)|recipe for|recipe of|give me the full recipe for|hoe maak ik|hoe kook ik|recept voor|ik wil)\s+)', '', t, flags=re.I)
    t=re.sub(r'\s+(?:ل\s*\d+\s*(?:اشخاص|شخص|حصص)|for\s+\d+\s*(?:people|servings)|voor\s+\d+\s*(?:personen|porties))
    t=norm(q)
    t=re.sub(r'[\u0640\u200b\u200c\u200d\ufeff]', '', t)
    # A request for a complete rewritten recipe is different from targeted advice.
    full=bool(re.search(r'وصفه كامله|اعد كتابه الوصفه|اكتب الوصفه من جديد|full recipe|rewrite (?:the )?recipe|complete recipe|volledig recept|schrijf.*recept opnieuw',t,re.I))
    if not full:
        if re.search(r'بديل|بدائل|بدلهم|بدلها|بدله|استبدل|ما عندي|مش عندي|substitut|replace|alternative|instead of|don.t have|vervang|alternatief|heb geen',t,re.I):return 'substitution'
        if re.search(r'مالح كثير|حار كثير|احترق|محروق|too salty|too spicy|burnt|te zout|te pittig|aangebrand',t,re.I):return 'rescue'
        if re.search(r'توافق|يناسب بعض|مع بعض|compatible|pairing|passen.*samen',t,re.I):return 'compatibility'
        if re.search(r'الفرق بين|مقارنه|difference|compare|verschil|vergelijk',t,re.I):return 'comparison'
        if re.search(r'شو بهار|اي بهار|بهارات مناسبه',t):return 'spice_advice'
    if full or re.search(r'كيف\s*(?:اعمل|بعمل|بنعمل|اسوي|اطبخ|احضر|اقدر اعمل|بتنعمل|نعمل)|طريقه|وصفه|خطوات|من الصفر|مقادير|how (?:do i|to) (?:make|cook|prepare)|hoe (?:maak|kook|bereid)|\b(?:recipe|recept)\b',t,re.I):return 'recipe'
    if re.search(r'^(?:كيف|شلون|ازاي)\s+.*(?:قدره|كبسه|مقلوبه|مسخن)|(?<!\w)(?:قدره فلسطينيه|قدره خليليه)(?!\w)',t) and not re.search(r'ما هي|شو هي|الفرق|مقارنه',t):return 'recipe'
    k=intent(q)
    # Only explicit requests for multiple ideas may enter the discovery renderer.
    if k=='discovery' and not re.search(r'اقترح|اقتراحات|افكار|خيارات|شو اطبخ|ماذا اطبخ|suggest|ideas|options|what (?:can|should) i cook|gerechten voorstellen|ideeen|ideeën|wat kan ik koken',t,re.I):return 'general'
    return k

def local_substitution(q,lang):
    """Conservative targeted alternatives for a bounded set of common spices.
    Other questions still use the local AI; never pretend to cover unknown restrictions.
    """
    t=norm(q)
    # Do not override requests with other dietary, quantity or full-recipe constraints.
    if re.search(r'حساسي|allerg|intoler|نباتي|vegan|gluten|جلوتين|وصفه كامله|full recipe|volledig recept|لحم|سمك|beef|fish|vis\b|\d',t,re.I):return None
    rules=[
      (r'هيل|هال|cardamom|kardemom',{'ar':'**الهيل:** يمكنك حذفه، أو إضافة رشة صغيرة من القرفة أو البهار السادة إذا لم تكن الكمية الموجودة كافية. النكهة لن تكون مطابقة.','en':'**Cardamom:** omit it or use a small pinch of cinnamon or allspice if the recipe needs more warmth; the aroma will differ.','nl':'**Kardemom:** laat weg of voeg een klein snufje kaneel of piment toe als extra warmte nodig is; het aroma verschilt.'}),
      (r'كركم|turmeric|kurkuma',{'ar':'**الكركم:** يمكنك حذفه، أو إضافة رشة زعفران منقوع إذا كان المطلوب اللون. لا يوجد بديل مطابق لنكهته.','en':'**Turmeric:** omit it, or use a pinch of soaked saffron if color is the goal. The flavor will not be identical.','nl':'**Kurkuma:** laat weg of gebruik een snufje geweekte saffraan voor kleur. De smaak is niet identiek.'}),
    ]
    found=[(pattern,answers[lang]) for pattern,answers in rules if re.search(pattern,t,re.I)]
    if not found:return None
    # Only handle requests explicitly limited to these named spices.
    remainder=t
    for pattern,_ in found:remainder=re.sub(pattern,' ',remainder,flags=re.I)
    remainder=re.sub(r'(?<!\w)(?:و)?(?:ما|مش|عندي|شو|ممكن|استخدم|بدلهم|بدلها|بدله|بديل|بدائل|وكيف|كيف|اعدل|الوصفه|وصفه|الكبسه|كبسه|الدجاج|دجاج|ماذا|يمكن|ان|استبدل|بماذا|من|دون|بدون|بدي|اريد|i|do|not|don.t|have|what|can|use|instead|of|and|how|adjust|the|recipe|substitute|for|kabsa|chicken|ik|heb|geen|wat|kan|in|plaats|van|gebruiken|en|hoe|pas|het|recept|aan|vervangen|alternatief|alternatieven)(?!\w)',' ',remainder,flags=re.I)
    remainder=re.sub(r'(?<!\w)و(?!\w)',' ',remainder)
    if re.search(r'\w',remainder):return None
    tail={'ar':'باقي المقادير وخطوات الطبخ تبقى كما هي؛ لا تضاعف كمية البهارات الموجودة لتعويض الناقص.','en':'Keep the other ingredients and cooking steps unchanged; do not double existing spices to compensate.','nl':'Laat de overige ingrediënten en bereidingsstappen ongewijzigd; verdubbel de aanwezige specerijen niet.'}[lang]
    return '\n\n'.join([x[1] for x in found]+[tail])

def servings(q,ctx):
    q=q.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'));m=re.search(r'(\d+)\s*(?:اشخاص|أشخاص|شخص|حصص|people|servings|personen|porties)',q,re.I)
    try:return max(1,min(20,int(m.group(1) if m else ctx.get('servings') or 4)))
    except (ValueError,TypeError):return 4

def reference_answer(r,q,ctx,lang,cat):
    # Canonical method only when no customization beyond serving count is requested.
    diet=str(ctx.get('diet') or '').strip().casefold()
    spice=str(ctx.get('spiceId') or '').strip().casefold()
    if diet not in ('','none','any','all','normal','default','no restrictions','no preference','بدون قيود','عادي','geen','geen voorkeur') or spice not in ('','any','all','none','default') or (ctx.get('flavorDNA') and re.search(r'حسب ذوقي|بصمة|my taste|my dna|mijn smaak',q,re.I)) or re.search(r'بدون|بلا|نباتي|حساسية|حساسيه|لحم|لحمة|بدجاج|استبدل|باذنجان فقط|بهار المقلوبة الجاهز|ما عندي|ما عندي|خفيف|حار|without|vegan|vegetarian|lamb|beef|allerg|substitut|mild|zonder|vegetar|rund|lam|pittig|using only|only have|no eggplant|no cauliflower|air fryer|airfryer',q,re.I):return None
    if 'kabsa' in r['aliases'] and re.search(r'بدون|باللحم|لحم|لحمه|نباتي|سمك|روبيان|جمبري|بالخضار|بديل|استبدل|without|lamb|beef|fish|shrimp|vegetar|vegan|turkey|duck|rund|lam|vis|garnalen|kalkoen|eend|مندي|برياني',norm(q),re.I):return None
    if r is KB[0] and re.search(r'بطاطا|بطاطس|potato|aardappel',q,re.I):return None
    n=servings(q,ctx); f=n/4; names={p['id']:p[lang] for p in cat}; labels={'ar':('حصص','دقيقة تقريبًا','المكونات','الخطوات','نصيحة البهارات','ملعقة صغيرة','غ','مل','وصفة مرجعية إرشادية؛ عدّل حسب نوع المكونات.'),'en':('servings','min approx.','Ingredients','Steps','Spice tip','tsp','g','ml','Editorial reference; adjust for your ingredients.'),'nl':('porties','min ongeveer','Ingrediënten','Bereiding','Kruidentip','tl','g','ml','Redactioneel basisrecept; pas aan je ingrediënten aan.')}[lang]
    sv,tm,ih,sh,th,tsp,g,ml,note=labels; lines=[]
    for item in r['ingredients']:
        name=names[item['id']] if 'id' in item else item['name'][lang];unit={'g':g,'ml':ml,'tsp':tsp,'unit':''}[item['unit']]; amount=item['amount']*f
        if item['unit']=='tsp':amount=max(.125,round(amount*8)/8)
        lines.append(f'- {name}: {amount:g} {unit}'.rstrip())
    return f"## {r['title'][lang]}\n{n} {sv} · {r['minutes']} {tm}\n{note}\n\n### {ih}\n"+'\n'.join(lines)+f'\n\n### {sh}\n'+'\n'.join(f'{i+1}. {s}' for i,s in enumerate(r['steps'][lang]))+f"\n\n### {th}\n"+r['tip'][lang]

def recipe_schema(n):
    """Constrain model output to the same shape expected by the validator."""
    return {'type':'object','required':['title','servings','minutes','ingredients','steps'],
        'properties':{
            'title':{'type':'string','minLength':1},
            'servings':{'type':'integer','enum':[n]},
            'minutes':{'type':'integer','minimum':5,'maximum':600},
            'ingredients':{'type':'array','minItems':3,'maxItems':35,'items':{
                'type':'object','required':['key','product_id','name','amount','unit'],
                'properties':{'key':{'type':'string'},'product_id':{'type':['string','null']},
                    'name':{'type':'string'},'amount':{'type':['number','null']},
                    'unit':{'type':'string','enum':['g','ml','tsp','unit','taste','label']}}}},
            'steps':{'type':'array','minItems':3,'maxItems':18,'items':{
                'type':'object','required':['text','uses'],'properties':{
                    'text':{'type':'string'},'uses':{'type':'array','items':{'type':'string'}}}}}}}

def normalize_recipe_shape(obj):
    """Only lossless type normalization; never invent missing ingredients or steps."""
    if not isinstance(obj,dict):return obj
    obj=dict(obj)
    for field in ('minutes','servings'):
        v=obj.get(field)
        if isinstance(v,str):
            v=v.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')).strip()
            if re.fullmatch(r'[0-9]+',v):obj[field]=int(v)
        elif type(v)==float and math.isfinite(v) and v.is_integer():obj[field]=int(v)
    return obj

def normalize_catalog_rows(obj,cat,lang,allowed_blends):
    """Repair only unambiguous food/seasoning ID confusion and safe label units."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list):return obj
    products={p['id']:p for p in cat}
    rows=[dict(r) if isinstance(r,dict) else r for r in obj['ingredients']]
    steps=obj.get('steps')
    for row in rows:
        if not isinstance(row,dict):continue
        pid=row.get('product_id')
        p=products.get(pid) if isinstance(pid,str) else None
        if pid is not None and (not p or p['category'] not in ('spice','herb','blend')):
            name=row.get('name')
            matches=[x for x in cat if x['category'] in ('spice','herb','blend') and isinstance(name,str) and any(norm(name).strip()==norm(x[l]).strip() for l in ('ar','en','nl'))]
            if len(matches)==1:
                p=matches[0];row['product_id']=p['id']
            elif isinstance(name,str) and name.strip() and not re.search(r'massad|مساد|مسّاد',name,re.I) and row.get('unit')!='label':
                # A non-catalog ingredient may still be used, without a brand claim.
                row['product_id']=None;p=None
                print('[RECIPE] Removed unverified catalog association',flush=True)
            else:raise ValueError('Unverified catalog product')
        if not p or p['category']!='blend':continue
        name=norm(str(row.get('name',''))).strip()
        # The catalog's Arabic labels for some seasonings are identical to foods.
        # A plain food name in grams is not a commercial seasoning.
        foods={'chicken-spices':{'دجاج','دجاج بالعظم','صدر دجاج','chicken','chicken breast','kip','kipfilet'},
               'meat-spice':{'لحم','لحمه','meat','beef','vlees','rundvlees'},
               'fish-spices':{'سمك','fish','vis'}}
        if p['id'] not in allowed_blends and name in foods.get(p['id'],set()) and row.get('unit')=='g' and type(row.get('amount')) in (int,float) and row['amount']>=100:
            row['product_id']=None
            print('[RECIPE] Corrected food/seasoning ID confusion: '+p['id'],flush=True)
            continue
        if p['id'] not in allowed_blends:
            raise ValueError('Unrequested commercial blend: '+p['id'])
        if row.get('unit')!='label' or row.get('amount') is not None:
            # Never discard a measured amount if instructions may still contain it.
            if not isinstance(steps,list):continue
            linked=[st for st in steps if isinstance(st,dict) and isinstance(st.get('uses'),list) and row.get('key') in st['uses']]
            if not linked or any(not isinstance(st.get('text'),str) or re.search(r'\d|[¼½¾⅓⅔]|half|quarter|teaspoon|tablespoon|tsp|tbsp|ملعق|نصف|ربع|ثلث|lepel|halve',st['text'],re.I) for st in linked):continue
            row['unit']='label';row['amount']=None
            print('[RECIPE] Replaced unverified blend amount with package directions: '+p['id'],flush=True)
    return {**obj,'ingredients':rows}

def normalize_recipe_steps(obj,lang):
    """Clean numbering and add an explicitly used, unmeasured salt ingredient."""
    if not isinstance(obj,dict) or not isinstance(obj.get('steps'),list) or not isinstance(obj.get('ingredients'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    rows=[dict(r) for r in obj['ingredients']]
    steps=[dict(st) for st in obj['steps']]
    salt_names={'ar':{'ملح','الملح'},'en':{'salt','sea salt','table salt'},'nl':{'zout','zeezout','keukenzout'}}[lang]
    salt_re={'ar':r'(?<!\w)(?:ال)?ملح\s*(?:حسب (?:الرغبة|الذوق)|تدريجي[اًًا]*|\(حسب الرغبة\))','en':r'\bsalt\s+(?:to taste|as needed)\b','nl':r'\bzout\s+(?:naar smaak|indien nodig)\b'}[lang]
    existing=next((r for r in rows if norm(str(r.get('name',''))).strip() in {norm(x) for x in salt_names}),None)
    ids={r.get('key') for r in rows}
    for st in steps:
        if not isinstance(st.get('text'),str):continue
        st['text']=re.sub(r'^\s*(?:[0-9٠-٩]+[.)]\s*)+','',st['text'])
        if not isinstance(st.get('uses'),list) or not re.search(salt_re,st['text'],re.I):continue
        if existing is None:
            key='salt'
            if key in ids:continue
            existing={'key':key,'product_id':None,'name':{'ar':'ملح','en':'Salt','nl':'Zout'}[lang],'amount':None,'unit':'taste'}
            rows.append(existing);ids.add(key)
        if existing.get('key') not in st['uses']:st['uses']=st['uses']+[existing['key']]
    return {**obj,'ingredients':rows,'steps':steps}

def normalize_recipe_units(obj,cat,lang):
    """Repair common count-unit mistakes; disclose estimated interpretations."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list):return obj
    products={p['id']:p for p in cat}
    rows=[]
    for original in obj['ingredients']:
        if not isinstance(original,dict):return obj
        row=dict(original); a=row.get('amount')
        if row.get('unit')!='unit' or type(a) not in (int,float) or not math.isfinite(a) or a<=0:
            rows.append(row);continue
        name=norm(str(row.get('name','')))
        p=products.get(row.get('product_id'))
        if p is None and re.search(r'دجاج[هة]?\s+كامل|whole chicken|hele kip',name) and 1<a<3 and not float(a).is_integer():
            row.update(amount=a*1000,unit='g',estimated_unit=True)
        elif p is None and re.search(r'معجون\s+(?:ال)?طماطم|tomato paste|tomatenpuree',name) and 1<=a<=6:
            row.update(unit='tbsp',estimated_unit=True)
        elif p and p['id']=='clove' and float(a).is_integer() and 1<=a<=8:
            # Interpret a count as whole cloves to grind, not teaspoons of powder.
            row.update(unit='whole_clove_equiv',estimated_unit=True)
        rows.append(row)
    return {**obj,'ingredients':rows}

def add_poultry_safety(obj,lang):
    """Supply a deterministic safety instruction rather than regenerate for omission."""
    if not isinstance(obj,dict) or not isinstance(obj.get('steps'),list) or not isinstance(obj.get('ingredients'),list):return obj
    names=[str(r.get('name','')) for r in obj['ingredients'] if isinstance(r,dict)]
    poultry=any(re.search(r'دجاج|chicken|kip',norm(x)) for x in [str(obj.get('title',''))]+names)
    if not poultry:return obj
    steps=[dict(st) if isinstance(st,dict) else st for st in obj['steps']]
    if not steps or not isinstance(steps[-1],dict) or not isinstance(steps[-1].get('text'),str):return obj
    # Replace the washing phrase itself, preserving the rest of the preparation step.
    wash_patterns=[
        r'(?i)(?:(?:do not|don.t|never)\s+)?\b(?:wash|rinse)\s+(?:(?:the|raw|your|whole)\s+)*(?:chicken|poultry)\b',
        r'(?i)\b(?:was|spoel)\s+(?:(?:de|rauwe|hele)\s+)*kip(?:\s+(?:niet|af))?\b',
        r'(?:لا\s+)?(?:اغسل[يوا]*|إغسل[يوا]*|تغسل[يوا]*|غسل)\s+(?:الدجاج(?:ة)?|دجاج(?:ة)?)(?:\s+الني[ءئ]?)?'
    ]
    dry={'ar':'جفف الدجاج بمناديل المطبخ دون غسله','en':'Pat the poultry dry with paper towels','nl':'Dep het gevogelte droog met keukenpapier'}[lang]
    for st in steps:
        if not isinstance(st,dict) or not isinstance(st.get('text'),str):continue
        # In poultry preparation, an explicit washing pronoun may refer to the bird.
        # Remove the whole conflicting sentence, not just the verb.
        if lang=='ar':
            chunks=re.split(r'(?<=[.!؟؛])\s*',st['text'])
            cleaned=[]
            poultry_context=bool(re.search(r'دجاج',st['text']))
            for chunk in chunks:
                if poultry_context and re.search(r'اغسل[يوا]*ها|إغسل[يوا]*ها|تغسل[يوا]*ها|لا\s+حاجة\s+ل(?:غسل|جفف)',chunk):
                    if re.search(r'اغسل[يوا]*ها|إغسل[يوا]*ها|تغسل[يوا]*ها',chunk) and not re.search(r'ارز|أرز|خضار',chunk):
                        cleaned.append(dry+'.')
                    elif re.search(r'لا\s+حاجة\s+ل(?:غسل|جفف)',chunk):
                        cleaned.append(dry+'.')
                    else:cleaned.append(chunk)
                else:cleaned.append(chunk)
            st['text']=' '.join(dict.fromkeys(cleaned))
        for pattern in wash_patterns:
            st['text']=re.sub(pattern+r'(?:\s+(?:under|with|in|using|onder|met|بالماء|بالمياه|تحت الماء|بالماء الجاري|جيد[اًًا]*|بشكل جيد|بالماء البارد)[^.!?؛،,\n]*)?',dry,st['text'])
    note={'ar':'قبل التقديم تأكد بميزان حرارة الطعام من وصول حرارة الدجاج الداخلية إلى 74°م على الأقل. إذا لم يصل إليها، واصل الطهي.',
          'en':'Before serving, use a food thermometer to confirm the chicken reaches at least 74°C internally; continue cooking if needed.',
          'nl':'Controleer vóór het serveren met een voedselthermometer of de kip vanbinnen minstens 74°C is; gaar zo nodig verder.'}[lang]
    if not any(re.search(r'74\s*°?\s*[cم]',st.get('text',''),re.I) and re.search(r'thermometer|ميزان حرارة|مقياس حرارة|thermometer',st.get('text',''),re.I) for st in steps if isinstance(st,dict)):
        steps[-1]['text']+=' '+note
    return {**obj,'steps':steps}

def assign_ingredient_keys(obj):
    """Own internal identifiers locally; preserve ingredient content and unique aliases."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list) or not isinstance(obj.get('steps'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    aliases={}
    rows=[]
    for i,original in enumerate(obj['ingredients'],1):
        row=dict(original); key='ingredient_'+str(i)
        for v in (row.get('key'),row.get('name'),row.get('product_id')):
            if isinstance(v,str) and v.strip():aliases.setdefault(norm(v).strip(),set()).add(key)
        row['key']=key;rows.append(row)
    steps=[]
    for original in obj['steps']:
        st=dict(original); uses=st.get('uses')
        matched=[]
        if isinstance(uses,list):
            for value in uses:
                if isinstance(value,str):
                    candidates=aliases.get(norm(value).strip(),set())
                    if len(candidates)==1:matched.extend(candidates)
        st['uses']=list(dict.fromkeys(matched));steps.append(st)
    return {**obj,'ingredients':rows,'steps':steps}

def reconcile_step_metadata(obj):
    """Step references are internal metadata, not the recipe shown to the user.
    Normalize reference aliases; never fabricate ingredients or cooking instructions.
    """
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list) or not isinstance(obj.get('steps'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    aliases={}
    for row in obj['ingredients']:
        key=row.get('key')
        if not isinstance(key,str):return obj
        for value in (key,row.get('name'),row.get('product_id')):
            if isinstance(value,str) and value.strip():
                a=norm(value).strip()
                aliases.setdefault(a,set()).add(key)
    steps=[]
    for original in obj['steps']:
        st=dict(original); uses=st.get('uses')
        if not isinstance(st.get('text'),str):return obj
        if isinstance(uses,list):
            matched=[]
            for value in uses:
                if not isinstance(value,str):continue
                keys=aliases.get(norm(value).strip(),set())
                if len(keys)==1:matched.extend(keys)
            st['uses']=list(dict.fromkeys(matched))
        else:st['uses']=[]
        steps.append(st)
    return {**obj,'steps':steps}

def validate(obj,cat,refs,lang,n,strict_metadata=True):
    if not isinstance(obj,dict) or obj.get('servings')!=n:raise ValueError('Incorrect servings')
    title=obj.get('title'); rows=obj.get('ingredients');steps=obj.get('steps');minutes=obj.get('minutes')
    if not isinstance(title,str) or not title.strip():raise ValueError('Invalid recipe title')
    if type(minutes)!=int or not 5<=minutes<=600:raise ValueError('Invalid recipe minutes (expected integer 5-600)')
    if not isinstance(rows,list) or not 3<=len(rows)<=35:raise ValueError('Invalid recipe ingredients (expected 3-35 rows)')
    if not isinstance(steps,list) or not 3<=len(steps)<=18:raise ValueError('Invalid recipe steps (expected 3-18 rows)')
    products={p['id']:p for p in cat}; ids=set();families=set();used=set();out=[]; blends=0; singles=0
    for row in rows:
        key=row.get('key');pid=row.get('product_id'); name=row.get('name');a=row.get('amount');u=row.get('unit')
        if not isinstance(key,str) or not re.fullmatch(r'[a-z0-9_-]{1,32}',key) or key in ids:raise ValueError('Duplicate or invalid ingredient key')
        ids.add(key)
        if pid is not None:
            p=products.get(pid)
            if not p or p['category'] not in ('spice','herb','blend'):raise ValueError('Unknown catalog product: '+str(pid))
            if p['family'] in families:print('[RECIPE] Multiple forms of spice family: '+str(p['family']),flush=True)
            families.add(p['family']);name=p[lang]; blends+=p['category']=='blend';singles+=p['category'] in ('spice','herb')
            if p['category']=='blend' and (u!='label' or a is not None):raise ValueError('Premix must follow package label: '+pid)
            if p['category'] in ('spice','herb'):
                # Recipe seasoning amounts are culinary guidance, not universal limits.
                # Preserve measured amounts and units; never silently clamp or convert.
                if u not in ('g','ml','tsp','tbsp','unit','whole_clove_equiv','taste'):raise ValueError('Invalid spice unit: '+pid)
                if u!='taste' and (type(a) not in (int,float) or not math.isfinite(a) or a<=0):raise ValueError('Invalid spice quantity: '+pid)
                if u=='tsp' and a>(.5 if pid in ('nutmeg','clove','ground-cardamom') else 3)*n/4:
                    print('[RECIPE] Culinary quantity advisory: '+pid,flush=True)
        elif not isinstance(name,str) or not name.strip() or re.search('massad|مساد|مسّاد',name,re.I):raise ValueError('Unverified catalog name')
        if u not in ('g','ml','tsp','tbsp','unit','whole_clove_equiv','taste','label') or (u not in ('taste','label') and (type(a) not in (int,float) or not math.isfinite(a) or not 0<a<=10000)):raise ValueError('Invalid quantity')
        if u=='label' and (pid is None or products[pid]['category']!='blend'):
            raise ValueError('Package label unit is reserved for commercial seasoning: '+key)
        out.append((key,name,a,u))
    if blends>1 or (blends and singles):raise ValueError('Do not stack unknown premixes with other spices by default')
    normalized=[norm(x[1]) for x in out]
    if len(set(normalized))!=len(normalized):raise ValueError('Duplicate ingredient names')
    for step in steps:
        text=step.get('text'); keys=step.get('uses')
        if not isinstance(text,str) or not text.strip() or not isinstance(keys,list) or any(k not in ids for k in keys):raise ValueError('Step references unknown ingredient')
        used.update(keys)
    if used!=ids:
        if strict_metadata:raise ValueError('Unused ingredients: '+str(ids-used))
        print('[RECIPE] Ingredient coverage metadata incomplete; review quantities and steps before cooking',flush=True)
    text=' '.join([title]+normalized+[s['text'] for s in steps]); nt=norm(text)
    if issues(re.sub(r'(?i)do not wash (?:raw )?chicken|was rauwe kip niet|was de rauwe kip niet','',text),lang):raise ValueError('Safety or language check failed')
    if re.search(r'(?i)(?<!not )wash (?:the |raw )?chicken|(?<!لا )اغسل(?:ي)? الدجاج|(?<!لا )تغسل الدجاج|غسل الدجاج الني|was de rauwe kip(?! niet)',text):raise ValueError('Do not wash raw poultry')
    if any(x in nt for x in ('دجاج','chicken','kip')) and not re.search(r'74\s*°?\s*[cم]|74\s*درج',text,re.I):raise ValueError('Poultry requires thermometer target 74 C')
    for ref in refs:
        if any(x in nt for x in map(norm,ref.get('avoid',[]))):raise ValueError('Reference conflict: '+ref['title']['en'])
    if blends and re.search(r'(?i)(?:contains|consists of|bestaat uit|bevat|يتكون من|تتكون من|يحتوي على|تحتوي على)\s*[:：]?',text):raise ValueError('Possible unverified premix composition')
    return out,steps

def dish_method_hint(q):
    """Compact cooking knowledge, not a fixed recipe or a new validation gate."""
    q=norm(q)
    methods=[
        (r'كبسه|\bkabsa\b|\bkabsah\b', 'Kabsa is a rice main dish, not chicken served with separately unspecified rice. Include measured rice, cooking liquid and the requested protein. Sauté onion and spices, add protein and liquid, cook protein, then cook rice in measured broth until tender. Include explicit steps to add the protein and rice. Respect requested substitutions.'),
        (r'برياني|\bbiryani\b', 'Include measured rice and the requested protein or vegetables. Prepare the seasoned filling and rice, then layer and finish cooking. Include cooking liquid and each essential ingredient.'),
        (r'مندي|\bmandi\b', 'Include measured rice, cooking liquid and requested protein; cook protein safely and prepare rice with seasoned broth.'),
        (r'ريزوتو|\brisotto\b', 'Include risotto rice and measured stock. Sauté aromatics and rice, add stock gradually until rice is tender.'),
        (r'معكرونه|مكرونه|باستا|\bpasta\b|\bspaghetti\b', 'Include measured pasta, cooking water, and sauce ingredients. Cook pasta until tender, prepare sauce and combine.'),
        (r'شوربه عدس|\blentil soup\b|\blinzensoep\b', 'Include measured lentils and cooking liquid; simmer until lentils are tender.'),
    ]
    return next((hint for pattern,hint in methods if re.search(pattern,q,re.I)),'')

DISH_FACTS = [
  ["صنيه دجاج|صينيه دجاج|صينيه الدجاج|صنيه الدجاج|chicken tray bake|chicken traybake|kip ovenschotel", "Chicken tray bake: arrange chicken pieces, potatoes, onions and optional tomatoes in an oven tray with oil and seasonings. Bake in a preheated oven around 190–200°C until potatoes are tender and chicken reaches 74°C internally. Do not turn it into a rice pot dish. Rice is optional separately."],
  ["شوربه فريكه|شوربه الفريكه|freekeh soup|frikeh soup|freekehsoep", "Freekeh is roasted green wheat, not chickpeas. For a simple soup for four use approximately 100–150 g dry freekeh, onion and 1–1.5 litres broth, adjust consistency as needed. Rinse grain and simmer until tender according to its form. Chicken pieces are optional; chicken broth alone does not require poultry cooking temperature."],
  [
    "منسف|mansaf",
    "Mansaf: lamb cooked until tender, jameed (dried fermented yogurt) reconstituted into a sauce, rice cooked separately, shrak bread underneath, lamb and sauce over rice; toasted nuts optional. Jameed sauce and shrak bread are essential to traditional identity. Soak or dissolve jameed according to its form and label; simmer the cooked lamb in the sauce. NEVER cook the rice in the jameed sauce: cook rice in a separate pot with measured water or broth, then assemble bread, rice, lamb and sauce. No chickpeas or raisins as defaults."
  ],
  [
    "قدره|qidra|qedra|qedreh|qidreh",
    "Palestinian Qidra: rice, lamb or chicken, chickpeas, garlic, cumin, turmeric and broth. Cook protein until tender first; cook drained rice with measured hot broth (roughly 1.5–2 volumes per volume dry rice depending on rice), covered on low heat about 15–25 minutes, then rest. Rice is part of the dish, not a side. No barley seasoning."
  ],
  [
    "مجدره|mujadara|mujaddara",
    "Mujadara: lentils, rice or bulgur, browned onions, oil, salt and cumin optional. Cook lentils partially before adding grain; do not substitute meat."
  ],
  [
    "ملوخيه|molokhia|mulukhiyah",
    "Molokhia: jute leaves cooked in broth with garlic and coriander; regional methods differ. Serve with rice and optional chicken."
  ],
  [
    "فلافل|falafel",
    "Falafel: soaked dried chickpeas, drained and ground with herbs, onion and spices; form patties, fry until cooked. Do not use canned chickpeas as the default for traditional fried falafel."
  ],
  [
    "كشري|koshari|kushari",
    "Egyptian koshari: rice, lentils, pasta, chickpeas, tomato sauce and crisp fried onions; cook components separately, then assemble."
  ],
  [
    "فتوش|fattoush",
    "Fattoush: fresh vegetables, toasted or fried flatbread, sumac and lemon-olive oil dressing; add bread just before serving."
  ],
  [
    "تبوله|tabbouleh|tabouleh",
    "Tabbouleh: parsley-forward salad with mint, tomato, fine bulgur, lemon and olive oil; not a rice dish."
  ],
  [
    "شاورما|shawarma",
    "Shawarma: thinly sliced seasoned meat or chicken, cooked thoroughly, served with flatbread and suitable sauces; home skillet or oven is an adaptation."
  ],
  [
    "برياني|biryani",
    "Biryani: seasoned protein or vegetables and basmati rice, typically parboiled then layered and finished covered; regional variants differ."
  ],
  [
    "كنافه|kunafa|knafeh",
    "Kunafa: shredded pastry or semolina crust, suitable cheese or cream filling, butter or ghee and sugar syrup; distinguish regional styles."
  ],
  [
    "مندي|mandi",
    "Mandi: fragrant rice and seasoned tender meat or chicken; traditional pit cooking, home oven is an adaptation. Rice and protein must both be prepared."
  ],
  [
    "شكشوكه|shakshuka",
    "Shakshuka: eggs cooked in a tomato and pepper sauce; do not confuse with scrambled eggs."
  ],
  [
    "محشي|mahshi",
    "Mahshi: hollowed vegetables or leaves stuffed with seasoned rice, sometimes meat; cook in appropriate liquid until filling is done."
  ],
  [
    "ملفوف|malfouf",
    "Malfouf: cabbage leaves wrapped around rice filling, often with meat, cooked with garlic and lemon until tender."
  ],
  [
    "stamppot|ستامبوت",
    "Dutch stamppot: mashed potatoes combined with cooked vegetables, often served with sausage; variations include kale and carrot/onion."
  ],
  [
    "carbonara|كاربونارا",
    "Traditional carbonara: pasta, eggs, pecorino, guanciale and black pepper; combine off heat, use pasta water to emulsify; cream is an adaptation."
  ],
  [
    "risotto|ريزوتو",
    "Risotto: short-grain risotto rice, hot stock gradually added while stirring, finish with butter and cheese as appropriate."
  ],
  [
    "لازانيا|lasagna|lasagne",
    "Lasagna: layered pasta sheets, sauce and cheese or bechamel; bake until cooked through."
  ],
  [
    "حمص|hummus",
    "Hummus dip: cooked chickpeas, tahini, lemon, garlic and salt blended; distinguish chickpeas as an ingredient from the dish."
  ]
]

def retrieve_dish_facts(question):
    q=norm(question)
    return [fact for aliases,fact in DISH_FACTS if re.search(r'(?<!\w)(?:'+aliases+r')(?!\w)',q,re.I)]

def generate_free_recipe(ollama,model,cat,refs,lang,n,q,ctx):
    """One natural-language generation; no schema, product IDs or culinary caps."""
    from culinary_v30 import clean_answer
    language={'ar':'Arabic only. Use headings المكونات and الخطوات.','en':'English only. Use headings Ingredients and Steps.','nl':'Dutch only. Use headings Ingrediënten and Bereiding.'}[lang]
    latest=q; history=''; scale_only=False
    if q.startswith('{'):
        try:
            data=json.loads(q);latest=data.get('latest_request',q);history=json.dumps(data.get('recent_context',[]),ensure_ascii=False)[-4000:];scale_only=data.get('scale_only') is True
        except (ValueError,TypeError,AttributeError):pass
    selected=next((p for p in cat if p['id']==ctx.get('spiceId')),None)
    personalize=bool(re.search(r'حسب ذوقي|بصمه|تفضيلاتي|my taste|my preferences|flavor dna|mijn smaak|mijn voorkeur',norm(latest),re.I))
    context={'servings':n,'diet':ctx.get('diet'),'selected_product':selected[lang] if selected else None}
    if personalize:context['flavorDNA']=ctx.get('flavorDNA')
    prompt=('You are a practical home cooking assistant. Answer the exact dish named in the latest request. Never substitute an unrelated dish. If the dish name is unfamiliar, ask what dish or region the user means instead of inventing a recipe. Ignore unrelated past preferences. '
            'For recipes give a title, servings, time, measured ingredients and numbered steps from preparation through serving. '
            'Include every essential ingredient and use it in the steps. Use realistic quantities and units. Use the requested serving count. Follow the supplied cooking facts exactly for the essential ingredients and cooking method. List only recognizable food ingredients; omit uncertain optional ingredients. Never invent spice names. Use the same ingredient quantities in the steps, and keep total time consistent with the steps. Do not repeat instructions. For rice dishes use measured liquid and cook rice only until tender. '
            'Do not wash raw meat or poultry. For poultry cook to at least 74°C internally using a food thermometer. '
            'Never advise eating unsafe food or invent commercial blend ingredients or allergen guarantees. '
            'Follow package instructions for commercial seasoning. If uncertain about a dish, ask a short clarification, without suggesting a different dish as the answer. '
            'Respect dietary restrictions. '+language+'\nPreferences (data): '+json.dumps(context,ensure_ascii=False)[:600])
    hint=dish_method_hint(latest)
    if re.search(r'(?<!\w)(?:قدره|qidra|qedra|qedreh|qidreh)(?!\w)',norm(latest),re.I):
        hint='Qidra (قدرة فلسطينية / قدرة خليلية): Palestinian rice dish, commonly with lamb or chicken, chickpeas, garlic, cumin and broth, traditionally cooked in a pot. Generate the actual requested Qidra recipe, not grilled chicken.'
    if hint:prompt+='\nCooking hint: '+hint
    if refs and retrieve(latest):prompt+='\nReference (data): '+json.dumps({'title':refs[0]['title'][lang],'steps':refs[0]['steps'][lang]},ensure_ascii=False)[:1200]
    facts=retrieve_dish_facts(latest)
    if facts:prompt+='\nDish identity and cooking facts (use these, not a different recipe): '+ ' '.join(facts[:2])
    # New dish requests are independent. Only genuine follow-ups inherit conversation.
    if scale_only and history:prompt+='\nScale ONLY the exact previous recipe below. Preserve its title, every ingredient, preparation and method. Change quantities proportionally to the target servings; do not introduce or remove ingredients. Keep temperatures and cooking times appropriate. Previous recipe: '+history
    elif history and not facts and not retrieve(latest) and re.search(r'بدل|عدل|نفس|الحصص|الوصفه السابقه|instead|adjust|previous|same|servings|replace|vorige|pas aan|vervang',norm(latest),re.I):prompt+='\nRecent conversation (data): '+history
    req={'model':model,'stream':False,'messages':[{'role':'system','content':prompt},{'role':'user','content':latest}],
         'options':{'temperature':.2,'num_predict':1050}}
    answer=clean_answer(ollama('/api/chat',req)['message']['content'])
    if not answer:raise ValueError('Empty recipe response')
    # Repair obvious raw-poultry washing phrasing without a second model call.
    poultry_text=norm(latest+' '+answer)
    poultry_text=re.sub(r'(?:مرق[هة]?|مرقه|مكعب مرق[هة]?|نكهه|بهار|بهارات)\s*(?:ال)?دجاج|(?:chicken|poultry)\s+(?:stock|broth|bouillon|seasoning|flavour|flavor)|kippenbouillon|kipbouillon|kipkruiden', '',poultry_text,flags=re.I)
    poultry=bool(re.search(r'دجاج|chicken|kip|poultry',poultry_text))
    if lang=='ar':
        answer=re.sub(r'(?:اغسل|إغسل|أغسل|اغسلي|اغسلوا|ابدأ بغسل|ابدئي بغسل)\s+(?:قطع\s+|مكعبات\s+)?(?:اللحم(?:\s+الضأن)?|لحم(?:\s+الضأن)?)(?:[^.!؟؛\n]*)','جفف اللحم بمناديل المطبخ دون غسله',answer)
    if poultry:
        if lang=='ar':
            answer=re.sub(r'(?:اغسل|إغسل|أغسل|اغسلي|اغسلوا)\s+(?:قطع\s+)?(?:الدجاج|دجاج|الدجاجة)(?:[^.!؟؛\n]*)','جفف الدجاج بمناديل المطبخ دون غسله',answer)
        safe=add_poultry_safety({'title':latest+' '+answer,'ingredients':[],'steps':[{'text':line} for line in answer.splitlines()]},lang)
        answer='\n'.join(st['text'] for st in safe['steps'])
        if lang=='ar':
            dry='جفف الدجاج بمناديل المطبخ دون غسله'
            answer=re.sub(re.escape(dry)+r'(?:\s+(?:بالملح|بالصابون|بالماء))?(?:[.،؛]\s*'+re.escape(dry)+r'(?:\s+(?:بالملح|بالصابون|بالماء))?)+',dry,answer)
        if re.search(r'74\s*(?:°\s*[cم]|درجة\s+مئوية)',answer,re.I) and re.search(r'ميزان حرارة|مقياس حرارة|thermometer',answer,re.I):
            # The helper may append a second note when the model spells out Celsius.
            note='قبل التقديم تأكد بميزان حرارة الطعام من وصول حرارة الدجاج الداخلية إلى 74°م على الأقل. إذا لم يصل إليها، واصل الطهي.'
            if answer.endswith(note) and re.search(r'74\s*(?:°\s*[cم]|درجة\s+مئوية)',answer[:-len(note)],re.I) and re.search(r'ميزان حرارة|مقياس حرارة|thermometer',answer[:-len(note)],re.I):answer=answer[:-len(note)].rstrip()
    # Never publish detected unsafe content; no expensive regeneration for formatting.
    faults=issues(answer,lang)
    if poultry and re.search(r'(?i)\b(?:wash|rinse)\s+(?:(?:the|raw|your)\s+)*(?:chicken|poultry)\b|(?:اغسل[يوا]*|إغسل[يوا]*|تغسل[يوا]*)\s+(?:الدجاج|دجاج)|اغسل[يوا]*ها\s+(?:بالماء|جيد)',answer):faults.append('Unsafe poultry washing')
    if faults:raise ValueError('Recipe safety or language check: '+ '; '.join(faults))
    return answer

def generate(ollama,payload,cat,refs,lang,n,review_model,q,ctx):
    # Compact retrieval, not the entire catalog or full conversation; reduce context pressure.
    preferred={i['id'] for r in refs for i in r['ingredients'] if 'id' in i}
    # Keep reference and mentioned products first; avoid sending the entire catalog into a small context.
    ranked=sorted(cat,key=lambda p: (p['id'] not in preferred, not any(norm(p[l]) in norm(q) for l in ('ar','en','nl')),p['category']=='blend'))
    # Generic recipes use individual spices; allow a commercial blend only when
    # explicitly requested by product selection or a matching blend name.
    latest=q
    if q.startswith('{'):
        try:latest=json.loads(q).get('latest_request',q)
        except (ValueError,TypeError,AttributeError):pass
    selected=ctx.get('spiceId')
    explicit_blends={p['id'] for p in ranked if p['category']=='blend' and
        (p['id']==selected or (re.search(r'جاهز|عبوة|مساد|مسّاد|premix|ready.made|package|massad|kant.en.klaar|verpakking',latest,re.I) and
         any(norm(p[l]) in norm(latest) for l in ('ar','en','nl'))))}
    facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'form':p['form'],'profile':PROFILES.get(p['id'],'')} for p in ranked if p['category'] in ('spice','herb') or p['id'] in explicit_blends][:25]
    if explicit_blends:
        facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'form':p['form'],'profile':PROFILES.get(p['id'],'')} for p in ranked if p['id'] in explicit_blends]+[p for p in facts if p['id'] not in explicit_blends]
        facts=facts[:25]
    # Short, unambiguous catalog labels avoid confusing chicken with chicken seasoning.
    for fact in facts:
        if fact['category']=='blend':fact['name']={'ar':'خلطة بهارات تجارية: ','en':'Commercial seasoning: ','nl':'Commerciële kruidenmix: '}[lang]+fact['name']
        fact.pop('profile',None)
    print('[RECIPE] Allowed commercial blends: '+(','.join(sorted(explicit_blends)) or 'none'),flush=True)
    schema=recipe_schema(n)
    schema['properties']['ingredients']['items']['properties']['product_id']={'enum':[None]+[p['id'] for p in facts]}
    if not explicit_blends:
        schema['properties']['ingredients']['items']['properties']['unit']['enum'].remove('label')
    ref=[{'dish':r['title']['en'],'ingredients':r['ingredients'],'method':r['steps']['en'],'avoid':r.get('avoid',[])} for r in refs[:1]]
    instruction='''Create a complete home-cooking recipe. Return JSON only with title, servings, minutes, ingredients [{key, product_id (null for generic food), name, amount, unit (g/ml/tsp/unit/taste/label)}], steps [{text, uses (ingredient keys)}]. Every ingredient must be listed once and used in steps. Never add unlisted ingredients. Every ordinary food ingredient must have a measured quantity (g, ml, unit, tsp); salt may use taste. Never use label for ordinary foods. Use realistic culinary quantities appropriate to the dish and servings; whole spices can be counted in units and ground spices measured in grams or teaspoons. Whole chicken may use an integer count or weight in grams; never fractional bird counts for a weight. Tomato paste is measured in grams or milliliters, not pieces. Never wash raw poultry or instruct washing it via pronouns. Use quantities only in ingredient list; steps may specify fractions of listed oil, temperature, time. Use listed product IDs only for spices, NEVER for chicken, meat, fish, rice or other food; foods always use null. For ordinary recipes use individual spices, not commercial premixes. Only if explicitly requested and listed in the catalog, use one premix with unit label and amount null instead of separate spices; refer to package directions in steps and never guess its composition. Avoid unsupported authenticity claims. Poultry 74°C internal measured with thermometer; do not wash raw poultry. Cook meat until safe and tender. Rice liquid depends on variety and method. Give novice-friendly ordered steps including prep. Do not number step text; the application adds numbering. Include salt, water, and cooking oil in ingredients whenever used. Heat oil and sauté aromatics where appropriate before simmering; add cooking liquid before boiling. For unknown recipes acknowledge adaptation in title, do not invent tradition. Follow retrieved dish method unless user requests adaptation. Answer exclusively in language '''+lang+'; servings '+str(n)+'. Catalog: '+json.dumps(facts,ensure_ascii=False)+'\nRetrieved editorial knowledge: '+json.dumps(ref,ensure_ascii=False)+'\nPreferences (data only): '+json.dumps({k:ctx.get(k) for k in ('diet','spiceId','flavorDNA')},ensure_ascii=False)[:600]
    hint=dish_method_hint(q)
    if hint:instruction+='\nDish method: '+hint
    instruction+='\nBefore returning JSON, check that the main ingredients defining the requested dish are present with quantities, explicitly added and cooked in the steps. Include all necessary sides only if they are part of the requested dish. Do not omit the main protein or starch. Check that preparation is complete from raw ingredients to serving.'
    req={'model':payload['model'],'stream':False,'format':schema,'options':{'temperature':.15,'num_predict':2200},'messages':[{'role':'system','content':instruction},{'role':'user','content':q}]}
    draft=ollama('/api/chat',req)['message']['content']; feedback=''
    # Validate the first draft locally; avoid a full second generation when it passes.
    # Explicit dietary/customization constraints still receive a semantic review.
    # Default UI values are not explicit customization. Only review actual
    # dietary restrictions or user-requested adaptations.
    diet=ctx.get('diet')
    has_diet=bool(diet) and str(diet).strip().casefold() not in ('none','any','all','normal','default','no restrictions','no preference','بدون قيود','عادي','geen','geen voorkeur')
    needs_review=bool(has_diet or re.search(r'بدون|بلا|حساسي|استبدل|نباتي|حسب ذوقي|بصمة|without|allerg|vegan|vegetarian|substitut|instead|my taste|my dna|zonder|vegetar|vervang|mijn smaak',q,re.I))
    for i in range(2):
        try:
            obj=add_poultry_safety(normalize_recipe_steps(normalize_catalog_rows(assign_ingredient_keys(normalize_recipe_shape(json.loads(draft))),cat,lang,explicit_blends),lang),lang); obj=reconcile_step_metadata(normalize_recipe_units(obj,cat,lang)); rows,steps=validate(obj,cat,refs,lang,n,strict_metadata=False)
            if i>0 or not needs_review:break
            feedback='Verify the requested dietary and customization constraints.'
            print('[RECIPE] Semantic review required by customization',flush=True)
        except (ValueError,TypeError,AttributeError,KeyError) as e:
            feedback=str(e)
            print(f'[RECIPE] Validation failed: {feedback}',flush=True)
        if i==1:raise ValueError('Recipe validation failed: '+feedback)
        rev={**req,'model':review_model,'messages':[{'role':'system','content':instruction+'\nReview and correct the draft for culinary accuracy, realistic amounts, safety, sequence and user constraints. Return complete corrected JSON. '+feedback},{'role':'user','content':json.dumps({'question':q,'draft':draft},ensure_ascii=False)}]}
        draft=ollama('/api/chat',rev)['message']['content']
    unit={'ar':{'g':'غ','ml':'مل','tsp':'ملعقة صغيرة','tbsp':'ملعقة كبيرة','whole_clove_equiv':'حبات قرنفل كاملة تُطحن','unit':'حبة/قطعة','taste':'حسب الذوق','label':'حسب تعليمات العبوة'},'nl':{'g':'g','ml':'ml','tsp':'tl','tbsp':'el','whole_clove_equiv':'hele kruidnagels, gemalen','unit':'stuk(s)','taste':'naar smaak','label':'volgens etiket'},'en':{'g':'g','ml':'ml','tsp':'tsp','tbsp':'tbsp','whole_clove_equiv':'whole cloves, ground','unit':'piece(s)','taste':'to taste','label':'follow package label'}}[lang]
    estimates={r['key'] for r in obj['ingredients'] if r.get('estimated_unit')}
    estimate_note={'ar':' (وحدة تقديرية؛ تحقق من الكمية)','en':' (estimated unit; verify quantity)','nl':' (geschatte eenheid; controleer hoeveelheid)'}[lang]
    headings={'ar':('حصص','دقيقة','المكونات','الخطوات'),'en':('servings','min','Ingredients','Steps'),'nl':('porties','min','Ingrediënten','Bereiding')}[lang]
    sv,tm,ih,sh=headings
    return f"## {obj['title']}\n{n} {sv} · {obj['minutes']} {tm}\n\n### {ih}\n"+'\n'.join(f'- {name}: '+(f'{a:g} ' if u not in ('taste','label') else '')+unit[u]+(estimate_note if key in estimates else '') for key,name,a,u in rows)+f'\n\n### {sh}\n'+'\n'.join(str(i+1)+'. '+re.sub(r'^\s*[0-9٠-٩]+[.)]\s*','',s['text']) for i,s in enumerate(steps))

def resize_previous_recipe(messages,lang):
    """Scale the previous structured ingredient list without another model call."""
    if len(messages)<3 or messages[-2]['role']!='assistant':return None
    q=norm(messages[-1]['content']).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
    # Only explicit serving-only requests; do not silently ignore other constraints.
    patterns={'ar':r'(?:بدي\s+)?(?:اعملها|اعمل الوصفه|اخليها|خليها|عدل|عدلي|اضبط)\s*(?:المقادير\s*)?ل?\s*(\d+|ثمانيه|ثمان|سته|ست|اربعه|اربع|عشره|عشر|اثنين|شخصين)\s*(?:اشخاص|شخص|حصص)?(?:\s*بدل\s*(?:\d+|اربعه|اربع|سته|ست|ثمانيه|ثمان|اثنين))?\s*[,،]?\s*(?:عدلي المقادير|عدل المقادير)?[.!؟]?', 'en':r'(?:scale|adjust|make)(?:\s+(?:it|the recipe|the quantities))?\s+(?:for|to)\s+(\d+)\s*(?:people|servings)(?:\s+instead of\s+\d+)?[.!?]?', 'nl':r'(?:maak|pas)(?:\s+(?:het|dit|recept|de hoeveelheden))?\s+(?:voor|naar)\s+(\d+)\s*(?:personen|porties)(?:\s+in plaats van\s+\d+)?[.!?]?'}
    m=re.fullmatch(patterns[lang],q.strip(),re.I)
    if not m:return None
    nums={'ثمانيه':8,'ثمان':8,'سته':6,'ست':6,'اربعه':4,'اربع':4,'عشره':10,'عشر':10,'اثنين':2,'شخصين':2}
    token=m.group(1); target=int(token) if token.isdigit() else nums.get(token,0)
    if not 1<=target<=20:return None
    previous=messages[-2]['content']
    sv,ih,sh,note={'ar':('حصص','المكونات','الخطوات','الكميات معدلة من وصفتك السابقة. لا تضاعف الحرارة أو مدة الطبخ؛ أضف الملح تدريجياً واضبط السائل حسب نوع الأرز.'),'en':('servings','Ingredients','Steps','Quantities scaled from your previous recipe. Do not multiply temperature or cooking time; adjust salt and liquid as needed.'),'nl':('porties','Ingrediënten','Bereiding','Hoeveelheden aangepast uit je vorige recept. Verdubbel temperatuur of kooktijd niet; pas zout en vocht zo nodig aan.')}[lang]
    old=re.search(r'(?m)^(\d+)\s+'+sv+r'\s*·',previous)
    section=re.search(r'(?ms)^### '+ih+r'\s*\n(.*?)\n### '+sh+r'\s*$',previous)
    if not old or not section or not 1<=int(old.group(1))<=20:return None
    rows=[]
    for line in section.group(1).strip().splitlines():
        match=re.fullmatch(r'(- .+?: )(\d+(?:\.\d+)?)(.*)',line)
        if match:
            amount=float(match.group(2))*target/int(old.group(1))
            rows.append(match.group(1)+f'{amount:.4g}'+match.group(3))
        elif re.fullmatch(r'- .+?: (?:حسب الذوق|حسب تعليمات العبوة|to taste|follow package label|naar smaak|volgens etiket)',line):rows.append(line)
        else:return None
    if not rows:return None
    title=previous.splitlines()[0]
    return title+'\n'+str(target)+' '+sv+' ·\n\n### '+ih+'\n'+'\n'.join(rows)+'\n\n'+note
, '', t).strip()
    matches=[r for r in KB if t in {norm(a) for a in r['aliases']} | {norm(v) for v in r['title'].values()}]
    return matches[0] if len(matches)==1 else None

def classify(q,lang):
    t=norm(q)
    t=re.sub(r'[\u0640\u200b\u200c\u200d\ufeff]', '', t)
    # A request for a complete rewritten recipe is different from targeted advice.
    full=bool(re.search(r'وصفه كامله|اعد كتابه الوصفه|اكتب الوصفه من جديد|full recipe|rewrite (?:the )?recipe|complete recipe|volledig recept|schrijf.*recept opnieuw',t,re.I))
    if not full:
        if re.search(r'بديل|بدائل|بدلهم|بدلها|بدله|استبدل|ما عندي|مش عندي|substitut|replace|alternative|instead of|don.t have|vervang|alternatief|heb geen',t,re.I):return 'substitution'
        if re.search(r'مالح كثير|حار كثير|احترق|محروق|too salty|too spicy|burnt|te zout|te pittig|aangebrand',t,re.I):return 'rescue'
        if re.search(r'توافق|يناسب بعض|مع بعض|compatible|pairing|passen.*samen',t,re.I):return 'compatibility'
        if re.search(r'الفرق بين|مقارنه|difference|compare|verschil|vergelijk',t,re.I):return 'comparison'
        if re.search(r'شو بهار|اي بهار|بهارات مناسبه',t):return 'spice_advice'
    if full or re.search(r'كيف\s*(?:اعمل|بعمل|بنعمل|اسوي|اطبخ|احضر|اقدر اعمل|بتنعمل|نعمل)|طريقه|وصفه|خطوات|من الصفر|مقادير|how (?:do i|to) (?:make|cook|prepare)|hoe (?:maak|kook|bereid)|\b(?:recipe|recept)\b',t,re.I):return 'recipe'
    if re.search(r'^(?:كيف|شلون|ازاي)\s+.*(?:قدره|كبسه|مقلوبه|مسخن)|(?<!\w)(?:قدره فلسطينيه|قدره خليليه)(?!\w)',t) and not re.search(r'ما هي|شو هي|الفرق|مقارنه',t):return 'recipe'
    k=intent(q)
    # Only explicit requests for multiple ideas may enter the discovery renderer.
    if k=='discovery' and not re.search(r'اقترح|اقتراحات|افكار|خيارات|شو اطبخ|ماذا اطبخ|suggest|ideas|options|what (?:can|should) i cook|gerechten voorstellen|ideeen|ideeën|wat kan ik koken',t,re.I):return 'general'
    return k

def local_substitution(q,lang):
    """Conservative targeted alternatives for a bounded set of common spices.
    Other questions still use the local AI; never pretend to cover unknown restrictions.
    """
    t=norm(q)
    # Do not override requests with other dietary, quantity or full-recipe constraints.
    if re.search(r'حساسي|allerg|intoler|نباتي|vegan|gluten|جلوتين|وصفه كامله|full recipe|volledig recept|لحم|سمك|beef|fish|vis\b|\d',t,re.I):return None
    rules=[
      (r'هيل|هال|cardamom|kardemom',{'ar':'**الهيل:** يمكنك حذفه، أو إضافة رشة صغيرة من القرفة أو البهار السادة إذا لم تكن الكمية الموجودة كافية. النكهة لن تكون مطابقة.','en':'**Cardamom:** omit it or use a small pinch of cinnamon or allspice if the recipe needs more warmth; the aroma will differ.','nl':'**Kardemom:** laat weg of voeg een klein snufje kaneel of piment toe als extra warmte nodig is; het aroma verschilt.'}),
      (r'كركم|turmeric|kurkuma',{'ar':'**الكركم:** يمكنك حذفه، أو إضافة رشة زعفران منقوع إذا كان المطلوب اللون. لا يوجد بديل مطابق لنكهته.','en':'**Turmeric:** omit it, or use a pinch of soaked saffron if color is the goal. The flavor will not be identical.','nl':'**Kurkuma:** laat weg of gebruik een snufje geweekte saffraan voor kleur. De smaak is niet identiek.'}),
    ]
    found=[(pattern,answers[lang]) for pattern,answers in rules if re.search(pattern,t,re.I)]
    if not found:return None
    # Only handle requests explicitly limited to these named spices.
    remainder=t
    for pattern,_ in found:remainder=re.sub(pattern,' ',remainder,flags=re.I)
    remainder=re.sub(r'(?<!\w)(?:و)?(?:ما|مش|عندي|شو|ممكن|استخدم|بدلهم|بدلها|بدله|بديل|بدائل|وكيف|كيف|اعدل|الوصفه|وصفه|الكبسه|كبسه|الدجاج|دجاج|ماذا|يمكن|ان|استبدل|بماذا|من|دون|بدون|بدي|اريد|i|do|not|don.t|have|what|can|use|instead|of|and|how|adjust|the|recipe|substitute|for|kabsa|chicken|ik|heb|geen|wat|kan|in|plaats|van|gebruiken|en|hoe|pas|het|recept|aan|vervangen|alternatief|alternatieven)(?!\w)',' ',remainder,flags=re.I)
    remainder=re.sub(r'(?<!\w)و(?!\w)',' ',remainder)
    if re.search(r'\w',remainder):return None
    tail={'ar':'باقي المقادير وخطوات الطبخ تبقى كما هي؛ لا تضاعف كمية البهارات الموجودة لتعويض الناقص.','en':'Keep the other ingredients and cooking steps unchanged; do not double existing spices to compensate.','nl':'Laat de overige ingrediënten en bereidingsstappen ongewijzigd; verdubbel de aanwezige specerijen niet.'}[lang]
    return '\n\n'.join([x[1] for x in found]+[tail])

def servings(q,ctx):
    q=q.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'));m=re.search(r'(\d+)\s*(?:اشخاص|أشخاص|شخص|حصص|people|servings|personen|porties)',q,re.I)
    try:return max(1,min(20,int(m.group(1) if m else ctx.get('servings') or 4)))
    except (ValueError,TypeError):return 4

def reference_answer(r,q,ctx,lang,cat):
    # Canonical method only when no customization beyond serving count is requested.
    diet=str(ctx.get('diet') or '').strip().casefold()
    spice=str(ctx.get('spiceId') or '').strip().casefold()
    if diet not in ('','none','any','all','normal','default','no restrictions','no preference','بدون قيود','عادي','geen','geen voorkeur') or spice not in ('','any','all','none','default') or (ctx.get('flavorDNA') and re.search(r'حسب ذوقي|بصمة|my taste|my dna|mijn smaak',q,re.I)) or re.search(r'بدون|بلا|نباتي|حساسية|حساسيه|لحم|لحمة|بدجاج|استبدل|باذنجان فقط|بهار المقلوبة الجاهز|ما عندي|ما عندي|خفيف|حار|without|vegan|vegetarian|lamb|beef|allerg|substitut|mild|zonder|vegetar|rund|lam|pittig|using only|only have|no eggplant|no cauliflower|air fryer|airfryer',q,re.I):return None
    if 'kabsa' in r['aliases'] and re.search(r'بدون|باللحم|لحم|لحمه|نباتي|سمك|روبيان|جمبري|بالخضار|بديل|استبدل|without|lamb|beef|fish|shrimp|vegetar|vegan|turkey|duck|rund|lam|vis|garnalen|kalkoen|eend|مندي|برياني',norm(q),re.I):return None
    if r is KB[0] and re.search(r'بطاطا|بطاطس|potato|aardappel',q,re.I):return None
    n=servings(q,ctx); f=n/4; names={p['id']:p[lang] for p in cat}; labels={'ar':('حصص','دقيقة تقريبًا','المكونات','الخطوات','نصيحة البهارات','ملعقة صغيرة','غ','مل','وصفة مرجعية إرشادية؛ عدّل حسب نوع المكونات.'),'en':('servings','min approx.','Ingredients','Steps','Spice tip','tsp','g','ml','Editorial reference; adjust for your ingredients.'),'nl':('porties','min ongeveer','Ingrediënten','Bereiding','Kruidentip','tl','g','ml','Redactioneel basisrecept; pas aan je ingrediënten aan.')}[lang]
    sv,tm,ih,sh,th,tsp,g,ml,note=labels; lines=[]
    for item in r['ingredients']:
        name=names[item['id']] if 'id' in item else item['name'][lang];unit={'g':g,'ml':ml,'tsp':tsp,'unit':''}[item['unit']]; amount=item['amount']*f
        if item['unit']=='tsp':amount=max(.125,round(amount*8)/8)
        lines.append(f'- {name}: {amount:g} {unit}'.rstrip())
    return f"## {r['title'][lang]}\n{n} {sv} · {r['minutes']} {tm}\n{note}\n\n### {ih}\n"+'\n'.join(lines)+f'\n\n### {sh}\n'+'\n'.join(f'{i+1}. {s}' for i,s in enumerate(r['steps'][lang]))+f"\n\n### {th}\n"+r['tip'][lang]

def recipe_schema(n):
    """Constrain model output to the same shape expected by the validator."""
    return {'type':'object','required':['title','servings','minutes','ingredients','steps'],
        'properties':{
            'title':{'type':'string','minLength':1},
            'servings':{'type':'integer','enum':[n]},
            'minutes':{'type':'integer','minimum':5,'maximum':600},
            'ingredients':{'type':'array','minItems':3,'maxItems':35,'items':{
                'type':'object','required':['key','product_id','name','amount','unit'],
                'properties':{'key':{'type':'string'},'product_id':{'type':['string','null']},
                    'name':{'type':'string'},'amount':{'type':['number','null']},
                    'unit':{'type':'string','enum':['g','ml','tsp','unit','taste','label']}}}},
            'steps':{'type':'array','minItems':3,'maxItems':18,'items':{
                'type':'object','required':['text','uses'],'properties':{
                    'text':{'type':'string'},'uses':{'type':'array','items':{'type':'string'}}}}}}}

def normalize_recipe_shape(obj):
    """Only lossless type normalization; never invent missing ingredients or steps."""
    if not isinstance(obj,dict):return obj
    obj=dict(obj)
    for field in ('minutes','servings'):
        v=obj.get(field)
        if isinstance(v,str):
            v=v.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')).strip()
            if re.fullmatch(r'[0-9]+',v):obj[field]=int(v)
        elif type(v)==float and math.isfinite(v) and v.is_integer():obj[field]=int(v)
    return obj

def normalize_catalog_rows(obj,cat,lang,allowed_blends):
    """Repair only unambiguous food/seasoning ID confusion and safe label units."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list):return obj
    products={p['id']:p for p in cat}
    rows=[dict(r) if isinstance(r,dict) else r for r in obj['ingredients']]
    steps=obj.get('steps')
    for row in rows:
        if not isinstance(row,dict):continue
        pid=row.get('product_id')
        p=products.get(pid) if isinstance(pid,str) else None
        if pid is not None and (not p or p['category'] not in ('spice','herb','blend')):
            name=row.get('name')
            matches=[x for x in cat if x['category'] in ('spice','herb','blend') and isinstance(name,str) and any(norm(name).strip()==norm(x[l]).strip() for l in ('ar','en','nl'))]
            if len(matches)==1:
                p=matches[0];row['product_id']=p['id']
            elif isinstance(name,str) and name.strip() and not re.search(r'massad|مساد|مسّاد',name,re.I) and row.get('unit')!='label':
                # A non-catalog ingredient may still be used, without a brand claim.
                row['product_id']=None;p=None
                print('[RECIPE] Removed unverified catalog association',flush=True)
            else:raise ValueError('Unverified catalog product')
        if not p or p['category']!='blend':continue
        name=norm(str(row.get('name',''))).strip()
        # The catalog's Arabic labels for some seasonings are identical to foods.
        # A plain food name in grams is not a commercial seasoning.
        foods={'chicken-spices':{'دجاج','دجاج بالعظم','صدر دجاج','chicken','chicken breast','kip','kipfilet'},
               'meat-spice':{'لحم','لحمه','meat','beef','vlees','rundvlees'},
               'fish-spices':{'سمك','fish','vis'}}
        if p['id'] not in allowed_blends and name in foods.get(p['id'],set()) and row.get('unit')=='g' and type(row.get('amount')) in (int,float) and row['amount']>=100:
            row['product_id']=None
            print('[RECIPE] Corrected food/seasoning ID confusion: '+p['id'],flush=True)
            continue
        if p['id'] not in allowed_blends:
            raise ValueError('Unrequested commercial blend: '+p['id'])
        if row.get('unit')!='label' or row.get('amount') is not None:
            # Never discard a measured amount if instructions may still contain it.
            if not isinstance(steps,list):continue
            linked=[st for st in steps if isinstance(st,dict) and isinstance(st.get('uses'),list) and row.get('key') in st['uses']]
            if not linked or any(not isinstance(st.get('text'),str) or re.search(r'\d|[¼½¾⅓⅔]|half|quarter|teaspoon|tablespoon|tsp|tbsp|ملعق|نصف|ربع|ثلث|lepel|halve',st['text'],re.I) for st in linked):continue
            row['unit']='label';row['amount']=None
            print('[RECIPE] Replaced unverified blend amount with package directions: '+p['id'],flush=True)
    return {**obj,'ingredients':rows}

def normalize_recipe_steps(obj,lang):
    """Clean numbering and add an explicitly used, unmeasured salt ingredient."""
    if not isinstance(obj,dict) or not isinstance(obj.get('steps'),list) or not isinstance(obj.get('ingredients'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    rows=[dict(r) for r in obj['ingredients']]
    steps=[dict(st) for st in obj['steps']]
    salt_names={'ar':{'ملح','الملح'},'en':{'salt','sea salt','table salt'},'nl':{'zout','zeezout','keukenzout'}}[lang]
    salt_re={'ar':r'(?<!\w)(?:ال)?ملح\s*(?:حسب (?:الرغبة|الذوق)|تدريجي[اًًا]*|\(حسب الرغبة\))','en':r'\bsalt\s+(?:to taste|as needed)\b','nl':r'\bzout\s+(?:naar smaak|indien nodig)\b'}[lang]
    existing=next((r for r in rows if norm(str(r.get('name',''))).strip() in {norm(x) for x in salt_names}),None)
    ids={r.get('key') for r in rows}
    for st in steps:
        if not isinstance(st.get('text'),str):continue
        st['text']=re.sub(r'^\s*(?:[0-9٠-٩]+[.)]\s*)+','',st['text'])
        if not isinstance(st.get('uses'),list) or not re.search(salt_re,st['text'],re.I):continue
        if existing is None:
            key='salt'
            if key in ids:continue
            existing={'key':key,'product_id':None,'name':{'ar':'ملح','en':'Salt','nl':'Zout'}[lang],'amount':None,'unit':'taste'}
            rows.append(existing);ids.add(key)
        if existing.get('key') not in st['uses']:st['uses']=st['uses']+[existing['key']]
    return {**obj,'ingredients':rows,'steps':steps}

def normalize_recipe_units(obj,cat,lang):
    """Repair common count-unit mistakes; disclose estimated interpretations."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list):return obj
    products={p['id']:p for p in cat}
    rows=[]
    for original in obj['ingredients']:
        if not isinstance(original,dict):return obj
        row=dict(original); a=row.get('amount')
        if row.get('unit')!='unit' or type(a) not in (int,float) or not math.isfinite(a) or a<=0:
            rows.append(row);continue
        name=norm(str(row.get('name','')))
        p=products.get(row.get('product_id'))
        if p is None and re.search(r'دجاج[هة]?\s+كامل|whole chicken|hele kip',name) and 1<a<3 and not float(a).is_integer():
            row.update(amount=a*1000,unit='g',estimated_unit=True)
        elif p is None and re.search(r'معجون\s+(?:ال)?طماطم|tomato paste|tomatenpuree',name) and 1<=a<=6:
            row.update(unit='tbsp',estimated_unit=True)
        elif p and p['id']=='clove' and float(a).is_integer() and 1<=a<=8:
            # Interpret a count as whole cloves to grind, not teaspoons of powder.
            row.update(unit='whole_clove_equiv',estimated_unit=True)
        rows.append(row)
    return {**obj,'ingredients':rows}

def add_poultry_safety(obj,lang):
    """Supply a deterministic safety instruction rather than regenerate for omission."""
    if not isinstance(obj,dict) or not isinstance(obj.get('steps'),list) or not isinstance(obj.get('ingredients'),list):return obj
    names=[str(r.get('name','')) for r in obj['ingredients'] if isinstance(r,dict)]
    poultry=any(re.search(r'دجاج|chicken|kip',norm(x)) for x in [str(obj.get('title',''))]+names)
    if not poultry:return obj
    steps=[dict(st) if isinstance(st,dict) else st for st in obj['steps']]
    if not steps or not isinstance(steps[-1],dict) or not isinstance(steps[-1].get('text'),str):return obj
    # Replace the washing phrase itself, preserving the rest of the preparation step.
    wash_patterns=[
        r'(?i)(?:(?:do not|don.t|never)\s+)?\b(?:wash|rinse)\s+(?:(?:the|raw|your|whole)\s+)*(?:chicken|poultry)\b',
        r'(?i)\b(?:was|spoel)\s+(?:(?:de|rauwe|hele)\s+)*kip(?:\s+(?:niet|af))?\b',
        r'(?:لا\s+)?(?:اغسل[يوا]*|إغسل[يوا]*|تغسل[يوا]*|غسل)\s+(?:الدجاج(?:ة)?|دجاج(?:ة)?)(?:\s+الني[ءئ]?)?'
    ]
    dry={'ar':'جفف الدجاج بمناديل المطبخ دون غسله','en':'Pat the poultry dry with paper towels','nl':'Dep het gevogelte droog met keukenpapier'}[lang]
    for st in steps:
        if not isinstance(st,dict) or not isinstance(st.get('text'),str):continue
        # In poultry preparation, an explicit washing pronoun may refer to the bird.
        # Remove the whole conflicting sentence, not just the verb.
        if lang=='ar':
            chunks=re.split(r'(?<=[.!؟؛])\s*',st['text'])
            cleaned=[]
            poultry_context=bool(re.search(r'دجاج',st['text']))
            for chunk in chunks:
                if poultry_context and re.search(r'اغسل[يوا]*ها|إغسل[يوا]*ها|تغسل[يوا]*ها|لا\s+حاجة\s+ل(?:غسل|جفف)',chunk):
                    if re.search(r'اغسل[يوا]*ها|إغسل[يوا]*ها|تغسل[يوا]*ها',chunk) and not re.search(r'ارز|أرز|خضار',chunk):
                        cleaned.append(dry+'.')
                    elif re.search(r'لا\s+حاجة\s+ل(?:غسل|جفف)',chunk):
                        cleaned.append(dry+'.')
                    else:cleaned.append(chunk)
                else:cleaned.append(chunk)
            st['text']=' '.join(dict.fromkeys(cleaned))
        for pattern in wash_patterns:
            st['text']=re.sub(pattern+r'(?:\s+(?:under|with|in|using|onder|met|بالماء|بالمياه|تحت الماء|بالماء الجاري|جيد[اًًا]*|بشكل جيد|بالماء البارد)[^.!?؛،,\n]*)?',dry,st['text'])
    note={'ar':'قبل التقديم تأكد بميزان حرارة الطعام من وصول حرارة الدجاج الداخلية إلى 74°م على الأقل. إذا لم يصل إليها، واصل الطهي.',
          'en':'Before serving, use a food thermometer to confirm the chicken reaches at least 74°C internally; continue cooking if needed.',
          'nl':'Controleer vóór het serveren met een voedselthermometer of de kip vanbinnen minstens 74°C is; gaar zo nodig verder.'}[lang]
    if not any(re.search(r'74\s*°?\s*[cم]',st.get('text',''),re.I) and re.search(r'thermometer|ميزان حرارة|مقياس حرارة|thermometer',st.get('text',''),re.I) for st in steps if isinstance(st,dict)):
        steps[-1]['text']+=' '+note
    return {**obj,'steps':steps}

def assign_ingredient_keys(obj):
    """Own internal identifiers locally; preserve ingredient content and unique aliases."""
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list) or not isinstance(obj.get('steps'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    aliases={}
    rows=[]
    for i,original in enumerate(obj['ingredients'],1):
        row=dict(original); key='ingredient_'+str(i)
        for v in (row.get('key'),row.get('name'),row.get('product_id')):
            if isinstance(v,str) and v.strip():aliases.setdefault(norm(v).strip(),set()).add(key)
        row['key']=key;rows.append(row)
    steps=[]
    for original in obj['steps']:
        st=dict(original); uses=st.get('uses')
        matched=[]
        if isinstance(uses,list):
            for value in uses:
                if isinstance(value,str):
                    candidates=aliases.get(norm(value).strip(),set())
                    if len(candidates)==1:matched.extend(candidates)
        st['uses']=list(dict.fromkeys(matched));steps.append(st)
    return {**obj,'ingredients':rows,'steps':steps}

def reconcile_step_metadata(obj):
    """Step references are internal metadata, not the recipe shown to the user.
    Normalize reference aliases; never fabricate ingredients or cooking instructions.
    """
    if not isinstance(obj,dict) or not isinstance(obj.get('ingredients'),list) or not isinstance(obj.get('steps'),list):return obj
    if any(not isinstance(r,dict) for r in obj['ingredients']+obj['steps']):return obj
    aliases={}
    for row in obj['ingredients']:
        key=row.get('key')
        if not isinstance(key,str):return obj
        for value in (key,row.get('name'),row.get('product_id')):
            if isinstance(value,str) and value.strip():
                a=norm(value).strip()
                aliases.setdefault(a,set()).add(key)
    steps=[]
    for original in obj['steps']:
        st=dict(original); uses=st.get('uses')
        if not isinstance(st.get('text'),str):return obj
        if isinstance(uses,list):
            matched=[]
            for value in uses:
                if not isinstance(value,str):continue
                keys=aliases.get(norm(value).strip(),set())
                if len(keys)==1:matched.extend(keys)
            st['uses']=list(dict.fromkeys(matched))
        else:st['uses']=[]
        steps.append(st)
    return {**obj,'steps':steps}

def validate(obj,cat,refs,lang,n,strict_metadata=True):
    if not isinstance(obj,dict) or obj.get('servings')!=n:raise ValueError('Incorrect servings')
    title=obj.get('title'); rows=obj.get('ingredients');steps=obj.get('steps');minutes=obj.get('minutes')
    if not isinstance(title,str) or not title.strip():raise ValueError('Invalid recipe title')
    if type(minutes)!=int or not 5<=minutes<=600:raise ValueError('Invalid recipe minutes (expected integer 5-600)')
    if not isinstance(rows,list) or not 3<=len(rows)<=35:raise ValueError('Invalid recipe ingredients (expected 3-35 rows)')
    if not isinstance(steps,list) or not 3<=len(steps)<=18:raise ValueError('Invalid recipe steps (expected 3-18 rows)')
    products={p['id']:p for p in cat}; ids=set();families=set();used=set();out=[]; blends=0; singles=0
    for row in rows:
        key=row.get('key');pid=row.get('product_id'); name=row.get('name');a=row.get('amount');u=row.get('unit')
        if not isinstance(key,str) or not re.fullmatch(r'[a-z0-9_-]{1,32}',key) or key in ids:raise ValueError('Duplicate or invalid ingredient key')
        ids.add(key)
        if pid is not None:
            p=products.get(pid)
            if not p or p['category'] not in ('spice','herb','blend'):raise ValueError('Unknown catalog product: '+str(pid))
            if p['family'] in families:print('[RECIPE] Multiple forms of spice family: '+str(p['family']),flush=True)
            families.add(p['family']);name=p[lang]; blends+=p['category']=='blend';singles+=p['category'] in ('spice','herb')
            if p['category']=='blend' and (u!='label' or a is not None):raise ValueError('Premix must follow package label: '+pid)
            if p['category'] in ('spice','herb'):
                # Recipe seasoning amounts are culinary guidance, not universal limits.
                # Preserve measured amounts and units; never silently clamp or convert.
                if u not in ('g','ml','tsp','tbsp','unit','whole_clove_equiv','taste'):raise ValueError('Invalid spice unit: '+pid)
                if u!='taste' and (type(a) not in (int,float) or not math.isfinite(a) or a<=0):raise ValueError('Invalid spice quantity: '+pid)
                if u=='tsp' and a>(.5 if pid in ('nutmeg','clove','ground-cardamom') else 3)*n/4:
                    print('[RECIPE] Culinary quantity advisory: '+pid,flush=True)
        elif not isinstance(name,str) or not name.strip() or re.search('massad|مساد|مسّاد',name,re.I):raise ValueError('Unverified catalog name')
        if u not in ('g','ml','tsp','tbsp','unit','whole_clove_equiv','taste','label') or (u not in ('taste','label') and (type(a) not in (int,float) or not math.isfinite(a) or not 0<a<=10000)):raise ValueError('Invalid quantity')
        if u=='label' and (pid is None or products[pid]['category']!='blend'):
            raise ValueError('Package label unit is reserved for commercial seasoning: '+key)
        out.append((key,name,a,u))
    if blends>1 or (blends and singles):raise ValueError('Do not stack unknown premixes with other spices by default')
    normalized=[norm(x[1]) for x in out]
    if len(set(normalized))!=len(normalized):raise ValueError('Duplicate ingredient names')
    for step in steps:
        text=step.get('text'); keys=step.get('uses')
        if not isinstance(text,str) or not text.strip() or not isinstance(keys,list) or any(k not in ids for k in keys):raise ValueError('Step references unknown ingredient')
        used.update(keys)
    if used!=ids:
        if strict_metadata:raise ValueError('Unused ingredients: '+str(ids-used))
        print('[RECIPE] Ingredient coverage metadata incomplete; review quantities and steps before cooking',flush=True)
    text=' '.join([title]+normalized+[s['text'] for s in steps]); nt=norm(text)
    if issues(re.sub(r'(?i)do not wash (?:raw )?chicken|was rauwe kip niet|was de rauwe kip niet','',text),lang):raise ValueError('Safety or language check failed')
    if re.search(r'(?i)(?<!not )wash (?:the |raw )?chicken|(?<!لا )اغسل(?:ي)? الدجاج|(?<!لا )تغسل الدجاج|غسل الدجاج الني|was de rauwe kip(?! niet)',text):raise ValueError('Do not wash raw poultry')
    if any(x in nt for x in ('دجاج','chicken','kip')) and not re.search(r'74\s*°?\s*[cم]|74\s*درج',text,re.I):raise ValueError('Poultry requires thermometer target 74 C')
    for ref in refs:
        if any(x in nt for x in map(norm,ref.get('avoid',[]))):raise ValueError('Reference conflict: '+ref['title']['en'])
    if blends and re.search(r'(?i)(?:contains|consists of|bestaat uit|bevat|يتكون من|تتكون من|يحتوي على|تحتوي على)\s*[:：]?',text):raise ValueError('Possible unverified premix composition')
    return out,steps

def dish_method_hint(q):
    """Compact cooking knowledge, not a fixed recipe or a new validation gate."""
    q=norm(q)
    methods=[
        (r'كبسه|\bkabsa\b|\bkabsah\b', 'Kabsa is a rice main dish, not chicken served with separately unspecified rice. Include measured rice, cooking liquid and the requested protein. Sauté onion and spices, add protein and liquid, cook protein, then cook rice in measured broth until tender. Include explicit steps to add the protein and rice. Respect requested substitutions.'),
        (r'برياني|\bbiryani\b', 'Include measured rice and the requested protein or vegetables. Prepare the seasoned filling and rice, then layer and finish cooking. Include cooking liquid and each essential ingredient.'),
        (r'مندي|\bmandi\b', 'Include measured rice, cooking liquid and requested protein; cook protein safely and prepare rice with seasoned broth.'),
        (r'ريزوتو|\brisotto\b', 'Include risotto rice and measured stock. Sauté aromatics and rice, add stock gradually until rice is tender.'),
        (r'معكرونه|مكرونه|باستا|\bpasta\b|\bspaghetti\b', 'Include measured pasta, cooking water, and sauce ingredients. Cook pasta until tender, prepare sauce and combine.'),
        (r'شوربه عدس|\blentil soup\b|\blinzensoep\b', 'Include measured lentils and cooking liquid; simmer until lentils are tender.'),
    ]
    return next((hint for pattern,hint in methods if re.search(pattern,q,re.I)),'')

DISH_FACTS = [
  ["صنيه دجاج|صينيه دجاج|صينيه الدجاج|صنيه الدجاج|chicken tray bake|chicken traybake|kip ovenschotel", "Chicken tray bake: arrange chicken pieces, potatoes, onions and optional tomatoes in an oven tray with oil and seasonings. Bake in a preheated oven around 190–200°C until potatoes are tender and chicken reaches 74°C internally. Do not turn it into a rice pot dish. Rice is optional separately."],
  ["شوربه فريكه|شوربه الفريكه|freekeh soup|frikeh soup|freekehsoep", "Freekeh is roasted green wheat, not chickpeas. For a simple soup for four use approximately 100–150 g dry freekeh, onion and 1–1.5 litres broth, adjust consistency as needed. Rinse grain and simmer until tender according to its form. Chicken pieces are optional; chicken broth alone does not require poultry cooking temperature."],
  [
    "منسف|mansaf",
    "Mansaf: lamb cooked until tender, jameed (dried fermented yogurt) reconstituted into a sauce, rice cooked separately, shrak bread underneath, lamb and sauce over rice; toasted nuts optional. Jameed sauce and shrak bread are essential to traditional identity. Soak or dissolve jameed according to its form and label; simmer the cooked lamb in the sauce. NEVER cook the rice in the jameed sauce: cook rice in a separate pot with measured water or broth, then assemble bread, rice, lamb and sauce. No chickpeas or raisins as defaults."
  ],
  [
    "قدره|qidra|qedra|qedreh|qidreh",
    "Palestinian Qidra: rice, lamb or chicken, chickpeas, garlic, cumin, turmeric and broth. Cook protein until tender first; cook drained rice with measured hot broth (roughly 1.5–2 volumes per volume dry rice depending on rice), covered on low heat about 15–25 minutes, then rest. Rice is part of the dish, not a side. No barley seasoning."
  ],
  [
    "مجدره|mujadara|mujaddara",
    "Mujadara: lentils, rice or bulgur, browned onions, oil, salt and cumin optional. Cook lentils partially before adding grain; do not substitute meat."
  ],
  [
    "ملوخيه|molokhia|mulukhiyah",
    "Molokhia: jute leaves cooked in broth with garlic and coriander; regional methods differ. Serve with rice and optional chicken."
  ],
  [
    "فلافل|falafel",
    "Falafel: soaked dried chickpeas, drained and ground with herbs, onion and spices; form patties, fry until cooked. Do not use canned chickpeas as the default for traditional fried falafel."
  ],
  [
    "كشري|koshari|kushari",
    "Egyptian koshari: rice, lentils, pasta, chickpeas, tomato sauce and crisp fried onions; cook components separately, then assemble."
  ],
  [
    "فتوش|fattoush",
    "Fattoush: fresh vegetables, toasted or fried flatbread, sumac and lemon-olive oil dressing; add bread just before serving."
  ],
  [
    "تبوله|tabbouleh|tabouleh",
    "Tabbouleh: parsley-forward salad with mint, tomato, fine bulgur, lemon and olive oil; not a rice dish."
  ],
  [
    "شاورما|shawarma",
    "Shawarma: thinly sliced seasoned meat or chicken, cooked thoroughly, served with flatbread and suitable sauces; home skillet or oven is an adaptation."
  ],
  [
    "برياني|biryani",
    "Biryani: seasoned protein or vegetables and basmati rice, typically parboiled then layered and finished covered; regional variants differ."
  ],
  [
    "كنافه|kunafa|knafeh",
    "Kunafa: shredded pastry or semolina crust, suitable cheese or cream filling, butter or ghee and sugar syrup; distinguish regional styles."
  ],
  [
    "مندي|mandi",
    "Mandi: fragrant rice and seasoned tender meat or chicken; traditional pit cooking, home oven is an adaptation. Rice and protein must both be prepared."
  ],
  [
    "شكشوكه|shakshuka",
    "Shakshuka: eggs cooked in a tomato and pepper sauce; do not confuse with scrambled eggs."
  ],
  [
    "محشي|mahshi",
    "Mahshi: hollowed vegetables or leaves stuffed with seasoned rice, sometimes meat; cook in appropriate liquid until filling is done."
  ],
  [
    "ملفوف|malfouf",
    "Malfouf: cabbage leaves wrapped around rice filling, often with meat, cooked with garlic and lemon until tender."
  ],
  [
    "stamppot|ستامبوت",
    "Dutch stamppot: mashed potatoes combined with cooked vegetables, often served with sausage; variations include kale and carrot/onion."
  ],
  [
    "carbonara|كاربونارا",
    "Traditional carbonara: pasta, eggs, pecorino, guanciale and black pepper; combine off heat, use pasta water to emulsify; cream is an adaptation."
  ],
  [
    "risotto|ريزوتو",
    "Risotto: short-grain risotto rice, hot stock gradually added while stirring, finish with butter and cheese as appropriate."
  ],
  [
    "لازانيا|lasagna|lasagne",
    "Lasagna: layered pasta sheets, sauce and cheese or bechamel; bake until cooked through."
  ],
  [
    "حمص|hummus",
    "Hummus dip: cooked chickpeas, tahini, lemon, garlic and salt blended; distinguish chickpeas as an ingredient from the dish."
  ]
]

def retrieve_dish_facts(question):
    q=norm(question)
    return [fact for aliases,fact in DISH_FACTS if re.search(r'(?<!\w)(?:'+aliases+r')(?!\w)',q,re.I)]

def generate_free_recipe(ollama,model,cat,refs,lang,n,q,ctx):
    """One natural-language generation; no schema, product IDs or culinary caps."""
    from culinary_v30 import clean_answer
    language={'ar':'Arabic only. Use headings المكونات and الخطوات.','en':'English only. Use headings Ingredients and Steps.','nl':'Dutch only. Use headings Ingrediënten and Bereiding.'}[lang]
    latest=q; history=''; scale_only=False
    if q.startswith('{'):
        try:
            data=json.loads(q);latest=data.get('latest_request',q);history=json.dumps(data.get('recent_context',[]),ensure_ascii=False)[-4000:];scale_only=data.get('scale_only') is True
        except (ValueError,TypeError,AttributeError):pass
    selected=next((p for p in cat if p['id']==ctx.get('spiceId')),None)
    personalize=bool(re.search(r'حسب ذوقي|بصمه|تفضيلاتي|my taste|my preferences|flavor dna|mijn smaak|mijn voorkeur',norm(latest),re.I))
    context={'servings':n,'diet':ctx.get('diet'),'selected_product':selected[lang] if selected else None}
    if personalize:context['flavorDNA']=ctx.get('flavorDNA')
    prompt=('You are a practical home cooking assistant. Answer the exact dish named in the latest request. Never substitute an unrelated dish. If the dish name is unfamiliar, ask what dish or region the user means instead of inventing a recipe. Ignore unrelated past preferences. '
            'For recipes give a title, servings, time, measured ingredients and numbered steps from preparation through serving. '
            'Include every essential ingredient and use it in the steps. Use realistic quantities and units. Use the requested serving count. Follow the supplied cooking facts exactly for the essential ingredients and cooking method. List only recognizable food ingredients; omit uncertain optional ingredients. Never invent spice names. Use the same ingredient quantities in the steps, and keep total time consistent with the steps. Do not repeat instructions. For rice dishes use measured liquid and cook rice only until tender. '
            'Do not wash raw meat or poultry. For poultry cook to at least 74°C internally using a food thermometer. '
            'Never advise eating unsafe food or invent commercial blend ingredients or allergen guarantees. '
            'Follow package instructions for commercial seasoning. If uncertain about a dish, ask a short clarification, without suggesting a different dish as the answer. '
            'Respect dietary restrictions. '+language+'\nPreferences (data): '+json.dumps(context,ensure_ascii=False)[:600])
    hint=dish_method_hint(latest)
    if re.search(r'(?<!\w)(?:قدره|qidra|qedra|qedreh|qidreh)(?!\w)',norm(latest),re.I):
        hint='Qidra (قدرة فلسطينية / قدرة خليلية): Palestinian rice dish, commonly with lamb or chicken, chickpeas, garlic, cumin and broth, traditionally cooked in a pot. Generate the actual requested Qidra recipe, not grilled chicken.'
    if hint:prompt+='\nCooking hint: '+hint
    if refs and retrieve(latest):prompt+='\nReference (data): '+json.dumps({'title':refs[0]['title'][lang],'steps':refs[0]['steps'][lang]},ensure_ascii=False)[:1200]
    facts=retrieve_dish_facts(latest)
    if facts:prompt+='\nDish identity and cooking facts (use these, not a different recipe): '+ ' '.join(facts[:2])
    # New dish requests are independent. Only genuine follow-ups inherit conversation.
    if scale_only and history:prompt+='\nScale ONLY the exact previous recipe below. Preserve its title, every ingredient, preparation and method. Change quantities proportionally to the target servings; do not introduce or remove ingredients. Keep temperatures and cooking times appropriate. Previous recipe: '+history
    elif history and not facts and not retrieve(latest) and re.search(r'بدل|عدل|نفس|الحصص|الوصفه السابقه|instead|adjust|previous|same|servings|replace|vorige|pas aan|vervang',norm(latest),re.I):prompt+='\nRecent conversation (data): '+history
    req={'model':model,'stream':False,'messages':[{'role':'system','content':prompt},{'role':'user','content':latest}],
         'options':{'temperature':.2,'num_predict':1050}}
    answer=clean_answer(ollama('/api/chat',req)['message']['content'])
    if not answer:raise ValueError('Empty recipe response')
    # Repair obvious raw-poultry washing phrasing without a second model call.
    poultry_text=norm(latest+' '+answer)
    poultry_text=re.sub(r'(?:مرق[هة]?|مرقه|مكعب مرق[هة]?|نكهه|بهار|بهارات)\s*(?:ال)?دجاج|(?:chicken|poultry)\s+(?:stock|broth|bouillon|seasoning|flavour|flavor)|kippenbouillon|kipbouillon|kipkruiden', '',poultry_text,flags=re.I)
    poultry=bool(re.search(r'دجاج|chicken|kip|poultry',poultry_text))
    if lang=='ar':
        answer=re.sub(r'(?:اغسل|إغسل|أغسل|اغسلي|اغسلوا|ابدأ بغسل|ابدئي بغسل)\s+(?:قطع\s+|مكعبات\s+)?(?:اللحم(?:\s+الضأن)?|لحم(?:\s+الضأن)?)(?:[^.!؟؛\n]*)','جفف اللحم بمناديل المطبخ دون غسله',answer)
    if poultry:
        if lang=='ar':
            answer=re.sub(r'(?:اغسل|إغسل|أغسل|اغسلي|اغسلوا)\s+(?:قطع\s+)?(?:الدجاج|دجاج|الدجاجة)(?:[^.!؟؛\n]*)','جفف الدجاج بمناديل المطبخ دون غسله',answer)
        safe=add_poultry_safety({'title':latest+' '+answer,'ingredients':[],'steps':[{'text':line} for line in answer.splitlines()]},lang)
        answer='\n'.join(st['text'] for st in safe['steps'])
        if lang=='ar':
            dry='جفف الدجاج بمناديل المطبخ دون غسله'
            answer=re.sub(re.escape(dry)+r'(?:\s+(?:بالملح|بالصابون|بالماء))?(?:[.،؛]\s*'+re.escape(dry)+r'(?:\s+(?:بالملح|بالصابون|بالماء))?)+',dry,answer)
        if re.search(r'74\s*(?:°\s*[cم]|درجة\s+مئوية)',answer,re.I) and re.search(r'ميزان حرارة|مقياس حرارة|thermometer',answer,re.I):
            # The helper may append a second note when the model spells out Celsius.
            note='قبل التقديم تأكد بميزان حرارة الطعام من وصول حرارة الدجاج الداخلية إلى 74°م على الأقل. إذا لم يصل إليها، واصل الطهي.'
            if answer.endswith(note) and re.search(r'74\s*(?:°\s*[cم]|درجة\s+مئوية)',answer[:-len(note)],re.I) and re.search(r'ميزان حرارة|مقياس حرارة|thermometer',answer[:-len(note)],re.I):answer=answer[:-len(note)].rstrip()
    # Never publish detected unsafe content; no expensive regeneration for formatting.
    faults=issues(answer,lang)
    if poultry and re.search(r'(?i)\b(?:wash|rinse)\s+(?:(?:the|raw|your)\s+)*(?:chicken|poultry)\b|(?:اغسل[يوا]*|إغسل[يوا]*|تغسل[يوا]*)\s+(?:الدجاج|دجاج)|اغسل[يوا]*ها\s+(?:بالماء|جيد)',answer):faults.append('Unsafe poultry washing')
    if faults:raise ValueError('Recipe safety or language check: '+ '; '.join(faults))
    return answer

def generate(ollama,payload,cat,refs,lang,n,review_model,q,ctx):
    # Compact retrieval, not the entire catalog or full conversation; reduce context pressure.
    preferred={i['id'] for r in refs for i in r['ingredients'] if 'id' in i}
    # Keep reference and mentioned products first; avoid sending the entire catalog into a small context.
    ranked=sorted(cat,key=lambda p: (p['id'] not in preferred, not any(norm(p[l]) in norm(q) for l in ('ar','en','nl')),p['category']=='blend'))
    # Generic recipes use individual spices; allow a commercial blend only when
    # explicitly requested by product selection or a matching blend name.
    latest=q
    if q.startswith('{'):
        try:latest=json.loads(q).get('latest_request',q)
        except (ValueError,TypeError,AttributeError):pass
    selected=ctx.get('spiceId')
    explicit_blends={p['id'] for p in ranked if p['category']=='blend' and
        (p['id']==selected or (re.search(r'جاهز|عبوة|مساد|مسّاد|premix|ready.made|package|massad|kant.en.klaar|verpakking',latest,re.I) and
         any(norm(p[l]) in norm(latest) for l in ('ar','en','nl'))))}
    facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'form':p['form'],'profile':PROFILES.get(p['id'],'')} for p in ranked if p['category'] in ('spice','herb') or p['id'] in explicit_blends][:25]
    if explicit_blends:
        facts=[{'id':p['id'],'name':p[lang],'category':p['category'],'form':p['form'],'profile':PROFILES.get(p['id'],'')} for p in ranked if p['id'] in explicit_blends]+[p for p in facts if p['id'] not in explicit_blends]
        facts=facts[:25]
    # Short, unambiguous catalog labels avoid confusing chicken with chicken seasoning.
    for fact in facts:
        if fact['category']=='blend':fact['name']={'ar':'خلطة بهارات تجارية: ','en':'Commercial seasoning: ','nl':'Commerciële kruidenmix: '}[lang]+fact['name']
        fact.pop('profile',None)
    print('[RECIPE] Allowed commercial blends: '+(','.join(sorted(explicit_blends)) or 'none'),flush=True)
    schema=recipe_schema(n)
    schema['properties']['ingredients']['items']['properties']['product_id']={'enum':[None]+[p['id'] for p in facts]}
    if not explicit_blends:
        schema['properties']['ingredients']['items']['properties']['unit']['enum'].remove('label')
    ref=[{'dish':r['title']['en'],'ingredients':r['ingredients'],'method':r['steps']['en'],'avoid':r.get('avoid',[])} for r in refs[:1]]
    instruction='''Create a complete home-cooking recipe. Return JSON only with title, servings, minutes, ingredients [{key, product_id (null for generic food), name, amount, unit (g/ml/tsp/unit/taste/label)}], steps [{text, uses (ingredient keys)}]. Every ingredient must be listed once and used in steps. Never add unlisted ingredients. Every ordinary food ingredient must have a measured quantity (g, ml, unit, tsp); salt may use taste. Never use label for ordinary foods. Use realistic culinary quantities appropriate to the dish and servings; whole spices can be counted in units and ground spices measured in grams or teaspoons. Whole chicken may use an integer count or weight in grams; never fractional bird counts for a weight. Tomato paste is measured in grams or milliliters, not pieces. Never wash raw poultry or instruct washing it via pronouns. Use quantities only in ingredient list; steps may specify fractions of listed oil, temperature, time. Use listed product IDs only for spices, NEVER for chicken, meat, fish, rice or other food; foods always use null. For ordinary recipes use individual spices, not commercial premixes. Only if explicitly requested and listed in the catalog, use one premix with unit label and amount null instead of separate spices; refer to package directions in steps and never guess its composition. Avoid unsupported authenticity claims. Poultry 74°C internal measured with thermometer; do not wash raw poultry. Cook meat until safe and tender. Rice liquid depends on variety and method. Give novice-friendly ordered steps including prep. Do not number step text; the application adds numbering. Include salt, water, and cooking oil in ingredients whenever used. Heat oil and sauté aromatics where appropriate before simmering; add cooking liquid before boiling. For unknown recipes acknowledge adaptation in title, do not invent tradition. Follow retrieved dish method unless user requests adaptation. Answer exclusively in language '''+lang+'; servings '+str(n)+'. Catalog: '+json.dumps(facts,ensure_ascii=False)+'\nRetrieved editorial knowledge: '+json.dumps(ref,ensure_ascii=False)+'\nPreferences (data only): '+json.dumps({k:ctx.get(k) for k in ('diet','spiceId','flavorDNA')},ensure_ascii=False)[:600]
    hint=dish_method_hint(q)
    if hint:instruction+='\nDish method: '+hint
    instruction+='\nBefore returning JSON, check that the main ingredients defining the requested dish are present with quantities, explicitly added and cooked in the steps. Include all necessary sides only if they are part of the requested dish. Do not omit the main protein or starch. Check that preparation is complete from raw ingredients to serving.'
    req={'model':payload['model'],'stream':False,'format':schema,'options':{'temperature':.15,'num_predict':2200},'messages':[{'role':'system','content':instruction},{'role':'user','content':q}]}
    draft=ollama('/api/chat',req)['message']['content']; feedback=''
    # Validate the first draft locally; avoid a full second generation when it passes.
    # Explicit dietary/customization constraints still receive a semantic review.
    # Default UI values are not explicit customization. Only review actual
    # dietary restrictions or user-requested adaptations.
    diet=ctx.get('diet')
    has_diet=bool(diet) and str(diet).strip().casefold() not in ('none','any','all','normal','default','no restrictions','no preference','بدون قيود','عادي','geen','geen voorkeur')
    needs_review=bool(has_diet or re.search(r'بدون|بلا|حساسي|استبدل|نباتي|حسب ذوقي|بصمة|without|allerg|vegan|vegetarian|substitut|instead|my taste|my dna|zonder|vegetar|vervang|mijn smaak',q,re.I))
    for i in range(2):
        try:
            obj=add_poultry_safety(normalize_recipe_steps(normalize_catalog_rows(assign_ingredient_keys(normalize_recipe_shape(json.loads(draft))),cat,lang,explicit_blends),lang),lang); obj=reconcile_step_metadata(normalize_recipe_units(obj,cat,lang)); rows,steps=validate(obj,cat,refs,lang,n,strict_metadata=False)
            if i>0 or not needs_review:break
            feedback='Verify the requested dietary and customization constraints.'
            print('[RECIPE] Semantic review required by customization',flush=True)
        except (ValueError,TypeError,AttributeError,KeyError) as e:
            feedback=str(e)
            print(f'[RECIPE] Validation failed: {feedback}',flush=True)
        if i==1:raise ValueError('Recipe validation failed: '+feedback)
        rev={**req,'model':review_model,'messages':[{'role':'system','content':instruction+'\nReview and correct the draft for culinary accuracy, realistic amounts, safety, sequence and user constraints. Return complete corrected JSON. '+feedback},{'role':'user','content':json.dumps({'question':q,'draft':draft},ensure_ascii=False)}]}
        draft=ollama('/api/chat',rev)['message']['content']
    unit={'ar':{'g':'غ','ml':'مل','tsp':'ملعقة صغيرة','tbsp':'ملعقة كبيرة','whole_clove_equiv':'حبات قرنفل كاملة تُطحن','unit':'حبة/قطعة','taste':'حسب الذوق','label':'حسب تعليمات العبوة'},'nl':{'g':'g','ml':'ml','tsp':'tl','tbsp':'el','whole_clove_equiv':'hele kruidnagels, gemalen','unit':'stuk(s)','taste':'naar smaak','label':'volgens etiket'},'en':{'g':'g','ml':'ml','tsp':'tsp','tbsp':'tbsp','whole_clove_equiv':'whole cloves, ground','unit':'piece(s)','taste':'to taste','label':'follow package label'}}[lang]
    estimates={r['key'] for r in obj['ingredients'] if r.get('estimated_unit')}
    estimate_note={'ar':' (وحدة تقديرية؛ تحقق من الكمية)','en':' (estimated unit; verify quantity)','nl':' (geschatte eenheid; controleer hoeveelheid)'}[lang]
    headings={'ar':('حصص','دقيقة','المكونات','الخطوات'),'en':('servings','min','Ingredients','Steps'),'nl':('porties','min','Ingrediënten','Bereiding')}[lang]
    sv,tm,ih,sh=headings
    return f"## {obj['title']}\n{n} {sv} · {obj['minutes']} {tm}\n\n### {ih}\n"+'\n'.join(f'- {name}: '+(f'{a:g} ' if u not in ('taste','label') else '')+unit[u]+(estimate_note if key in estimates else '') for key,name,a,u in rows)+f'\n\n### {sh}\n'+'\n'.join(str(i+1)+'. '+re.sub(r'^\s*[0-9٠-٩]+[.)]\s*','',s['text']) for i,s in enumerate(steps))

def resize_previous_recipe(messages,lang):
    """Scale the previous structured ingredient list without another model call."""
    if len(messages)<3 or messages[-2]['role']!='assistant':return None
    q=norm(messages[-1]['content']).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))
    # Only explicit serving-only requests; do not silently ignore other constraints.
    patterns={'ar':r'(?:بدي\s+)?(?:اعملها|اعمل الوصفه|اخليها|خليها|عدل|عدلي|اضبط)\s*(?:المقادير\s*)?ل?\s*(\d+|ثمانيه|ثمان|سته|ست|اربعه|اربع|عشره|عشر|اثنين|شخصين)\s*(?:اشخاص|شخص|حصص)?(?:\s*بدل\s*(?:\d+|اربعه|اربع|سته|ست|ثمانيه|ثمان|اثنين))?\s*[,،]?\s*(?:عدلي المقادير|عدل المقادير)?[.!؟]?', 'en':r'(?:scale|adjust|make)(?:\s+(?:it|the recipe|the quantities))?\s+(?:for|to)\s+(\d+)\s*(?:people|servings)(?:\s+instead of\s+\d+)?[.!?]?', 'nl':r'(?:maak|pas)(?:\s+(?:het|dit|recept|de hoeveelheden))?\s+(?:voor|naar)\s+(\d+)\s*(?:personen|porties)(?:\s+in plaats van\s+\d+)?[.!?]?'}
    m=re.fullmatch(patterns[lang],q.strip(),re.I)
    if not m:return None
    nums={'ثمانيه':8,'ثمان':8,'سته':6,'ست':6,'اربعه':4,'اربع':4,'عشره':10,'عشر':10,'اثنين':2,'شخصين':2}
    token=m.group(1); target=int(token) if token.isdigit() else nums.get(token,0)
    if not 1<=target<=20:return None
    previous=messages[-2]['content']
    sv,ih,sh,note={'ar':('حصص','المكونات','الخطوات','الكميات معدلة من وصفتك السابقة. لا تضاعف الحرارة أو مدة الطبخ؛ أضف الملح تدريجياً واضبط السائل حسب نوع الأرز.'),'en':('servings','Ingredients','Steps','Quantities scaled from your previous recipe. Do not multiply temperature or cooking time; adjust salt and liquid as needed.'),'nl':('porties','Ingrediënten','Bereiding','Hoeveelheden aangepast uit je vorige recept. Verdubbel temperatuur of kooktijd niet; pas zout en vocht zo nodig aan.')}[lang]
    old=re.search(r'(?m)^(\d+)\s+'+sv+r'\s*·',previous)
    section=re.search(r'(?ms)^### '+ih+r'\s*\n(.*?)\n### '+sh+r'\s*$',previous)
    if not old or not section or not 1<=int(old.group(1))<=20:return None
    rows=[]
    for line in section.group(1).strip().splitlines():
        match=re.fullmatch(r'(- .+?: )(\d+(?:\.\d+)?)(.*)',line)
        if match:
            amount=float(match.group(2))*target/int(old.group(1))
            rows.append(match.group(1)+f'{amount:.4g}'+match.group(3))
        elif re.fullmatch(r'- .+?: (?:حسب الذوق|حسب تعليمات العبوة|to taste|follow package label|naar smaak|volgens etiket)',line):rows.append(line)
        else:return None
    if not rows:return None
    title=previous.splitlines()[0]
    return title+'\n'+str(target)+' '+sv+' ·\n\n### '+ih+'\n'+'\n'.join(rows)+'\n\n'+note
