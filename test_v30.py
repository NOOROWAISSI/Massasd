import unittest
from culinary_v30 import *
class Regression(unittest.TestCase):
 def test_options(self):
  self.assertTrue(clean_answer('1. OPTION | A | Inspired | 45 | B').startswith('OPTION |'))
  self.assertEqual(options_answer({'options':[{'title':x,'category':'Inspired','minutes':30,'description':'Try this dish'} for x in ('Roast','Soup','Salad')]},'en').count('OPTION |'),3)
 def test_language(self):
  self.assertEqual(language('Welke MASSAD-kruiden passen het beste bij gegrilde kip? Ik hou van milde smaken.','en'),'nl')
  self.assertEqual(language('What can I cook with chicken and onions?','nl'),'en')
 def test_safety(self):
  self.assertTrue(issues('Rinse the chicken and cook it.','en'))
  self.assertTrue(issues('Cook the fish to 74°C.','en'))
  self.assertTrue(issues('Cooking video: [Insert Video Link Here]','en'))
 def test_recipe(self):
  q={'role':'user','content':'I want to cook traditional Palestinian Maqluba for 4 people.'}; a=maqluba_reference([q],{},'en');self.assertIn('750 ml',a);self.assertIn('uncooked rice',a)
  b=maqluba_reference([q,{'role':'assistant','content':a},{'role':'user','content':"Actually, make it for 6 people. I don't have cardamom, and I prefer mild seasoning."}],{},'en');self.assertIn('1125 ml',b);self.assertIn('600 g basmati rice',b);self.assertNotIn('cardamom',b.lower());self.assertIn('6 servings',b)
if __name__=='__main__':unittest.main()
