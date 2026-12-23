import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fillBand, geometry, geoOut, lightOut, measure, planSea, slopes } from '../field.ts';
import { WATER } from '../spectrum.ts';
import { STEPS, WINDOW, planFoam, rank, stepFoam } from '../foam.ts';
import { surf, surfOut, wavenumber } from '../surf.ts';
import { planWinds } from '../winds.ts';
import { BODIES } from '../../planet-wind/wind.ts';
const W = planWinds({ body: BODIES.earth!, seed: 1, set: { U: 10, dir: 0 }, film: 0 }, [0.5, -0.6, 0.62], 0, [1e5], 4); for (let i = 0; i < 16; i++) W.lv[0]!.d.set([10, 10, 10, 0, 0, 0], 6 * i);
const st = { liquid: WATER, U: 10, fetch: 3e5, duration: 1e5, depth: 1e9 }, s = planSea(st, 0, 5, [], { n: 128 }); fillBand({ sea: s, t: 3 }, 0, s.bands.length); measure(s);
const at = (i: number) => [3e4 * Math.sin(i * 12.9898), 3e4 * Math.sin(i * 78.233)] as const;
test('patches keep the wave height of the spectrum', () => { let v = 0; const N = 20000; for (let i = 0; i < N; i++) { geometry(s, W, ...at(i), 0); v += geoOut.h ** 2 / N; } const h = 4 * Math.sqrt(v); assert.ok(Math.abs(h / s.Hs - 1) < 0.08, `${h} ${s.Hs}`); });
test('slopes drawn plus slopes left over stay the same at every pixel size', () => { const tot: number[] = []; for (const fp of [0.01, 0.3, 3, 30, 3000]) { let v = 0; const N = 6000; for (let i = 0; i < N; i++) { slopes(s, W, ...at(i), fp); v += (lightOut.sx ** 2 + lightOut.sy ** 2 + lightOut.vxx + lightOut.vyy) / N; } tot.push(v); } for (const v of tot) assert.ok(Math.abs(v / tot[4]! - 1) < 0.06, tot.join(' ')); });
test('slopes are the gradient of the height', () => { // longest band; the weights' own gradient is left out, so not exact
  let a = 0, b = 0; for (let i = 0; i < 400; i++) { const [x, y] = at(i), e = 1, f = 0, q = { ...s, bands: s.bands.slice(0, 1) }; geometry(q, W, x + e, y, f); const p = geoOut.h; geometry(q, W, x - e, y, f); const g = (p - geoOut.h) / (2 * e); slopes(q, W, x, y, f); a += (g - lightOut.sx) ** 2; b += g * g; } assert.ok(Math.sqrt(a / b) < 0.3, `${Math.sqrt(a / b)}`); });
test('foam: stepping on from the past equals rebuilding from the window', () => {
  const run = (from: number) => { const F = planFoam(1, 0, 14, [60], [0, 0], 24); F.sg = 0.1; const dt = WINDOW / STEPS; for (let k = from; k >= 0; k--) { fillBand({ sea: s, t: 50 - k * dt }, 0, 3); stepFoam({ f: F, s: { ...s, bands: s.bands.slice(0, 3) }, w: W, dt, first: k === from }, 0, 24); } rank(F); return F.lv[0]!.G; };
  const a = run(STEPS - 1), b = run(3 * STEPS); let d = 0, top = 0; const t = Float32Array.from(b).sort()[Math.floor(b.length * 0.8)]!; for (let i = 0; i < a.length; i++) if (b[i]! > t) { d = Math.max(d, Math.abs(a[i]! - b[i]!)); top++; } assert.ok(top > 50 && d < 0.02, `${d}`); });
test('beach: wavenumber solves the dispersion law, waves shrink toward the shore and never stand under the bed', () => { const w = 2 * Math.PI / 10, k = wavenumber(w, 3, 9.81); assert.ok(Math.abs(9.81 * k * Math.tanh(3 * k) - w * w) < 1e-9); const B = { at: 0, out: 0, slope: 0.025, H: 1.5, T: 10, ang: 0.2, g: 9.81, seed: 3 }; const hi = (x: number) => { let m = 0; for (let t = 0; t < 40; t += 0.25) { surf(B, x, 0, t); m = Math.max(m, surfOut.h); assert.ok(Number.isFinite(surfOut.h + surfOut.ds)); } return m; }; assert.ok(hi(110) > hi(30), `${hi(110)} ${hi(30)}`); });
