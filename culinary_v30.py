"""Local editorial reference and safeguards; not verified company formulations."""
import re, json
from knowledge import wrong_language

NL_MARKERS={'welke','kruiden','gerecht','gerechten','recept','hoe','lekker','kip','rijst','maken','porties','ik','hou','van','bij','gegrilde','graag','zonder','heb','voor','wat','kan','met','niet'}
def language(text,default):
    w=set(re.findall(r'\b[a-z]+\b',text.lower()))
    if len(w&NL_MARKERS)>=3:return 'nl'
    if len(w&{'what','which','how','want','cook','recipe','people','have','please','with','make','actually'})>=2:return 'en'
    return default

def clean_answer(text):
    text=re.sub(r'(?im)^\s*(?:\d+[.)]\s*)?(?:[-*]\s*)?\**(OPTION\s*\|)',r'\1',text)
    text=re.sub(r'(?im)^\s*(?:[-*]\s*)?.*\[\s*insert video link here\s*\].*$','',text)
    text=re.sub(r'(?im)^\s*(?:#{1,6}\s*)?(?:Cooking Videos|Kookvideo.s)\s*:\s*$','',text)
    text=re.sub(r'(?im)^\s*\**(Ingredients|Ingrediënten|Steps|Bereiding)\**\s*:\s*$',r'### \1',text)
    return text.strip()

def issues(text,lang):
    out=[]
    if wrong_language(text,lang):out.append('Wrong answer language')
    if re.search(r'(?i)\b(?:wash|rinse)\s+(?:the\s+|raw\s+|your\s+)*(?:chicken|poultry|fish)\b',text) or re.search(r'(?i)\b(?:was|spoel)\s+(?:de\s+|rauwe\s+)*(?:kip|vis)\b',text):out.append('Do not instruct washing raw poultry or fish; pat dry')
    if re.search(r'(?i)\b(?:fish|vis)\b',text) and re.search(r'74\s*°?\s*C|165\s*°?\s*F',text) and not re.search(r'(?i)\b(?:chicken|kip|poultry)\b',text):out.append('Fish temperature should be 63°C, not 74°C')
    if re.search(r'(?i)insert video link|\[video link\]|https?://',text):out.append('No generated URLs or placeholders; UI builds search links')
    return out

def maqluba_reference(messages,ctx,lang):
    q=messages[-1]['content'].lower(); previous=' '.join(m['content'].lower() for m in messages[:-1][-4:]);
    direct=bool(re.search(r'\b(?:maqluba|maqlouba|maklouba|مقلوبة)\b',q)) and bool(re.search(r'recipe|cook|recept|koken|bereid',q))
    follow='maqluba' in previous and bool(re.search(r'\b(?:make it|adjust|scale|servings|people|porties|personen)\b',q)) and not re.search(r'\b(?:why|what|which|substitute|replace|waarom|welke)\b',q)
    if not (direct or follow):return None
    if re.search(r'\b(?:vegetarian|vegan|lamb|beef|vegetarisch|lam|rund|allerg\w*|gluten|dairy|without eggplant|without cauliflower|no eggplant|no cauliflower)\b',q) or ctx.get('diet'):return None
    match=re.search(r'(\d+)\s*(?:people|servings|persons|porties|personen|mensen)',q)
    old=re.findall(r'(\d+)\s*(?:people|servings|porties|personen)',previous)
    n=max(1,min(30,int(match.group(1) if match else old[-1] if follow and old else ctx.get('servings') or 4)))
    f=n/4; mild=bool(re.search(r'mild|light|zacht',q)); no_card=bool(re.search(r"(?:don't have|no|without|geen|zonder)\s+(?:ground\s+)?(?:cardamom|kardemom)",q)); intensity=.65 if mild else 1
    num=lambda x:f'{x:g}'
    from culinary_v31 import fmt
    unit='tl' if lang=='nl' else 'tsp'
    nl=lang=='nl'; title='Palestijnse kipmaqluba' if nl else 'Palestinian chicken Maqluba'
    veg=[(f'{num(350*f)} g', 'aubergine','eggplant'),(f'{num(350*f)} g','bloemkool','cauliflower')]
    if 'potato' in q or 'aardappel' in q or (follow and ('potato' in previous or 'aardappel' in previous)):veg.append((f'{num(300*f)} g','aardappelen','potatoes'))
    ingredients=[(f'{num(800*f)} g','kip met bot','bone-in chicken'),(f'{num(400*f)} g','basmatirijst','basmati rice'),*veg,(f'{num(150*f)} g','ui','onion'),(f'{num(750*f)} ml','kippenbouillon (startwaarde)','chicken broth (starting amount)'),(f'{num(60*f)} ml','olie','oil'),(f'{fmt(1*f*intensity)} {unit}','MASSAD gemalen piment','MASSAD ground allspice'),(f'{fmt(.5*f*intensity)} {unit}','MASSAD gemalen kaneel','MASSAD ground cinnamon'),(f'{fmt(.5*f*intensity)} {unit}','MASSAD kurkuma','MASSAD turmeric'),(f'{fmt(.25*f*intensity)} {unit}','MASSAD zwarte peperpoeder','MASSAD black pepper powder')]
    if not no_card:ingredients.append((f'{fmt(.25*f*intensity)} {unit}','MASSAD gemalen kardemom','MASSAD ground cardamom'))
    ingredients.append(('','zout naar smaak','salt to taste'))
    if nl:steps=['Spoel de rijst, week 20 minuten en giet af. Dep de rauwe kip droog; was haar niet.', 'Snijd de groenten. Bestrijk met de helft van de olie en rooster op 220°C tot goudbruin (ongeveer 25 minuten).','Bak de ui en kip in de resterende olie. Voeg de bouillon en alle afgemeten specerijen toe: piment en kaneel voor warmte, kurkuma voor kleur, peper voor pit'+(' en kardemom voor aroma' if not no_card else '')+'. Laat zacht koken tot de kip 74°C bereikt; bewaar de bouillon.','Leg de kip en groenten onderin een schone pan. Verdeel de ongekookte, uitgelekte rijst erboven. Voeg de bewaarde bouillon toe tot net boven de rijst; gebruik indien nodig extra heet water volgens de rijstverpakking.','Breng aan de kook, dek af en kook zachtjes 20–30 minuten tot de rijst gaar is. Voeg alleen indien nodig een beetje heet water toe.','Laat 10 minuten rusten en keer voorzichtig om op een grote schaal.']; tip='MASSAD Maqluba-kruiden zijn een alternatief voor de afzonderlijke specerijen, geen extra laag. Volg het etiket; de samenstelling is niet geverifieerd.'
    else:steps=['Rinse the rice, soak for 20 minutes, then drain. Pat raw chicken dry; do not wash it.','Slice the vegetables, coat with half the oil and roast at 220°C until golden (about 25 minutes).','Sauté onion and chicken in the remaining oil. Add broth and all measured spices: allspice and cinnamon for warmth, turmeric for color, pepper for gentle heat'+(' and cardamom for aroma' if not no_card else '')+'. Simmer until chicken reaches 74°C internally; reserve the broth.','Layer chicken and vegetables in a clean pot. Add the drained, uncooked rice on top. Pour the reserved broth to just above the rice; supplement with hot water if necessary according to the rice package.','Bring to a boil, cover and simmer on low for 20–30 minutes until rice is tender. Add a splash of hot water only if needed.','Rest for 10 minutes, then carefully invert onto a large serving platter.'];tip='MASSAD Maqluba seasoning is an alternative to the individual spices, not an additional layer. Follow its label; the exact formulation is not verified.'
    return f'## {title}\n{n} '+('porties' if nl else 'servings')+' · 85–95 min\n'+('Redactioneel basisrecept, aangepast aan je porties.' if nl else 'Local editorial reference recipe, scaled to your servings.')+'\n### '+('Ingrediënten' if nl else 'Ingredients')+'\n'+'\n'.join('- '+(a+' ' if a else '')+(b if nl else c) for a,b,c in ingredients)+'\n### '+('Bereiding' if nl else 'Steps')+'\n'+'\n'.join(f'{i+1}. {s}' for i,s in enumerate(steps))+'\n### '+('Kruidentip' if nl else 'Spice tip')+'\n'+tip

GUIDANCE='''Be critical rather than agreeable. For fish, cinnamon is an optional trace in some traditions, not a default teaspoon-level addition; recommend fish seasoning as a label-directed alternative, or a modest individual mix such as cumin, sumac, garlic, sweet paprika and black pepper. Fish 63°C, poultry 74°C. Never advise washing raw poultry or fish. Ground cumin is earthy/warm, not herbal. Sweet paprika is not automatically smoked. Fine crushed and powder differ in texture and dispersion, not inherently mild versus strong; whole peppercorns can infuse broth or be freshly crushed. For Maqluba layer uncooked soaked drained rice over cooked chicken and vegetables and simmer in measured reserved broth, not pre-cook rice separately. No invented sauce. Prefer either label-directed named blend OR individual spices, not both by default. Never describe unknown premix ingredients, salt or allergens as known. Never output URLs or video placeholders. UI builds video searches. Do not call new inventions traditional. Use headings ### Ingredients and ### Steps (Dutch ### Ingrediënten and ### Bereiding), bullets for ingredients and numbered steps. If generating options use exactly OPTION | title | category | minutes | description, with no leading number. For advice, comparisons, or compatibility questions do not output a full recipe unless requested. For serving adjustments use the previous recipe, scale rice, liquid and other quantities consistently; adjust seasoning to preferences. Only recommend catalog names accurately; acknowledge uncertainty.'''

def is_discovery(text):
    return bool(re.search(r'what (?:can|could|should) i (?:cook|make)|what dishes|suggest (?:distinct|different|more) (?:meals|dishes|recipes)|wat kan ik|stel verschillende gerechten|stel andere gerechten',text,re.I))

def options_answer(obj,lang):
    opts=obj.get('options',[]); seen=set(); lines=[]
    if not isinstance(opts,list):raise ValueError('Invalid options')
    for o in opts[:4]:
        if not isinstance(o,dict):continue
        title=o.get('title'); desc=o.get('description'); category=o.get('category'); minutes=o.get('minutes')
        if not all(isinstance(x,str) and x.strip() and '|' not in x and '\n' not in x for x in (title,desc,category)) or type(minutes) is not int or not 5<=minutes<=480:continue
        key=re.sub(r'\W+','',title.lower());
        if key in seen:continue
        seen.add(key);lines.append(f'OPTION | {title} | {category} | {minutes} | {desc}')
    if len(lines)<3:raise ValueError('Not enough distinct options')
    return ('Kies een gerecht:\n' if lang=='nl' else 'Choose a dish:\n')+'\n'.join(lines)
