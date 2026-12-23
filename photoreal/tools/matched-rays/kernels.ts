// npx vite-node tools/matched-rays/kernels.ts <out dir>     (from photoreal/)
// The renderer's own point spreads (observe/psf.ts) on a half-pixel grid, three bands (red, green, blue), for every instrument and output pixel used in the study.
import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {telescopeKernels,kernelFwhm} from '../../src/photometric/observe/psf';
import {computeCameraPixelScaleArcsec} from '../../src/photometric/camera-optics';
import {PHYSICAL_CAMERA_PRESETS as C,SURVEY_PRESETS as S} from '../../src/photometric/generated/config';
const out=process.argv.find((a,i)=>i>1&&!a.endsWith('.ts'))!,R=96;mkdirSync(out,{recursive:true});
const set:[string,keyof typeof C,keyof typeof S][]=[['hst','hst_acs','hst_acs_bvi'],['jwst','jwst_nircam','jwst_nircam'],['sdss','sdss_2p5m','sdss_gri'],['rubin','rubin_lsstcam','lsst_gri'],['eye','human_eye','sdss_gri'],['film','alexa65','alexa65_rgb']];
const rows:any[]=[];
for(const [name,cam,sur] of set)for(const z of [4,2,1,.5,.25]){ // output pixel in native pixels
  const camera=C[cam],survey=S[sur],native=computeCameraPixelScaleArcsec(camera),t0=Date.now();
  const w=name==='eye'?[.62,.54,.46]:survey.wavelengthsUm; // the eye's own three bands, about its cone peaks
  const ks=telescopeKernels({camera,survey:{...survey,wavelengthsUm:w} as any,pixelScaleArcsec:native*z/2},512);
  const n=2*R+1,a=new Float32Array(3*n*n),row:any={name,z,px:native*z,wavelengths:w,fwhm:[],outside:[]};
  ks.forEach((k,b)=>{const m=2*k.radius+1;let s=0,tot=0;for(const f of k.flux)tot+=f;
    for(let y=-R;y<=R;y++)for(let x=-R;x<=R;x++)if(Math.abs(x)<=k.radius&&Math.abs(y)<=k.radius){const f=k.flux[(y+k.radius)*m+x+k.radius]!;a[b*n*n+(y+R)*n+x+R]=f;s+=f;}
    row.fwhm.push(kernelFwhm(k,8)/2);row.outside.push(1-s/tot);});
  writeFileSync(join(out,`${name}-${z}.f32`),new Uint8Array(a.buffer));rows.push(row);console.log(name,z,row.fwhm.map((v:number)=>v.toFixed(2)).join(' '),'px; outside',row.outside.map((v:number)=>v.toFixed(4)).join(' '),Date.now()-t0,'ms');
}
writeFileSync(join(out,'kernels.json'),JSON.stringify({radius:R,step:.5,rows},null,1));
