// Read back the light the shared spread published, after the first frame and after all sixteen (check_gpu.py). args.views as dump.js
const put=async(n,u8)=>{let b='';const C=3<<18;for(let o=0,k=0;o<u8.length;o+=C,k++){const s=u8.subarray(o,o+C);b='';for(let j=0;j<s.length;j+=32768)b+=String.fromCharCode.apply(null,s.subarray(j,j+32768));await window.__put(n,btoa(b),k)}}
const BPP={rgba32float:16,rgba16float:8,r16float:2,r32float:4,rgba8unorm:4}
async function buf(b,max){const z=Math.min(b.size,max??b.size),r=dev.createBuffer({size:z,usage:9}),e=dev.createCommandEncoder();e.copyBufferToBuffer(b,0,r,0,z);Q.submit([e.finish()]);await r.mapAsync(1);const a=new Uint8Array(r.getMappedRange()).slice();r.destroy();return a}
async function tex(t){const p=BPP[t.format];if(!p)throw Error(t.format+' '+t.label);const parts=[],dims=[]
 for(let m=0;m<t.mipLevelCount;m++){const w=Math.max(1,t.width>>m),h=Math.max(1,t.height>>m),z=t.dimension==='3d'?Math.max(1,t.depthOrArrayLayers>>m):t.depthOrArrayLayers,pi=Math.ceil(w*p/256)*256
  const r=dev.createBuffer({size:pi*h*z,usage:9}),e=dev.createCommandEncoder();e.copyTextureToBuffer({texture:t,mipLevel:m},{buffer:r,bytesPerRow:pi,rowsPerImage:h},[w,h,z]);Q.submit([e.finish()]);await r.mapAsync(1)
  const a=new Uint8Array(r.getMappedRange()),o=new Uint8Array(w*p*h*z);for(let y=0;y<h*z;y++)o.set(a.subarray(y*pi,y*pi+w*p),y*w*p);r.destroy();parts.push(o);dims.push([w,h,z])}
 const n=parts.reduce((s,x)=>s+x.length,0),o=new Uint8Array(n);let k=0;for(const x of parts){o.set(x,k);k+=x.length}
 return{a:o,meta:{format:t.format,dims,layers:t.dimension!=='3d'}}}
for(const[S,first,survey,N,T,K]of args.views){
 const st=await scene(S,survey);for(const c of st.flight){if(c.sensorShortMm&&c.focalLength_mm)c.sensorShortMm/=K;else if(c.mode==='fly')c.fovYDeg=360/Math.PI*Math.atan(Math.tan(c.fovYDeg*Math.PI/360)/K);else c.zoom*=K}
 st.obs.exposureProgram='Auto';v.setCamera(st.flight[first]);await settle(st,st.flight[first]);await d.whenBuilt();for(let i=0;i<12;i++){if(i>3&&window.__vtReady!==false)break;frame(st,st.flight[first]);await idle()}
 const pose=structuredClone(st.flight[first]),away=structuredClone(pose);if(away.fovYDeg)away.fovYDeg*=1.01;away.zoom*=1.01;
 frame(st,away);await idle();frame(st,pose);await idle();log('spread',!!d.spread,'frames',d.accFrames); // a nudge and back starts the mean again
 const read=async n=>{const x=await tex(d.spread?d.spread.out:d.half[2]);await put(`${T}.${n}`,x.a);const px=frameAndGrab(st,pose);await put(`${T}.${n}.rgba`,new Uint8Array(px.buffer))};
 const x1=await tex(d.spread?d.spread.out:d.half[2]);await put(`${T}.f${d.accFrames}`,x1.a);
 for(let k=0;k<60&&d.accFrames<16;k++){frame(st,pose);await idle()}log('frames',d.accFrames);await read('f16');log('read',T)}
