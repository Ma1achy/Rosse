// node --test tests/*.test.ts
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, rmSync } from 'node:fs';
import * as L from '../laws.ts';
import { WILD, alive, tell, unfitWild, wild } from '../record.ts';
import { PLACES } from '../places.ts';
import { GLOBES, coverMap } from '../globe.ts';
import { flat, plan, strew } from '../grow.ts';
import { siteOf } from '../land.ts';
import { mat, pools } from '../stairs.ts';
import { path } from '../descent.ts';
import { Scene } from '../../living-ground/kit.ts';
import { folded } from '../../life-core/genome.ts';
const near = (a: number, b: number, part: number) => assert.ok(Math.abs(a - b) <= part * Math.abs(b), `${a} is not within ${part} of ${b}`);

test('laws give the numbers of known places', () => {
  near(L.shineOf(5772, 1), L.LSUN, 0.01); near(L.orbitFor(L.LSUN, 1361), L.AU, 0.01); near(L.year(L.AU, L.MSUN) / 86400, 365.25, 0.005); near(L.halfWidth(L.RSUN, L.AU), 0.2665, 0.01);
  near(L.density(101325, 288.15, 0.02896), 1.225, 0.01); near(L.boil(101325), 100, 0.01); near(L.boil(8e5), 170.4, 0.03);
  near(L.tide(7.35e22, L.ME, L.RE, 3.844e8), 0.54, 0.05); near(L.wave(9.81, 4000), 198, 0.01); near(L.eclipse(L.RE, 3.844e8, 27.32 * 86400) / 3600, 3.5, 0.1); near(L.blanket(0.09) / 1e5, 1000, 1.5);
});
test('at least eight worlds, each with one cause and marked reasons; none repeats alien-lands', () => {
  const n = Object.keys(WILD); assert.ok(n.length >= 8); assert.equal(new Set(n.map(k => WILD[k]!.cause)).size, n.length);
  for (const k of n) { const w = WILD[k]!; assert.ok(w.reasons.length >= 5, k); for (const r of w.reasons) { assert.ok(['KNOWN', 'GUESS', 'INVENTED', 'DERIVED'].includes(r.mark)); assert.ok(r.why.length > 5); if (r.value !== undefined) assert.ok(Number.isFinite(r.value), `${k}: ${r.so}`); } assert.ok(tell(w).includes(w.cause)); assert.ok(!['holm', 'sel', 'vesper', 'lyre', 'rove', 'pane', 'keel', 'umbra'].includes(k)); assert.ok(PLACES[k]); }
});
test('life is off until asked for, and each world could bear it', () => {
  for (const k of Object.keys(WILD)) { assert.equal(alive(wild(k)), false, k); assert.equal(WILD[k]!.imaginedLand, false); assert.equal(unfitWild(wild(k)), null, k); assert.equal(alive(wild(k, { imaginedLife: true })), true, k); }
  assert.equal(alive(wild('mere', { imaginedLife: true, T: 400 })), false);
});
test('no plant and no beast stands on a world with life off', () => {
  const w = wild('ebb', { imaginedLand: true }), G = PLACES.ebb!.ground(w, {}), sc = new Scene(), eye: [number, number, number] = [0, 0, G.h(0, 0, 0.1) + 1.7];
  strew(sc, siteOf(G, w.seed, { T: w.T, wet: 0.9, R: w.radius, eye, soil: () => 1 }), w, [{ g: plan(w, 1, flat, { size: 1 }), n: 1 }], { eye, az: 0, fov: 60, pix: 0.0006, R: 100, star: 5600 }); assert.equal(sc.ni, 0);
});
test('ground is the same each time, finite, and does not jump when seen finer', () => {
  for (const k of Object.keys(PLACES)) { const w = wild(PLACES[k]!.world), A = PLACES[k]!.ground(w, {}), B = PLACES[k]!.ground(w, {}); for (let i = 0; i < 60; i++) { const x = 37.7 * i * Math.cos(i), y = 41.3 * i * Math.sin(i), h = A.h(x, y, 0.2); assert.ok(Number.isFinite(h), k); assert.equal(h, B.h(x, y, 0.2)); if (k !== 'salina') assert.ok(Math.abs(A.h(x, y, 0.1) - h) < 0.25 + 0.004 * Math.abs(h), `${k} ${x} ${y}`); for (const c of A.tone(x, y, h, 0.1, 0.2)) assert.ok(c >= 0 && c <= 1); } }
});
test('pools lie below their own dams and cool as they run', () => {
  const s = { size: 8.5, seed: 9, hot: 88, air: 26, run: (_x: number, y: number) => 200 - y, slope: (_x: number, y: number) => 0.088 * y }; let wet = 0; const T: number[] = [];
  for (let j = 0; j < 60; j++) { let t = 0; for (let i = 0; i < 40; i++) { const p = pools(s, i * 0.9, j * 3, 0.05); assert.ok(Number.isFinite(p.z)); if (p.water > p.z) { wet++; assert.ok(p.water - p.z < 1.2); } t += p.T; } T.push(t / 40); } assert.ok(wet > 600, String(wet)); assert.ok(T[55]! > T[5]! + 10);
  assert.ok(mat(80)[2]! > 0.6 && mat(80)[0]! - mat(80)[2]! < 0.1, 'white where nothing green can live'); assert.ok(mat(56)[0]! > 2 * mat(56)[2]!, 'orange below 60 C');
});
test('folding keeps the plant and shuts its cup', () => {
  const w = wild('ebb'), g = plan(w, 1, flat, { size: 24, stems: 1, organ: { L: 0.4, count: 15, lift: 0.75, turn: 0.75 } }), f = folded(g, 1); assert.equal(f.size, g.size); assert.equal(f.plant!.organ.L, g.plant!.organ.L); assert.equal(f.plant!.organ.count, g.plant!.organ.count); assert.ok(f.plant!.organ.lift + f.plant!.organ.turn < g.plant!.organ.lift + g.plant!.organ.turn);
});
test('kites fly, bags float', () => {
  const h = wild('halyard'), k = L.kite(L.density(h.p0, h.T + L.C2K, h.mu), 4.5, 2.4, h.g); assert.ok(k.lift > 1 && k.angle > 20 && k.angle < 80); assert.ok(L.kite(0.02, 4.5, 2.4, h.g).lift < 1, 'not in the air of Mars');
  const a = wild('aloft'), r = L.density(a.p0, a.T + L.C2K, a.mu), d = r * (1 - 2.016 / 2.35), R = L.bagRadius(0.05, d); near(L.bagLoad(R, 0.05, d) + 1, 1, 0.02); assert.ok(L.bagLoad(2 * R, 0.05, d) > 0);
});
test('the flood that is drawn is the flood that the moon raises', () => { const r = WILD.ebb!.reasons.find(q => q.so.includes('under this much water'))!; near(r.value!, 13, 0.12); });
test('globes are finite and weather leaves gaps', () => {
  for (const k of Object.keys(GLOBES)) { const G = GLOBES[k]!(wild(k, { imaginedLife: true, imaginedLand: true })); let sum = 0, n = 0; for (let i = 0; i < 400; i++) { const z = 1 - 2 * (i + 0.5) / 400, a = i * 2.39996, q = Math.sqrt(1 - z * z), s = G([q * Math.cos(a), q * Math.sin(a), z], 0.01); assert.ok(Number.isFinite(s.h), k); assert.ok(s.cloud >= 0 && s.cloud <= 1); for (const c of s.c) assert.ok(c >= 0 && c <= 1); sum += s.cloud; n++; } if (k !== 'nox') assert.ok(sum / n > 0.02 && sum / n < 0.85, `${k} ${sum / n}`); }
  const f = import.meta.dirname + '/map.cover'; coverMap(f, GLOBES.tethra!(wild('tethra')), 64); const b = readFileSync(f); rmSync(f); assert.equal(b.length, 8 + 64 * 32);
});
test('the way down never climbs and never stops short', () => {
  const R = 4.7e6; let d = 1e12; for (let i = 0; i <= 500; i++) { const p = path(i / 500, R, [0, 0, 1.7], 84, 13); assert.ok(p.d <= d + 1e-6); assert.ok(p.d > d * 0.90 || i === 0, `a step of ${p.d / d} at ${i}`); assert.ok(p.eye[2] >= 1.69); d = p.d; } assert.ok(d < 1.3);
});
