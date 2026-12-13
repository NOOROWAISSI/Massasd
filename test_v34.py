import unittest,json,threading,urllib.request
from blend_ai import analyze
import server
class V34(unittest.TestCase):
 def test_schema_and_missing_field_retry(self):
  calls=[]
  def mock(path,payload):
   calls.append(payload)
   self.assertIn('speech',payload['format']['required'])
   self.assertIn('sumac',payload['format']['properties']['actions']['items']['properties']['id']['enum'])
   return {'message':{'content':json.dumps({'title':'Test'} if len(calls)==1 else {'title':'Tangy blend','speech':'Sumac adds tang.','details':['Use with chicken.'],'uses':['Roast chicken'],'actions':[]})}}
  out=analyze({'language':'en','base':'chicken','weight':1000,'items':{'sumac':1}},server.MIXABLE,'gemma3:4b',mock)
  self.assertEqual(out['speech'],'Sumac adds tang.')
  self.assertIn('speech',calls[1]['messages'][-1]['content'])
 def test_cache_bypass(self):
  http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
  t=threading.Thread(target=http.serve_forever,daemon=True);t.start()
  try:
   req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}/index.html',headers={'If-Modified-Since':'Wed, 01 Jan 2099 00:00:00 GMT'})
   with urllib.request.urlopen(req) as r:
    self.assertEqual(r.status,200);self.assertIn('no-store',r.headers['Cache-Control']);self.assertRegex(r.read().decode(),r'lab-v19\.js\?v=\d+')
  finally:http.shutdown();http.server_close();t.join()
