// npx vite-node tools/psf-sampling/kernels.ts <out dir>     (from photoreal/)
// The renderer's own spreads (observe/psf.ts) without the pixel box at a quarter-pixel lattice, three bands, for the study.
import {mkdirSync,writeFileSync} from 'node:fs';
import {bandKernel} from '../../src/photometric/observe/psf';
import {bandCamera} from '../../src/photometric/observe/telescope';
import {idealCamera} from '../../src/photometric/observe/detector';
import {makeDefaultObs} from '../../src/session/defaults';
import {PHYSICAL_CAMERA_PRESETS as C,SURVEY_PRESETS as S} from '../../src/photometric/generated/config';
const out=process.argv.find((a,i)=>i>1&&!a.endsWith('.ts'))!;mkdirSync(out,{recursive:true});
// name, camera, survey, screen pixel in arcsec, radius in px. 0.0323: a whole galaxy on a 3024 px screen; 0.0148: 2.5 times closer.
const set:[string,keyof typeof C,keyof typeof S,number,number][]=[['hst','hst_acs','hst_acs_bvi',.03227,40],['jwst','jwst_nircam','jwst_nircam',.03227,40],['ideal','ideal_space','hst_acs_bvi',.03227,40],['roman','roman_wfi','roman_press' as any,.03227,48],['hstclose','hst_acs','hst_acs_bvi',.01481,48],['sdss','sdss_2p5m','sdss_gri',.396,48]];
for(const [name,cam,sur,px,R] of set){
  const survey=(S as any)[sur]??Object.values(S).find((s:any)=>s.camera===cam),n=8*R+1,a=new Float32Array(3*n*n),rep:string[]=[];
  survey.wavelengthsUm.forEach((um:number,b:number)=>{
    let c=C[cam];if(c.virtualCamera)c=idealCamera(c,{...makeDefaultObs(),exposureProgram:'Auto'} as any,px);else c=bandCamera(c,survey.id??sur,um);
    const k=bandKernel(c,um,px/4,4*R),m=2*k.radius+1;let s=0;
    for(let y=-4*R;y<=4*R;y++)for(let x=-4*R;x<=4*R;x++)if(Math.max(Math.abs(x),Math.abs(y))<=k.radius){const f=k.flux[(y+k.radius)*m+x+k.radius]!;a[b*n*n+(y+4*R)*n+x+4*R]=f;s+=f;}
    rep.push(`${um} um r=${k.radius/4} px sum ${s.toFixed(3)}`);
  });
  writeFileSync(`${out}/${name}.f32`,new Uint8Array(a.buffer));console.log(name,rep.join('; '));
}
