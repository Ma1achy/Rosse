import { createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import { WORLDS } from '../../src/photometric/body/living/record.ts';
import { atAge, crustCause } from '../../src/photometric/body/living/crust.ts';
import { readAt } from '../../src/photometric/body/living/globe.ts';
import { globeOf, livingSheet } from '../../src/photometric/body/living/relief.ts';
const R = 6.371e6, W = 1200, H = 600, way = (x: number, y: number) => { const la = Math.PI * (.5 - (y + .5) / H), lo = 2 * Math.PI * ((x + .5) / W - .5); return [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)] as const; };
for (const seed of [11, 1, 2]) { const g = globeOf({ ...WORLDS.wet, seed } as never, R) as any, h = createHash('sha256'); for (const k of ['warmth', 'rain', 'rivers', 'lakes', 'start', 'list', 'moist', 'flows']) h.update(new Uint8Array(g[k].buffer)); console.log('without a crust', seed, g.rivers.length / 10, g.lakes.length / 6, h.digest('hex').slice(0, 16)); }
for (const seed of process.argv.slice(2).map(Number)) {
  const p = { ...WORLDS.wet, seed } as any, planet = { ...p, crust: crustCause(p) }, g = globeOf(planet, R) as any, L: number[] = g.basins.level, c = g.crust;
  let land = 0, thick = 0, sum = 0, shelf = 0, over = 0, old = 0, floor = 0, heat = 0, quakes = 0; const n = 40000, heights: number[] = [];
  for (let i = 0; i < n; i++) { const z = 1 - (2 * i + 1) / n, a = i * 2.399963, r = Math.sqrt(1 - z * z), d = [r * Math.cos(a), r * Math.sin(a), z] as never, h = readAt(c.h, c.n, d), f = readAt(c.floorAge, c.n, d); if (readAt(c.thickKm, c.n, d) > 17) thick++; if (h > 0) { land++; sum += h; heights.push(h); if (h > 1000) over++; } else if (h > -200) shelf++; if (f >= 0) { floor++; if (f > 200) old++; } heat += readAt(c.heat, c.n, d); quakes += readAt(c.quakes, c.n, d); }
  heights.sort((a, b) => a - b); const q = (x: number) => heights[Math.floor(x * heights.length)]!.toFixed(0), speeds = Array.from({ length: c.plates.length / 8 }, (_, i) => [c.plates[8 * i + 6], Math.hypot(c.plates[8 * i], c.plates[8 * i + 1], c.plates[8 * i + 2]) * 6371]).filter(x => x[0] > .02).map(x => `${x[1].toFixed(0)}`).join(' ');
  console.log(`seed ${seed} grain ${planet.crust.grain} heat ${planet.crust.heat}: land ${(land / n).toFixed(3)}, thick crust ${(thick / n).toFixed(3)}, shelf ${(shelf / n).toFixed(3)}, land mean ${(sum / land).toFixed(0)} m, quarters ${q(.25)} ${q(.5)} ${q(.75)}, over 1 km ${(over / land).toFixed(2)}, floor over 200 Myr ${(old / floor).toFixed(2)} of the floor, ${(heat / n * 510).toFixed(0)} TW, shocks of 5 a year ${(quakes / n * 5.1e4).toFixed(0)}, plates over 2 %: ${speeds} mm a year`);
  console.log(`  basins ${L.length - 1}, with water ${L.filter(l => l > 0).length}, salt ${L.filter((l, i) => l > 0 && g.basins.salt[i]).length}, levels ${L.slice(1).filter(l => l > 0).map(l => l.toFixed(0)).join(' ')}; reaches ${g.rivers.length / 10}, small lakes ${g.lakes.length / 6}`);
  const m = 257, h = new Float32Array(6 * m * m), wat = new Float32Array(6 * m * m), rain = new Float32Array(6 * m * m); for (let f = 0; f < 6; f++) { const s = livingSheet({ planet, radiusM: R, globe: g }, f, 2, 0, 0, m, m); h.set(s.h, f * m * m); wat.set(s.water, f * m * m); rain.set(s.rain, f * m * m); }
  for (const x of h) if (!Number.isFinite(x)) throw new Error(`seed ${seed}: a height is no number`);
  writeFileSync(`out/e${seed}.h.f32`, h); writeFileSync(`out/e${seed}.w.f32`, wat); writeFileSync(`out/e${seed}.r.f32`, rain); writeFileSync(`out/e${seed}.v.f32`, g.rivers);
  if (seed === 5) for (const ago of [0, 100, 115, 130, 145, 160, 300, 430]) { const o = new Float32Array(2 * W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const a = atAge(c, way(x, y) as never, ago); o[2 * (y * W + x)] = a.h; o[2 * (y * W + x) + 1] = a.plate; } writeFileSync(`out/a${ago}.f32`, o); }
}
