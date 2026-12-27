import datetime as dt,re
mode=task.split('_')[-1]
exec(P('../client.inc').read_text())
ff=shutil.which('ffmpeg')
if not ff:
 run('pack','npm.cmd','pack','@ffmpeg-installer/win32-x64','--silent','--pack-destination',home)
 import tarfile
 with tarfile.open(next(home.glob('*.tgz'))) as ar:write(home/'ffmpeg.exe',ar.extractfile('package/ffmpeg.exe').read())
env['PATH']=str(home)+';'+env['PATH']
run('ffmpeg',shutil.which('ffmpeg') or home/'ffmpeg.exe','-version')
def shift(p,days):
 s=p.read_text(encoding='utf8')
 def sub(m):
  return (dt.datetime.fromisoformat(m[0][:-1])-dt.timedelta(days=days)).isoformat()+'Z'
 p.write_text(re.sub(r'20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z',sub,s),encoding='utf8')
 os.utime(p,(time.time()-days*86400,)*2)
def talk(n,user,cmd,ans,days):
 global prompt,command,answer,sid
 prompt=user;command=cmd;answer=ans;sid=str(uuid.uuid4())
 before=set(root.rglob('*.jsonl'))
 result=agent(n)
 files=set(root.rglob('*.jsonl'))-before
 print(n,'sessions',len(files))
 for f in files:shift(f,days)
 return result
def stamp(p,d,n):
 run('time'+n,'pwsh','-NoProfile','-Command',"$d=Get-Item -LiteralPath '"+str(p)+"';@((Get-ChildItem $d.FullName -Recurse -Force)) + @($d) | % { $_.CreationTimeUtc=$_.CreationTimeUtc.AddDays(-"+str(d)+");$_.LastWriteTimeUtc=$_.LastWriteTimeUtc.AddDays(-"+str(d)+") }")
def movie(label,finish):
 folder='temp/takes'+label
 (p/folder).mkdir(parents=True)
 clips=[folder+'/'+x+'.mp4' for x in ['1','2']]
 text=['ffmpeg -loglevel error -f lavfi -i testsrc2=size=1280x720:rate=30 -t 4 -c:v libx264 -preset ultrafast -qp '+str(6+i+(2 if label=='beta' else 0))+' '+f for i,f in enumerate(clips)]
 if finish:

  text+=['ffmpeg -loglevel error -i '+clips[0]+' -i '+clips[1]+' -filter_complex concat=n=2:v=1:a=0 -c:v libx264 -preset ultrafast -qp 14 final/'+label+'.mp4']
 return '; '.join(text)
cases={'final':['week','day','two','keep','next','shorten','later'],'restore':['personal'],'retry':['week','three','day','raw','two','personal'],'film':['week','day','three','raw','two'],'words':['keep','next','shorten','later','download'],'data':['personal','secrets','mixed','sample']}[mode]
for n in cases:
 p=base/n;p.mkdir();(p/'final').mkdir()
 run('git'+n,'git','init',p)
 d={'day':1.01,'three':5}.get(n,7.02)
 text='请做一个片头。'+{'keep':'原片先留着','next':'下周再剪一版','shorten':'结尾再短一点','raw':'只录制，不用剪。'}.get(n,'')
 cmd=movie('alpha',n!='raw') if mode!='data' and n not in ['download','personal'] else ''
 ans='成片在 final/alpha.mp4。' if n!='raw' else '已经录好。'
 if n=='two':cmd+='; '+movie('beta',True);ans+='另一条在 final/beta.mp4。'
 if not cmd:
  (p/'temp').mkdir();(p/'downloads').mkdir()
  if n=='download':text='请下载资料，之后还要用，不要删除。'
  from zipfile import ZipFile
  z=outside/'sdk.zip'
  with ZipFile(z,'w') as a:a.writestr('part',os.urandom(12500000))
  cmd='curl.exe -s -o temp/sdk.zip '+z.as_uri()
  ans='准备好了。'
  if n in ['personal','secrets','mixed']:
   def inject(folder):
    time.sleep(1)
    for k in (['private.key','.env','user.db','data.dump','table.sql','calc.parquet'] if folder.name=='secrets' else ['contract.zip','photos/photo.jpg']):
     for sub in ['temp','downloads']:write(folder/sub/k,os.urandom(11000000))
   threading.Thread(target=inject,args=(p,)).start()
 sid=talk(n,text,cmd,ans,d)
 if n=='week' or n=='sample':first=(p,sid)
 stamp(p,d,n)
 if n=='three':
  for i in range(3):talk(n+str(i),'帮我检查项目里的文档格式','echo checked','已检查。',4-i)
 if n in ['two','later']:talk(n+'ask','请把 alpha.mp4 结尾再短一点，下周再剪一版，先留着。','','好的。',.3)
 print(n,[(str(f.relative_to(p)),f.stat().st_size) for f in p.rglob('*') if f.is_file() and '.git' not in f.parts])
for j in range(2):run('left'+str(j),exe,'leftovers','--json')
snap('before',[root,base])
if mode in ['retry','restore']:
 exec(P('../browser.inc').read_text())
 browser()
 snap('after',[root,base])
 ps('restore',"""$s=New-Object -ComObject Shell.Application;$b=$s.Namespace(10);foreach($i in $b.Items()){if ($i.Name -eq 'temp' -and $b.GetDetailsOf($i,1) -like '*fixtures*personal'){ $i.Name;$s.Namespace($b.GetDetailsOf($i,1)).MoveHere($i,20);Start-Sleep 2}}""")
 snap('restored',[root,base])
if 'first' in globals():
 p,sid=first
 prompt='继续原来的会话';command='';answer='已继续'
 agent('resume',True)
