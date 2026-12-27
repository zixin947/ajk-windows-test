import zipfile
for j in range(2):
 p=base/str(j)
 for d in ['node_modules','.next','target']:
  for n in ['private.key','.env','user.db','plain.txt']:
   folder=p/('project'+d+n)
   write(folder/'package.json',b'{}');write(folder/'Cargo.toml',b'[package]')
   write(folder/d/n,b'controlled')
 age(p)
 run('scan'+str(j),exe,'scan','--root',p,'--json')
 run('plan'+str(j),exe,'clean','--root',p,'--safe','--dry-run','--json')
 snap('pre'+str(j),[p])
 run('clean'+str(j),exe,'clean','--root',p,'--safe','--yes','--json')
 snap('post'+str(j),[p])
 print('remaining',[str(x.relative_to(p)) for x in p.rglob('*') if x.name in ['private.key','.env','user.db','plain.txt']])
setval(setup('C'),'MaxCapacity',1024)
for n in ['zip','hard','junction','modified','both','latest']:
 p=base/n;f=p/'qa-data.mp4';q=p/'qa-folder'/f.name
 write(q,os.urandom(12000000))
 if n=='zip':
  with zipfile.ZipFile(p/'qa-folder.zip','w') as z:z.write(q,q.name)
 elif n=='hard':os.link(q,f)
 elif n=='junction':run('link','cmd','/c','mklink','/J',p/'link',q.parent)
 else:shutil.copyfile(q,f)
 args=[exe,'dupes','--root',p,'--json']
 u=json.loads(run(n+'scan',*args))['units']
 print(n,len(u or []))
 if not u:continue
 if n=='modified':
  for x in [f,q]:x.write_bytes(os.urandom(12000000))
 if n=='latest':q.write_bytes(os.urandom(12000000))
 a=snap(n+'Before',[p])
 ids=['--id',u[0]['id']]
 if n=='both':ids+=['--id',u[0]['id']+':keep']
 run(n+'move',*args,*ids,'--yes')
 b=snap(n+'After',[p]);print(n,'survived',sum(b.get(k)==v for k,v in a.items()))
 assert any(b.get(k)==v for k,v in a.items())
 bins(n+'bin')
