// The sky uniform and film constants of modes already captured. args {scene,pose,frame,modes}
only(TREE);skip(MARCH);await scene(args.pose??args.scene,args.frame);const out=[]
const psf=await mod('psf')
for(const[tag,name,obs]of args.modes){await device(name,obs);let grid;const t=R.telescope,h=t&&Object.getPrototypeOf(t).prepare;if(t)t.prepare=function(g,...a){grid=g;return h.call(this,g,...a)};R.opticalFrame=undefined;frame();await idle();
 if(grid&&args.psf?.includes(tag)){const ks=psf.telescopeKernels({...grid,supplements:[]},200),a=ks[0].radius,o=new Float32Array(3*(2*a+1)**2);ks.forEach((q,c)=>o.set(q.flux,c*(2*a+1)**2));await put(`${args.scene}_${tag}.psf`,o);await put(`${args.scene}_${tag}.psfj`,new TextEncoder().encode(JSON.stringify({radius:a,fwhm:ks.map(q=>psf.kernelFwhm(q)),pixelScaleArcsec:grid.pixelScaleArcsec})))}
 await put(`${args.scene}_${tag}.sky`,await buf(R.skyExtraBuf));out.push(tag)}
return out.length
