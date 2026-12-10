import unittest,json
from culinary_v32 import *
from server import MIXABLE
Q='Ik heb 1 kg kip, MASSAD sumak, zoet paprikapoeder en knoflookpoeder. Kun je drie verschillende milde kruidenmixen voorstellen?'
class V32(unittest.TestCase):
 def test_intent(self):self.assertTrue(blend_intent(Q));self.assertFalse(blend_intent('What can I cook with chicken?'))
 def test_pantry(self):self.assertEqual({p['id'] for p in allowed_products(Q,MIXABLE)},{'sumac','sweet-paprika','garlic-powder'})
 def test_validate(self):
  def make(i,spices):return {'title':str(i),'flavor':'Milde smaak','timing':'Voeg toe voor het grillen.','spices':[{'id':k,'tsp_per_kg':v} for k,v in spices.items()]}
  obj={'blends':[make(1,{'sumac':3,'sweet-paprika':1}),make(2,{'sweet-paprika':3,'sumac':1}),make(3,{'garlic-powder':2,'sumac':1})]};a=allowed_products(Q,MIXABLE);self.assertEqual(len(validate(obj,a,3,'nl')),3)
  obj['blends'][2]=make(3,{'ground-cumin':1});self.assertRaises(ValueError,validate,obj,a,3,'nl')
  obj['blends'][2]=make(3,{'sumac':3,'sweet-paprika':1});self.assertRaises(ValueError,validate,obj,a,3,'nl')
