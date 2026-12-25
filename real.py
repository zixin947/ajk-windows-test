import zipfile,tarfile,stat
if task in ['release','portable','oldfacts']:
 arch='arm64' if os.environ['RUNNER_ARCH']=='ARM64' else 'amd64'
 name='AJK-windows.zip' if task=='portable' else 'ajk-windows-'+arch+'.tar.gz'
 for target in ['SHA256SUMS',name]:
  run(target,'curl.exe','-fsSL','--retry','3','https://github.com/zixin947/ajk/releases/download/windows-v0.4.0/'+target,'-o',target)
 digest=hashlib.sha256(P(name).read_bytes()).hexdigest()
 print(name,digest)
 assert digest in {'ba2ac0cacf006619c82bef92bbbc53bd27dd217a5d12dc5b72d78eab2cbf441e','9b1d6a6c26ba3b8682cb26bd38c13f6e5aec1a37a8e926bdb99a8dea359646dc','9685126182a69f31d218850fb757f686c13b94b15ae093ab97141312ea61839f'}
 assert digest+'  '+name in P('SHA256SUMS').read_text()
 if task=='portable':
  exe=P.cwd()/'portable/AJK.exe';write(exe,zipfile.ZipFile(name).read('AJK.exe'));(exe.parent/'data').mkdir()
 else:
  with tarfile.open(name) as a:write(exe,a.extractfile(next(x for x in a if x.name.endswith('.exe'))).read())
else:build()
run('version',exe,'version')
def ctl(n,verb,*args):
 return json.loads(run(n,exe,verb,*args,'--json'))
def clean(n,root,*ids):
 args=['--root',root]+(['--safe'] if not ids else [v for i in ids for v in ['--id',i]])
 a=snap(n+'Before',[base])
 plan=ctl(n+'Preview','clean','--dry-run',*args)
 assert a==snap(n+'Checked',[base])
 paths=[P(i['path']) for i in plan['items'] if i['selected']]
 assert all(p.is_relative_to(root) for p in paths)
 print('selected',paths)
 r=ctl(n,'clean','--yes',*args)
 b=snap(n+'After',[base])
 changed=[k for k in a if b.get(k)!=a[k]]
 odd=[k for k in changed if not any(P(k).is_relative_to(p) for p in paths)]
 save(n+'Diff',dict(odd=odd,count=len(changed),size=sum(a[k][0] for k in changed if type(a[k][0])==int),reported=r['bytes']))
 run(n+'History',exe,'history','--json')
 assert not odd,odd[:2]
 return r
def cases():
 root=base/'cases'
 for i,k in enumerate(['old','recent','tracked','protect','secret','database','busy','junction','symbol','readonly','测试 folder','long','manual']):
  p=root/k
  if k=='long':p=p.joinpath(*(['abcdefghijklmn']*19))
  project(p,100000+i)
  if k=='tracked':
   run('init','git','init',p);run('add','git','-C',p,'add','.')
  if k=='protect':run('protect',exe,'protect','add',p)
  if k in ['secret','database']:write(p/'node_modules'/('private.key' if k=='secret' else 'user.db'),b'synthetic')
  if k in ['junction','symbol']:
   outside=base/'outside';write(outside/'keep',b'original')
   run(k,'cmd.exe','/c','mklink','/J' if k=='junction' else '/D',p/'node_modules/link',outside)
  if k=='readonly':os.chmod(p/'node_modules/lib.js',stat.S_IREAD)
  if k not in ['recent','manual']:age(p)
 for i in range(2):
  with open(root/'busy/node_modules/lib.js','rb') as held:
   r=ctl('scan'+str(i),'scan','--root',root)
   if i==0:clean('safe',root)
   item=next((x for x in r['items'] if 'busy' in x['path']),None)
   if item:clean('held'+str(i),root,item['id'])
  for k in ['busy','junction','symbol']:
   p=root/k/'node_modules'
   if not p.exists():print('gone',k)
 r=ctl('manualScan','scan','--root',root)
 ids=[x['id'] for x in r['items'] if any(k in P(x['path']).parts for k in ['manual','junction','symbol','readonly','long','测试 folder'])]
 if ids:clean('manual',root,*ids)
 ctl('post','scan','--root',root)
def projects():
 for k,repo,tag in [('node','sindresorhus/is-number','main'),('rust','dtolnay/itoa','1.0.15'),('py','pallets/itsdangerous','2.2.0')]:
  if k=='node':repo,tag='chalk/ansi-styles','v6.2.1'
  p=base/k
  run(k+'Clone','git','clone','-q','--depth','1','--branch',tag,'https://github.com/'+repo+'.git',p)
  if not p.exists():continue
  cmds={'node':[['npm.cmd','install','--ignore-scripts','--no-audit','--no-fund'],['node','--check','index.js']], 'rust':[['cargo','build']], 'py':[['python','-m','venv','.venv'],['.venv/Scripts/python.exe','-m','pip','install','pytest'],['.venv/Scripts/python.exe','-m','compileall','-q','src']]}[k]
  for j,c in enumerate(cmds):run(k+str(j),*c,cwd=p)
  age(p)
  r=ctl(k+'Scan','scan','--root',p)
  clean(k+'Safe',p)
  for j,c in enumerate(cmds):run(k+'Again'+str(j),*c,cwd=p)
def recovery():
 for j in range(2):
  p=project(base/('break'+str(j)),512);d=p/'node_modules'
  for i in range(7000):write(d/str(i),b'fixture')
  age(p);snap('pre'+str(j),[p])
  args=[str(exe),'clean','--root',str(p),'--safe','--yes','--json']
  q=sp.Popen(args,stdout=sp.PIPE,stderr=sp.PIPE)
  while q.poll()==None:
   if not d.exists():
    time.sleep(.08)
    if q.poll()==None:q.kill()
    break
   time.sleep(.002)
  a,b=q.communicate();save('interrupted'+str(j),[args,q.returncode,a.decode(),b.decode()])
  snap('mid'+str(j),[p]);run('restart'+str(j),exe,'history','--json');ctl('rescan'+str(j),'scan','--root',p)
  project(p/'next',200);age(p/'next');clean('continue'+str(j),p/'next')
 print('locks',list((home/'.local/state/ajk').glob('*lock*')))
if task=='projects':projects()
elif task=='recovery':recovery()
elif task in ['facts','oldfacts','trees']:exec(P('../facts.py').read_text())
elif task=='extra':exec(P('../extra.py').read_text())
elif task=='languages':exec(P('../languages.py').read_text())
else:cases()
