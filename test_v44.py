import unittest,json
from blend_ai import analyze
from server import MIXABLE
class V44(unittest.TestCase):
 def test_atlas_context_and_no_unverified_scores(self):
  def mock(path,payload):
   self.assertIn('Do not invent numeric compatibility ratings',payload['messages'][0]['content'])
   ctx=json.loads(payload['messages'][1]['content'])
   self.assertEqual(ctx['mode'],'atlas'); self.assertEqual(ctx['latest_change'],'sumac'); self.assertEqual(ctx['amounts_tsp_per_kg']['ground-cumin'],.5)
   return {'message':{'content':json.dumps({'title':'Bright earthy pairing','speech':'Sumac brings acidity to cumin.','details':['Try with roasted vegetables.'],'uses':['Roasted vegetables'],'actions':[]})}}
  out=analyze({'language':'en','base':'veg','items':{'sumac':.25,'ground-cumin':.5},'weight':1000,'latest':'sumac','mode':'atlas'},MIXABLE,'gemma3:4b',mock)
  self.assertEqual(out['title'],'Bright earthy pairing')
