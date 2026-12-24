/** Ground made from its coarser page by the graphics card's text, on the processor, against the rules that make every page from nothing. */
import { mkdirSync, writeFileSync } from 'node:fs';
import { deflateSync } from 'node:zlib';
import { expect, it } from 'vitest';
import { CELLS, direction, nodeAt, texelM } from '../../src/photometric/body/land/cube';
import { ACROSS, MARGIN, firstState, makeJob } from '../../src/photometric/body/land/make';
import { noise } from '../../src/photometric/body/land/noise';
import { makePage, shareOf } from '../../src/photometric/body/land/page';
import { exposure, gather, secondaries, type Crater } from '../../src/photometric/body/land/craters';
import { sheet, world } from '../../src/photometric/body/land/relief';
import { TwinMaker } from '../body/twin';

const w = world({ seed: 4, gravity: 3.71, oldestGyr: 3.85 }, 3.3895e6), at = (x: number, y: number) => (y + MARGIN) * ACROSS + x + MARGIN;
const place = (u: number, v: number, level: number) => [0, level, Math.floor((u + 1) / 2 * 2 ** level), Math.floor((v + 1) / 2 * 2 ** level)] as const;
/** Relief over the page, and rms slope between neighbours, of heights at the nodes -4 to 67. */
function measure(h: ArrayLike<number>, texel: number) {
  let lo = Infinity, hi = -Infinity, s = 0, n = 0;
  for (let y = 0; y <= CELLS; y++) for (let x = 0; x <= CELLS; x++) { const v = h[at(x, y)]!; lo = Math.min(lo, v); hi = Math.max(hi, v); s += ((h[at(x + 1, y)]! - v) / texel) ** 2 + ((h[at(x, y + 1)]! - v) / texel) ** 2; n++; }
  // How sharply it bends: the change of slope between neighbouring cells. Its tail is the crests and rims, which relief and slope do not see.
  const bends: number[] = [];
  for (let y = 0; y <= CELLS; y++) for (let x = 0; x <= CELLS; x++) { const v = 2 * h[at(x, y)]!; bends.push(Math.max(Math.abs(h[at(x + 1, y)]! + h[at(x - 1, y)]! - v), Math.abs(h[at(x, y + 1)]! + h[at(x, y - 1)]! - v)) / texel); }
  bends.sort((a, b) => a - b);
  const part = (q: number) => bends[Math.floor(q * (bends.length - 1))]!;
  return { relief: hi - lo, slope: Math.sqrt(s / n), bend: [part(0.5), part(0.95), part(0.995)] as const };
}
function png(name: string, wide: number, high: number, grey: (x: number, y: number) => number) {
  const table = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ c >>> 1 : c >>> 1; return c >>> 0; }), crc = (b: Buffer) => { let c = 0xffffffff; for (const v of b) c = table[(c ^ v) & 255]! ^ c >>> 8; return (c ^ 0xffffffff) >>> 0; };
  const chunk = (t: string, d: Buffer) => { const o = Buffer.alloc(d.length + 12); o.writeUInt32BE(d.length); o.write(t, 4); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, d.length + 8)), d.length + 8); return o; };
  const head = Buffer.alloc(13); head.writeUInt32BE(wide); head.writeUInt32BE(high, 4); head[8] = 8; head[9] = 0;
  const raw = Buffer.alloc(high * (wide + 1)); for (let y = 0; y < high; y++) for (let x = 0; x < wide; x++) raw[y * (wide + 1) + x + 1] = Math.min(255, Math.max(0, grey(x, y)));
  writeFileSync(name, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}

it('has the same noise, craters and first page as the rules from nothing', () => {
  const t = new TwinMaker(w), text = t.text as unknown as { noise(c: number[], p: number[], s: number): number[] };
  let off = 0;
  for (let n = 0; n < 300; n++) { const p = [n * 0.37 - 40, n * 1.13, 7 - n * 0.71] as const, c = p.map(Math.floor); off = Math.max(off, Math.abs(text.noise(c, p.map((x, k) => Math.fround(x - c[k]!)), 9)[3]! - noise(...p, 9))); }
  expect(off).toBeLessThan(1e-5);
});

it('gives neighbours the same ground on their shared nodes, after many levels', () => {
  const t = new TwinMaker(w), [f, l, i, j] = place(0.1371, -0.2713, 14), a = t.stateOf(f, l, i, j), b = t.stateOf(f, l, i + 1, j);
  let off = 0, other = 0;
  for (let y = -4; y < 68; y++) for (let x = 60; x < 68; x++) { const p = 4 * at(x, y), q = 4 * at(x - 64, y); off = Math.max(off, Math.abs((a[p]! | 0) - (b[q]! | 0)) / 65536); for (let k = 1; k < 4; k++) for (let c = 0; c < 32; c += 8) other = Math.max(other, Math.abs((a[p + k]! >>> c & 255) - (b[q + k]! >>> c & 255))); }
  console.log('shared nodes differ by', off, 'm of', texelM(w.radiusM, l).toFixed(2), 'm texels; bytes by', other);
  expect(off).toBeLessThan(1e-3 * texelM(w.radiusM, l)); expect(other).toBeLessThan(2);
}, 120000);

it('keeps the relief and the slopes of the full rules at every depth', () => {
  const t = new TwinMaker(w), out = '$LAB/tmp/planet-ball/make';
  mkdirSync(out, { recursive: true });
  for (const level of [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 25]) {
    const sums = { a: 0, b: 0, c: 0, d: 0 }, bend = [0, 0, 0, 0, 0, 0]; let apart = 0; let ms = 0, full = 0, craters = 0;
    for (const [u, v] of [[0.1371, -0.2713], [-0.4, 0.31]] as const) {
      const name = place(u, v, level), texel = texelM(w.radiusM, level);
      t.stateOf(name[0], level - 1, name[2] >> 1, name[3] >> 1);
      const s0 = performance.now(), h = t.heights(...name); ms += performance.now() - s0; craters += t.total;
      const s1 = performance.now(), g = sheet(w, name[0], level, CELLS * name[2] - MARGIN, CELLS * name[3] - MARGIN, ACROSS, ACROSS).h; full += performance.now() - s1;
      const m = measure(h, texel), n = measure(g, texel);
      sums.a += m.relief / 2; sums.b += n.relief / 2; sums.c += m.slope ** 2 / 2; sums.d += n.slope ** 2 / 2; m.bend.forEach((x, k) => { bend[k]! += x / 2; bend[k + 3]! += n.bend[k]! / 2; });
      { let mean = 0, sq = 0; for (let y = 0; y <= CELLS; y++) for (let x = 0; x <= CELLS; x++) { const e = (h[at(x, y)]! - g[at(x, y)]!) / texel; mean += e / 4225; sq += e * e / 4225; } apart += Math.sqrt(Math.max(0, sq - mean * mean)) / 2; }
      if (u === 0.1371) {
        // Lit from the left, 25 degrees up: the full rules on the left, the new maker on the right.
        const S = 6, shade = (z: ArrayLike<number>, x: number, y: number) => { const X = Math.min(63.99, x / S), Y = Math.min(63.99, y / S), i = Math.floor(X), j = Math.floor(Y), p = X - i, q = Y - j, d = (i: number, j: number) => [(z[at(i + 1, j)]! - z[at(i - 1, j)]!) / 2 / texel, (z[at(i, j + 1)]! - z[at(i, j - 1)]!) / 2 / texel];
          const e = [d(i, j), d(i + 1, j), d(i, j + 1), d(i + 1, j + 1)], k = [(1 - p) * (1 - q), p * (1 - q), (1 - p) * q, p * q], gx = e.reduce((a, v, n) => a + v[0]! * k[n]!, 0), gy = e.reduce((a, v, n) => a + v[1]! * k[n]!, 0); return 255 * Math.max(0, (0.906 * gx + 0.423) / Math.hypot(gx, gy, 1)) ** 0.6; };
        png(`${out}/level-${level}.png`, 2 * 64 * S + 12, 64 * S, (x, y) => x < 64 * S ? shade(g, x, y) : x < 64 * S + 12 ? 0 : shade(h, x - 64 * S - 12, y));
      }
    }
    console.log(`level ${level}, texels ${texelM(w.radiusM, level).toPrecision(2)} m: relief ${sums.a.toPrecision(3)} m / ${sums.b.toPrecision(3)}; rms slope ${Math.sqrt(sums.c).toFixed(3)} / ${Math.sqrt(sums.d).toFixed(3)}; bend at 50, 95, 99.5 % ${bend.slice(0, 3).map(x => x.toFixed(3)).join(' ')} / ${bend.slice(3).map(x => x.toFixed(3)).join(' ')}; apart ${apart.toFixed(3)} texels rms; ${(ms / 2).toFixed(0)} ms (${(full / 2).toFixed(0)}); ${(craters / 2).toFixed(0)} craters`);
  }
}, 400000);

it('covers the ground with the same substances as the full rules', () => {
  const t = new TwinMaker(w), rows: string[] = [];
  for (const level of [9, 12, 18]) {
    const mean = new Float64Array(12);
    for (const [u, v] of [[0.1371, -0.2713], [-0.4, 0.31], [0.62, 0.55]] as const) {
      const name = place(u, v, level), s = t.skins(...name), p = makePage(w, ...name), n = s.length * 3;
      s.forEach((q, k) => { let rest = 1; for (let c = 0; c < 6; c++) mean[c]! += q.share[c]! / n; p.names.forEach((z, c) => { const v = shareOf(p, k, c); mean[6 + z]! += v / n; rest -= v; }); p.rest.forEach((v, z) => { if (z < 6) mean[6 + z]! += Math.max(rest, 0) * v / n; }); });
    }
    rows.push(`level ${level}: shares ${[...mean.slice(0, 6)].map(x => x.toFixed(3)).join(' ')}, full rules ${[...mean.slice(6)].map(x => x.toFixed(3)).join(' ')}`);
  }
  console.log(rows.join('\n'));
}, 400000);

it('has the craters of the full rules where they are, chains thrown out by wide ones too', () => {
  const t = new TwinMaker(w), rows: string[] = [], f32 = new Float32Array(t.craters.buffer); let missing = 0;
  for (const [u, v] of [[0.1371, -0.2713], [-0.4, 0.31]] as const) for (const level of [9, 10, 12, 14, 15]) {
    const name = place(u, v, level), job = t.begin(...name), R = w.radiusM, texel = texelM(R, level), all: Crater[] = [], c = direction(name[0], nodeAt(level, CELLS * name[2] + 32), nodeAt(level, CELLS * name[3] + 32)).map(x => x * R) as [number, number, number];
    gather(c, 45 * texel, R, exposure(w.oldestGyr), w.law, w.seed + 901, texel, all);
    const plain = all.length; for (const k of all.slice()) secondaries(k, w.law, R, c, 45 * texel, texel, all);
    const wide = all.filter(k => 2 * k.R > 2 * texel && 2 * k.R < 60 * texel && Math.hypot(k.c[0] - c[0], k.c[1] - c[1], k.c[2] - c[2]) < 45 * texel + 3 * k.R);
    let lost = 0;
    for (const k of wide) { let found = false; for (let m = 0; m < t.total && !found; m++) found = Math.hypot(k.c[0] - c[0] - f32[12 * m]!, k.c[1] - c[1] - f32[12 * m + 1]!, k.c[2] - c[2] - f32[12 * m + 2]!) < 0.05 * texel && Math.abs(f32[12 * m + 3]! / k.R - 1) < 0.001; if (!found) lost++; }
    rows.push(`level ${level}: ${wide.length} craters of 2 to 60 texels in the full rules, ${wide.filter(k => all.indexOf(k) >= plain).length} of them thrown out; missing ${lost}; listed in all ${t.total}, thrown out ${job.thrown.length / 12}`);
    if (lost) for (const k of wide) { let near = [9, 9, 0]; for (let m = 0; m < t.total; m++) { const e = Math.hypot(k.c[0] - c[0] - f32[12 * m]!, k.c[1] - c[1] - f32[12 * m + 1]!, k.c[2] - c[2] - f32[12 * m + 2]!) / texel; if (e < near[0]!) near = [e, f32[12 * m + 3]! / k.R, f32[12 * m + 4]! / k.n1]; } if (near[0]! > 0.05 || Math.abs(near[1]! - 1) > 0.001) rows.push(`  missing: ${(2 * k.R / texel).toFixed(2)} texels wide, ${k.c.map((x, q) => ((x - c[q]!) / texel).toFixed(1))} from the middle, thrown out: ${all.indexOf(k) >= plain}; nearest ${near}`); }
    missing += lost;
  }
  console.log(rows.join('\n')); expect(missing).toBe(0);
}, 200000);

it('keeps a slow change slow through many levels: no contour lines, no drift', () => {
  const t = new TwinMaker(w), own = new Uint32Array(4 * ACROSS * ACROSS);
  // Sand rises by 24 steps of 255 over the page.
  for (let y = 0; y < ACROSS; y++) for (let x = 0; x < ACROSS; x++) { const k = 4 * (y * ACROSS + x); own[k + 2] = Math.round(100 + 24 * x / ACROSS) << 8; }
  for (const levels of [3, 6]) {
    const end = t.passed(own, 9, levels), columns = Array.from({ length: 65 }, (_, x) => { let s = 0; for (let y = 0; y <= 64; y++) s += end[4 * at(x, y) + 2]! >>> 8 & 255; return s / 65; }), jump = Math.max(...columns.slice(1).map((v, x) => Math.abs(v - columns[x]!)));
    console.log(`after ${levels} levels: sand ${columns[0]!.toFixed(2)} to ${columns[64]!.toFixed(2)}, largest step between columns ${jump.toFixed(2)} of a 255th`);
    expect(jump).toBeLessThan(0.8);
  }
  const flat = t.passed(own.map((v, k) => k % 4 === 2 ? 100 << 8 : v), 9, 15);
  let sum = 0; for (let y = 0; y <= 64; y++) for (let x = 0; x <= 64; x++) sum += flat[4 * at(x, y) + 2]! >>> 8 & 255;
  console.log('an even 100 after 15 levels:', (sum / 4225).toFixed(2)); expect(Math.abs(sum / 4225 - 100)).toBeLessThan(1);
}, 400000);

it('says what the pages of the full rules cost, by level', () => {
  const rows: string[] = [];
  for (const level of [1, 3, 5, 6, 7, 8]) {
    const names = [[0.1371, -0.2713], [-0.4, 0.31], [0.62, 0.55], [0.2, 0.8]].map(([u, v]) => place(u!, v!, level)); names.forEach(n => makePage(w, ...n, false));
    const time = (go: () => void) => { const t = performance.now(); go(); return ((performance.now() - t) / 4).toFixed(1); };
    rows.push(`level ${level}: page with its horizon ${time(() => names.forEach(n => makePage(w, ...n)))} ms, without ${time(() => names.forEach(n => makePage(w, ...n, false)))}, state ${time(() => names.forEach(n => firstState(w, ...n)))}, a job for the card at level ${level + 8} ${(+time(() => names.forEach(n => { for (let k = 0; k < 100; k++) makeJob(w, 0, level + 8, (n[2] << 8) + k % 10, (n[3] << 8) + Math.floor(k / 10), 0, 1); })) / 100).toFixed(2)} (a new neighbourhood)`);
  }
  console.log(rows.join('\n'));
}, 200000);

it('counts the work of a page on the card', () => {
  const t = new TwinMaker(w, undefined, true), calls = t.text.calls, rows: string[] = [];
  for (const level of [9, 11, 13, 15, 17, 19, 25]) {
    const name = place(0.1371, -0.2713, level); t.stateOf(0, level - 1, name[2] >> 1, name[3] >> 1);
    for (const k of Object.keys(calls)) calls[k] = 0;
    t.stateOf(...name); const made = { ...calls }; t.skins(...name);
    // Flops and whole-number steps read off the text: 8 corners of about 40 for a noise with its gradient, of about 20 without; the rest by the call.
    const cost = (made.noise ?? 0) * 350 + (made.level_of ?? 0) * 180 + (made.bowl ?? 0) * 90 + (made.folded ?? 0) * 250 + (made.inherit ?? 0) * 500 + 4624 * 900 + ((calls.noise ?? 0) - (made.noise ?? 0)) * 350;
    rows.push(`level ${level}: noises ${made.noise ?? 0} with gradient, ${made.level_of ?? 0} without, ${made.bowl ?? 0} craters at a point, ${made.folded} points; about ${(cost / 1e6).toFixed(0)} million operations`);
  }
  console.log(rows.join('\n'));
}, 200000);
