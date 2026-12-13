import unittest
from blend_ai import validate_analysis
class V35(unittest.TestCase):
 def test_light_amount(self):
  ids={'sumac':'Sumac','sweet-paprika':'Sweet paprika','garlic-powder':'Garlic powder'}
  obj={'title':'Balanced blend','speech':'A fresh blend.','details':[],'uses':['Roast chicken'],'actions':[]}
  out=validate_analysis(obj,ids,dict.fromkeys(ids,.25),{},'chicken','en')
  self.assertIn('light starting amount',out['speech'])
  self.assertIn('avoid tasting raw meat',out['details'][0])
 def test_no_warning_for_pairing(self):
  out=validate_analysis({'title':'Sumac','speech':'Tangy.','details':[],'uses':[],'actions':[]},{'sumac':'Sumac'},{'sumac':.25},{'mode':'pairing'},'chicken','en')
  self.assertEqual(out['speech'],'Tangy.')
