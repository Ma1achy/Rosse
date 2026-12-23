// node draw.mjs <view> <mode tag> <variant,...> ['<obs patch>']: the real picture (stars, telescope, detector or film, display) of proto.py's planes, by inject.js.
import http from 'node:http'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
const D=process.env.NB_DIR,[view,tag,vars,obs]=process.argv.slice(2),modes=JSON.parse(readFileSync(join(D,'modes.json'),'utf8')).concat([['film35','Canon AE-1 · Portra 400'],['filmsx70','Polaroid SX-70'],['filmimax','IMAX 15/70 (Vision3 500T)']])
const send=(src,args)=>new Promise((ok,no)=>{const q=http.request({host:'127.0.0.1',port:+(process.env.NB_PORT??9333),method:'POST',timeout:0},r=>{let t='';r.on('data',x=>t+=x).on('end',()=>{const o=JSON.parse(t);o.error?no(Error(o.error)):ok(o)})});q.on('error',no);q.end(JSON.stringify({src,args}))})
const src=readFileSync(new URL('inject.js',import.meta.url),'utf8'),name=modes.find(m=>m[0]===tag)[1],suffix=process.env.NB_AS??''
for(const v of vars.split(',')){const r=await send(src,{scene:view,frame:view==='disc'?45:0,name,obs:obs?JSON.parse(obs):{},march:`${view}_${tag}.${v}.planes`,out:`${view}_${tag}.${v}${suffix}`});console.log(v,JSON.stringify(r))}
