// args {scene,pose,frame,name,obs,march,out}: draw the real frame with a CPU march (KNOTS=1, one setting, whole half-resolution frame) in place of the GPU's.
// Writes <out>.opt (telescope image, rgba f32), <out>.fg (raster: march plus stars) and <out>.rgba (the canvas).
await scene(args.pose??args.scene,args.frame);await device(args.name,args.obs);only(TREE);skip(MARCH);await settle()
const a=new Float32Array((await get(args.march)).buffer),w=d.halfW,h=d.halfH,n=w*h,t=[0,1,2].map(()=>new Float32Array(4*n));if(a.length!==12*n)throw Error(`march ${a.length} for ${w} x ${h}`)
for(let i=0;i<n;i++)for(let k=0;k<4;k++){t[2][4*i+k]=a[12*i+k];t[0][4*i+k]=a[12*i+4+k];t[1][4*i+k]=a[12*i+8+k]}
d.accFrames=16;for(const s of[d.half,d.mean])for(let i=0;i<3;i++)Q.writeTexture({texture:s[i]},t[i],{bytesPerRow:16*w,rowsPerImage:h},[w,h])
only(null);R.opticalFrame=undefined;R.filmSceneKey='';const t0=performance.now();frame()
const c=document.createElement('canvas'),q=document.querySelector('#galaxy-canvas');c.width=q.width;c.height=q.height;const x=c.getContext('2d');x.drawImage(q,0,0);const im=x.getImageData(0,0,c.width,c.height).data;await idle()
await put(args.out+'.rgba',new Uint8Array(im.buffer));if(R.telescope?.result&&!R.film)await put(args.out+'.opt',await buf(R.telescope.result,0,q.width*q.height*16));await put(args.out+'.fg',await buf(R.fgEmissionBuf,0,q.width*q.height*16))
await put(args.out+'.state',await buf(R.autoExpStateBuf));if(R.film)await put(args.out+'.film',await buf(R.film.meter));return{s:(performance.now()-t0)/1000,w,h,reading:R.film?.reading}
