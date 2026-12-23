// npx vite-node tools/psf-sampling/widths.ts <out.json>     (from photoreal/)
// How wide the spread is, in screen pixels, for every device in the picker: the renderer's own kernels (observe/psf.ts) and film widths (film.wgsl spread()).
import {writeFileSync} from 'node:fs';
import {bandKernel,kernelFwhm,registeredFwhm,type Kernel} from '../../src/photometric/observe/psf';
import {bandCamera} from '../../src/photometric/observe/telescope';
import {idealCamera} from '../../src/photometric/observe/detector';
import {computeCameraPixelScaleArcsec} from '../../src/photometric/camera-optics';
import {PHYSICAL_CAMERA_PRESETS as C,SURVEY_PRESETS as S,REGISTERED_BANDS as RB} from '../../src/photometric/generated/config';
import {library} from '../../src/graph/observe';
import {hardware} from '../../src/graph/hardware';
import {filmDevice} from '../../src/photometric/film/device';
import {filmParameters} from '../../src/photometric/film/parameters';
import {renderGrid,galaxyScale} from '../../src/photometric/scene/units';
import {ALL_SCENARIOS as P} from '../../src/photometric/presets';
import {defaultCamera} from '../../src/rosse-core/camera';
import {makeDefaultObs} from '../../src/session/defaults';
import {origin} from '../../tests/motion-paths';

const out=process.argv.find(a=>a.endsWith('.json'))!;
// Second moment within a radius, and the share of light outside 8 px: what sampling and rebuilding care about.
function stats(k:Kernel){const n=2*k.radius+1;let tot=0,far=0;const c=k.flux[k.radius*n+k.radius]!;let sq=0;
  for(let y=-k.radius;y<=k.radius;y++)for(let x=-k.radius;x<=k.radius;x++){const f=k.flux[(y+k.radius)*n+x+k.radius]!;tot+=f;sq+=f*f;if(Math.hypot(x,y)>8)far+=f;}
  return {far:far/tot,centre:c/tot,area:tot*tot/sq,radius:k.radius};}
const W=3024,H=1890;
// The screen pixel of each view, from the app's own camera. Fly views have one pixel scale whatever the distance.
const views:Record<string,number>={};
for(const [id,preset] of [['opening',(P as any[])[0].id],['face','milky_way'],['i60','milky_way'],['edge','milky_way'],['sun','milky_way']] as const){
  const e:any=(P as any[]).find(p=>p.id===preset),params=e.params;const obs={...makeDefaultObs(),...(e.obsPatch??{})} as any;
  const cam={...defaultCamera(W,H),...(e.camera??{}),...(id==='opening'?{}:origin(id,params))} as any;cam.width=W;cam.height=H;
  views[id]=renderGrid(params,cam,obs).pixelScaleArcsec;
  console.log(id,'px',views[id]!.toPrecision(4),'arcsec; distance',obs.distanceMpc?.toPrecision(4),'Mpc; kpc/unit',galaxyScale(params).toPrecision(3));
}
// The spread's own FWHM in arcsec, without the pixel: measured where it covers 6 to 12 px, the pixel's box taken out in quadrature.
function angular(c:any,u:number){let px=.05;for(let i=0;i<8;i++){const f=kernelFwhm(bandKernel(c,u,px,60),12);if(f>6&&f<14)return Math.sqrt(f*f-.88*.88)*px;px*=Math.min(8,Math.max(.125,f/9));}return NaN;}
const rows:any[]=[];
const seen=new Set<string>();
// The picker's devices, then every other registered survey, then hardware without a survey.
const all:any[]=[...library,...Object.entries(S).map(([k,v]:any)=>({name:C[v.camera as keyof typeof C]?.label+' · '+k,survey:k})),...Object.keys(hardware).map(k=>({name:(C as any)[k].label,survey:'sdss_gri',instrument:k}))];
for(const d of all){
  if('film' in d){
    const dev=filmDevice(d.film),fr=dev.lens.fRange!;const f=Math.min(fr[1]!,Math.max(fr[0]!,1.8));
    for(const stop of [f,Math.min(fr[1]!,8)]){
      const p=filmParameters({id:d.film,cdPerUnit:1,skyCd:0,seconds:1/60,fNumber:stop,automatic:false,tracking:false,crop:1,frame:0} as any,W,H);
      const pitch=p[2]!,g=(i:number,c=0)=>p[4*i+c]!;const N=g(2),ratio=g(3)/N;
      const sig=[.64,.55,.46].map((um,c)=>Math.sqrt((.437*N*um)**2+(g(6,c)/(4*N))**2+(g(7,3)*ratio**3)**2+(187.39/g(7,c))**2));
      rows.push({kind:'film',name:d.name,id:d.film,stop:N,pitchUm:pitch,sigmaUm:sig,fwhmPx:sig.map(s=>2.3548*s/pitch),veilFwhmPx:sig.map(s=>2.3548*3.0333*s/pitch),iso:g(4)});
    }
    continue;
  }
  const s=(S as any)[d.survey],camId=(d.instrument??(d.ideal?'ideal_space':s.camera)) as keyof typeof C,camera=C[camId];
  const bands=(hardware as any)[camId]??s.bandIds,um=bands.map((b:string)=>RB.find(r=>r.id===b)!.effectiveWavelengthUm);
  const key=camId+'|'+bands;if(seen.has(key))continue;seen.add(key);
  const native=computeCameraPixelScaleArcsec(camera),row:any={kind:camera.virtualCamera?'ideal':'telescope',name:d.name,camera:camId,survey:d.survey,um,native,at:{}};
  row.arcsec=um.map((u:number)=>registeredFwhm(bandCamera(camera,d.survey,u),u)??null);
  const scales:Record<string,number>=camera.virtualCamera?{...views}:{native,opening:views.opening!,i60:views.i60!,sun:views.sun!};
  for(const [v,px] of Object.entries(scales)){
    const cam0=camera.virtualCamera?idealCamera(camera,{...makeDefaultObs(),exposureProgram:'Auto'} as any,px):camera;
    try{row.at[v]={px,bands:um.map((u:number)=>{const c=bandCamera(cam0,d.survey,u),k=bandKernel(c,u,px,300);return {true:angular(cam0===camera?c:cam0,u)/px,...stats(k)};})};}
    catch(e:any){row.at[v]={px,error:e.message};}
  }
  rows.push(row);
  console.log(row.kind,row.name,camId,um.map((x:number)=>x.toPrecision(3)).join('/'),'native',native.toPrecision(3),Object.entries(row.at).map(([v,a]:any)=>v+': '+(a.bands?.map((b:any)=>b.true.toFixed(2)).join(' ')??a.error)).join(' | '));
}
for(const r of rows)if(r.kind==='film')console.log('film',r.name,'f/'+r.stop.toFixed(1),'pitch',r.pitchUm.toFixed(2),'um; FWHM px',r.fwhmPx.map((x:number)=>x.toFixed(2)).join(' '));
writeFileSync(out,JSON.stringify({width:W,height:H,views,rows},null,1));
