import unittest,json
from culinary_v31 import intent,fmt,advice_answer,generate_advice
from server import CULINARY
class V31(unittest.TestCase):
 def test_routing(self):
  for q,k in [('Welke MASSAD-kruiden passen het beste bij gegrilde kip? Ik hou van milde en aromatische smaken.','spice_advice'),('Which spices should I use for grilled lamb?','spice_advice'),('What is the difference between black pepper forms?','comparison'),('Is this a good combination?','compatibility'),('I have chicken and potatoes. What can I cook?','discovery'),('Give me a recipe for grilled chicken','recipe')]:self.assertEqual(intent(q),k)
 def sample(self):return {'intro':'Voor een milde smaak raad ik deze kruiden aan.', 'spices':[{'id':'sweet-paprika','tsp_per_kg':1,'reason':'Geeft een milde smaak.','when':'Voeg toe aan de marinade.'},{'id':'coriander-ground','tsp_per_kg':.5,'reason':'Geeft een fris aroma.','when':'Meng door de marinade.'}], 'alternative_blend_id':'chicken-spices','tip':'Laat de kip in de koelkast marineren.'}
 def test_review(self):
  calls=[]
  def mock(path,payload):calls.append(payload);return {'message':{'content':json.dumps(self.sample())}}
  out=generate_advice(mock,{'model':'generator','messages':[{'role':'system','content':'Local context: {}'},{'role':'user','content':'Welke kruiden voor kip?'}]},CULINARY,'nl','reviewer')
  self.assertEqual([p['model'] for p in calls],['generator','reviewer']);self.assertIn('½ tl',out);self.assertIn('Volg het etiket',out);self.assertNotIn('Bereiding',out)
 def test_invalid(self):
  for invalid in ['invented','chicken-spices','nutmeg']:
   x=self.sample();x['spices'][0]['id']=invalid
   with self.assertRaises(ValueError):advice_answer(x,CULINARY,'nl')
 def test_duplicate(self):
  x=self.sample();x['spices'][1]['id']='sweet-paprika'
  with self.assertRaises(ValueError):advice_answer(x,CULINARY,'nl')
 def test_round(self):self.assertEqual([fmt(x) for x in (.975,.4875,.24375)],['1','½','¼'])
