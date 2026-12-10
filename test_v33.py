import unittest,json,io
from unittest.mock import patch
from blend_ai import analyze
from culinary_v33 import timing_text,parse_object
from culinary_v32 import validate
import server
class V33(unittest.TestCase):
 def test_retry_lab(self):
  calls=[]
  def mock(path,payload):
   calls.append(payload)
   return {'message':{'content':'bad' if len(calls)==1 else json.dumps({'title':'Milde mix','speech':'Deze mix is aards en fris.','details':['Sumak geeft zuur.'],'uses':['Kip'],'actions':[]})}}
  out=analyze({'language':'nl','base':'chicken','weight':1000,'items':{'sumac':1}},server.MIXABLE,'gemma3:4b',mock)
  self.assertEqual(len(calls),2);self.assertEqual(out['title'],'Milde mix')
 def test_measurement(self):
  with self.assertRaises(ValueError):timing_text('Voeg 0.25 tsp toe.','nl')
  self.assertEqual(timing_text('Voeg toe voor het grillen.','nl'),'Voeg toe voor het grillen.')
 def test_single_spice(self):
  with self.assertRaises(ValueError):validate({'blends':[{'title':'Sumak','flavor':'Fris','timing':'Voeg toe na het grillen.','spices':[{'id':'sumac','tsp_per_kg':1}]}]},server.MIXABLE,1,'nl')
 def test_model_options(self):
  with patch.object(server.urllib.request,'urlopen',return_value=io.BytesIO(b'{}')) as m:
   server.ollama('/api/chat',{'model':'qwen3.5:4b','options':{'num_ctx':8192}})
   p=json.loads(m.call_args.args[0].data);self.assertEqual(p['think'],False);self.assertEqual(p['options']['num_ctx'],4096)
 def test_fenced_json(self):self.assertEqual(parse_object('```json\n{"x":1}\n```'),{'x':1})
