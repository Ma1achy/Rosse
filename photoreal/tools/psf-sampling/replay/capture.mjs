// node capture.mjs <out dir> <view> ...     views below. Capture the march's inputs with software WebGPU (no graphics card).
// SCRIPT=gpu.js QUERY='?matchedRays=1': the shader's own rebuild instead, for check_gpu.py.
// Small canvas, full-frame pixel scale: the brick tree refines as it would for the 1280 x 800 frame, over all directions.
import {mkdirSync,mkdtempSync,readFileSync as read,rmSync,writeFileSync,appendFileSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {tmpdir} from 'node:os'
import {createRequire} from 'node:module'
const here=new URL('.',import.meta.url).pathname,root=resolve(here,'../../..'),OUT=resolve(process.argv[2]);mkdirSync(OUT,{recursive:true});process.chdir(root)
const {build,preview}=await import(join(root,'node_modules/vite/dist/node/index.js')),{chromium}=createRequire(import.meta.url)('playwright')
// scene, first pose of the flight, frames, zoom on top of the 1280 x 800 frame
const VIEWS={sun:['sun',0,1,1],disc:['disc',60,1,1],face:['face',0,1,1],edge:['edge',0,1,1],star:['sun',0,1,12]}
const src=read(join(here,'lib.js'),'utf8')+read(join(here,process.env.SCRIPT??'dump.js'),'utf8'),dist=mkdtempSync(join(tmpdir(),'mr-'))
const cfg={root,envDir:false,cacheDir:join(tmpdir(),'vite-mr'),configLoader:'runner',logLevel:'error',build:{outDir:dist,sourcemap:false},plugins:[{name:'x',enforce:'pre',
 buildStart(){for(const[f,n]of[['tests/motion-paths.ts','motion'],['src/bench/scenarios.ts','scenarios']])this.emitFile({type:'chunk',id:join(root,f),fileName:'hb-'+n+'.js',preserveSignature:'strict'})},
 load(id){if(!id.endsWith('/gpu/context.ts'))return;const a=read(id,'utf8'),b=a.replace('}, 15000);','}, 900000);');if(a===b)throw Error('deadline');return b}}]}
await build(cfg);const s=await preview({...cfg,preview:{host:'127.0.0.1',port:0}});let bad=0
for(const n of process.argv.slice(3)){const[S,first,N,zoom]=VIEWS[n],t0=Date.now()
 const b=await chromium.launch({executablePath:process.env.CHROMIUM??'/opt/pw-browsers/chromium',args:['--enable-unsafe-webgpu','--ignore-gpu-blocklist','--disable-gpu-watchdog','--enable-features=Vulkan','--use-webgpu-adapter=swiftshader','--use-angle=swiftshader','--use-vulkan=swiftshader']})
 const p=await b.newPage({viewport:{width:256,height:256}});p.setDefaultTimeout(1800000);p.on('pageerror',e=>console.log('pageerror',e.message));p.on('console',m=>{if(m.type()==='error'||m.text().startsWith('LOG'))console.log(((Date.now()-t0)/1e3).toFixed(0),m.text().slice(0,1500))})
 await p.exposeFunction('__put',(f,x,k)=>{(k?appendFileSync:writeFileSync)(join(OUT,f),Buffer.from(x,'base64'))});await p.addInitScript({path:join(here,'hook.js')})
 try{await p.goto(s.resolvedUrls.local[0]+(process.env.QUERY??''));await p.waitForFunction(()=>window.__galaxyViewer?.getState().lastTelemetry)
  await p.evaluate(({src,args})=>new Function('args','return (async()=>{'+src+'\n})()')(args),{src,args:{W:256,H:256,motionUrl:'/hb-motion.js',scenUrl:'/hb-scenarios.js',views:[[S,first,null,N,n,zoom*800/256]]}})
  console.log('done',n,((Date.now()-t0)/1e3).toFixed(0)+' s')}catch(e){bad++;console.log('FAILED',n,e.message.slice(0,1500))}finally{await b.close()}}
await s.close();rmSync(dist,{recursive:true,force:true});process.exit(bad?1:0)
