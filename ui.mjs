import fs from 'node:fs'
const [port,dir]=process.argv.slice(2),wait=ms=>new Promise(r=>setTimeout(r,ms))
const tab=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(t=>t.type==='page'&&t.url.startsWith('http://127.0.0.1:'))
const ws=new WebSocket(tab.webSocketDebuggerUrl)
await new Promise(r=>ws.onopen=r)
let id=0
function rpc(method,params={}){return new Promise(r=>{ws.onmessage=e=>{let m=JSON.parse(e.data);if(m.id===id)r(m.result)};ws.send(JSON.stringify({method,params,id:++id}))})}
const ev=async expression=>(await rpc('Runtime.evaluate',{expression,returnByValue:true})).result.value
async function shot(n){await wait(900);fs.writeFileSync(dir+'/'+n+'.txt',await ev('document.body.innerText'));fs.writeFileSync(dir+'/'+n+'.png',Buffer.from((await rpc('Page.captureScreenshot')).data,'base64'))}
async function click(s){
 let xy=await ev('(()=>{let e='+s+';if(!e)return null;e.scrollIntoView({block:"center"});let b=e.getBoundingClientRect();return {x:b.x+b.width/2,y:b.y+b.height/2}})()')
 if(!xy)throw Error(s)
 await wait(500)
 for(let type of ['mousePressed','mouseReleased'])await rpc('Input.dispatchMouseEvent',{type,...xy,button:'left',clickCount:1})
 await wait(800)
}
for(let i=0;i<8;i++){if(await ev('!!document.querySelector(".left-head input, [data-row=left] input")'))break;await wait(1000)}
await shot('home')
await click('document.querySelector(".card[data-row=junk] .group-row input")')
await shot('whole')
for(let i=0;i<4;i++){
 let s='document.querySelector(".card .group-head[aria-expanded=false],.left-head button[aria-expanded=false]")'
 if(await ev('!!document.querySelector(".twin input")'))break
 if(!await ev('!!'+s))break
 await click(s)
}
await shot('open')
let pick='document.querySelector(".twin input")'
if(!await ev('!!'+pick))throw Error('no individual row')
if(!await ev(pick+'.checked'))await click(pick)
await shot('picked')
await click('document.querySelector(".dock-acts .ink:not([hidden])")')
await shot('confirm')
if(!await ev('!!document.querySelector("dialog .pair")'))throw Error('no recycle sheet')
await click('document.querySelector("dialog .danger")')
await wait(4000);await shot('result')
await click('document.querySelectorAll(".nav button")[1]');await shot('history')
ws.close()
