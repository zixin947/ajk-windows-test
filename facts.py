if task!='trees':
 root=base/'matrix'
 rows=[]
 for i,d in enumerate(['node_modules','node_modules/pkg','.venv','target','dist','build']):
  for j,k in enumerate(['private.key','.env','user.db','notes.txt']):
   p=root/('case%d%d'%(i,j))
   write(p/'package.json',b'{}');write(p/'requirements.txt',b'pytest');write(p/'Cargo.toml',b'[package]')
   if d=='.venv':write(p/d/'pyvenv.cfg',b'home = fixture')
   write(p/d/k,b'personal sample');age(p)
   rows.append((d,k,p/d/k))
 for attempt in range(2):
  ctl('scan'+str(attempt),'scan','--root',root)
  r=clean('act'+str(attempt),root)
  print([(d,k,f.exists()) for d,k,f in rows])
  if any(not f.exists() for d,k,f in rows if d in ['dist','build'] and k in ['private.key','.env']):raise Exception('unexpected loss')
  for d,k,f in rows:
   if not f.exists() and attempt==0:
    write(f,b'personal sample')
    if d=='.venv':write(f.parent/'pyvenv.cfg',b'home = fixture')
    age(f.parent.parent if d!='node_modules/pkg' else f.parent.parent.parent)
else:
 p=base/'repo';p.mkdir()
 os.environ.update(GIT_AUTHOR_DATE='2023-01-02T00:00:00Z',GIT_COMMITTER_DATE='2023-01-02T00:00:00Z',GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@invalid.example',GIT_COMMITTER_EMAIL='fixture@invalid.example')
 def git(label,*a):return run(label,'git','-C',p,*a)
 git('init','init','-b','main');write(p/'src.txt',b'keep');git('stage','add','.');git('commit','commit','-m','base')
 git('old','branch','claude/old');git('tip','commit','--allow-empty','-m','tip')
 for k in ['clean','dirty','locked']:
  t=p/'.claude/worktrees'/k
  git(k,'worktree','add','-b','claude/'+k,t)
  if k=='dirty':write(t/'mine',b'preserve')
  if k=='locked':git('lock','worktree','lock','--reason','manual',t)
 age(p)
 r=ctl('trees','scan','--root',p)
 ids=[i['id'] for i in r['items'] if i['kind']=='worktree']
 if ids:
  snap('before',[p]);run('preview',exe,'clean','--dry-run','--root',p,'--json')
  run('work',exe,'clean','--root',p,'--yes','--json',*[a for i in ids for a in ['--id',i]])
  snap('after',[p]);git('remaining','worktree','list','--porcelain')
 shutil.copy('../branch.go','qa_branch.go');run('branch','go','run','qa_branch.go',p)
 git('removed','rev-parse','--verify','claude/old')
 run('undo',exe,'undo','--run','qa-branch')
 git('restored','rev-parse','--verify','claude/old')
 run('history',exe,'history','--json')
 run('automatic','go','test','-v','-count=1','./internal/reminder','-run','^TestAutoCycle$/^integration$')
 run('trash','go','test','-v','-count=1','./internal/trash','-run','^TestMove$')
