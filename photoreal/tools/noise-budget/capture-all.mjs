// node capture-all.mjs [views] [sky]: every device of the picker but films, for the four views. Tags are d<index in the picker's list>.
// "sky": only the second pass (sky uniform, and point spreads the first pass missed).
import http from 'node:http'
import {existsSync,readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
const send=(src,args)=>new Promise((ok,no)=>{const q=http.request({host:'127.0.0.1',port:+(process.env.NB_PORT??9333),method:'POST',timeout:0},r=>{let t='';r.on('data',x=>t+=x).on('end',()=>{const o=JSON.parse(t);o.error?no(Error(o.error)):ok(o.v)})});q.on('error',no);q.end(JSON.stringify({src,args}))})
const names=await send('const g=await mod("graph"),k=await mod("picker");return k.choices("hst_true_halpha",g.currentGraph(S.obs).device).map(x=>[x.name,x.survey??"",!!x.film])',{})
const V=[['sun','sun',0],['disc','disc',45],['face','face',0],['edge','edge',0]].filter(v=>!process.argv[2]||process.argv[2].split(',').includes(v[0]))
const list=names.map((n,i)=>[...n,i]).filter(n=>!n[2]&&!n[1].startsWith('custom')),seen=new Set(),modes=[]
for(const[n,,,i]of list){if(seen.has(n))continue;seen.add(n);modes.push(['d'+i,n,{}])}
writeFileSync(join(process.env.NB_DIR,'modes.json'),JSON.stringify(modes))
const src=readFileSync(new URL('capture.js',import.meta.url),'utf8')
if(process.argv[3]!=='sky')for(const[scene,pose,frame]of V)for(let i=0;i<modes.length;i+=8){const r=await send(src,{scene,pose,frame,modes:modes.slice(i,i+8)});console.log(JSON.stringify(r))}
const missing=(s,m)=>m.filter(x=>!existsSync(join(process.env.NB_DIR,`${s}_${x[0]}.psf`))).map(x=>x[0]),sky=readFileSync(new URL('sky.js',import.meta.url),'utf8')
for(const[scene,pose,frame]of V)for(let i=0;i<modes.length;i+=20){const m=modes.slice(i,i+20);console.log(scene,'sky',await send(sky,{scene,pose,frame,modes:m,psf:missing(scene,m)}))}
