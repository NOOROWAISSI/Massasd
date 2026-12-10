import io,json,threading,unittest,urllib.request
from unittest.mock import patch
import server
class TestV13(unittest.TestCase):
 def test_stream_and_reference(self):
  http=server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=http.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{http.server_port}'
  original=urllib.request.urlopen
  def call(q,lang='en'):
   return original(urllib.request.Request(base+'/api/chat',data=json.dumps({'messages':[{'role':'user','content':q}],'context':{'language':lang,'servings':4},'stream':True}).encode(),headers={'Content-Type':'application/json'}))
  try:
   def mock(req,*args,**kwargs):
    if req.full_url.startswith(server.BASE):return io.BytesIO(b'{"message":{"content":"Hello chef"}}')
    return original(req,*args,**kwargs)
   with patch.object(server.urllib.request,'urlopen',side_effect=mock):
    with call('Give me the full recipe for Palestinian Musakhan') as r:
     self.assertIn('application/json',r.headers['Content-Type']);result=json.load(r);self.assertIn('musakhan',result['answer'].lower());self.assertEqual(result['source'],'editorial-reference-v50')
  finally:http.shutdown();http.server_close()
if __name__=='__main__':unittest.main()
