// args {scene, modes:[[tag,device name|null,obs patch]]}: march inputs, camera uniforms and point spreads of each mode, without marching.
// Written for transport-split's march.cpp: <scene>_<tag>.<...>; plus .cam (60 f32), .ae (40), .psf (3 kernels) and .json.
const H=window.__seen??=new Map(),hash=a=>{let h=a.length;const u=new Uint32Array(a.buffer,0,a.byteLength>>2);for(let i=0;i<u.length;i++)h=Math.imul(h^u[i],16777619);return h>>>0}
// Files equal to one already written are hard links. Capture into an empty folder.
const share=async(n,a)=>{const k=n.split('.').at(-1)+hash(a)+':'+a.length,o=H.get(k);if(o)return o===n||window.__link(o,n);await put(n,a);H.set(k,n)}
only(TREE);skip(MARCH);await scene(args.pose??args.scene,args.frame);const psf=await mod('psf'),un=await mod('units'),out=[]
for(const[tag,name,obs]of args.modes){const T=args.scene+'_'+tag,t0=performance.now()
 await device(name,obs);let grid=null;const t=R.telescope,film=!!S.obs.filmDevice&&S.obs.filmDevice!=='telescope'
 if(t&&!t.__h){t.__h=t.prepare;t.prepare=function(g,...a){window.__grid=g;return t.__h.call(this,g,...a)}}
 window.__grid=null;const n=await settle();d.lastMarch='';frame();await idle();grid=window.__grid
 const g=d.marchBgs[0].__e,vg=d.vt.bindGroup().__e,m={scene:args.scene,tag,name,film,n,tex:{},camera:S.camera,obs:S.obs,effective:R.opticalCamera,supplements:(R.supplements??[]).length}
 for(const[k,x]of[[0,'obs'],[1,'clips'],[26,'acc']])await put(`${T}.0.${x}`,await buf(g.get(k).buffer))
 await put(`${T}.0.systems`,await buf(vg.get(0).buffer));await put(`${T}.0.frame`,await buf(vg.get(6).buffer))
 let x=await tex(g.get(32).__tex);m.tex.froxel=x.meta;await share(`${T}.0.froxel`,x.a)
 for(const[k,y]of[[1,'nodes'],[2,'prims'],[3,'tables']])await share(`${T}.${y}`,await buf(vg.get(k).buffer))
 for(const[k,y]of[[6,'sed'],[10,'peak'],[31,'blue']])await share(`${T}.${y}`,await buf(g.get(k).buffer))
 for(const[k,y,b]of[[20,'star',g],[8,'c1',vg],[16,'lut',vg],[22,'gas',vg]]){x=await tex(b.get(k).__tex);m.tex[y]=x.meta;await share(`${T}.${y}`,x.a)}
 await put(`${T}.cam`,R.camOpticsF32);await put(`${T}.ae`,R.autoExpUniF32);await put(`${T}.obsf`,R.obsF32.slice(0,80))
 if(grid&&!film){m.pixelScaleArcsec=grid.pixelScaleArcsec;const ks=psf.telescopeKernels({...grid,supplements:[]},args.reach??200),a=ks[0].radius,o=new Float32Array(3*(2*a+1)**2);ks.forEach((q,c)=>o.set(q.flux,c*(2*a+1)**2));m.radius=a;m.fwhm=ks.map(q=>psf.kernelFwhm(q));await put(`${T}.psf`,o)}
 const lines=Object.entries(m.tex).map(([n,x])=>`${n} ${x.format} ${x.dims.length} ${x.dims.flat().join(' ')}\n`).join('')
 await put(`${T}.txt`,new TextEncoder().encode(lines));await put(`${T}.json`,new TextEncoder().encode(JSON.stringify(m)))
 out.push([T,n,Math.round(performance.now()-t0)]);log(out.at(-1))}
return out
