import os,sys,json,subprocess as sp,shutil,concurrent.futures as cf
from pathlib import Path
task=sys.argv[1]
out=Path('evidence').resolve()
os.chdir('src')
def run(name,args,env=None):
 r=sp.run(args,capture_output=True,env=env)
 for ext,data in [('out',r.stdout),('err',r.stderr)]:
  (out/(name+'.'+ext)).write_bytes(data)
 (out/(name+'.json')).write_text(json.dumps([args,r.returncode]),encoding='utf8')
 return r.returncode,r.stdout.decode('utf8','replace')
assert run('go',['go','version'])[0]==0
if task in ['build','vet','unit']:
 cmd=['go',task,'./...'] if task!='unit' else ['go','test','-json','./...']
 code,text=run(task,cmd)
 if task=='unit':
  events=[json.loads(l) for l in text.splitlines() if l.startswith('{')]
  counts={a:sum(e['Action']==a and 'Test' in e for e in events) for a in ['pass','fail','skip']}
  print(counts)
  assert counts['pass']>0
 if code:run(task+'2',cmd)
 sys.exit(code)
if task=='desktop':
 cmd=['go','build','-tags','desktop,production','-o','desk.exe','.']
 code,_=run('desktop',cmd)
 if code:run('desktop2',cmd)
 else:
  assert Path('desk.exe').stat().st_size>100000
  code,v=run('version',['.\\desk.exe','version'])
  assert v.strip()
 sys.exit(code)
assert run('cli',['go','build','-o','ajk.exe','.'])[0]==0
bash=Path(shutil.which('git')).parent.parent/'bin/bash.exe'
assert bash.exists(),bash
base=Path(os.environ['TEMP'])
root=base/'ajk-test-fixture'
cn=base/'ajk 测试 folder'
root.mkdir()
cn.mkdir()
try:
 home=base/'ajk-isolated-profile'
 home.mkdir()
 created=True
 env=os.environ.copy()
 for key in ['USERPROFILE','HOME','LOCALAPPDATA','APPDATA','TEMP','TMP']:
  p=home if key in ['USERPROFILE','HOME'] else home/key
  p.mkdir(parents=True,exist_ok=True)
  env[key]=str(p)
 for k in list(env):
  if k.startswith('XDG_'):del env[k]
 env.update(LANG='en_US.UTF-8',MSYS2_ARG_CONV_EXCL='*')
 long=cn.joinpath(*(['Segment0123456789']*16))
 for ix,p in enumerate([root,cn,long]):
  p.mkdir(parents=True,exist_ok=True)
  (p/'package.json').write_text('{}')
  for d,size in [('node_modules',3145728+ix),('.cache',1048576)]:
   (p/d).mkdir()
   (p/d/'data.bin').write_bytes(b'x'*size)
 print('long length',len(str(long)))
 expected={str(p/'node_modules'):3145728+i for i,p in enumerate([root,cn,long])}
 print(expected)
 def invoke(shell,label,cmd):
  args=[str(bash),'--noprofile','--norc','-c',cmd] if shell=='bash' else ['pwsh','-NoProfile','-Command',cmd+';exit $LASTEXITCODE']
  return run(shell+label,args,env)
 for shell in ['bash','ps']:
  invoke(shell,'shell','echo "$BASH_VERSION"' if shell=='bash' else '$PSVersionTable.PSVersion.ToString()')
  c,h=invoke(shell,'help','./ajk.exe help')
  assert not c and '--root' in h
  invoke(shell,'version','./ajk.exe version')
  invoke(shell,'invalid','./ajk.exe scan --invalid')
  invoke(shell,'empty','./ajk.exe scan --json')
  for ix,p in enumerate([root,cn,long]):
   for j in range(2):
    cmd='./ajk.exe scan --root "'+str(p)+'"'
    invoke(shell,str(ix)+'text'+str(j),cmd)
    invoke(shell,str(ix)+'json'+str(j),cmd+' --json')
 for i in range(2):
  with cf.ThreadPoolExecutor(2) as pool:
   list(pool.map(lambda s:invoke(s,'parallel'+str(i),'./ajk.exe scan --json --root "'+str(root)+'"'),['ps','bash']))
 for j in range(2):
  args=['./ajk.exe','scan','--root',str(root),'--json']
  pair=[sp.Popen(args,env=env,stdout=sp.PIPE,stderr=sp.PIPE) for _ in range(2)]
  print('overlap',j,[p.poll() for p in pair])
  for i,p in enumerate(pair):
   stdout,stderr=p.communicate(timeout=60)
   name='pair%d%d'%(j,i)
   (out/(name+'.out')).write_bytes(stdout)
   (out/(name+'.err')).write_bytes(stderr)
   (out/(name+'.json')).write_text(json.dumps([args,p.returncode]))
   assert p.returncode==0 and json.loads(stdout)['totalBytes']==3145728
 print('profile files',[str(p.relative_to(home)) for p in home.rglob('*') if p.is_file()])
 print('locks',[str(p) for r in [root,cn] for p in r.rglob('*lock*')])
 for p,n in expected.items():assert (Path(p)/'data.bin').stat().st_size==n
 for f in out.glob('*.out'):
  if 'json' in f.name or 'parallel' in f.name:
   data=json.loads(f.read_text(encoding='utf-8-sig'))
   got={i['path']:i['size']['bytes'] for i in data['items'] or []}
   print(f.name,got)
   index=1 if '1json' in f.name else 2 if '2json' in f.name else 0
   want=([3145728],[3145729,3145730],[3145730])[index]
   assert sorted(got.values())==want and data['totalBytes']==sum(want)
   assert all(any(os.path.samefile(k,p) and n==v for p,v in expected.items()) for k,n in got.items())
 for key,size in [('USERPROFILE',111),('LOCALAPPDATA',222),('APPDATA',333),('TEMP',444)]:
  p=Path(env[key])/'code'/'sample'
  (p/'node_modules').mkdir(parents=True)
  (p/'package.json').write_text('{}')
  (p/'node_modules'/'x').write_bytes(b'x'*size)
 env['HOME']=str(home/'other')
 for shell in ['ps','bash']:
  for j in range(2):
   code,text=invoke(shell,'profile'+str(j),'./ajk.exe scan --json')
   print(shell,'profile',code,json.loads(text)['totalBytes'])
 for shell in ['ps','bash']:
  for j in range(2):
   assert json.loads((out/(shell+'profile'+str(j)+'.out')).read_text(encoding='utf8'))['totalBytes']==111
  assert json.loads((out/(shell+'empty.out')).read_text(encoding='utf8'))['totalBytes']==0
  assert json.loads((out/(shell+'invalid.json')).read_text())[1]==2
finally:
 for d in [cn,root]+([home] if locals().get('created') else []):shutil.rmtree(d)
