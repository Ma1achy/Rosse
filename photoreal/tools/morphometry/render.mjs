// Run from photoreal against a local production preview. One invocation owns one GPU slot.
import {chromium} from 'playwright';
import {build} from 'esbuild';
import {mkdir, readFile, writeFile, rename} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {join} from 'node:path';

const [url, dir, count='200', seed='8926042', seconds='320', experiment] = process.argv.slice(2);
if (!url || !dir || !Number.isSafeInteger(+count) || +count < 1 || !Number.isSafeInteger(+seed))
  throw Error('render.mjs LOCAL_URL DIR [per_class seed seconds experiment.json]');
if (!(Number(seconds)>0 && Number(seconds)<=350)) throw Error("seconds must be in (0,350]");
const deadline = Date.now()+1000*Number(seconds);
await mkdir(dir,{recursive:true});
const bundle = await build({stdin:{resolveDir:process.cwd(),contents:`
  export {generateSurpriseGalaxy} from './src/photometric/surprise';
  export {ALL_SCENARIOS} from './src/photometric/presets';
  export {galaxyInput} from './src/photometric/physics/galaxy-model';
  export {GalaxyPotential} from './src/photometric/physics/potential';
  export {luminosityDistanceMpc} from './src/photometric/scene/cosmology';`},bundle:true,
  platform:'node',format:'esm',write:false});
const {generateSurpriseGalaxy,ALL_SCENARIOS,galaxyInput,GalaxyPotential,luminosityDistanceMpc} = await import('data:text/javascript;base64,'+
  Buffer.from(bundle.outputFiles[0].contents).toString('base64'));

const anchors = {
  spiral:['spiral','rosse_loose_open_arms','rosse_dusty_spiral'],
  barred:['barred','gz2_barred'], flocculent:['flocculent'],
  'multi-arm':['rosse_tightly_wound','clumpy_vdi'], ring:['rosse_ringed','gz2_ring'],
  lenticular:['quenched_s0','rosse_disc_no_arms'], elliptical:['elliptical','rosse_cigar_shaped'],
  'edge-on':['edge_on','gz2_edge_on'],
  disturbed:['rosse_merger_minor','rosse_merger_dry','rosse_merger_coalescing','rosse_merger_polar'],
};
function classify({params:p,camera:c,baseScenario:b}) {
  if (!Object.values(anchors).flat().includes(b.id)) return;
  if (p.mergerActive) return 'disturbed';
  if (p.bulge>.82 && !p.arms) return 'elliptical';
  if (c.inclDeg>78) return 'edge-on';
  if (p.ring>.5) return 'ring';
  if (p.bar>.45 && p.arms) return 'barred';
  if (!p.arms) return p.bulge>.32 ? 'lenticular' : undefined;
  if (p.flocc>.55) return 'flocculent';
  if (p.arms>=3) return 'multi-arm';
  if (p.arms===2) return 'spiral';
}

function sample(label,index,key) {
  let state=key;
  const rand=()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/2**32);
  const pool=anchors[label];
  let preset=pool[Math.floor(index/2)%pool.length], params={seed:key}, camera={};
  if (index%2) {
    for (let attempt=0;;attempt++) {
      if (attempt>=10000) throw Error('No Surprise draw for '+label);
      const draw=generateSurpriseGalaxy(rand);
      if (classify(draw)!==label) continue;
      preset=draw.baseScenario.id;
      params=draw.params;
      camera=draw.camera;
      break;
    }
  } else {
    camera={inclDeg:label==='edge-on'?82+8*rand():Math.acos(.25+.75*rand())*180/Math.PI,
      azDeg:360*rand(),paDeg:360*rand()};
  }
  // Sample in apparent magnitude, limiting distance by the physical disc size.
  // Use the same mass, halo spin and angular diameter distance as the viewer.
  const p={...ALL_SCENARIOS.find(s=>s.id===preset).params,...params};
  const rd=new GalaxyPotential(galaxyInput(p)).rd;
  const absolute=4.65-2.5*Math.log10(p.intrinsicLum1e6LsunR*1e6);
  const target=15.1+3.2*Math.sqrt(rand());
  const limit=10**((target-absolute-.6-25)/5);
  let lo=0,hi=.16;
  for(let i=0;i<20;i++){
    const z=(lo+hi)/2, dl=luminosityDistanceMpc(z);
    if(dl>limit || 206.265*rd*(1+z)**2/dl<1.65) hi=z;
    else lo=z;
  }
  return {label,index,key,preset,params,camera,redshiftZ:hi,rd,target};
}

function* population() {
  for (let i=0;i<Number(count);i++) {
    for(const [j,label] of Object.keys(anchors).entries()) {
      const id=seed+'-'+label+'-'+i;
      yield {id,label,index:i,key:(+seed+Math.imul(i*9+j+1,2654435761))>>>0};
    }
  }
}

if (url==='--plan') {
  const plan=Array.from(population(),({id,label,index,key})=>({id,...sample(label,index,key)}));
  await writeFile(join(dir,'plan.jsonl'),plan.map(d=>JSON.stringify(d)+'\n').join(''));
  process.exit(0);
}

// An intervention reuses the original draw IDs, camera, sky and detector noise.
const trials = experiment ? JSON.parse(await readFile(experiment,'utf8')) : null;
async function* cases() {
  if (!trials) {
    for (const item of population()) yield {...item,folder:dir,patch:{}};
    return;
  }
  const byId=new Map(Array.from(population(),item=>[item.id,item]));
  for(const [name,patch] of Object.entries(trials.variants)) {
    if (!/^[a-zA-Z0-9_-]+$/.test(name)) throw Error('invalid variant name');
    const folder=join(dir,name);
    await mkdir(folder,{recursive:true});
    for (const id of trials.ids) {
      if(!byId.has(id)) throw Error('unknown draw '+id);
      yield {...byId.get(id),folder,patch};
    }
  }
}

const browser=await chromium.launch({channel:'chrome',headless:true,
  args:['--enable-unsafe-webgpu','--use-angle=metal','--ignore-gpu-blocklist','--disable-breakpad']});
const timeout = setTimeout(()=>browser.close(), Math.max(1,deadline-Date.now()+45000));
try {
  const page=await browser.newPage({viewport:{width:512,height:512}});
  page.on('pageerror',e=>console.error(e.message));
  // No intervening display frames at the preset zoom between native-grid readbacks.
  await page.addInitScript(()=>{window.requestAnimationFrame=()=>0;});
  await page.goto(url+'/headless.html');
  await page.waitForFunction(()=>!!window.__galaxySession,null,{timeout:100000,polling:100});
  for await (const {id,label,index,key,folder,patch} of cases()) {
    if(Date.now()>deadline) break;
    const path=join(folder,id);
    if(existsSync(path+'.json')) continue;
    const start=Date.now();
    const draw=sample(label,index,key);
    Object.assign(draw.params,patch);
    const {clean,observed,distanceMpc}=await page.evaluate(async d=>{
      const v=window.__galaxySession;
      v.setScene(d);
      v.setInstrument({surveyPreset:'sdss_gri',obs:{cameraPreset:'sdss_2p5m',viewSurveyMode:'sdss',redshiftZ:d.redshiftZ,
        skyMagArcsec2:20.1,exposureProgram:undefined,autoExposure:false,exposureTimeSec:54,stackCount:1,
        freezeDetectorNoise:true,detectorFrame:d.key%65536,
        enableLensing:false,enableDeepField:false,enableForegroundStars:false,cirrusStrength:0}});
      v.setCamera(d.camera);
      const read=async stage=>(await v.readback({width:256,height:256,pixelScaleArcsec:.396,stage})).b64;
      const clean=await read('optics');
      v.setInstrument({obs:{enableDeepField:true,enableForegroundStars:true,cirrusStrength:.15}});
      return {clean,observed:await read('calibrated'),distanceMpc:v.state().obs.distanceMpc};
    },draw);
    for(const [name,data] of Object.entries({clean,observed}))
      await writeFile(path+'.'+name+'.f32',Buffer.from(data,'base64'));
    await writeFile(path+'.partial',JSON.stringify({id,...draw,distanceMpc}));
    await rename(path+'.partial',path+'.json');
    console.log(folder,Date.now()-start,id,draw.preset,distanceMpc);
  }
} finally { clearTimeout(timeout); await browser.close(); }
