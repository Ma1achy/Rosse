const S=window.__nb,r=S.renderer,R=r.resources,d=R.dustVolume,dev=r.device,Q=dev.queue
const log=(...a)=>console.log('LOG',...a.map(x=>typeof x==='string'?x:JSON.stringify(x)))
if(!window.__err){window.__err=1;dev.addEventListener('uncapturederror',e=>console.error('GPUERR',e.error.message))}
const idle=()=>Q.onSubmittedWorkDone()
const mod=n=>import('/nb-'+n+'.js')
const b64=a=>{const p=[];for(let i=0;i<a.length;i+=32766)p.push(btoa(String.fromCharCode.apply(null,a.subarray(i,i+32766))));return p.join('')}
const put=async(n,a)=>{const u=a instanceof Uint8Array?a:new Uint8Array(a.buffer??a,a.byteOffset??0,a.byteLength);const C=32766*400;if(!u.length)return window.__put(n,'',0);for(let o=0,k=0;o<u.length;o+=C,k++)await window.__put(n,b64(u.subarray(o,o+C)),k)}
const get=async n=>{const C=12e6;let[N,x]=await window.__get(n,0,C);const o=new Uint8Array(N);let k=0;for(;;){const s=atob(x);for(let i=0;i<s.length;i++)o[k+i]=s.charCodeAt(i);k+=s.length;if(k>=N)return o;[N,x]=await window.__get(n,k,C)}}
const BPP={rgba32float:16,rgba16float:8,r16float:2,r32float:4,rgba8unorm:4,bgra8unorm:4}
async function buf(b,off=0,size){const z=size??b.size-off,q=dev.createBuffer({size:z,usage:9}),e=dev.createCommandEncoder();e.copyBufferToBuffer(b,off,q,0,z);Q.submit([e.finish()]);await q.mapAsync(1);const a=new Uint8Array(q.getMappedRange()).slice();q.destroy();return a}
const f32=async(b,o,z)=>new Float32Array((await buf(b,o,z)).buffer)
async function tex(t){const p=BPP[t.format];if(!p)throw Error(t.format+' '+t.label);const parts=[],dims=[]
 for(let m=0;m<t.mipLevelCount;m++){const w=Math.max(1,t.width>>m),h=Math.max(1,t.height>>m),z=t.dimension==='3d'?Math.max(1,t.depthOrArrayLayers>>m):t.depthOrArrayLayers,pi=Math.ceil(w*p/256)*256
  const q=dev.createBuffer({size:pi*h*z,usage:9}),e=dev.createCommandEncoder();e.copyTextureToBuffer({texture:t,mipLevel:m},{buffer:q,bytesPerRow:pi,rowsPerImage:h},[w,h,z]);Q.submit([e.finish()]);await q.mapAsync(1)
  const a=new Uint8Array(q.getMappedRange()),o=new Uint8Array(w*p*h*z);for(let y=0;y<h*z;y++)o.set(a.subarray(y*pi,y*pi+w*p),y*w*p);q.destroy();parts.push(o);dims.push([w,h,z])}
 const o=new Uint8Array(parts.reduce((s,x)=>s+x.length,0));let k=0;for(const x of parts){o.set(x,k);k+=x.length}
 return{a:o,meta:{format:t.format,dims}}}
const MARCH=['ks_classify','ks_tail','ks_light','ks_dense1','ks_denseN','ks_prim','prep_scan']
const TREE=['lod-spawn','clear-tiles','cull-count','dust-volume']
const only=l=>{window.__only=l&&new Set(l)}
const skip=l=>{window.__skip=new Set(l)}
const replace=(t,s)=>{for(const k of Object.keys(t))delete t[k];Object.assign(t,structuredClone(s))}
const frame=()=>r.render(S.params,S.camera,S.obs,false,false,false,undefined,undefined,false,null,true)
async function scene(id,at){const mp=await mod('motion');S.applyPreset('milky_way');const{width,height}=S.camera;S.setCamera(mp.origin(id,S.params));S.setCamera({width,height});if(at)S.setCamera({...mp.trajectory(id,structuredClone(S.camera))[at].pose,width,height});window.__obs0??=structuredClone(S.obs);window.__cam0=structuredClone(S.camera)}
async function device(name,obs){const g=await mod('graph'),k=await mod('picker');replace(S.camera,window.__cam0);replace(S.obs,window.__obs0);S.syncInstrument()
 if(name){const x=k.choices(S.obs.surveyPreset,g.currentGraph(S.obs).device).find(e=>e.name===name);if(!x)throw Error('device '+name);const pose=structuredClone(S.camera);g.compile(g.graph(x)).install(S);if(!('film'in x))replace(S.camera,pose)}
 S.setObs({freezeDetectorNoise:true,motionBlurStrength:0,...obs})}
async function settle(max=60){let calm=0,i=0;for(;i<max&&calm<3;i++){const t=frame();await idle();await d.whenBuilt?.();calm=t.hierarchy?.spawnsThisFrame>0||t.starfield?.budgetExhausted||t.starfield?.fadingIn?0:calm+1;const v=d.vt?.version;if(v!==window.__v){calm=0;window.__v=v}}return i}
