import unittest
from unittest.mock import Mock
import live_voice_v51 as v
import server
class VoiceTests(unittest.TestCase):
 def call(self,model,messages,lang='ar'):
  return v.reply(model,'gemma','gemma',server.CULINARY,server.SYSTEM,{'language':lang,'messages':messages,'context':{'servings':4}})
 def test_context(self):
  m=Mock(return_value={'message':{'content':'قطّع الباذنجان ثم حمّره، وأخبرني عندما تنتهي.'}})
  a=self.call(m,[{'role':'user','content':'كيف أعمل مقلوبة؟'},{'role':'assistant','content':'انقع الأرز.'},{'role':'user','content':'خلصت، شو أعمل؟'}]);self.assertIn('الباذنجان',a)
  p=m.call_args.args[1];self.assertIn('مقلوبة',p['messages'][0]['content']);self.assertEqual(p['messages'][-1]['content'],'خلصت، شو أعمل؟')
 def test_repair(self):
  m=Mock(side_effect=[{'message':{'content':'https://bad.example'}},{'message':{'content':'Add the spices to the broth, then simmer.'}}]);self.assertIn('broth',self.call(m,[{'role':'user','content':'What next?'}],'en'));self.assertEqual(m.call_count,2)
 def test_invalid(self):
  with self.assertRaises(ValueError):self.call(Mock(),[{'role':'system','content':'bad'}])
 def test_fail_closed(self):
  m=Mock(return_value={'message':{'content':'https://bad.example'}})
  with self.assertRaises(ValueError):self.call(m,[{'role':'user','content':'What next?'}],'en')
