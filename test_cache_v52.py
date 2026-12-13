import json, tempfile, threading, time, unittest, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
from smart_cache_v52 import PersistentCache, public_recipe, public_blend, public_advice, public_chat_blends
from load_guard_v52 import ModelGuard, BoundedHTTPServer, BusyError
import server

def clean(q):return [{'role':'user','content':q}]

class CacheTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'cache.sqlite3';self.cache=PersistentCache(self.path,'v1')
    def test_persistence_version(self):
        self.assertEqual(self.cache.run(['key'],lambda:'answer'),('answer','miss'))
        restarted=PersistentCache(self.path,'v1')
        self.assertEqual(restarted.run(['key'],lambda:self.fail('model called')),('answer','hit'))
        self.assertEqual(PersistentCache(self.path,'v2').run(['key'],lambda:'new'),('new','miss'))
    def test_expired_and_bounded(self):
        c=PersistentCache(self.path,'bounded',max_entries=2,ttl=100)
        for n in range(3):c.run([n],lambda:n)
        self.assertEqual(c.stats()['entries'],2)
        with c.connect() as db:db.execute('UPDATE answers SET created=0')
        self.assertEqual(c.run([2],lambda:10),(10,'miss'))
    def test_error_not_saved(self):
        def fail():raise ValueError('invalid')
        with self.assertRaises(ValueError):self.cache.run(['bad'],fail)
        self.assertEqual(self.cache.stats()['entries'],0)
        self.assertEqual(self.cache.run(['bad'],lambda:'corrected'),('corrected','miss'))
    def test_private_bypass(self):
        for n in range(2):self.assertEqual(self.cache.run(None,lambda:n),(n,'private-bypass'))
        self.assertEqual(self.cache.stats()['entries'],0)
    def test_aliases_and_constraints(self):
        a=public_recipe(clean('كيف اعمل مقلوبة وشو محتاجة بهار واعطيني الخطوات من الصفر'),{},'ar',4)
        b=public_recipe(clean('طريقة عمل المقلوبة'),{},'ar',4)
        self.assertIsNotNone(a);self.assertEqual(a,b)
        self.assertNotEqual(a,public_recipe(clean('طريقة عمل المقلوبة'),{},'ar',8))
        self.assertNotEqual(a,public_recipe(clean('recipe for maqluba'),{},'en',4))
        self.assertIsNone(public_recipe(clean('كيف اعمل مقلوبة بدون باذنجان'),{},'ar',4))
        self.assertIsNone(public_recipe(clean('طريقة عمل المقلوبة'),{'diet':'allergy'},'ar',4))
        self.assertIsNone(public_recipe(clean('طريقة عمل المقلوبة'),{'flavorDNA':{'private':'data'}},'ar',4))
        self.assertIsNone(public_recipe(clean('طريقة عمل المقلوبة')*2,{},'ar',4))
        self.assertIsNone(public_recipe(clean('recipe for pizza'),{'servings':{'private':'data'}},'en',4))
    def test_blend_keys(self):
        ids={'sumac','white-pepper'}; d={'base':'fish','items':{'sumac':1,'white-pepper':.5},'mode':'atlas','description':'Dish: Fish & seafood; Compare with catalog ID sumac'}
        k=public_blend(d,ids);self.assertIsNotNone(k)
        self.assertEqual(k,public_blend({**d,'items':{'white-pepper':.5,'sumac':1.0}},ids))
        self.assertNotEqual(k,public_blend({**d,'weight':500},ids))
        self.assertIsNone(public_blend({**d,'description':'private notes'},ids))
        self.assertIsNone(public_blend({**d,'latest':'private'},ids))
        self.assertIsNone(public_blend({**d,'dna':[1,2]},ids))
    def test_generic_advice_blend(self):
        self.assertEqual(public_advice(clean('What spices for fish?'),{},'en'),public_advice(clean('Which spices for fish?'),{},'en'))
        self.assertIsNotNone(public_advice(clean('What spices for fish?'),{},'en'))
        self.assertIsNone(public_advice(clean('What spices for fish without garlic?'),{},'en'))
        self.assertIsNotNone(public_chat_blends(clean('Suggest three spice blends for chicken'),{},'en'))
        self.assertIsNone(public_chat_blends(clean('Suggest three spice blends for chicken'),{'diet':'private'},'en'))
    def test_single_flight(self):
        lock=threading.Lock();count=0;start=threading.Barrier(10)
        def compute():
            nonlocal count
            with lock:count+=1
            time.sleep(.15);return 'ok'
        def work(_):start.wait();return self.cache.run(['same'],compute)
        with ThreadPoolExecutor(max_workers=10) as pool:results=list(pool.map(work,range(10)))
        self.assertEqual(count,1);self.assertTrue(all(v=='ok' for v,_ in results));self.assertEqual(sum(s=='miss' for _,s in results),1)
    def test_guard_queue(self):
        g=ModelGuard(workers=1,queue=1,wait=.15,deadline=2);g.begin();g.acquire();g.acquire()
        waiting=threading.Event()
        def worker():
            g.begin();waiting.set()
            try:g.acquire()
            except BusyError:return 'busy'
            finally:g.end()
        with ThreadPoolExecutor(max_workers=2) as pool:
            f=pool.submit(worker);waiting.wait()
            for _ in range(100):
                if g.stats()['waiting']==1:break
                time.sleep(.001)
            self.assertEqual(pool.submit(worker).result(),'busy');self.assertEqual(f.result(),'busy')
        g.end();self.assertEqual(g.stats()['active'],0);self.assertEqual(g.stats()['rejected'],2)
        g.begin();g.acquire();g.end()

class HTTPTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.cache=PersistentCache(Path(tmp.name)/'cache.sqlite','http')
        self.guard=ModelGuard(workers=1,queue=1,wait=.15,deadline=5)
        self.patches=[patch.object(server,'CACHE',self.cache),patch.object(server,'GUARD',self.guard)]
        for p in self.patches:p.start();self.addCleanup(p.stop)
        self.http=BoundedHTTPServer(('127.0.0.1',0),server.Handler);self.t=threading.Thread(target=self.http.serve_forever,daemon=True);self.t.start();self.addCleanup(self.stop)
        self.url=f'http://127.0.0.1:{self.http.server_port}'
    def stop(self):self.http.shutdown();self.http.server_close();self.t.join()
    def request(self,q,ctx=None):
        req=urllib.request.Request(self.url+'/api/chat',data=json.dumps({'messages':clean(q),'context':ctx or {'language':'en','servings':4}}).encode(),headers={'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=8) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as e:return e.code,json.load(e)
    def test_ten_concurrent_http(self):
        calls=[];start=threading.Barrier(10)
        def generate(*args):self.guard.acquire();calls.append(1);time.sleep(.25);return 'Validated soup recipe'
        def work(_):start.wait();return self.request('Recipe for tomato soup')
        with patch.object(server.culinary50,'generate_free_recipe',side_effect=generate):
            with ThreadPoolExecutor(max_workers=10) as pool:rows=list(pool.map(work,range(10)))
            self.assertEqual(len(calls),1);self.assertTrue(all(status==200 and d['answer']=='Validated soup recipe' for status,d in rows));self.assertEqual(self.request('How do I make tomato soup?')[1]['cache'],'hit')
        self.assertEqual(self.guard.stats()['active'],0)
    def test_overload_and_hot_cache(self):
        self.assertEqual(self.request('Recipe for maqluba')[0],200)
        entered=threading.Event();release=threading.Event()
        def generate(*args):self.guard.acquire();entered.set();release.wait(3);return 'Validated recipe'
        with patch.object(server.culinary50,'generate_free_recipe',side_effect=generate):
            with ThreadPoolExecutor(max_workers=3) as pool:
                f=pool.submit(self.request,'Recipe for tomato soup');self.assertTrue(entered.wait(2))
                g=pool.submit(self.request,'Recipe for pizza')
                for _ in range(100):
                    if self.guard.stats()['waiting']==1:break
                    time.sleep(.001)
                try:
                    status,d=self.request('Recipe for lasagna');self.assertEqual(status,503);self.assertEqual(d['code'],'busy')
                    status,d=self.request('How do I make maqluba?');self.assertEqual(status,200);self.assertEqual(d['cache'],'hit')
                    with urllib.request.urlopen(self.url+'/api/cache-status') as r:self.assertEqual(json.load(r)['model_load']['active'],1)
                    self.assertEqual(g.result()[0],503)
                finally:release.set()
                self.assertEqual(f.result()[0],200)
        self.assertEqual(self.guard.stats()['active'],0)
    def test_arabic_advice_reviewed_cache(self):
        obj={'intro':'هذه بهارات تناسب السمك.','spices':[{'id':'ground-cumin','tsp_per_kg':.5,'reason':'يعطي نكهة دافئة.','when':'قبل الشوي.'},{'id':'sumac','tsp_per_kg':.5,'reason':'يضيف حموضة لطيفة.','when':'قبل الشوي.'}],'alternative_blend_id':None,'tip':'ابدأ بكمية خفيفة.'}
        mocked={'message':{'content':json.dumps(obj,ensure_ascii=False)}}
        with patch.object(server,'ollama',return_value=mocked) as m:
            status,d=self.request('شو بهارات سمك',{'language':'ar','servings':4})
            self.assertEqual(status,200);self.assertIn('ملعقة صغيرة',d['answer']);self.assertEqual(d['cache'],'miss');self.assertEqual(m.call_count,2)
            status,d=self.request('اي بهارات سمك',{'language':'ar','servings':4})
            self.assertEqual(status,200);self.assertEqual(d['cache'],'hit');self.assertEqual(m.call_count,2)
    def test_failed_recipe_never_cached(self):
        with patch.object(server.culinary50,'generate_free_recipe',side_effect=ValueError('bad')):
            self.assertEqual(self.request('Recipe for pizza')[0],502)
        with patch.object(server.culinary50,'generate_free_recipe',return_value='Valid') as m:
            self.assertEqual(self.request('Recipe for pizza')[1]['cache'],'miss');m.assert_called_once()
            self.assertEqual(self.request('Recipe for pizza')[1]['cache'],'hit');m.assert_called_once()

if __name__=='__main__':unittest.main()
