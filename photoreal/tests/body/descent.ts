/** Pictures of the ground by the real body pass and store, frame by frame: for tools/body/descent.mjs. */
import { BodyPass } from '../../src/photometric/body/pass';
import { finestLevel } from '../../src/photometric/body/land/cube';
import { worldOf } from '../../src/photometric/body/land/make';
import { cross, unit } from '../../src/photometric/body/land/noise';
import { groundHeight } from '../../src/photometric/body/land/relief';
import { systemFrames, twoSuns } from '../../src/photometric/body/scene';
import { MILKY_WAY_KPC_PER_UNIT } from '../../src/photometric/milky-way';
import { flightFrames } from '../../src/photometric/scene/frames';
import { defaultCamera } from '../../src/rosse-core/camera';
import { convertVector } from '../../src/rosse-core/frames';
import type { V3 } from '../../src/photometric/body/light';
import { unpackLight } from '../../src/photometric/gpu/packed-light';
import { traced } from './gpu';
import { place, poses, sphere } from './poses';

export interface Shot {
  width: number; height: number; fps: number;
  /** Pages the card makes a frame; 0: workers make all by the full rules. */
  onCard: number;
  /** A pose of poses.ts, or a way down: heights over the ground, m, seconds, and a sun's height, degrees. */
  pose?: string; down?: { from: number; to: number; seconds: number; hold: number; sun: number };
}
export async function open(shot: Shot) {
  const adapter = (await navigator.gpu.requestAdapter())!, device = await adapter.requestDevice(), errors: string[] = [];
  device.addEventListener('uncapturederror', e => errors.push((e as GPUUncapturedErrorEvent).error.message));
  const scene = twoSuns(), k = MILKY_WAY_KPC_PER_UNIT, W = sphere(scene, 'world'), R = W.radiusM, frames = flightFrames(k, systemFrames(scene)), pass = new BodyPass(device), { width: w, height: h } = shot;
  pass.landOnCard = shot.onCard; pass.scene = scene; pass.size(w, h);
  const bands = { channels: [0.63, 0.53, 0.45].map(x => [[x, 1]] as [number, number][]), z: 0 }, cam = defaultCamera(w, h);
  // Where the first sun stands so high, on the side where the second has set or stands low.
  const a = sphere(scene, 'sun a').position, toSun = unit(a.map((x, i) => x - W.position[i]!) as V3), side = unit(cross([0, 0, 1], toSun)), up0 = shot.down ? toSun.map((x, i) => x * Math.sin(shot.down!.sun * Math.PI / 180) + side[i]! * Math.cos(shot.down!.sun * Math.PI / 180)) as V3 : toSun;
  const ground = frames.solid!.find(x => x.frame.id.endsWith('/world'))!.ground, high = groundHeight(worldOf(W.land!, R), finestLevel(R));
  const at = (t: number) => {
    if (!shot.down) { Object.assign(cam, defaultCamera(w, h), poses(scene, k)[shot.pose!]); return 0; }
    const { from, to, seconds } = shot.down, q = Math.min(t / seconds, 1), height = from * (to / from) ** (q * q * (3 - 2 * q)), ahead = unit(cross(side, up0).map((x, i) => x + 0 * up0[i]!) as V3);
    // Forward as it falls, slower and slower, towards the sun's side.
    const along = Math.min(0.3, 2 * height / R), up = unit(up0.map((x, i) => x - ahead[i]! * along) as V3), g = high(unit([...convertVector(up, scene.frame, ground)] as V3)), fore = unit(ahead.map((x, i) => x + up0[i]! * along) as V3), tilt = 0.2 + 0.5 * Math.min(1, height / 2e5);
    Object.assign(cam, defaultCamera(w, h), place(scene, k, up.map((x, i) => W.position[i]! + x * (R + g + height)) as V3, fore.map((x, i) => x * Math.cos(tilt) - up[i]! * Math.sin(tilt)) as V3, up, 60));
    return height;
  };
  const step = (seconds: number) => pass.write(cam, frames, 1, 1, bands, seconds), wait = (ms: number) => new Promise(r => setTimeout(r, ms));
  let time = 0, white = 0;
  const settle = async () => { const t = performance.now(); let n = 0; at(time); do { step(n++ ? 1 / shot.fps : Infinity); await device.queue.onSubmittedWorkDone(); await wait(5); } while (!pass.land.ready && performance.now() - t < 240000); return { frames: n, ready: pass.land.ready, ms: performance.now() - t, ...pass.land.made }; };
  return {
    errors, settle,
    /** The next picture, sRGB; white is kept from the first. Pages come only by what the frame makes. */
    async next(): Promise<{ rgba: string; height: number; made: typeof pass.land.made }> {
      const height = at(time); step(1 / shot.fps); time += 1 / shot.fps;
      const got = await traced(device, pass, w, h), rgb = unpackLight(got.light), n = rgb.length / (w * h), out = new Uint8ClampedArray(4 * w * h);
      const lum = Float32Array.from({ length: w * h }, (_, i) => rgb[i * n + 1]!).sort(), now = lum[Math.floor(0.98 * (lum.length - 1))]!;
      // Slowly to the light there is, as a camera does.
      white = white ? white * (now / white) ** 0.15 : now;
      const s = (x: number) => { const v = x / white * 0.75, y = v < 0.8 ? v : 0.8 + 0.2 * (1 - Math.exp(-(v - 0.8) / 0.2)); return 255 * (y <= 0.0031308 ? 12.92 * y : 1.055 * y ** (1 / 2.4) - 0.055); };
      for (let i = 0; i < w * h; i++) { for (let c = 0; c < 3; c++) out[4 * i + c] = s(rgb[i * n + c]!); out[4 * i + 3] = 255; }
      const canvas = new OffscreenCanvas(w, h); canvas.getContext('2d')!.putImageData(new ImageData(out, w, h), 0, 0);
      const bytes = new Uint8Array(await (await canvas.convertToBlob({ type: 'image/png' })).arrayBuffer()); let text = ''; for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768));
      return { rgba: btoa(text), height, made: { ...pass.land.made } };
    },
  };
}
