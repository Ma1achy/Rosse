/** The small world drawn by the engine's own body pass and nothing else (no galaxy, telescope or film): quick looks, and numbers to hold against the old pictures. Imported by a page served by vite (tools/small/alone.mjs). */
import { cameraFocalPx, defaultCamera, type CameraState } from '../../src/core/camera';
import { workerCrew } from '../../src/engine/crew';
import { Jobs } from '../../src/engine/jobs';
import { BodyPass } from '../../src/photometric/body/pass';
import { radiance } from '../../src/photometric/body/planck';
import { systemFrames } from '../../src/photometric/body/scene';
import { unpackLight } from '../../src/photometric/gpu/packed-light';
import { MILKY_WAY_KPC_PER_UNIT } from '../../src/photometric/milky-way';
import { flightFrames } from '../../src/photometric/scene/frames';
import { LADDERS } from '../../src/small/ladder';
import { cameraAt, frameOf, halfOf, sceneOf, smallScene } from '../../src/small/scenes';
import { poseAt } from '../../src/small/way';

/** `field`: m across; `off`: the middle moved aside, in widths; `keys`: as in flight, without the page a view at rest gets; `living`: with its world, not a plain ball; `paths`: light paths a pixel inside a cell, all of them when left out. */
export interface View { scene: string; field?: number; fov?: number; off?: [number, number]; keys?: boolean; living?: boolean; paths?: number; width?: number; height?: number; um?: [number, number, number] }
let device: GPUDevice | null = null, pass: BodyPass | null = null; const errors: string[] = [];
export async function draw(v: View): Promise<{ b64: string; info: object }> {
  const t0 = performance.now(), w = v.width ?? 640, h = v.height ?? 480, k = MILKY_WAY_KPC_PER_UNIT, S = sceneOf(v.scene)!, scene = smallScene(S), fov = v.fov ?? S.fov;
  if (!v.living) for (const b of scene.spheres) { delete b.planet; delete b.land; delete b.air; }
  if (!device) {
    device = await (await navigator.gpu.requestAdapter())!.requestDevice(); device.addEventListener('uncapturederror', e => errors.push((e as GPUUncapturedErrorEvent).error.message.slice(0, 900)));
    pass = new BodyPass(device); pass.landLayers = 2; const jobs = new Jobs(workerCrew(() => new Worker(new URL('../../src/kinds/worker.ts', import.meta.url), { type: 'module' }))); pass.jobs = () => jobs;
  }
  const dev = device, P = pass!, frames = flightFrames(k, systemFrames(scene)), field = v.field ?? S.field, camera: CameraState = Object.assign(defaultCamera(w, h), cameraAt(poseAt(LADDERS[S.thing], field, halfOf(w, h, fov), v.off), frameOf(scene, frames, scene.small![0]!), frames), { width: w, height: h, fovYDeg: fov, focalLength_mm: undefined });
  await P.compile(); await P.prepare(scene); P.scene = scene; P.size(w, h);
  const um = v.um ?? [0.61, 0.55, 0.465], bands = { channels: um.map(x => [[x, 1] as [number, number]]), z: 0 }, seen = globalThis as { __smallReady?: boolean };
  let n = 0; const until = performance.now() + 150000;
  // The view's own page is asked for when the eye has stood still; a cut counts as that.
  for (; performance.now() < until; n++) {
    P.write(camera, frames, 1e9, 1, bands, v.keys ? 0.01 : Infinity);
    const e = dev.createCommandEncoder(); P.encode(e); dev.queue.submit([e.finish()]); await dev.queue.onSubmittedWorkDone();
    if (!P.partsWaited && n > 2 && (seen.__smallReady || v.paths && n > v.paths)) break;
    if (v.keys && n > 400) break;
    await new Promise(r => setTimeout(r, v.paths ? 0 : 60));
  }
  const read = dev.createComputePipeline({ layout: 'auto', compute: { entryPoint: 'm', module: dev.createShaderModule({ code: `@group(0) @binding(0) var a: texture_2d<u32>; @group(0) @binding(1) var<storage, read_write> o: array<vec4u>; @group(0) @binding(2) var t: texture_2d<f32>; @group(0) @binding(3) var d: texture_2d<f32>;
    @compute @workgroup_size(8, 8) fn m(@builtin(global_invocation_id) i: vec3u) { let s = textureDimensions(a); if (any(i.xy >= s)) { return; } o[i.y * s.x + i.x] = vec4u(textureLoad(a, i.xy, 0).x, bitcast<u32>(textureLoad(t, i.xy, 0).g), bitcast<u32>(textureLoad(d, i.xy, 0).x), 0u); }` }) } });
  const out = dev.createBuffer({ size: w * h * 16, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC }), back = dev.createBuffer({ size: w * h * 16, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ }), q = dev.createCommandEncoder(), p = q.beginComputePass();
  p.setPipeline(read); p.setBindGroup(0, dev.createBindGroup({ layout: read.getBindGroupLayout(0), entries: [{ binding: 0, resource: P.light.createView() }, { binding: 1, resource: { buffer: out } }, { binding: 2, resource: P.through.createView() }, { binding: 3, resource: P.dist.createView() }] })); p.dispatchWorkgroups(Math.ceil(w / 8), Math.ceil(h / 8)); p.end(); q.copyBufferToBuffer(out, 0, back, 0, w * h * 16); dev.queue.submit([q.finish()]);
  await back.mapAsync(GPUMapMode.READ); const words = new Uint32Array(back.getMappedRange().slice(0)); back.destroy(); out.destroy();
  const W = scene.spheres.find(x => x.id === 'world')!, sun = scene.spheres[0]!, d = Math.hypot(...W.position.map((x, i) => x - sun.position[i]!)), white = um.map(x => radiance(sun.temperatureK, x) * (sun.radiusM / d) ** 2 * (Math.PI / 648000) ** 2), light = unpackLight(Uint32Array.from({ length: w * h }, (_, i) => words[4 * i]!)), far = new Float32Array(words.buffer), focal = cameraFocalPx(camera), data = new Uint8ClampedArray(4 * w * h);
  let bad = 0, covered = 0;
  for (let i = 0; i < w * h; i++) {
    const wide = (1 + (((i % w) + 0.5 - w / 2) ** 2 + (Math.floor(i / w) + 0.5 - h / 2) ** 2) / focal ** 2) ** 1.5;
    if (far[4 * i + 1]! < 0.01) covered++;
    for (let c = 0; c < 3; c++) { const x = light[4 * i + c]! / white[c]! * wide; if (!Number.isFinite(x)) bad++; data[4 * i + c] = 255 * (x <= 0.0031308 ? 12.92 * x : 1.055 * Math.min(1, x) ** (1 / 2.4) - 0.055); } data[4 * i + 3] = 255;
  }
  const to = new OffscreenCanvas(w, h); to.getContext('2d')!.putImageData(new ImageData(data, w, h), 0, 0);
  const b = new Uint8Array(await (await to.convertToBlob({ type: 'image/png' })).arrayBuffer()); let t = ''; for (let i = 0; i < b.length; i += 8192) t += String.fromCharCode(...b.subarray(i, i + 8192));
  const mid = Math.floor(h / 2) * w + Math.floor(w / 2);
  return { b64: btoa(t), info: { field, passes: n, s: Math.round((performance.now() - t0) / 100) / 10, parts: P.parts, ready: seen.__smallReady, covered: Math.round(covered / w / h * 1000) / 1000, km: far[4 * mid + 2], bad, errors: errors.splice(0) } };
}
