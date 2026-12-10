import unittest,json
from blend_ai import analyze
from server import MIXABLE
class TestDNA(unittest.TestCase):
 def test_ai_generated_dna(self):
  def mock(path,payload):
   self.assertIn('personalized blend',payload['messages'][0]['content']); self.assertIn('Smoky',payload['messages'][1]['content'])
   return {'message':{'content':json.dumps({'title':'Warm blend','speech':'Try this blend','details':['Aromatic'],'uses':['Rice'],'actions':[{'type':'add','id':'ground-cumin','amount':.5,'reason':'Earthy'},{'type':'add','id':'invented','amount':1,'reason':'bad'},{'type':'add','id':'ground-cumin','amount':.5,'reason':'duplicate'}]})}}
  out=analyze({'language':'en','base':'rice','weight':500,'items':{},'mode':'dna','dna':{'traits':{'Smoky':25}}},MIXABLE,'mock',mock)
  self.assertEqual([a['id'] for a in out['actions']],['ground-cumin'])
