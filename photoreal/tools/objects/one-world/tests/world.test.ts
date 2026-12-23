/** The proofs of the brief: npx vitest run --root . tools/objects/one-world/tests (README.md). */
import { describe, expect, it } from 'vitest';
import { at, convert, convertVector, PC_PER_KM, separationPc } from '../../../../src/rosse-core/frames';
import { heightAt } from '../../planet-surfaces/height';
import { bodyFrame, galaxyFrame, latlon, resolve, system } from '../address';
import { density, densityIntegral, galaxy, type V3 } from '../galaxy';
import { along, distanceAt, flight, HOME, line, NIGHT, PEAK, TARGET } from '../journey';
import { FADE, ladder, lumOf, shownAt, starAt, starsFrom, unresolved } from '../ladder';
import { altAz, eastNorth, skyAt } from '../site';
import { discs, heading, homeLight, over, type Kit } from '../view';
import type { Region } from '../shots';

const g = galaxy(4711), place = resolve(HOME), s = place.system, regions = g.ctx.hii!.clusters.map((c, i) => ({ i, centre: c.centre })) as unknown as Region[];
const k: Kit = { place, tables: new Float32Array(0), regions, target: TARGET, dir: '' }, eyeG = convert(over(k, NIGHT, 1.7), galaxyFrame(g)).offset;
const len = (a: readonly number[]) => Math.hypot(...a), sub = (a: readonly number[], b: readonly number[]) => a.map((x, i) => x - b[i]!) as V3, angle = (a: V3, b: V3) => { const c = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; return Math.atan2(len(c), a[0] * b[0] + a[1] * b[1] + a[2] * b[2]); };

describe('address', () => {
  it('finds the same star, planet and seed again, from the text alone', () => {
    const again = system(g, starAt(g, HOME.split('/')[1]!)); expect(again.star).toEqual(s.star); expect(again.planets).toEqual(s.planets); expect(again.world.seed).toBe(s.world.seed);
  });
  it('names a star the galaxy holds for any observer', () => {
    const near = starsFrom(g, s.star.at.map(x => x + 5 / g.pc) as V3, lumOf(6) / (20 / g.pc) ** 2); expect(near.some(q => q.id === s.star.id)).toBe(true);
  });
});
describe('the star ladder', () => {
  it('gives two observers the same stars', () => {
    const lim = lumOf(8) / (10 / g.pc) ** 2, a = starsFrom(g, eyeG, lim), b = new Map(starsFrom(g, [eyeG[0] + 20 / g.pc, eyeG[1], eyeG[2]], lim).map(q => [q.id, q]));
    const both = a.filter(q => b.has(q.id)); expect(both.length).toBeGreaterThan(0.75 * a.length); for (const q of both) expect(b.get(q.id)!.at).toEqual(q.at);
  });
  it('draws the density it is given: counts in a ball within 3 sigma', () => {
    const R = 60 / g.pc, rs = ladder(g), inBall = (M: number) => { const r = rs.findIndex(q => Math.abs(q.M - M) < 0.01); return starsFrom(g, eyeG, rs[r]!.lum * 10 ** -0.1 / (R * R) * 0.98).filter(q => q.id.startsWith(`${r}.`) && len(sub(q.at, eyeG)) < R).length; };
    let mean = 0; const n = 4000; for (let i = 0; i < n; i++) { const z = 1 - (2 * i + 1) / n, a = i * 2.399963, q = Math.sqrt(1 - z * z), r = R * Math.cbrt((i * 0.61803 % 1)); mean += density(g, [eyeG[0] + r * q * Math.cos(a), eyeG[1] + r * q * Math.sin(a), eyeG[2] + r * z]).total / n; }
    let got = 0, want = 0; for (const M of [2.75, 3.25, 3.75, 4.25]) { got += inBall(M); want += mean * rs.find(q => Math.abs(q.M - M) < 0.01)!.perDensity * 4 / 3 * Math.PI * R ** 3; }
    expect(Math.abs(got - want)).toBeLessThan(3 * Math.sqrt(want) + 0.02 * want);
  });
  it('keeps the light: what stars do not carry stays in the smooth glow, at any limit', () => {
    const rs = ladder(g), all = rs.reduce((a, r) => a + r.lum * r.perDensity, 0); 
    // the rungs end at M = 16; the half per cent of the light in fainter stars is never drawn singly and stays in the glow
    expect(all / g.lightPerDensity).toBeGreaterThan(0.994); expect(all / g.lightPerDensity).toBeLessThan(1.0001);
    for (const x of [1e-9, 1e-6, 1e-4]) { const drawn = rs.reduce((a, r) => a + r.lum * r.perDensity * shownAt(r.lum / x), 0) / all; expect(drawn + unresolved(rs, x)).toBeCloseTo(1, 12); }
    expect(shownAt(1)).toBe(0); expect(shownAt(FADE)).toBe(1); expect(densityIntegral(g.ctx) * g.lightPerDensity / g.smoothLum).toBeCloseTo(1, 6);
  });
});
describe('(a) one ground from every height', () => {
  it('agrees between texel sizes within the relief a texel hides, and is the same function', () => {
    const w = s.world, u = latlon(place.lat, place.lon); for (let i = 0; i < 6; i++) {
      const d = latlon(place.lat + 0.02 * i, place.lon + 0.013 * i); const stand = heightAt(w, d, 0.05).h, air = heightAt(w, d, 12).h, orbit = heightAt(w, d, 300).h;
      // rock fails above a slope of 1.05 (planet-land.md), so a texel cannot hide more height than that times its size
      expect(Math.abs(stand - air)).toBeLessThan(1.05 * 12 + 1); expect(Math.abs(stand - orbit)).toBeLessThan(1.05 * 300 + 1);
    } expect(heightAt(w, u, 0.05).h).toBe(heightAt(w, u, 0.05).h);
  }, 60000);
});
describe('(a) the mountain', () => {
  it('has its summit in one place for the orbiter, the plane and the walker, within two cells of the map each reads', () => {
    const w = s.world, u = latlon(place.lat, place.lon), f = heading(u, PEAK.az, 0), c = u.map((x, i) => x + f[i]! * PEAK.d / w.R) as V3, [e, n] = eastNorth(c.map(x => x / len(c)) as V3);
    const top = (texel: number, x0: number, y0: number, half: number, step: number) => { let best = -1e9, at: [number, number] = [0, 0]; for (let y = y0 - half; y <= y0 + half; y += step) for (let x = x0 - half; x <= x0 + half; x += step) { const v = c.map((q, i) => q + (e[i]! * x + n[i]! * y) / w.R), h = heightAt(w, v.map(q => q / len(v)) as V3, texel).h; if (h > best) { best = h; at = [x, y]; } } return { h: best, at }; };
    const orbit = top(300, 0, 0, 2400, 300), plane = top(75, ...orbit.at, 600, 75), foot = top(12, ...plane.at, 150, 15);
    // the orbit's texels read the 390 m land map, the plane's the 49 m one; measured shifts 605 m and under 150 m
    expect(len([orbit.at[0] - plane.at[0], orbit.at[1] - plane.at[1]])).toBeLessThan(780); expect(len([foot.at[0] - plane.at[0], foot.at[1] - plane.at[1]])).toBeLessThan(150); expect(Math.abs(foot.h - orbit.h)).toBeLessThan(315); expect(foot.h).toBeGreaterThan(3000);
  }, 120000);
});
describe('(b) the nebula where the galaxy has it', () => {
  it('stands in the direction and at the distance its position gives', () => {
    const c = regions[TARGET]!.centre, b = bodyFrame(s, NIGHT), a = skyAt(g, s, NIGHT, c).target, v = separationPc(over(k, NIGHT, 1.7), at(galaxyFrame(g), c));
    // separationPc is in the axes of the deepest common frame, the galaxy
    expect(angle(a, convertVector(v, galaxyFrame(g), b))).toBeLessThan(2e-9); const [alt] = altAz(latlon(place.lat, place.lon), a); expect(alt).toBeGreaterThan(15); expect(len(v)).toBeCloseTo(len(sub(c, eyeG)) * g.pc, 3);
  });
  it('rises and sets with the turning of the planet', () => {
    const day = 2 * Math.PI / s.planets[s.home]!.spin, u = latlon(place.lat, place.lon), alt = [0, 0.25, 0.5, 0.75].map(f => altAz(u, skyAt(g, s, NIGHT + f * day, regions[TARGET]!.centre).target)[0]);
    expect(Math.max(...alt) - Math.min(...alt)).toBeGreaterThan(30); expect(altAz(u, skyAt(g, s, NIGHT + day, regions[TARGET]!.centre).target)[0]).toBeCloseTo(alt[0]!, 6);
  });
  it('sees the home star at the light its orbit gives', () => { const st = discs(k, { name: '', eye: over(k, NIGHT, 1.7), fwd: [1, 0, 0], up: [0, 0, 1], fov: 1, t: NIGHT, size: [10, 10] }).find(q => q.what === 'star')!; expect(st.rgb[1] * Math.PI * st.radius ** 2).toBeCloseTo(1, 3); expect(homeLight(place)).toBeGreaterThan(0); });
});
describe('(c) a long flight without a jump', () => {
  it('moves smoothly through every frame change', () => {
    const l = line(k), n = 2000; let last = 0; for (let i = 0; i <= n; i++) { const D = distanceAt(l, i / n); if (i) { expect(D).toBeGreaterThanOrEqual(last * (1 - 1e-12)); if (last > 1) expect(D / last).toBeLessThan(1.2); } last = D; }
    // the two sides of each change of frame give the same place
    const R = s.world.R; for (const D of [20 * R, 1500 * 1.495978707e11]) { const a = along(k, l, D * (1 - 1e-12)), b = along(k, l, D); expect(a.frame.id).not.toBe(b.frame.id); expect(len(separationPc(a, b)) / PC_PER_KM / D * 1000).toBeLessThan(1e-9); }
  });
  it('turns the camera by less than 6 degrees and shifts no far star by more than its parallax between frames of 480', () => {
    const l = line(k), n = 480, G = galaxyFrame(g), star = s.star; let f: V3 | null = null, e: V3 | null = null, worst = 0;
    const far = starsFrom(g, eyeG, lumOf(3) / (10 / g.pc) ** 2).filter(q => q.id !== star.id).slice(0, 60);
    for (let i = 0; i < n; i++) { const c = flight(k, l, i / (n - 1), '', [10, 10]), p = convert(c.eye, G).offset; if (f && e) { worst = Math.max(worst, angle(f, c.fwd)); const move = len(sub(p, e)); for (const q of far) { const a = sub(q.at, e), b = sub(q.at, p); expect(angle(a, b)).toBeLessThanOrEqual(1.6 * move / Math.min(len(a), len(b)) + 1e-7); } } f = c.fwd; e = p; }
    expect(worst * 57.2958).toBeLessThan(6);
  });
});
describe('(d) out and back', () => {
  it('returns to the same ground to the bit', () => {
    const w = s.world, u = latlon(place.lat, place.lon), before = heightAt(w, u, 0.02), l = line(k); for (const D of [1e3, 1e7, 1e13, 1e19]) convert(along(k, l, D), galaxyFrame(g));
    for (let i = 0; i < 40; i++) starsFrom(g, regions[(i * 7) % regions.length]!.centre, lumOf(4) / (10 / g.pc) ** 2); const back = resolve(HOME), after = heightAt(back.system.world, u, 0.02);
    expect(after.h).toBe(before.h); expect([...after.c]).toEqual([...before.c]);
  }, 60000);
});
describe('(e) a centimetre here and 10 kpc there', () => {
  it('holds both in one frame of reference', () => {
    const p = over(k, NIGHT, 1.7), u = latlon(place.lat, place.lon), q = at(p.frame, p.offset.map((x, i) => x + 0.01 * [u[1], -u[0], 0][i]! / Math.hypot(u[0], u[1])) as V3);
    expect(len(separationPc(p, q)) / PC_PER_KM * 1000).toBeCloseTo(0.01, 8);
    const far = at(galaxyFrame(g), [eyeG[0] + 1e4 / g.pc, eyeG[1], eyeG[2]]), a = separationPc(p, far), b = separationPc(q, far); expect(len(a)).toBeCloseTo(1e4, 6); expect(angle(a, b)).toBeLessThan(1e-9);
  });
});
