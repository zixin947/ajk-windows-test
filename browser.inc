def browser():
 web=sp.Popen([exe,'web','--addr','127.0.0.1:0'],stdout=sp.PIPE,stderr=sp.DEVNULL)
 try:
  address=web.stdout.readline().decode().strip();assert address.startswith('http://127.0.0.1:')
  binary=next(x for x in [P('C:/Program Files/Google/Chrome/Application/chrome.exe'),P('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')] if x.exists())
  profile=home/'headless'
  b=sp.Popen([binary,'--headless','--disable-background-networking','--no-first-run','--remote-debugging-port=0','--user-data-dir='+str(profile),address],stdout=sp.DEVNULL,stderr=sp.DEVNULL)
  try:
   time.sleep(6);port=(profile/'DevToolsActivePort').read_text().splitlines()[0]
   run('ui','node','../ui.mjs',port,out)
  finally:b.terminate();b.wait()
 finally:web.terminate();web.wait()
 run('history',exe,'history','--json')
