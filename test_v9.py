import unittest, threading, json, urllib.request
from unittest.mock import patch
import server
class TestChef(unittest.TestCase):
 def test_api(self):
  http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler); t=threading.Thread(target=http.serve_forever,daemon=True); t.start(); base=f'http://127.0.0.1:{http.server_port}'
  try:
   with urllib.request.urlopen(base+'/api/chef-catalog') as r: self.assertEqual(len(json.load(r)['products']),72)
   req=urllib.request.Request(base+'/api/chat',data=json.dumps({'messages':[{'role':'user','content':'Maak musakhan'}],'context':{'language':'nl','spiceId':'sumac','servings':3}}).encode(),headers={'Content-Type':'application/json'})
   with patch.object(server,'ollama',return_value={'message':{'content':'Test response'}}) as mock:
    with urllib.request.urlopen(req) as r:self.assertEqual(json.load(r)['answer'],'Test response')
    prompt=mock.call_args.args[1]['messages'][0]['content']; self.assertIn('"language": "nl"',prompt);self.assertIn('"selectedProduct": {"id": "sumac"',prompt);self.assertIn('"servings": 3',prompt)
  finally:http.shutdown();http.server_close()
if __name__=='__main__':unittest.main()
