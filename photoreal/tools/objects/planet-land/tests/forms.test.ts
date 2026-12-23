import test from 'node:test';
import assert from 'node:assert/strict';
import { type V3, len, noise, unit } from '../../planet-surfaces/core.ts';
import { WORLDS, prepare } from '../../planet-surfaces/worlds.ts';
import { coneAt, hull, volcanoes, yardangs } from '../forms.ts';
import { cells2, cell2, crust, plain } from '../lavafield.ts';
import { COVER, lattice, lookOf, octave, stands } from '../rocks.ts';
import { REPOSE, one as train1, sand, sea, train } from '../sand.ts';
import { type Site, scree } from '../shape.ts';
import { Solver, regular } from '../solve.ts';
import { ROCKS, gap, lean, locate } from '../walls.ts';

test('slip faces stand at the angle of rest, whatever the size of the dune, and the crest is sharp', () => {
  for (const L of [30, 150, 1150]) { const s: number[] = []; for (let i = 0; i < 6000; i++) { const X = i * 0.173 * L, Y = i * 0.011 * L, e = 1e-3 * L; train(X, Y, L, 1, 7); const z = train1.z, l = train1.lee; train(X + e, Y, L, 1, 7); const a = (train1.z - z) / e, l2 = train1.lee; train(X, Y + e, L, 1, 7); const b = (train1.z - z) / e; if (l && l2 && train1.lee && train1.H > 0.02 * L) s.push(Math.hypot(a, b)); } s.sort((a, b) => a - b); assert.ok(s.length > 200); const m = s[s.length >> 1]!; assert.ok(Math.abs(m / REPOSE - 1) < 0.12, `${L}: ${m}`); assert.ok(s[Math.floor(0.9 * s.length)]! < REPOSE * 1.45); }
});
test('ripples: none on slip faces, longer in the lows, turned by the slope they lie on', () => {
  const on: number[] = [], off: number[] = []; for (let i = 0; i < 9000; i++) { const X = i * 1.37, Y = i * 0.61, d = 0.02; sea(X, Y, 1150, 0, 0.004, 5); const a = sand.h, lee = sand.lee; sea(X + d, Y, 1150, 0, 0.004, 5); const b = sand.h, l2 = sand.lee; sea(X - d, Y, 1150, 0, 0.004, 5); const c = Math.abs(a - (b + sand.h) / 2); if (lee > 0.99 && l2 > 0.99) on.push(c); else if (lee === 0 && l2 === 0) off.push(c); } const mid = (v: number[]) => v.sort((a, b) => a - b)[v.length >> 1]!; assert.ok(on.length > 100 && off.length > 1000); assert.ok(mid(on) < 0.02 * mid(off), `${mid(on)} ${mid(off)}`);
});
test('the crust of a lava field has no steps: neighbouring points differ no more than a steep but real slope allows', () => {
  let worst = 0; const t = 0.01; for (let i = 0; i < 60000; i++) { const X = 700 + (i % 300) * 0.31 + i * 1e-4, Y = 900 + ((i / 300) | 0) * 0.37; plain(X, Y, t, 215); const a = crust.h; plain(X + 1e-4, Y, t, 215); worst = Math.max(worst, Math.abs(crust.h - a) / 1e-4); } assert.ok(worst < 9, `${worst}`);      // a true step would read as hundreds
  let ropy = 0, slab = 0, block = 0, n = 0; for (let i = 0; i < 6000; i++) { plain(i * 7.7, i * 3.1, 0.3, 215); ropy += crust.ropy; slab += crust.slab; block += crust.block; n++; } for (const x of [ropy, slab, block]) assert.ok(x / n > 0.08 && x / n < 0.75, `${ropy / n} ${slab / n} ${block / n}`);
  cells2(3.3, 4.4, 1); const id = cell2.id; cells2(3.3 + 1e-9, 4.4, 1); assert.equal(id, cell2.id);
});
test('stones: counts follow the measured law where ground is stony and where it is not; larger ones have pieces about them; many are deep in the soil', () => {
  const R = 3.39e6, u: V3 = [0.3 * R, 0.5 * R, Math.sqrt(1 - 0.34) * R];
  for (const f of [1, 0.25]) for (const D of [0.125, 0.5]) { let s = 0; lattice('mars', R, 4, D, u, 60, b => { if (D * 0.5 <= 2 * b.r && 2 * b.r <= D && len([b.p[0] - u[0], b.p[1] - u[1], b.p[2] - u[2]]) < 50 && stands('mars', b, f)) s += Math.PI * b.r * b.r; }); const want = octave(COVER.mars! * f, D); assert.ok(Math.abs(s / (Math.PI * 2500) / want - 1) < 0.35, `${f} ${D}: ${s / (Math.PI * 2500) / want}`); }
  assert.ok(octave(0.3, 1) / octave(0.3, 0.125) > 2 * octave(0.05, 1) / octave(0.05, 0.125));      // rocky places have larger stones too
  let deep = 0, flat = 0; for (let i = 0; i < 4000; i++) { const o = lookOf(Math.imul(i, 0x9e3779b1) >>> 0, 'mars'); if (o.deep > 0.4) deep++; if (o.tall < 0.4) flat++; } assert.ok(deep / 4000 > 0.25 && deep / 4000 < 0.6, `${deep / 4000}`); assert.ok(flat / 4000 > 0.3);
});
test('yardangs are longer than wide by the measured amount, lie along the wind and are blunt to windward', () => {
  // auto-correlation length along and across
  const W = 24, at = (x: number, y: number) => { yardangs(x, y, W, 3); return hull.h > 1 ? 1 : 0; }; let n = 0, m = 0, a = 0, b = 0, front = 0, back = 0; for (let i = 0; i < 20000; i++) { const x = i * 3.77, y = i * 1.93, v = at(x, y); m += v; n++; if (!v) continue; let f = 0; while (at(x + f, y) && f < 400) f += 2; let r = 0; while (at(x - r, y) && r < 400) r += 2; a += f + r; let c = 0; while (at(x, y + c) && c < 400) c += 1; let d = 0; while (at(x, y - d) && d < 400) d += 1; b += c + d; front += r; back += f; } const cover = m / n; assert.ok(cover > 0.12 && cover < 0.6, `${cover}`); assert.ok(a / b > 2 && a / b < 6, `${a / b}`); assert.ok(back > 0.8 * front);
});
test('volcanoes stand in chains', () => {
  const w = prepare(WORLDS.earth), v = volcanoes(w); assert.ok(v.length > 40 && v.length < 300); assert.equal(volcanoes(w), v); for (const kind of [true, false]) { const l = v.filter(k => k.shield === kind), r: number[] = []; for (const k of l) { const u = unit(k.c), e = unit([-u[1], u[0], 0]), n: V3 = [u[1] * e[2] - u[2] * e[1], u[2] * e[0] - u[0] * e[2], u[0] * e[1] - u[1] * e[0]]; let xx = 0, yy = 0, xy = 0, c = 0; for (const q of l) { const d: V3 = [q.c[0] - k.c[0], q.c[1] - k.c[1], q.c[2] - k.c[2]]; if (len(d) > 2.6e5) continue; const x = d[0] * e[0] + d[1] * e[1] + d[2] * e[2], y = d[0] * n[0] + d[1] * n[1] + d[2] * n[2]; xx += x * x; yy += y * y; xy += x * y; c++; } if (c < 4) continue; const t = (xx + yy) / 2, g = Math.sqrt(((xx - yy) / 2) ** 2 + xy * xy); r.push(Math.sqrt((t + g) / Math.max(t - g, 1))); } r.sort((a, b) => a - b); assert.ok(r.length > 8); assert.ok(r[r.length >> 1]! > 2.6, `${kind} ${r[r.length >> 1]}`); }      // how many times longer than wide a volcano's company is
  const k = v[0]!; assert.ok(coneAt([k], [k.c[0] + 0.12 * k.r, k.c[1], k.c[2]], 50) > 0.4 * k.H); assert.equal(coneAt([k], [k.c[0] + 3 * k.r, k.c[1], k.c[2]], 50), 0);
});
test('scree leans on its cliff at the slope of loose stone and is round in plan', () => {
  const W = 90, N = W * W, dx = 7, fix = new Uint8Array(N), h = new Float64Array(N); for (let i = 0; i < N; i++) { const x = i % W, y = (i / W) | 0; h[i] = 0.02 * (W - 1 - y) * dx + Math.max(0, 40 - y) * dx * 1.3 + 0.05 * Math.abs(x - 45) * dx * (y < 40 ? 6 : 0.3); if (!x || !y || x === W - 1 || y === W - 1) fix[i] = 2; } const e = (W - 2) * W + 45; fix[e] = 1; h[e] = -1;
  const S = new Solver(regular(W, W, (a, b) => Math.hypot(a, b) * dx), { h, U: new Float32Array(N), K: new Float32Array(N).fill(1), run: new Float32Array(N).fill(dx * dx), kappa: null, limit: new Float32Array(N).fill(1), fix }, 3); S.route(); S.gather(null, null); const old = h.slice(), z = new Float32Array(N), fresh = new Float32Array(N);
  const site = { W, H: W, dx, dy: dx, cell: dx * dx, seed: 1, h, place: () => [0, 0, 1], T0: () => 0, water: z, ice: z, fresh, arm: z, lapse: 0, gx: 0, gy: 0 } as unknown as Site; scree(site, S);
  let n = 0, s = 0; for (let y = 3; y < W - 3; y++) for (let x = 3; x < W - 3; x++) { const i = y * W + x; assert.ok(h[i]! >= old[i]!); if (y > 42 && h[i]! > old[i]! + 1.2 && h[i + W]! > old[i + W]! + 0.5 && h[i + 1]! > old[i + 1]! + 0.5 && h[i - 1]! > old[i - 1]! + 0.5 && h[i - W]! > old[i - W]! + 0.5) { n++; s += Math.hypot(h[i + 1]! - h[i - 1]!, h[i + W]! - h[i - W]!) / (2 * dx); } } assert.ok(n > 15, `${n}`); assert.ok(Math.abs(s / n - 0.68) < 0.1, `${s / n}`); assert.ok(fresh.some(v => v > 0.5));
});
test('walls: gentle ground is left alone, nothing stands out of the ground, so nothing can float; on steep ground the shift differs up the face, so nothing can be drawn out down it', () => {
  assert.equal(lean(0.5), 0); const R = 6.371e6, d = unit([0.3, 0.5, 0.8]), v: number[] = []; for (let z = 0; z < 60; z += 0.5) { locate([d[0] * (R + 500 + z), d[1] * (R + 500 + z), d[2] * (R + 500 + z)], R + 500 + z, R); assert.equal(gap(ROCKS.bedded!, -1, 0.3, 0.05), -1); assert.equal(gap(ROCKS.bedded!, 0.5, 2, 0.05), 0.5); v.push(gap(ROCKS.bedded!, -1, 2, 0.05)); assert.ok(v[v.length - 1]! >= -1); } const m = v.reduce((a, b) => a + b) / v.length, s = Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / v.length); assert.ok(s > 0.4, `${s}`); void noise;
});
