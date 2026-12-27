import os,sys,time,hashlib,json,subprocess as sp,shutil,sqlite3,ctypes,signal,http.client
from pathlib import Path as P
task=sys.argv[1]
out=P('evidence').resolve()
import tempfile,winreg as reg,random
home=P(tempfile.mkdtemp()).resolve()
for k in ['HOME','USERPROFILE','TMPDIR','TEMP','TMP','APPDATA','LOCALAPPDATA','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME','XDG_STATE_HOME']:
 p=home if k in ['HOME','USERPROFILE'] else home/k
 p.mkdir(exist_ok=True);os.environ[k]=str(p)
(home/'gh.cmd').write_text('@exit /b 1')
os.environ['PATH']=str(home)+';'+os.environ['PATH']
base=home/'fixtures'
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
if task=='unit':
 run('unit','go','test','./...')
 sys.exit(json.loads((out/'unit.json').read_text())['code'])
build()
if task not in ['normal','fresh','policy','edge']:
 exec(P('../'+('film' if '_' in task else task)+'.py').read_text(encoding='utf8'))
 sys.exit()
def ps(n,s):
 return run(n,'pwsh','-NoProfile','-Command',s)
def setup(letter):
 vol=ctypes.create_unicode_buffer(100)
 assert ctypes.windll.kernel32.GetVolumeNameForVolumeMountPointW(letter+':\\',vol,100)
 return r'Software\Microsoft\Windows\CurrentVersion\Explorer\BitBucket\Volume'+'\\'+vol.value[vol.value.index('{'):].rstrip('\\')
pol=r'Software\Microsoft\Windows\CurrentVersion\Policies\Explorer'
def read(key):
 try:
  with reg.OpenKey(reg.HKEY_CURRENT_USER,key) as h:return {reg.EnumValue(h,j)[0]:reg.EnumValue(h,j)[1:] for j in range(reg.QueryInfoKey(h)[1]) if reg.EnumValue(h,j)[0] in ['MaxCapacity','NukeOnDelete','NoRecycleFiles','RecycleBinSize']}
 except OSError as e:return e.winerror
def setval(k,n,v):
 with reg.CreateKey(reg.HKEY_CURRENT_USER,k) as h:reg.SetValueEx(h,n,0,reg.REG_SZ if isinstance(v,str) else reg.REG_DWORD,v)
 assert read(k)[n][0]==v
def bins(n,restore=''):
 return ps(n,"""$s=New-Object -ComObject Shell.Application;$b=$s.Namespace(10);foreach($i in $b.Items()){if ($i.Name -like 'qa-*'){ $i.Name; $i.Path; if($i.Name -like '"""+restore+"""*' -and '"""+restore+"""'.Length -gt 1){$s.Namespace($b.GetDetailsOf($i,1)).MoveHere($i,20);Start-Sleep -Milliseconds 700}}}""")
def disk(l):
 f=home/(l+'.vhdx');script=home/(l+'.txt')
 assert not P(l+':/').exists()
 script.write_text('create vdisk file="'+str(f)+'" maximum=512 type=expandable\nselect vdisk file="'+str(f)+'"\nattach vdisk\ncreate partition primary\nformat fs=ntfs quick\nassign letter='+l+'\n')
 run(l+'disk','diskpart','/s',script)
 print(l,shutil.disk_usage(l+':/'),read(setup(l)))
def trial(l,n,size,hold=False,restore=True):
 k=setup(l);p=P(l+':/qa-bin')/n;p.mkdir(parents=True)
 f=p/('qa-'+n+'.mp4');other=p/('qa-'+n)/f.name
 with f.open('wb') as h:
  chunk=os.urandom(1<<20)
  for j in range(size):h.write(chunk)
 other.parent.mkdir();shutil.copyfile(f,other)
 if n=='readonly':other.chmod(0o444)
 if n=='long':
  tail=P(*(['segment0123456789']*15))
  for x in [other.parent,p]:write(x/tail/'tiny',b'long')
 if n in ['junction','symlink']:
  ext=p.parent/('external'+n);write(ext/'file',b'sentinel')
  run(n+'link','cmd','/c','mklink','/J' if n=='junction' else '/D',other.parent/'outside',ext)
 args=[exe,'dupes','--root',p]
 report=json.loads(run(n+'scan',*args,'--json'))
 a=snap(n+'before',[p])
 print(n,read(k),read(pol),len(report.get('units') or []))
 if not report.get('units'):return
 u=report['units'][0];target=P(u['path']);keep=P(u['keep'])
 assert target in [other.parent,other,f];keep=f if target!=f else other;targetFile=other if target==other.parent else target
 if hold:h=targetFile.open('rb')
 try:
  if n.startswith('kill'):
   q=sp.Popen([*args,'--id',u['id'],'--yes'],stdout=sp.PIPE,stderr=sp.PIPE)
   while q.poll()==None and target.exists():time.sleep(.001)
   if q.poll()==None:q.kill()
   x,y=q.communicate();msg=str(q.returncode);save(n+'kill',[msg,x.decode(),y.decode()])
  else:msg=run(n+'move',*args,'--id',u['id'],'--yes')
 finally:
  if hold:h.close()
 b=snap(n+'after',[p])
 assert b.get(str(keep))==a[str(keep)]
 listing=bins(n+'bin','qa-'+n if restore else '')
 c=snap(n+'restored',[p])
 print(n,'gone',str(targetFile) not in b,'bin',('qa-'+n) in listing,'same',a==c,'message',msg[-160:])
 run(n+'history',exe,'history','--json')
if task=='fresh':
 for l,size in [('R',12),('S',180),('T',180),('U',12)]:
  disk(l);trial(l,l+'fresh',size)
else:
 k=setup('C');setval(k,'MaxCapacity',256);setval(k,'NukeOnDelete',0)
 trial('C','control',12)
 if task=='normal':
  trial('C','held',12,True)
  setval(k,'MaxCapacity',5);trial('C','small',12)
  setval(k,'MaxCapacity',25);trial('C','fill',16,restore=False);trial('C','next',16);bins('end','qa-fill')
  setval(k,'MaxCapacity',256);setval(k,'NukeOnDelete',1);trial('C','nuke',12)
 elif task=='policy':
  setval(pol,'NoRecycleFiles',1);trial('C','disabled',12)
  setval(pol,'NoRecycleFiles',0);setval(pol,'RecycleBinSize',1);trial('C','policy',12)
  setval(k,'MaxCapacity','5');trial('C','wrong',12)
  setval(k,'MaxCapacity',5)
  ps('acl',"""$p='HKCU:\\"""+k+"""';$a=Get-Acl $p;$a.AddAccessRule([Security.AccessControl.RegistryAccessRule]::new([Security.Principal.WindowsIdentity]::GetCurrent().User,'QueryValues','None','None','Deny'));Set-Acl $p $a""")
  trial('C','denied',12)

 elif task=='edge':
  for n in ['readonly','long','junction','symlink','kill1','kill2']:
   trial('C',n,12)
   if n in ['junction','symlink']:assert (P('C:/qa-bin')/('external'+n)/'file').read_bytes()==b'sentinel'
