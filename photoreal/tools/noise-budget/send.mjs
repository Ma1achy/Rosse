// node send.mjs script.js '<json args>'   |   node send.mjs -e 'code' '<json args>'
import {readFileSync} from 'node:fs'
import http from 'node:http'
const a=process.argv.slice(2),src=a[0]==='-e'?a.splice(0,2)[1]:readFileSync(a.shift(),'utf8')
const q=http.request({host:'127.0.0.1',port:+(process.env.NB_PORT??9333),method:'POST',timeout:0},r=>{r.pipe(process.stdout)});q.end(JSON.stringify({src,args:JSON.parse(a[0]??'{}')}))
