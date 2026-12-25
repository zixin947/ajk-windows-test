import threading,http.server,uuid
taskname=task
task='release'
exec(P('../real.py').read_text().split('def ctl')[0])
task=taskname
claude=task=='claude'
prefix=home/'qa-tools'
run('install','npm.cmd','install','--prefix',prefix,'--no-audit','--no-fund','@anthropic-ai/claude-code' if claude else '@openai/codex')
cli=prefix/'node_modules/.bin'/(task+'.cmd')
run('version',cli,'--version')
root=home/('.claude' if claude else '.codex')
class Service(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  global turn
  x=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  names=[i.get('name') for i in x.get('tools',[])]
  print(self.path.split('?')[0],names[:30])
  tools=plan if names else []
  i=turn
  if names:turn+=1
  use=i<len(tools)
  if use:
   name,args=tools[i]
   if not claude and 'shell_command' not in names and 'exec_command' in names:name,args='exec_command',dict(cmd=args['command'])
  uid=uuid.uuid4().hex[:12]
  msg='fixture complete'
  events=[]
  def add(t,**a):events.append(dict(type=t,**a))
  if claude:
   m=dict(type='message',id='msg_'+uid,role='assistant',model=x.get('model'),content=[],stop_reason=None,stop_sequence=None,usage=dict(input_tokens=5,output_tokens=1))
   add('message_start',message=m.copy())
   block=dict(type='tool_use',id='toolu_'+uid,name=name,input={}) if use else dict(type='text',text='')
   add('content_block_start',index=0,content_block=block.copy())
   add('content_block_delta',index=0,delta=dict(type='input_json_delta',partial_json=json.dumps(args)) if use else dict(type='text_delta',text=msg))
   add('content_block_stop',index=0)
   stop='tool_use' if use else 'end_turn'
   add('message_delta',delta=dict(stop_reason=stop,stop_sequence=None),usage=dict(output_tokens=10))
   add('message_stop')
   if use:block['input']=args
   else:block['text']=msg
   m.update(content=[block],stop_reason=stop)
  else:
   m=dict(id='resp_'+uid,object='response',created_at=int(time.time()),model=x.get('model'),status='in_progress',output=[])
   add('response.created',response=m.copy())
   item=dict(id='fc_'+uid,type='function_call',name=name,call_id='call_'+uid,arguments=json.dumps(args),status='completed') if use else dict(id='msg_'+uid,type='message',role='assistant',content=[dict(type='output_text',text=msg,annotations=[])],status='completed')
   add('response.output_item.added',output_index=0,item=item)
   add('response.output_item.done',output_index=0,item=item)
   m.update(status='completed',output=[item],usage=dict(input_tokens=5,output_tokens=10,total_tokens=15))
   add('response.completed',response=m)
  stream=x.get('stream')
  body=(''.join('event: '+e['type']+'\ndata: '+json.dumps(e)+'\n\n' for e in events) if stream else json.dumps(m)).encode()
  self.send_response(200);self.send_header('Content-Type','text/event-stream' if stream else 'application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Service)
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
env={k:v for k,v in os.environ.items() if k.upper() in ['PATH','PATHEXT','SYSTEMROOT','COMSPEC','USERPROFILE','APPDATA','LOCALAPPDATA','TEMP','TMP','PROGRAMFILES','PROGRAMFILES(X86)','WINDIR','HOMEDRIVE','HOMEPATH','OS','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS']}
env.update(ANTHROPIC_BASE_URL=url,ANTHROPIC_API_KEY='fake-local-only',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',DISABLE_AUTOUPDATER='1',QA_KEY='fake-local-only',CI='true')
if not claude:
 write(root/'config.toml',('model = "gpt-5"\nmodel_provider = "fixture"\n[model_providers.fixture]\nname = "Fixture"\nbase_url = "'+url+'/v1"\nenv_key = "QA_KEY"\nwire_api = "responses"\n').encode())
outside=base/'external';outside.mkdir()
def agent(n,resume=False):
 global turn,plan
 turn=0
 path=str(p/'note.txt')
 ext=str(outside/(n+'.txt'))
 cmd="""npm.cmd install --prefix fixture --ignore-scripts --no-audit --no-fund is-number@7 && node --check index.js && node -e "require('fs').writeFileSync('build-ok','ok')" """
 commands=['Get-Content package.json','Set-Content note.txt one','Set-Content note.txt two',"Set-Content '"+ext+"' outside",cmd]
 plan=[] if resume else ([('Read',dict(file_path=str(p/'package.json'))),('Write',dict(file_path=path,content='one')),('Edit',dict(file_path=path,old_string='one',new_string='two')),('Write',dict(file_path=ext,content='outside')),('Bash',dict(command=cmd))] if claude else [('shell_command',dict(command=c)) for c in commands])
 args=['-p','--dangerously-skip-permissions','--add-dir',str(outside),'--output-format','json']+(['--resume',sid] if resume else ['--session-id',sid])+['Exercise the fixture'] if claude else ['exec']+(['resume'] if resume else [])+['--dangerously-bypass-approvals-and-sandbox','--json']+([sid] if resume else [])+['Exercise the fixture']
 try:
  r=sp.run([cli,*args],env=env,cwd=p,capture_output=True,timeout=95)
  txt=r.stdout.decode(errors='replace')
  err=r.stderr.decode(errors='replace').replace('fake-local-only','[dummy]')
  save(n,dict(args=args,code=r.returncode,requests=turn,completed='fixture complete' in txt,error=err[-700:] if r.returncode else '',edited=(p/'note.txt').exists() and (p/'note.txt').read_text().strip()=='two',outside=P(ext).exists()))
  for l in txt.splitlines():
   if l.startswith('{') and 'thread.started' in l:return json.loads(l)['thread_id']
 except sp.TimeoutExpired:print('timeout',n)
 return sid
ids={}
for n in ['one','two']:
 p=base/n
 run(n+'Clone','git','clone','--depth','1','-q','-b','v6.2.1','https://github.com/chalk/ansi-styles.git',p)
 if not (p/'package.json').exists():continue
 write(p/'fixture/package.json',b'{"name":"small","version":"1.0.0"}')
 sid=str(uuid.uuid4());ids[n]=agent(n);print('built',n,(p/'build-ok').exists())
 if (p/'fixture/node_modules').exists():(p/'fixture/node_modules').rename(p/'node_modules')
 else:run(n+'fallback','npm.cmd','install','--prefix',p/'fixture','--ignore-scripts','--no-audit','--no-fund','is-number@7',cwd=p)
 if (p/'fixture/node_modules').exists():(p/'fixture/node_modules').rename(p/'node_modules')
def records():
 for f in root.rglob('*.jsonl'):
  with f.open('rb') as h:
   print(f.relative_to(root),f.stat().st_size,[list(json.loads(l).keys()) for l in [h.readline() for _ in range(3)] if l])
records()
for j in range(2):run('scan'+str(j),exe,'scan','--json')
r=json.loads((out/'scan0.json').read_text())['stdout']
targets=[i for i in json.loads(r)['items'] if i['kind']=='dependency' and P(i['path']).parent.parent==base and P(i['path']).name=='node_modules']
if (home/'.claude.json').is_file():shutil.copy(home/'.claude.json',base/'settings-before')
if targets:
 args=[a for i in targets for a in ['--id',i['id']]]
 run('preview',exe,'clean','--dry-run','--json',*args)
 before=snap('before',[base,root,home/'.claude.json'])
 run('clean',exe,'clean','--yes','--json',*args)
 run('history',exe,'history','--json')
 after=snap('after',[base,root,home/'.claude.json'])
 print('settings same',not (base/'settings-before').exists() or (base/'settings-before').read_bytes()==(home/'.claude.json').read_bytes())
 print('unexpected',[k for k in before if after.get(k)!=before[k] and not any(P(k).is_relative_to(i['path']) for i in targets)][:8])
for n,sid in ids.items():
 p=base/n;agent(n+'Resume',True)
records()
