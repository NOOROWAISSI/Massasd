import unittest, json, copy, threading, urllib.request
from unittest.mock import patch
import server, culinary_v50 as c
class Culinary50Tests(unittest.TestCase):
 def test_arabic_regression(self):
  q='كيف اعمل مقلوبة وشو محتاجة بهار واعطيني الخطوات من الصفر'
  self.assertEqual(c.classify(q,'ar'),'recipe'); r=c.retrieve(q)[0]
  a=c.reference_answer(r,q,{},'ar',server.CULINARY)
  ingredients=a.split('### الخطوات')[0];self.assertNotIn('زعتر',ingredients);self.assertNotIn('سماق',ingredients);self.assertIn('رتّب',a);self.assertIn('74°م',a);self.assertIn('400 غ',a)
 def test_three_languages(self):
  for r in c.KB:
   for lang in ('ar','en','nl'):
    a=c.reference_answer(r,r['aliases'][0],{},lang,server.CULINARY)
    self.assertTrue(a);self.assertIn(r['title'][lang],a)
 def test_constraints(self):
  r=c.KB[0];self.assertIsNone(c.reference_answer(r,'مقلوبة بدون باذنجان',{},'ar',server.CULINARY));self.assertIsNone(c.reference_answer(r,'maqluba',{'diet':'vegan'},'en',server.CULINARY))
 def test_servings(self):
  self.assertEqual(c.servings('مقلوبة ل ٦ أشخاص',{}),6)
 def sample(self):
  return {'title':'Roasted potatoes','servings':4,'minutes':45,'ingredients':[{'key':'potatoes','product_id':None,'name':'Potatoes','amount':900,'unit':'g'},{'key':'oil','product_id':None,'name':'Oil','amount':30,'unit':'ml'},{'key':'spice','product_id':'sweet-paprika','name':'whatever','amount':1,'unit':'tsp'}],'steps':[{'text':'Cut the potatoes.','uses':['potatoes']},{'text':'Coat with oil and paprika.','uses':['oil','spice']},{'text':'Roast until tender.','uses':['potatoes']}]}
 def test_validate(self):
  obj=self.sample();self.assertEqual(c.validate(obj,server.CULINARY,[],'en',4)[0][-1][1],'Sweet paprika')
  for mutation in ('duplicate','unknown','unused','large','premix'):
   bad=copy.deepcopy(obj)
   if mutation=='duplicate':bad['ingredients'].append(bad['ingredients'][0])
   if mutation=='unknown':bad['ingredients'][2]['product_id']='fake'
   if mutation=='unused':bad['steps'][1]['uses']=['oil']
   if mutation=='large':bad['ingredients'][2]['amount']=10001
   if mutation=='premix':bad['ingredients'][2]['product_id']='maqluba-spice'
   with self.assertRaises(ValueError):c.validate(bad,server.CULINARY,[],'en',4)
 def test_reviewer(self):
  good=self.sample();bad=copy.deepcopy(good);bad['ingredients'][2]['amount']=-1
  with patch.object(server,'ollama',side_effect=[{'message':{'content':json.dumps(bad)}},{'message':{'content':json.dumps(good)}}]) as m:
   answer=c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes',{})
   self.assertIn('Sweet paprika: 1 tsp',answer);self.assertEqual(m.call_count,2)
 def test_api_ar(self):
  http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=http.serve_forever,daemon=True).start()
  try:
   req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/api/chat',data=json.dumps({'messages':[{'role':'user','content':'كيف اعمل مقلوبة من الصفر'}],'context':{'language':'ar','servings':4}}).encode(),headers={'Content-Type':'application/json'})
   with patch.object(server,'ollama',side_effect=AssertionError('Reference should be local')):
    with urllib.request.urlopen(req) as f: result=json.load(f)
   self.assertEqual(result['source'],'editorial-reference-v50');self.assertIn('مقلوبة الدجاج',result['answer'])
  finally:http.shutdown();http.server_close()

 def test_serving_followup_without_model(self):
  previous=c.reference_answer(c.KB[0],'مقلوبة',{},'ar',server.CULINARY)
  messages=[{'role':'user','content':'كيف اعمل مقلوبة؟'},{'role':'assistant','content':previous},{'role':'user','content':'بدي أعملها لثمانية أشخاص بدل أربعة، عدلي المقادير.'}]
  result=c.resize_previous_recipe(messages,'ar')
  self.assertIsNotNone(result);self.assertIn('8 حصص',result);self.assertIn('800 غ',result)
  http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=http.serve_forever,daemon=True).start()
  try:
   req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/api/chat',data=json.dumps({'messages':messages,'context':{'language':'ar','servings':4}}).encode(),headers={'Content-Type':'application/json'})
   with patch.object(server,'ollama',side_effect=AssertionError('Scaling should not call model')):
    with urllib.request.urlopen(req) as response: result=json.load(response)
   self.assertEqual(result['source'],'local-serving-scale')
  finally:http.shutdown();http.server_close()
 def test_serving_followup_does_not_ignore_constraints(self):
  previous=c.reference_answer(c.KB[0],'maqluba',{},'en',server.CULINARY)
  messages=[{'role':'user','content':'maqluba recipe'},{'role':'assistant','content':previous},{'role':'user','content':'Make it for 8 people without eggplant'}]
  self.assertIsNone(c.resize_previous_recipe(messages,'en'))
  messages[-1]['content']='Make it for 8 people'
  self.assertIn('8 servings',c.resize_previous_recipe(messages,'en'))

 def test_valid_draft_skips_redundant_review(self):
  good=self.sample()
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   answer=c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes',{})
   self.assertIn('Sweet paprika: 1 tsp',answer);self.assertEqual(m.call_count,1)
 def test_dietary_constraint_keeps_review(self):
  good=self.sample()
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes without dairy',{'diet':'no dairy'})
   self.assertEqual(m.call_count,2)

 def test_recipe_schema_and_lossless_normalization(self):
  good=self.sample();good['minutes']='٤٥';good['servings']='4'
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   answer=c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes',{})
   self.assertIn('45 min',answer);self.assertEqual(m.call_count,1)
   schema=m.call_args.args[1]['format']
   self.assertEqual(schema['properties']['servings']['enum'],[4])
   self.assertIn('ingredients',schema['required'])
 def test_normalization_does_not_invent_missing_data(self):
  bad=self.sample();bad['minutes']='about an hour'
  with self.assertRaisesRegex(ValueError,'Invalid recipe minutes'):
   c.validate(c.normalize_recipe_shape(bad),server.CULINARY,[],'en',4)
  bad=self.sample();bad.pop('steps')
  with self.assertRaisesRegex(ValueError,'Invalid recipe steps'):
   c.validate(c.normalize_recipe_shape(bad),server.CULINARY,[],'en',4)

 def test_generic_recipe_schema_excludes_commercial_blends(self):
  good=self.sample()
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes from scratch',{})
   ids=m.call_args.args[1]['format']['properties']['ingredients']['items']['properties']['product_id']['enum']
   self.assertIn(None,ids)
   self.assertFalse(set(ids)&{p['id'] for p in server.CULINARY if p['category']=='blend'})
 def test_explicit_commercial_blend_is_available_in_schema(self):
  good=self.sample()
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe using maqluba spice',{'spiceId':'maqluba-spice'})
   ids=m.call_args.args[1]['format']['properties']['ingredients']['items']['properties']['product_id']['enum']
   self.assertIn('maqluba-spice',ids)

 def test_food_seasoning_id_confusion_arabic(self):
  obj={'ingredients':[{'key':'chicken','name':'دجاج','product_id':'chicken-spices','amount':800,'unit':'g'}]}
  normalized=c.normalize_catalog_rows(obj,server.CULINARY,'ar',set())
  self.assertIsNone(normalized['ingredients'][0]['product_id'])
  self.assertEqual(normalized['ingredients'][0]['amount'],800)
  self.assertEqual(obj['ingredients'][0]['product_id'],'chicken-spices')
 def test_unrequested_blend_is_not_silently_accepted(self):
  obj={'ingredients':[{'key':'spice','name':'كبسة خشنة','product_id':'kabsa-coarse','amount':2,'unit':'tsp'}]}
  with self.assertRaisesRegex(ValueError,'Unrequested commercial blend'):
   c.normalize_catalog_rows(obj,server.CULINARY,'ar',set())
 def test_safe_blend_label_normalization(self):
  obj={'ingredients':[{'key':'spice','name':'Kabsa seasoning','product_id':'kabsa-coarse','amount':2,'unit':'tsp'}],
       'steps':[{'text':'Add seasoning and stir.','uses':['spice']}]}
  normalized=c.normalize_catalog_rows(obj,server.CULINARY,'en',{'kabsa-coarse'})
  self.assertEqual(normalized['ingredients'][0]['unit'],'label')
  self.assertIsNone(normalized['ingredients'][0]['amount'])
  obj['steps'][0]['text']='Add 2 teaspoons of seasoning.'
  self.assertEqual(c.normalize_catalog_rows(obj,server.CULINARY,'en',{'kabsa-coarse'})['ingredients'][0]['unit'],'tsp')

 def test_realistic_spice_units_and_advisory_do_not_retry(self):
  for amount,unit in [(5,'tsp'),(8,'g'),(4,'unit'),(None,'taste')]:
   good=self.sample();good['ingredients'][2].update(amount=amount,unit=unit)
   with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
    c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes',{})
    self.assertEqual(m.call_count,1)

 def test_missing_poultry_temperature_does_not_regenerate(self):
  for lang,title,name in [('en','Chicken recipe','Chicken'),('ar','دجاج','دجاج'),('nl','Kip','Kip')]:
   obj=self.sample();obj['title']=title;obj['ingredients'][0]['name']=name
   fixed=c.add_poultry_safety(obj,lang)
   self.assertRegex(fixed['steps'][-1]['text'],r'74°[Cم]')
   self.assertNotEqual(fixed['steps'][-1]['text'],obj['steps'][-1]['text'])
  good=self.sample();good['title']='Chicken with paprika';good['ingredients'][0]['name']='Chicken'
  good['steps'][0]['text']='Prepare the chicken.'
  good['steps'][2]['text']='Roast the chicken until cooked.'
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   answer=c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','chicken recipe',{})
   self.assertIn('74°C',answer);self.assertEqual(m.call_count,1)

 def test_default_context_does_not_trigger_second_generation(self):
  good=self.sample()
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(good)}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes',{'diet':'none','flavorDNA':{'heat':'balanced'},'spiceId':''})
   self.assertEqual(m.call_count,1)

 def test_ordinary_food_cannot_use_package_label(self):
  bad=self.sample();bad['ingredients'][0].update(amount=None,unit='label')
  with self.assertRaisesRegex(ValueError,'Package label unit'):
   c.validate(bad,server.CULINARY,[],'en',4)
 def test_normal_recipe_schema_excludes_package_unit(self):
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(self.sample())}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','recipe for potatoes',{})
   units=m.call_args.args[1]['format']['properties']['ingredients']['items']['properties']['unit']['enum']
   self.assertNotIn('label',units)
   self.assertEqual(m.call_count,1)
 def test_numbering_and_explicit_salt_reference_are_normalized(self):
  obj=self.sample();obj['steps'][1]['text']='2. 2. Coat with oil and paprika; add salt to taste.'
  fixed=c.normalize_recipe_steps(obj,'en')
  self.assertTrue(fixed['steps'][1]['text'].startswith('Coat'))
  self.assertIn('salt',fixed['steps'][1]['uses'])
  self.assertEqual(fixed['ingredients'][-1]['unit'],'taste')
  self.assertEqual(len(c.validate(fixed,server.CULINARY,[],'en',4)[0]),4)

 def test_poultry_washing_is_repaired_before_validation(self):
  for lang,title,name,step in [
      ('en','Chicken recipe','Chicken','Wash the raw chicken under running water. Cut into pieces.'),
      ('ar','دجاج','دجاج','اغسلي الدجاجة بالماء. قطعيها إلى قطع.'),
      ('nl','Kip','Kip','Was de rauwe kip onder stromend water. Snijd in stukken.')]:
   obj=self.sample();obj['title']=title;obj['ingredients'][0]['name']=name
   obj['steps'][0]['text']=step
   fixed=c.add_poultry_safety(obj,lang)
   self.assertNotEqual(fixed['steps'][0]['text'],step)
   self.assertRegex(fixed['steps'][-1]['text'],r'74°[Cم]')
  obj=self.sample();obj['title']='Chicken recipe';obj['ingredients'][0]['name']='Chicken'
  obj['steps'][0]['text']='Wash the raw chicken under running water. Cut into pieces.'
  obj['steps'][2]['text']='Roast the chicken until cooked.'
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(obj)}}) as m:
   answer=c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','chicken recipe',{})
   self.assertIn('Pat the poultry dry',answer);self.assertNotIn('running water',answer);self.assertEqual(m.call_count,1)

 def test_count_unit_repairs_are_disclosed(self):
  obj={'ingredients':[{'name':'دجاجة كاملة','product_id':None,'amount':1.2,'unit':'unit'},{'name':'معجون طماطم','product_id':None,'amount':3,'unit':'unit'},{'name':'قرنفل ناعم','product_id':'clove','amount':3,'unit':'unit'}]}
  rows=c.normalize_recipe_units(obj,server.CULINARY,'ar')['ingredients']
  self.assertEqual((rows[0]['amount'],rows[0]['unit']),(1200,'g'))
  self.assertEqual(rows[1]['unit'],'tbsp')
  self.assertEqual(rows[2]['unit'],'whole_clove_equiv')
  self.assertTrue(all(r['estimated_unit'] for r in rows))
 def test_arabic_poultry_pronoun_washing_is_removed(self):
  obj=self.sample();obj['title']='دجاج';obj['ingredients'][0]['name']='دجاج'
  obj['steps'][0]['text']='قطعي الدجاجة. ثم اغسليها جيدًا بالماء البارد، وتجفيفها بمنشفة نظيفة. لا حاجة لغسل الدجاج.'
  result=c.add_poultry_safety(obj,'ar')['steps'][0]['text']
  self.assertNotIn('اغسليها',result)
  self.assertNotIn('لا حاجة',result)
  self.assertIn('قطعي الدجاجة',result)
  self.assertIn('دون غسله',result)

 def test_dish_method_hints_are_specific_and_nonblocking(self):
  for q in ('كيف أعمل كبسة دجاج لأربعة أشخاص؟','chicken kabsa recipe'):
   hint=c.dish_method_hint(q)
   self.assertIn('measured rice',hint);self.assertIn('add the protein',hint)
  self.assertIn('rice',c.dish_method_hint('biryani recipe'))
  self.assertIn('pasta',c.dish_method_hint('pasta recipe'))
  self.assertEqual(c.dish_method_hint('roasted potatoes'),'')
 def test_dish_hint_reaches_model_without_extra_call(self):
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(self.sample())}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock','kabsa recipe',{})
   self.assertIn('Dish method: Kabsa',m.call_args.args[1]['messages'][0]['content'])
   self.assertEqual(m.call_count,1)
 def test_poultry_temperature_instruction_not_duplicated(self):
  obj=self.sample();obj['title']='Chicken';obj['ingredients'][0]['name']='Chicken'
  obj['steps'][-1]['text']='Cook chicken to 74°C using a food thermometer.'
  fixed=c.add_poultry_safety(obj,'en')
  self.assertEqual(fixed['steps'][-1]['text'],obj['steps'][-1]['text'])

 def test_followup_intents_across_languages(self):
  for q,lang,kind in [
    ('ما عندي هيل وكركم، شو ممكن أستخدم بدلهم وكيف أعدل الوصفة؟','ar','substitution'),
    ('What can I use instead of cardamom in this recipe?','en','substitution'),
    ('Ik heb geen kardemom, hoe pas ik het recept aan?','nl','substitution'),
    ('كيف أعمل كبسة دجاج لأربعة أشخاص؟','ar','recipe'),
    ('اكتب الوصفة كاملة بدون هيل','ar','recipe'),
    ('كيف اصلح الوصفة اذا حار كثير','ar','rescue')]:
   self.assertEqual(c.classify(q,lang),kind,q)
 def test_known_substitution_without_model(self):
  q='ما عندي هيل وكركم، شو ممكن أستخدم بدلهم وكيف أعدل الوصفة؟'
  a=c.local_substitution(q,'ar')
  self.assertIsNotNone(a);self.assertIn('الهيل',a);self.assertIn('الكركم',a)
  self.assertIsNone(c.local_substitution('ما عندي هيل وكركم وكمون','ar'))
  self.assertIsNone(c.local_substitution('حساسية من هيل','ar'))
 def test_reference_kabsa_with_neutral_defaults(self):
  r=c.retrieve('كبسة')[0]
  a=c.reference_answer(r,'كيف أعمل كبسة دجاج؟',{'diet':'none','spiceId':'any'},'ar',server.CULINARY)
  self.assertIn('400 غ',a);self.assertIn('74°م',a)
  self.assertIsNone(c.reference_answer(r,'كبسة بدون دجاج',{},'ar',server.CULINARY))
 def test_followup_does_not_inherit_premix_from_history(self):
  q=json.dumps({'latest_request':'chicken recipe','recent_context':[{'role':'assistant','content':'Follow the package label for Chicken seasoning.'}]})
  with patch.object(server,'ollama',return_value={'message':{'content':json.dumps(self.sample())}}) as m:
   c.generate(server.ollama,{'model':'mock'},server.CULINARY,[],'en',4,'mock',q,{})
   ids=m.call_args.args[1]['format']['properties']['ingredients']['items']['properties']['product_id']['enum']
   self.assertNotIn('chicken-spices',ids)

 def test_free_recipe_uses_one_unstructured_model_call(self):
  draft='## Qidra\n4 servings\n### Ingredients\n- 400 g rice\n- 500 g lamb\n- 200 g chickpeas\n### Steps\n1. Cook the lamb.\n2. Add rice and chickpeas.\n3. Simmer until tender.'
  with patch.object(server,'ollama',return_value={'message':{'content':draft}}) as m:
   answer=c.generate_free_recipe(server.ollama,'mock',server.CULINARY,[],'en',4,'Qidra recipe',{})
   self.assertEqual(answer,draft);self.assertEqual(m.call_count,1)
   self.assertNotIn('format',m.call_args.args[1])
 def test_free_recipe_repeated_spices_do_not_trigger_regeneration(self):
  draft='## Rice\n### Ingredients\n- 400 g rice\n- 1 tsp black pepper\n- 1 tsp black pepper\n### Steps\n1. Cook rice with the seasoning.'
  with patch.object(server,'ollama',return_value={'message':{'content':draft}}) as m:
   self.assertIn('400 g rice',c.generate_free_recipe(server.ollama,'mock',server.CULINARY,[],'en',4,'rice recipe',{}))
   self.assertEqual(m.call_count,1)
 def test_free_recipe_http_path_uses_direct_ai(self):
  http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=http.serve_forever,daemon=True).start()
  try:
   req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/api/chat',data=json.dumps({'messages':[{'role':'user','content':'Qidra recipe from scratch'}],'context':{'language':'en','servings':4,'diet':'test context'}}).encode(),headers={'Content-Type':'application/json'})
   with patch.object(server,'ollama',return_value={'message':{'content':'## Qidra\n### Ingredients\n- Rice and lamb\n### Steps\n1. Cook until tender.'}}) as m:
    with urllib.request.urlopen(req) as response: result=json.load(response)
    self.assertEqual(result['source'],'direct-local-ai');self.assertEqual(m.call_count,1)
  finally:http.shutdown();http.server_close()

 def test_direct_arabic_recipe_not_discovery(self):
  for q in ('كيف اعمل قدرة فلسطينية','كيف أعمل قدرة من الصفر','كيف اعمل قدرة','كيف اعمل مسخن','طريقة تحضير البرياني'):
   self.assertEqual(c.classify(q,'ar'),'recipe',q)
 def test_profile_is_opt_in(self):
  with patch.object(server,'ollama',return_value={'message':{'content':'## Qidra\n### Ingredients\nRice, lamb, chickpeas.\n### Steps\nCook rice with the broth.'}}) as m:
   c.generate_free_recipe(server.ollama,'mock',server.CULINARY,[],'en',4,'Qidra recipe',{'flavorDNA':{'traits':{'Smoky':95}}})
   p=m.call_args.args[1]['messages'][0]['content']
   self.assertNotIn('Smoky',p);self.assertIn('rice dish',p)
