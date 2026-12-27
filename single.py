import datetime as dt,re
task='claude'
disk('V')
exec(P('../client.inc').read_text())
exec(P('../browser.inc').read_text())
class Payload(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header('Content-Length',str(160<<20));self.end_headers()
  for i in range(160):self.wfile.write(os.urandom(1<<20))
stream=http.server.ThreadingHTTPServer(('127.0.0.1',0),Payload)
threading.Thread(target=stream.serve_forever,daemon=True).start()
p=P('V:/project');(p/'temp').mkdir(parents=True)
run('git','git','init',p)
prompt='帮我做一个片头，下载工具到临时目录';answer='已完成。';sid=str(uuid.uuid4())
command='curl.exe -s -o temp/qa-sdk.zip http://127.0.0.1:'+str(stream.server_port)+'/sdk.zip'
agent('work')
stream.shutdown()
assert (p/'temp/qa-sdk.zip').stat().st_size==160<<20
exec(P('../film.py').read_text()[P('../film.py').read_text().index('def shift'):P('../film.py').read_text().index('def movie')])
for f in root.rglob('*.jsonl'):shift(f,8)
stamp(p,8,'age')
save('prior',str(read(setup('V'))))
report=json.loads(run('find',exe,'leftovers','--json'))
a=snap('before',[p,root])
if report['units'] and all(P(u['path']).is_relative_to(p/'temp') for u in report['units']):
 browser()
snap('after',[p,root])
ps('check',"""$s=New-Object -ComObject Shell.Application; $s.Namespace(10).Items() | % { $_.Path; $_.Name }; Get-ChildItem -Force -Recurse -LiteralPath 'V:\$Recycle.Bin' | Select-Object Name,Length""")
