"""Persistent public culinary cache; private requests never enter this store."""
import hashlib,json,math,re,sqlite3,threading,time
from contextlib import contextmanager
from concurrent.futures import Future
from pathlib import Path
from culinary_v50 import norm, KB

# Explicit generic vocabulary. Never use fuzzy similarity to discard dietary constraints.
DISHES = '''roasted potatoes|potato soup|tomato soup|chicken soup|mushroom soup|lentil soup|vegetable soup|rice pudding|chicken curry|vegetable curry|butter chicken|biryani|chicken biryani|kabsa|mandi|falafel|hummus|shakshuka|tabbouleh|fattoush|kibbeh|kofta|koshari|molokhia|mujadara|maqluba|musakhan|grilled fish|grilled chicken|roast chicken|pasta|carbonara|lasagna|risotto|pizza|pancakes|stamppot|hutspot|erwtensoep|pannenkoeken|aardappelsoep|gebakken aardappelen|tomatensoep|kippensoep|gegrilde kip|gegrilde vis|linzensoep|groentesoep|kipcurry|rijstepap|مقلوبة|مسخن|كبسة|مندي|برياني|فلافل|حمص|شكشوكة|تبولة|فتوش|كبة|كفتة|كشري|ملوخية|مجدرة|شوربة عدس|شوربة خضار|شوربة دجاج|شوربة فطر|بطاطا مشوية|بطاطس مشوية|سمك مشوي|دجاج مشوي|مكرونة|معكرونة|لازانيا|بيتزا|ارز بالحليب|رز بحليب'''.split('|')
DISHES={norm(x) for x in DISHES}|{norm(a) for r in KB for a in r['aliases']}
PREFIXES={'en':('how do i make ','how do i cook ','how to make ','how to cook ','how to prepare ','recipe for ','recipe of '),'nl':('hoe maak ik ','hoe maak je ','hoe kook ik ','hoe kook je ','hoe bereid ik ','recept voor ','recept van '),'ar':('كيف اعمل ','كيف بعمل ','كيف بنعمل ','كيف اطبخ ','كيف احضر ','كيف اسوي ','شو طريقة عمل ','شو طريقة ','طريقة عمل ','طريقة تحضير ','طريقة ','وصفة ')}
SUFFIXES={'en':(' from scratch',' step by step',' and what spices do i need'),'nl':(' vanaf nul',' stap voor stap',' en welke kruiden heb ik nodig'),'ar':(' من الصفر',' خطوة بخطوة',' وشو محتاجة بهار واعطيني الخطوات من الصفر',' وشو محتاجه بهار واعطيني الخطوات من الصفر',' وشو محتاجة بهار',' وشو بهاراتها')}

def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def public_context(ctx):
    return (isinstance(ctx,dict) and set(ctx)<= {'language','servings','spiceId','diet','flavorDNA','cabinet','savedBlends','sampleCatalog'}
            and ctx.get('language','en') in ('en','nl','ar')
            and (ctx.get('servings') is None or type(ctx['servings']) is int and 1<=ctx['servings']<=30)
            and all(ctx.get(k) in (None,'',[],{}) for k in ('spiceId','diet','flavorDNA','cabinet','savedBlends','sampleCatalog')))

def public_recipe(clean,ctx,lang,n):
    if len(clean)!=1 or clean[0].get('role')!='user' or not public_context(ctx):return None
    q=' '.join(norm(clean[0]['content']).strip(' ?؟!.').split())
    for suffix in sorted(SUFFIXES.get(lang,()),key=len,reverse=True):
        suffix=norm(suffix)
        if q.endswith(suffix):q=q[:-len(suffix)].rstrip();break
    # Serving count is explicit in the key; no other free-text modifiers accepted.
    q=re.sub(r'\s+(?:for |voor |ل\s*)?([0-9]+)\s*(?:people|servings|personen|porties|اشخاص|شخص|حصص)$','',q.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))).strip()
    for prefix in PREFIXES.get(lang,()):
        prefix=norm(prefix)
        if q.startswith(prefix):q=q[len(prefix):].strip();break
    else:return None
    if q not in DISHES:return None
    # Only merge aliases from the same curated reference. Unknown dishes retain exact name.
    ref=next((r for r in KB if q in {norm(a) for a in r['aliases']}),None)
    return ['recipe',ref['title']['en'] if ref else q,lang,n]

# Only fixed menu contexts and catalog IDs are eligible; descriptions from users are private.
ATLAS_DISHES={'Creamy soup & sauces','Roasted or mashed potatoes','Fish & seafood','Grilled chicken','Roasted vegetables','Aromatic rice','Meat & stews','Lentils & pulses','Palestinian musakhan','Palestinian maqluba','Falafel','Baking & sweet dishes','Cabbage & root vegetables','Tomato sauces'}
FOODS=DISHES|{norm(x) for x in ('chicken','fish','rice','meat','vegetables','beef','lamb','potatoes','kip','vis','rijst','vlees','groenten','aardappelen','دجاج','جاج','سمك','رز','أرز','لحم','لحمة','خضار','بطاطا')}

def public_advice(clean,ctx,lang):
    if len(clean)!=1 or clean[0].get('role')!='user' or not public_context(ctx):return None
    q=' '.join(norm(clean[0]['content']).strip(' ?؟!.').split())
    prefixes={'en':('what spices for ','which spices for ','best spices for ','what spices should i use for ','recommend spices for '),'nl':('welke kruiden voor ','beste kruiden voor ','welke specerijen voor '),'ar':('شو بهار ','شو بهارات ','اي بهار ','اي بهارات ','بهارات مناسبة ل')}
    for prefix in prefixes.get(lang,()):
        if q.startswith(norm(prefix)):
            target=q[len(norm(prefix)):].strip()
            if target in FOODS:return ['spice-advice',target,lang,ctx.get('servings') or 4]
    return None

def public_chat_blends(clean,ctx,lang):
    if len(clean)!=1 or clean[0].get('role')!='user' or not public_context(ctx):return None
    q=' '.join(norm(clean[0]['content']).strip(' ?؟!.').split())
    patterns={'en':r'(?:suggest|create|generate|make) (two|three|four|2|3|4)(?: different)? spice (?:mixes|blends) for (.+)', 'nl':r'(?:genereer|maak) (twee|drie|vier|2|3|4)(?: verschillende)? kruidenmixen voor (.+)'}
    if lang not in patterns:return None
    m=re.fullmatch(patterns[lang],q)
    if m and m.group(2) in FOODS:
        # Keep exact normalized prompt to avoid conflating quantities or different intent semantics.
        return ['chat-blends',q,lang,ctx.get('servings') or 4]
    return None

def public_blend(data,ids):
    if not isinstance(data,dict) or set(data)-{'language','base','weight','items','dna','latest','mode','description'}:return None
    mode=data.get('mode','blend');lang=data.get('language','en');base=data.get('base');weight=data.get('weight',1000);items=data.get('items');latest=data.get('latest');description=data.get('description','')
    if data.get('dna') or mode not in ('blend','pairing','atlas') or lang not in ('en','nl','ar') or base not in ('chicken','meat','rice','veg','fish','custom'):return None
    if type(weight) not in (int,float) or not math.isfinite(weight) or not 250<=weight<=2000 or not isinstance(items,dict) or not items:return None
    if any(k not in ids or type(v) not in (int,float) or not math.isfinite(v) or not 0<v<=100 for k,v in items.items()):return None
    if latest not in (None,'') and (not isinstance(latest,str) or latest not in ids):return None
    if not isinstance(description,str):return None
    if description:
        if mode!='atlas':return None
        for part in description.split('; '):
            if part.startswith('Dish: ') and part[6:] in ATLAS_DISHES:continue
            if part.startswith('Compare with catalog ID ') and part[24:] in ids:continue
            return None
    return ['blend',{'language':lang,'base':base,'weight':float(weight),'items':{k:float(v) for k,v in items.items()},'latest':latest or None,'mode':mode,'description':description}]

class PersistentCache:
    def __init__(self,path,namespace,max_entries=2000,ttl=30*86400):
        self.path=Path(path);self.namespace=namespace;self.max_entries=max_entries;self.ttl=ttl
        self.lock=threading.Lock();self.flights={};self.counts=dict(hit=0,miss=0,coalesced=0,write=0,error=0,bypass=0);self.ready=False
        try:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            with self.connect() as c:
                c.execute('PRAGMA journal_mode=WAL');c.execute('CREATE TABLE IF NOT EXISTS answers (k TEXT PRIMARY KEY, value TEXT NOT NULL, created REAL NOT NULL, used REAL NOT NULL)');c.execute('CREATE INDEX IF NOT EXISTS answers_used ON answers(used)')
            self.ready=True
        except (OSError,sqlite3.Error):self.bump('error')
    @contextmanager
    def connect(self):
        # Connections are per operation, not shared across worker threads, and always closed.
        c=sqlite3.connect(str(self.path),timeout=1.5)
        try:
            with c:yield c
        finally:c.close()
    def bump(self,k):
        with self.lock:self.counts[k]+=1
    def get(self,k):
        if not self.ready:return None
        try:
            with self.connect() as c:
                row=c.execute('SELECT value FROM answers WHERE k=? AND created>?',(k,time.time()-self.ttl)).fetchone()
                if row:
                    now=time.time();c.execute('UPDATE answers SET used=? WHERE k=? AND used<?',(now,k,now-300));return json.loads(row[0])
        except (sqlite3.Error,ValueError,OSError):self.bump('error')
        return None
    def put(self,k,value):
        if not self.ready:return
        try:
            encoded=json.dumps(value,ensure_ascii=False,allow_nan=False)
            if len(encoded.encode())>65536:return
            now=time.time()
            with self.connect() as c:
                c.execute('INSERT OR REPLACE INTO answers VALUES (?,?,?,?)',(k,encoded,now,now));c.execute('DELETE FROM answers WHERE created<?',(now-self.ttl,));c.execute('DELETE FROM answers WHERE k IN (SELECT k FROM answers ORDER BY used DESC LIMIT -1 OFFSET ?)',(self.max_entries,))
            self.bump('write')
        except (sqlite3.Error,ValueError,OSError):self.bump('error')
    def run(self,key,compute,wait=245):
        if key is None:self.bump('bypass');return compute(),'private-bypass'
        k=digest([self.namespace,key]);value=self.get(k)
        if value is not None:self.bump('hit');return value,'hit'
        with self.lock:
            f=self.flights.get(k);leader=f is None
            if leader:f=Future();self.flights[k]=f;self.counts['miss']+=1
            else:self.counts['coalesced']+=1
        if not leader:return f.result(timeout=wait),'coalesced'
        try:
            # Close race where another leader completed after our first lookup.
            value=self.get(k)
            if value is not None:self.bump('hit');f.set_result(value);return value,'hit'
            value=compute();self.put(k,value);f.set_result(value);return value,'miss'
        except BaseException as e:f.set_exception(e);raise
        finally:
            with self.lock:self.flights.pop(k,None)
    def stats(self):
        with self.lock:out={**self.counts,'inflight':len(self.flights),'persistent':self.ready,'max_entries':self.max_entries,'ttl_days':self.ttl/86400}
        if self.ready:
            try:
                with self.connect() as c:out['entries']=c.execute('SELECT count(*) FROM answers WHERE created>?',(time.time()-self.ttl,)).fetchone()[0]
            except sqlite3.Error:out['entries']=None
        return out
