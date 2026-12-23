// Keeps one headless renderer open and runs page scripts sent to it.
//   node serve.mjs [width height]          then: node send.mjs script.js '<json args>'
// Files: the page reads and writes DIR (env NB_DIR) through this process.
// WebGPU is SwiftShader (docs/noise-budget.md, "Running it").
import {createServer} from 'node:http'
import {readFileSync,writeFileSync,mkdirSync,mkdtempSync,linkSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {createRequire} from 'node:module'
import {fileURLToPath} from 'node:url'
const here=fileURLToPath(new URL('.',import.meta.url)),root=join(here,'../..'),DIR=process.env.NB_DIR
if(!DIR)throw Error('set NB_DIR')
mkdirSync(DIR,{recursive:true});process.chdir(root)
const {chromium}=createRequire(import.meta.url)('playwright'),{build,preview}=await import('vite')
const W=+(process.argv[2]??1512),H=+(process.argv[3]??944),PORT=+(process.env.NB_PORT??9333)
const dist=mkdtempSync(join(tmpdir(),'nb-'))
const swap=(id,a,b)=>{const s=readFileSync(id.split('?')[0],'utf8'),t=s.replace(a,b);if(s===t)throw Error('patch '+id);return t}
const cfg={root,logLevel:'error',build:{outDir:dist,sourcemap:false,target:'es2022'},plugins:[{name:'nb',enforce:'pre',
 buildStart(){for(const[f,n]of[['tests/motion-paths.ts','motion'],['src/graph/observe.ts','graph'],['src/ui/device-picker.ts','picker'],['src/photometric/observe/psf.ts','psf'],['src/photometric/scene/units.ts','units'],['src/photometric/camera-optics.ts','optics']])
  this.emitFile({type:'chunk',id:join(root,f),fileName:'nb-'+n+'.js',preserveSignature:'strict'})},
 load(id){ // software start-up is slow; tools need the session itself
  if(id.endsWith('/gpu/context.ts'))return swap(id,'resolve(); }, 15000)','resolve(); }, 900000)')
  if(id.endsWith('/gpu/pass-graph.ts'))return swap(id,'const bits = pass.encode(enc, ctx);','const only = (globalThis as any).__only; if (only && !only.has(pass.name)) continue; const bits = pass.encode(enc, ctx);') // pages can run part of a frame
  if(id.endsWith('/src/headless.ts'))return swap(id,"session.renderer.setProfiling('headless', true);",'(window as any).__nb = session; session.scriptedRafActive = true;')}}]}
await build(cfg);const s=await preview({...cfg,preview:{host:'127.0.0.1',port:0}})
const b=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM??'/opt/pw-browsers/chromium',args:['--enable-unsafe-webgpu','--ignore-gpu-blocklist','--disable-gpu-watchdog','--enable-features=Vulkan','--use-webgpu-adapter=swiftshader','--use-angle=swiftshader','--use-vulkan=swiftshader','--no-sandbox','--js-flags=--max-old-space-size=6000']})
const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});p.setDefaultTimeout(0)
p.on('pageerror',e=>console.log('pageerror',e.message));p.on('console',m=>console.log(m.type(),m.text().slice(0,1500)))
await p.exposeFunction('__put',(n,x,k)=>writeFileSync(join(DIR,n),Buffer.from(x,'base64'),{flag:k?'a':'w'}))
await p.exposeFunction('__link',(a,b)=>linkSync(join(DIR,a),join(DIR,b)))
await p.exposeFunction('__get',(n,o,z)=>{const f=readFileSync(join(DIR,n));return[f.length,f.subarray(o,o+z).toString('base64')]})
await p.addInitScript({path:join(here,'hook.js')})
await p.goto(s.resolvedUrls.local[0]+'headless.html');await p.waitForFunction(()=>window.__nb?.renderer?.device,null,{timeout:0})
createServer((q,r)=>{let t='';q.on('data',x=>t+=x).on('end',async()=>{const{src,args}=JSON.parse(t),t0=Date.now()
 try{const v=await p.evaluate(({src,args})=>new Function('args','return(async()=>{'+src+'\n})()')(args),{src:readFileSync(join(here,'page.js'),'utf8')+src,args});r.end(JSON.stringify({s:(Date.now()-t0)/1000,v})+'\n')}
 catch(e){r.end(JSON.stringify({s:(Date.now()-t0)/1000,error:e.message.slice(0,3000)})+'\n')}})}).listen(PORT,'127.0.0.1',()=>console.log('ready'))
