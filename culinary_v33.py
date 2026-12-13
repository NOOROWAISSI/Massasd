"""Small, deterministic presentation and JSON helpers for local model output."""
import json,re

def parse_object(text):
    text=text.strip()
    if text.startswith('```'):
        text=re.sub(r'^```(?:json)?\s*|\s*```$', '', text, flags=re.I)
    obj=json.loads(text)
    if not isinstance(obj,dict):raise ValueError('Expected JSON object')
    return obj

def localize(text,lang):
    if lang!='nl':return text
    for a,b in {'pungent':'scherp','earthy':'aards','sweet-warm':'zoet en warm','smoky':'rokerig','herbal':'kruidig','tsp':'tl','tbsp':'el','zoet paprikapoeder':'zoet paprikapoeder','combinatieën':'combinaties','grilten':'grillen','gegrillen':'grillen','vers knoflook':'verse knoflook'}.items():
        text=re.sub(r'(?<!\w)'+re.escape(a)+r'(?!\w)',b,text,flags=re.I)
    return text

def timing_text(text,lang):
    # Timing is descriptive only; the ingredient table owns the quantities.
    text=localize(text,lang)
    if re.search(r'\b(?:tl|el|tsp|tbsp|teaspoons?|tablespoons?|theelepels?|eetlepels?)\b',text,re.I):
        raise ValueError('Timing repeats spice measurements')
    return text
