for k,repo,tag in [('python','pallets/itsdangerous','2.2.0'),('rust','dtolnay/itoa','1.0.15'),('node','chalk/ansi-styles','v6.2.1')]:
 p=base/k
 run(k+'clone','git','clone','--depth','1','-b',tag,'https://github.com/'+repo+'.git',p)
 if not p.exists():continue
 py=p/'.venv/Scripts/python.exe'
 if k=='python':write(p/'requirements.txt',b'pytest')
 for j in range(2):
  def do(n,*a):run(k+n+str(j),*a,cwd=p)
  if k=='python':
   do('venv','python','-m','venv','.venv')
   do('pip',py,'-m','pip','install','-r','requirements.txt')
   do('build',py,'-m','compileall','-q','src')
   do('check',py,'-c','import pytest;print(pytest.__version__)')
  elif k=='rust':do('build','cargo','build')
  else:
   do('install','npm.cmd','install','--ignore-scripts','--no-audit','--no-fund','--fetch-retries=1')
   do('build','node','--input-type=module','-e',"import s from './index.js';import fs from 'node:fs';fs.writeFileSync('styles.json', JSON.stringify(s))")
  if j:break
  age(p)
  s=ctl(k+'scan','scan','--root',p)
  files={}
  for x in p.rglob('*'):
   if x.is_file() and x.relative_to(p).parts[0] in ['node_modules','target','.venv']:
    st=x.stat();files[str(x.relative_to(p))]=[st.st_size,st.st_ino,st.st_nlink]
  save(k+'links',files)
  clean(k+'default',p)
  s=ctl(k+'post','scan','--root',p)
  ids=[i['id'] for i in s['items'] if P(i['path']).name in ['.venv','node_modules','target'] and not i['protected']]
  if ids:clean(k+'manual',p,*ids)
