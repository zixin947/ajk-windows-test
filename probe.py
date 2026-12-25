import os,sys,time,hashlib,json,subprocess as sp,shutil,sqlite3,ctypes,signal,http.client
from pathlib import Path as P
task=sys.argv[1]
out=P('evidence').resolve()
home=P(os.environ['USERPROFILE']).resolve()
base=home/'ajk-fixtures'
base.mkdir()
os.chdir('src')
exe=P.cwd()/'qa.exe'
def save(n,x):
 (out/(n+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def run(n,*a,cwd=None,env=None):
 a=list(map(str,a));t=time.monotonic()
 r=sp.run(a,capture_output=True,cwd=cwd,env=env,timeout=300)
 text=r.stdout.decode('utf8','replace')
 save(n,dict(cmd=a,code=r.returncode,seconds=round(time.monotonic()-t,3),stdout=text,stderr=r.stderr.decode('utf8','replace')))
 print(n,r.returncode)
 return text
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def age(p):
 for f in [*p.rglob('*'),p]:os.utime(f,(time.time()-2592000,)*2)
def snap(n,roots):
 d={}
 for root in roots:
  for path,dirs,files in os.walk(root):
   dirs[:]=[k for k in dirs if not os.lstat(P(path)/k).st_file_attributes&1024]
   for k in files:
    f=P(path)/k
    if f.is_symlink():continue
    try:d[str(f)]=[f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()]
    except OSError:d[str(f)]=['busy']
 save(n,d);return d
def build(desktop=False):
 run('build','go','build',*(['-tags','desktop,production'] if desktop else []),'-o',exe,'.')
 assert exe.exists()
def project(p,n):
 write(p/'package.json',b'{}');write(p/'node_modules/lib.js',b'a'*n);return p
def record(i,p,style='claude'):
 u='00000000-0000-0000-0000-%012d'%i
 line=json.dumps({'cwd':str(p)}).encode()
 if style=='claude':f=home/'.claude/projects/demo'/(u+'.jsonl')
 elif style=='cursor':f=home/'.cursor/chats/key'/u/'meta.json'
 else:
  f=home/'.codex'/('archived_sessions' if style=='archive' else 'sessions/2026/01/01')/('rollout-2026-01-01T01-01-01-'+u+'.jsonl')
  line=json.dumps(dict(type='session_meta',payload=dict(cwd=str(p)))).encode()
  if style=='zst':
   f=P(str(f)+'.zst');line=bytes.fromhex('28b52ffd a0')+len(line).to_bytes(4,'little')+(len(line)*8+1).to_bytes(3,'little')+line
 write(f,line);return f
def web():
 p=sp.Popen([exe,'web','--addr','127.0.0.1:0'],creationflags=sp.CREATE_NEW_PROCESS_GROUP,stdout=sp.PIPE,stderr=sp.DEVNULL)
 url=p.stdout.readline().decode().strip();print('web',url)
 def get(path):
  c=http.client.HTTPConnection('127.0.0.1',int(url.split(':')[-1]),timeout=20);c.request('GET',path);r=c.getresponse();body=r.read();c.close();print(path,r.status,len(body));return body
 try:
  assert url.startswith('http://127.0.0.1:') and b'html' in get('/')
  save('initial',json.loads(get('/api/state')))
  browser=next(x for x in [P('C:/Program Files/Google/Chrome/Application/chrome.exe'),P('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')] if x.exists())
  b=sp.Popen([browser,'--headless','--disable-background-networking','--no-first-run','--user-data-dir='+str(home/'qaBrowser'),url],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
  try:
   for j in range(40):
    time.sleep(1);s=json.loads(get('/api/progress'))
    if s['scan']['status']=='done':break
   save('state',json.loads(get('/api/state')))
  finally:
   if b.poll()==None:b.terminate()
   b.wait()
 finally:
  try:p.send_signal(signal.CTRL_BREAK_EVENT);p.wait(8)
  except Exception:
   if p.poll()==None:p.terminate()
   p.wait();print('forced stop')
  print('web exit',p.pid,p.returncode)
def sessions():
 build()
 save('dirs',{k:os.environ[k] for k in ['USERPROFILE','APPDATA','LOCALAPPDATA','TEMP']})
 projects=[]
 for i,k in enumerate(['claude','plain','zst','archive','cursor','devin','kiro','short name here','测试 folder','long','disk','tracked','secret','recent']):
  p=base/k
  if k=='disk':p=P('D:/ajk-second-volume') if P('D:/').exists() else p
  if k=='long':p=p.joinpath(*(['abcdef123456789']*18))
  project(p,10001+i);projects.append(p);v=str(p)
  if k=='tracked':
   run('init','git','init',p);run('add','git','-C',p,'add','.')
  if k=='secret':write(p/'node_modules/private.key',b'synthetic')
  if k=='plain':v=v.replace(chr(92),'/')
  if k=='archive':v=v[0].lower()+v[1:]
  if k=='short name here':
   buf=ctypes.create_unicode_buffer(1024);assert ctypes.windll.kernel32.GetShortPathNameW(v,buf,1024);v=buf.value;print('short',v)
  if k in ['devin','kiro']:
   f=P(os.environ['APPDATA'])/'devin/cli/sessions.db' if k=='devin' else P(os.environ['LOCALAPPDATA'])/'kiro-cli/data.sqlite3'
   f.parent.mkdir(parents=True,exist_ok=True);db=sqlite3.connect(f)
   db.execute('create table sessions(working_directory,last_activity_at,created_at)' if k=='devin' else 'create table conversations_v2(key,updated_at)')
   db.execute('insert into sessions values (?,1,1)' if k=='devin' else 'insert into conversations_v2 values (?,1)',(v,));db.commit();db.close()
  else:record(i,v,k if i<5 else 'claude')
  if k!='recent':age(p)
 for n in ['.claude','.codex','.cursor']:age(home/n)
 roots=projects+[home/n for n in ['.claude','.codex','.cursor','AppData/Roaming/devin','AppData/Local/kiro-cli']]
 def scans(prefix):
  for sh,cmd in [('ps',['pwsh','-NoProfile','-Command','./qa.exe scan --json;exit $LASTEXITCODE']),('bash',[str(P(shutil.which('git')).parent.parent/'bin/bash.exe'),'-c','./qa.exe scan --json'])]:run(prefix+sh,*cmd)
 scans('good')
 for j,v in enumerate([str(projects[0]).lower(),str(projects[0]).replace(chr(92),'/'),projects[7],'Z:/missing',base/'gone','//offline.invalid/share/folder']):record(100+j,v,'plain')
 for j,b in enumerate([b'{',b'',b'x'*2200000,bytes([255,254,253])]):record(200+j,'').write_bytes(b)
 scans('bad')
 a=snap('before',roots)
 run('plan',exe,'clean','--dry-run','--json')
 print('identical',a==snap('after',roots))
 web()
 print('locks',list((home/'.local/state/ajk').glob('*lock*')))
if task=='sessions':sessions()
elif task=='screen':
 build(True);project(base/'Preview',50000);record(1,base/'Preview')
 run('window','pwsh','-NoProfile','-File','../screen.ps1',exe,out)
elif task in ['claude','codex']:exec(P('../agents.py').read_text(encoding='utf8'))
else:exec(P('../real.py').read_text(encoding='utf8'))
