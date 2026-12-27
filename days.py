import datetime as dt,re
task='codex'
exec(P('../client.inc').read_text())
exec(P('../film.py').read_text()[P('../film.py').read_text().index('def shift'):P('../film.py').read_text().index('def movie')])
p=base/'editor';p.mkdir()
run('git','git','init',p)
run('pack','npm.cmd','pack','@ffmpeg-installer/win32-x64','--silent','--pack-destination',home)
import tarfile
with tarfile.open(next(home.glob('*.tgz'))) as ar:write(home/'ffmpeg.exe',ar.extractfile('package/ffmpeg.exe').read())
folder=p/'temp/takes';folder.mkdir(parents=True);(p/'final').mkdir()
cmd='; '.join(['ffmpeg -loglevel error -f lavfi -i testsrc2=size=1280x720:rate=30 -t 4 -c:v libx264 -preset ultrafast -qp '+str(i+5)+' temp/takes/'+str(i)+'.mp4' for i in [1,2]]+['ffmpeg -loglevel error -i temp/takes/1.mp4 -i temp/takes/2.mp4 -filter_complex concat=n=2:v=1:a=0 -c:v libx264 -preset ultrafast -qp 14 final/alpha.mp4'])
talk('film','请做一个片头。',cmd,'成片在 final/alpha.mp4。',5)
stamp(p,5,'film')
for j in range(4):
 run('day'+str(j),exe,'leftovers','--json')
 if j==3:break
 prev=set(root.rglob('*.jsonl'))
 answer='检查完毕。';plan=[];turn=0
 q=sp.Popen([cli,'app-server'],env=env,cwd=p,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL)
 timer=threading.Timer(55,q.kill);timer.start()
 def send(i,method,params):
  a=dict(method=method,params=params)
  if i:a['id']=i
  q.stdin.write(json.dumps(a).encode()+b'\n');q.stdin.flush()
 def recv(i):
  for line in q.stdout:
   x=json.loads(line)
   if x.get('error'):print('error',x['error'].get('code'))
   if (i and x.get('id')==i) or (not i and x.get('method')=='turn/completed'):return x
 try:
  send(1,'initialize',dict(clientInfo=dict(name='qa',title='QA',version='1.0')));recv(1);send(None,'initialized',{})
  send(2,'thread/start',dict(cwd=str(p),model='gpt-5',modelProvider='fixture',approvalPolicy='never'))
  tid=recv(2)['result']['thread']['id']
  send(3,'turn/start',dict(threadId=tid,input=[dict(type='text',text='请检查文档中的标点'+str(j),text_elements=[])]))
  print('turn',bool(recv(None)))
 finally:
  q.stdin.close()
  try:q.wait(5)
  except sp.TimeoutExpired:q.kill();q.wait()
  timer.cancel()
 for f in set(root.rglob('*.jsonl'))-prev:
  print('source',json.loads(f.open(encoding='utf8').readline())['payload']['source']);shift(f,4-j)
