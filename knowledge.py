"""Editorial starter examples, not company-certified recipes."""
import re
OPTIONS={'en': [('Palestinian Musakhan','Traditional Palestinian',60,'Chicken, sumac, onions and olive oil on flatbread; you need flatbread and olive oil.'),('Sumac Chicken','Inspired',40,'Roast chicken with sumac and onions, without bread.'),('Musakhan Rolls','Modern adaptation',45,'Shredded chicken and sumac onions rolled in flatbread; you need wraps.')], 'nl':[('Palestijnse Musakhan','Traditioneel Palestijns',60,'Kip, sumak, uien en olijfolie op platbrood; platbrood en olijfolie zijn nodig.'),('Sumakkip','Geïnspireerd',40,'Geroosterde kip met sumak en uien, zonder brood.'),('Musakhanrolletjes','Moderne variant',45,'Kip en sumakuien in platbrood; je hebt wraps nodig.')]}
def norm(s):return s.lower().strip()
def starter(text,lang,servings):
 t=norm(text); opts=OPTIONS[lang]; nl=lang=='nl'
 if re.search(r'what (?:can|could|should) i (?:cook|make)|welk.*gerecht|wat kan ik|شو.*(?:اطبخ|اعمل)',t) and all(any(x in t for x in group) for group in [('chicken','kip','دجاج','جاج'),('onion','ui','بصل'),('sumac','sumak','سماق')]):
  return ('Met deze ingrediënten kun je verschillende gerechten maken.\n' if nl else 'You can make several distinct dishes with these ingredients.\n')+'\n'.join('OPTION | %s | %s | %s | %s'%o for o in opts)+'\n'+('Welk gerecht wil je proberen?' if nl else 'Which one would you like to try?')
 if not re.search(r'full recipe for|volledige recept voor',t):return None
 index=next((i for i,o in enumerate(opts) if norm(o[0]) in t),None)
 if index is None:return None
 n=max(1,min(30,int(servings or 4))); chicken=200*n; onions=200*n; sumac=round(n*.75,2); oil=round(n*1.5,2); title=opts[index][0]
 if nl:
  ingredients=[f'{chicken} g kip',f'{onions} g uien',f'{sumac:g} el sumak',f'{oil:g} el olijfolie','Zout en peper naar smaak']; steps=['Verwarm de oven voor op 200°C (ongeveer 10 min). Snijd de uien; dep de kip droog. Was rauwe kip niet.','Meng de kip met de helft van de olie en sumak. Breng op smaak met zout en peper.','Bak de kip ongeveer 35–45 min tot een thermometer 74°C in het dikste gedeelte aangeeft.','Bak de gesneden uien 25 min op matig laag vuur in de rest van de olie en voeg de resterende sumak toe.']
  if index!=1:ingredients.append(f'{n} stukken platbrood');steps.append('Verdeel de uien en kip over het platbrood.' if index==0 else 'Trek de gare kip uit elkaar, vul de wraps met kip en uien, rol ze op en bak ze kort krokant.')
  else:steps.append('Serveer de kip met de sumakuien.')
  return f'## {title}\n{n} porties · {opts[index][2]} min\n### Ingrediënten\n'+'\n'.join('- '+x for x in ingredients)+'\n### Bereiding\n'+'\n'.join(f'{i+1}. {x}' for i,x in enumerate(steps))
 ingredients=[f'{chicken} g chicken',f'{onions} g onions',f'{sumac:g} tbsp sumac',f'{oil:g} tbsp olive oil','Salt and pepper to taste'];steps=['Preheat the oven to 200°C (about 10 min). Slice the onions; pat the chicken dry. Do not wash raw chicken.','Coat the chicken with half the oil and sumac; season with salt and pepper.','Roast for about 35–45 min, until a thermometer measures 74°C in the thickest part of the chicken.','Soften sliced onions in the remaining oil over medium-low heat for 25 min, then stir in the remaining sumac.']
 if index!=1:ingredients.append(f'{n} pieces of flatbread');steps.append('Serve the onions and chicken on flatbread.' if index==0 else 'Shred the cooked chicken, fill the wraps with chicken and onions, roll up and toast until crisp.')
 else:steps.append('Serve the chicken with the sumac onions.')
 return f'## {title}\n{n} servings · {opts[index][2]} min\n### Ingredients\n'+'\n'.join('- '+x for x in ingredients)+'\n### Steps\n'+'\n'.join(f'{i+1}. {x}' for i,x in enumerate(steps))
def wrong_language(answer,lang):
 if lang=='ar':return len(re.findall(r'[\u0600-\u06ff]',answer))<8
 words=re.findall(r'\b[a-z]+\b',answer.lower()); en=sum(w in {'the','with','your','and','until','ingredients','servings','add','chicken','onions'} for w in words);nl=sum(w in {'het','een','met','voor','de','en','tot','voeg','bereiding','porties','kip','uien'} for w in words)
 return (nl>=4 and nl>en*1.7) if lang=='en' else (en>=4 and en>nl*1.7)
