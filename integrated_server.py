"""Single-origin integration of the scanner catalogue and existing local AI Studio."""
import os, io, re, json
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, urlencode
import server as studio
ROOT=Path(__file__).resolve().parent
PRODUCTS=json.loads((ROOT/'scanner/products.json').read_text(encoding='utf-8'))
BY_ID={p['id']:p for p in PRODUCTS}
SITE_URL=os.environ.get('SITE_URL','').rstrip('/')
PORT=int(os.environ.get('MASSAD_PORT','3090'))
HOST=os.environ.get('MASSAD_HOST','127.0.0.1')
class Handler(studio.Handler):
    def html(self,body):
        b=body.encode('utf-8');self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlsplit(self.path);p=u.path;q=parse_qs(u.query)
        if re.fullmatch(r'/product/MSD-\d+',p) or (p in ('/','/index.html') and q.get('product')):
            return self.html((ROOT/'scanner/product.html').read_text(encoding='utf-8'))
        if p in ('/','/index.html'):
            return self.html((ROOT/'scanner/index.html').read_text(encoding='utf-8'))
        if p=='/studio.html':
            body=(ROOT/'index.html').read_text(encoding='utf-8').replace('MASAD AI Studio','MASSAD AI Studio')
            body=body.replace('</head>','<link rel="stylesheet" href="/massad-bridge.css"><link rel="icon" href="/scanner/assets/massad-logo-original-crop.png"></head>').replace('</body>','<script src="/massad-bridge.js"></script></body>')
            return self.html(body)
        if p=='/api/health':return self.reply(200,{'ok':True,'products':len(PRODUCTS),'ai':'local Ollama','siteConfigured':bool(SITE_URL)})
        m=re.fullmatch(r'/api/(qr|product-url)/(MSD-\d+)',p)
        if m:
            kind,pid=m.groups()
            if pid not in BY_ID:return self.reply(404,{'error':'Unknown product'})
            if not SITE_URL.startswith(('https://','http://')):return self.reply(503,{'error':'Set SITE_URL to the public website before generating QR codes.'})
            size=q.get('size',['100'])[0];size=size if size in ('100','110','200','250') else '100'
            url=SITE_URL+'/product/'+pid+'?'+urlencode({'size':size})
            if kind=='product-url':return self.reply(200,{'url':url})
            try:
                import qrcode
                img=qrcode.make(url);buf=io.BytesIO();img.save(buf,format='PNG');b=buf.getvalue();self.send_response(200);self.send_header('Content-Type','image/png');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
            except ImportError:return self.reply(503,{'error':'Install qrcode[pil] to enable QR generation.'})
        if p in ('/api/status','/api/cache-status','/api/chef-catalog'):return super().do_GET()
        # Do not expose source code, cache, .env or directory listings.
        from urllib.parse import unquote
        target=(ROOT/unquote(p).lstrip('/')).resolve()
        if not target.is_relative_to(ROOT) or not target.is_file() or target.suffix.lower() not in ('.js','.css','.webp','.png','.jpg','.jpeg','.svg','.json','.ico') or any(x.startswith('.') for x in target.relative_to(ROOT).parts):return self.send_error(404)
        if target.suffix=='.json' and target!=ROOT/'scanner/products.json' and target!=ROOT/'chef-catalog.json':return self.send_error(404)
        return super().do_GET()
    def do_HEAD(self):return self.send_error(405)
    def do_POST(self):
        if self.path=='/api/arabic-speech':
            if os.environ.get('MASSAD_ONLINE_TTS')!='1':
                return self.reply(503,{'error':'Online speech is disabled'})
            try:
                import asyncio, edge_tts
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=100000:return self.reply(400,{'error':'Invalid speech request size'})
                data=json.loads(self.rfile.read(n))
                text=data.get('text','')
                if not isinstance(text,str) or not 0<len(text)<=16000:return self.reply(400,{'error':'Invalid speech text'})
                async def synthesize():
                    audio=bytearray()
                    async for chunk in edge_tts.Communicate(text,'ar-EG-SalmaNeural',rate='-12%').stream():
                        if chunk['type']=='audio':audio.extend(chunk['data'])
                    return bytes(audio)
                audio=asyncio.run(asyncio.wait_for(synthesize(),timeout=90))
                if not audio:raise ValueError('Empty audio')
            except Exception as exc:
                return self.reply(502,{'error':'Arabic speech unavailable: '+str(exc)[:180]})
            self.send_response(200)
            self.send_header('Content-Type','audio/mpeg')
            self.send_header('Content-Length',str(len(audio)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(audio)
            return
        if self.path=='/api/scanner-chef-disabled':return self.reply(410,{'error':'Use MASSAD AI Studio.'})
        return super().do_POST()
if __name__=='__main__':
    print(f'MASSAD integrated: http://127.0.0.1:{PORT}/ (bind: {HOST})',flush=True)
    if HOST != '127.0.0.1':
        print('LAN mode: use only on a trusted private network. No authentication is configured.',flush=True)
    studio.BoundedHTTPServer((HOST,PORT),Handler).serve_forever()
