"""Local preview. The museum's image server refuses localhost pages, so serve the downloaded 843px copies instead."""
import http.server,json,os,re
B=os.path.expanduser('~/personal-projects/connect-the-dots'); M={w['image_id']:w['id'] for w in json.load(open(B+'/works.json'))}
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=B+'/site',**k)
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def do_GET(s):
        p=s.path.split('?')[0]; m=re.match(r'/iiif/([0-9a-f-]{36})/',p)
        if m and m[1] in M: b=open(f'{B}/img/{M[m[1]]}.jpg','rb').read(); t='image/jpeg'
        elif p=='/app.js': b=open(B+'/site/app.js').read().replace('https://www.artic.edu/iiif/2/','/iiif/').encode(); t='text/javascript'
        else: return super().do_GET()
        s.send_response(200); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
http.server.ThreadingHTTPServer(('127.0.0.1',8977),H).serve_forever()
