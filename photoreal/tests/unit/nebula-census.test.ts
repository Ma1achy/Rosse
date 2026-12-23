import { beforeAll, describe, expect, it } from 'vitest';
import { discs } from '../../tools/objects/nebula-census/galaxies';
import { absorbedRate } from '../../src/photometric/physics/gas/ionisation';
import { sceneDust } from '../../src/photometric/physics/gas/birthplace';
import { drawCensus, eachHeavyStar, Q_LIMIT, type Census } from '../../src/photometric/physics/nebular/census';
import { burst, PATCH_VAR, PATCHES, stream } from '../../src/photometric/physics/nebular/bunch';
import { MYR_PER_KPC_PER_KMS } from '../../src/photometric/physics/units';
import * as L from '../../src/photometric/physics/nebular/chain';
import { shellTime } from '../../src/photometric/physics/nebular/remnant';
import { carryFront, SECTORS, type Surroundings } from '../../src/photometric/physics/nebular/surroundings';
import { clusterStars, discMean, hiiClusters, regionPhotons } from '../../src/photometric/volume/hii-clusters';
import { layerRow } from '../../src/photometric/volume/hii-gpu';
import { remnants } from '../../src/photometric/volume/remnants';

describe('laws of the chain', () => {
  it('draws stars from Kroupa\'s mass function', () => {
    let n = 0, above20 = 0, clusters = 0;
    for (let k = 0; k < 4000; k++) { let here = 0; eachHeavyStar(5, { slot: k, generation: 0 }, 0, 100, m => { n++; here++; if (m > 20) above20++; }); if (here) clusters++; }
    expect(n / 4000).toBeCloseTo(L.HEAVY_PER_MSUN * 100, 1);
    // Poisson: a cluster of 100 Msun has none at all in exp(-1.05) of cases.
    expect(1 - clusters / 4000).toBeCloseTo(Math.exp(-1.05), 1);
    expect(above20 / n).toBeCloseTo((20 ** -1.3 - 120 ** -1.3) / (8 ** -1.3 - 120 ** -1.3), 1);
  });
  it('gives the steady ionising yield within the spread of stellar models', () => {
    expect(L.PHOTON_MYR_PER_MSUN / 1.36e47).toBeGreaterThan(0.8); expect(L.PHOTON_MYR_PER_MSUN / 1.36e47).toBeLessThan(1.5);
  });
  it('grows regions without a jump, larger, thinner and fainter with age', () => {
    let last = 0;
    for (let t = 0.01; t < 9; t += 0.01) { const r = L.regionRadius(1e49, t, 10, L.cloudDensity(3e4), 1); expect(r).toBeGreaterThanOrEqual(last); expect(r - last).toBeLessThan(1.2); last = r; }
    // Column inside a cloud is constant, so density falls as 1 / size.
    const a = L.regionRadius(1e48, 1, 100, 20, 1), b = L.regionRadius(1e50, 1, 100, 20, 1);
    expect(b).toBeGreaterThan(a);
    // Orion, about 1e49 photons/s and 0.3 Myr old in a 3e4 Msun cloud: a few pc.
    expect(L.regionRadius(1e49, 0.3, L.cloudRadius(3e4), L.cloudDensity(3e4), 1)).toBeGreaterThan(1.5);
    expect(L.regionRadius(1e49, 0.3, L.cloudRadius(3e4), L.cloudDensity(3e4), 1)).toBeLessThan(8);
  });
  it('gives the Milky Way its Type Ia rate, and a dead galaxy one of the same order', () => {
    expect(L.iaPerCentury(5e10, 0.3, 1.65)).toBeGreaterThan(0.25); expect(L.iaPerCentury(5e10, 0.3, 1.65)).toBeLessThan(0.7);
    // Ellipticals: about 0.04 per century per 1e10 Msun.
    expect(L.iaPerCentury(1e11, 1, 0) / 10).toBeGreaterThan(0.015); expect(L.iaPerCentury(1e11, 1, 0) / 10).toBeLessThan(0.08);
  });
  it('puts the [O III] edge by the hottest star, and keeps the light of every layer', () => {
    expect(L.o3Edge(32000, -2.3)).toBeGreaterThan(0.5); expect(L.o3Edge(45000, -2.3)).toBeLessThan(0.2);
    for (const e of [0.05, 0.35, 0.7]) {
      const [s0, w, hi, lo] = layerRow(e); let a = 0, b = 0;
      for (let i = 0; i < 2000; i++) { const s = (i + 0.5) / 2000; a += 1 / (1 + Math.exp((s0 - s) / 0.08)) / 2000; b += Math.exp(-s / w) / 2000; }
      expect(a / hi).toBeCloseTo(1, 3); expect(b / lo).toBeCloseTo(1, 3);
    }
  });
});

describe('bursts of star formation', () => {
  const next = stream(1, 1), places = Array.from({ length: 30000 }, () => [40 * next() - 20, 40 * next() - 20, -72 * next(), 2 * Math.PI * next()] as const);
  const pairs = (kpc: number, myr = 0) => places.reduce((s, [x, y, t, a]) => s + burst(7, x, y, t) * burst(7, x + kpc * Math.cos(a), y + kpc * Math.sin(a), t + myr), 0) / places.length;
  it('leaves the mean alone, and gathers births as young stars are gathered', () => {
    expect(places.reduce((s, [x, y, t]) => s + burst(7, x, y, t), 0) / places.length).toBeCloseTo(1, 0);
    const near = pairs(0.1), mid = pairs(0.4), far = pairs(3);
    // Power of the pair excess with separation: young stars of the SMC, LMC, M33 and M31 have -0.2 to -1.0 (Odekon 2008).
    const slope = Math.log(near / mid) / Math.log(0.1 / 0.4);
    expect(slope).toBeLessThan(-0.2); expect(slope).toBeGreaterThan(-1); expect(far).toBeGreaterThan(0.8); expect(far).toBeLessThan(1.2);
    expect(near).toBeLessThan(Math.exp(PATCH_VAR * PATCHES.length));
    expect(pairs(0.1, 25)).toBeLessThan(0.75 * near);
  });
  it('is smooth in place, and comes round with the cycle', () => {
    for (const [x, y, t] of places.slice(0, 300)) { expect(Math.abs(Math.log(burst(7, x + 1e-5, y, t) / burst(7, x, y, t)))).toBeLessThan(2e-3); expect(burst(7, x, y, t + L.CYCLE)).toBeCloseTo(burst(7, x, y, t), 6); }
  });
});

describe('corrections of nebula-physics.md that newer code already holds', () => {
  const ramp: Surroundings = { slope: { dir: [0, 0, 1], perPc: 0.05 }, layer: { z: 0, height: 1e6 }, grain: 1 };
  const corr = (x: number[], y: number[]) => { const m = (a: number[]) => a.reduce((s, v) => s + v, 0) / a.length, p = m(x), q = m(y); let a = 0, b = 0, c = 0; x.forEach((v, i) => { a += (v - p) * (y[i]! - q); b += (v - p) ** 2; c += (y[i]! - q) ** 2; }); return a / Math.sqrt(b * c); };
  // Light per area of each direction by its own speed, density and column, as sectorLight and rb_shine have it.
  const bright = (t: number) => {
    const f = carryFront(ramp, t, 1, 1, 1.4), ln = Array.from(f.ln), light = ln.map((g, i) => {
      const x = Math.log10(f.column[i]!) + 0.39 - 4.2 * Math.log10(f.v[i]! / 100), s = Math.min(1, Math.max(0, (x + 0.4) / 0.6));
      return (f.v[i]! / 100) ** 2.41 * Math.exp(g) * s * s * (3 - 2 * s);
    });
    return corr(ln, light);
  };
  it('row 2: dense sides shine first, thin sides once the shell has formed', () => {
    expect(SECTORS.length).toBe(128);
    console.info('row 2', [0.4, 0.5, 0.75, 1, 1.3, 2, 3].map(a => `${a}: ${bright(a * 44).toFixed(2)}`).join('  '));
    expect(bright(0.5 * 44)).toBeGreaterThan(0.5);
    // The runs reach -0.7; ours turns later and less.
    expect(bright(2 * 44)).toBeLessThan(-0.1);
  });
  it('row 10, now by age: every hot shell heeds clumps less than every cooled one', () => {
    const { ctx, activity } = discs('lmc', 1)[0]!, c = drawCensus(ctx, ctx.gas!, activity), r = remnants(ctx, ctx.gas!, sceneDust(ctx), c, discMean(ctx, ctx.gas!));
    const young = r.shells.filter(s => s.kind === 1 && s.speed > 800).map(s => s.soft / 0.45), old = r.shells.filter(s => s.kind === 0 && s.ageKyr > 2 * shellTime(s.n, 1.1)).map(s => s.soft);
    expect(young.length).toBeGreaterThan(0); expect(old.length).toBeGreaterThan(20);
    expect(Math.max(...young)).toBeLessThan(Math.min(...old));
  });
});

describe('the census of a small spiral', () => {
  const { ctx, activity } = discs('m33', 1)[0]!, gas = ctx.gas!;
  let c: Census;
  beforeAll(() => { c = drawCensus(ctx, gas, activity); });
  it('is the same every time, and another seed gives another galaxy', () => {
    const again = drawCensus(ctx, gas, activity);
    expect(again).toEqual(c);
    const o = discs('m33', 2)[0]!;
    expect(drawCensus(o.ctx, o.ctx.gas!, o.activity).regions[0]!.q).not.toBe(c.regions[0]!.q);
  });
  it('forms exactly the galaxy\'s stars and keeps its light', () => {
    expect(c.complexes.reduce((a, x) => a + x.msun, 0) / (c.sfr * 1e6 * L.CYCLE)).toBeCloseTo(1, 1);
    expect(c.q * c.scale / absorbedRate(gas, activity)).toBeCloseTo(1, 9);
    expect(c.regions.reduce((a, r) => a + r.q, 0) + c.faintQ).toBeCloseTo(c.q, -Math.floor(Math.log10(c.q)) + 6);
    expect(c.regions.every(r => r.q >= Q_LIMIT && r.held <= r.q && r.radiusPc > 0)).toBe(true);
  });
  it('carries its births downstream at the speed of its own rotation curve', () => {
    const k = gas.kpcPerUnit, pattern = gas.model.sample('omega', ctx.rCorotation * k); let seen = 0;
    for (const x of c.complexes.slice(0, 3000)) {
      if (x.ageMyr < 14 || x.r < 1) continue;
      const x0 = x.at[0] - x.moved[0], y0 = x.at[1] - x.moved[1], turn = Math.atan2(x0 * x.at[1] - y0 * x.at[0], x0 * x.at[0] + y0 * x.at[1]), want = -ctx.winding * (gas.model.sample('omega', x.r) - pattern) / MYR_PER_KPC_PER_KMS * x.ageMyr;
      // Its own drift, some 20 km/s at most, blurs this.
      expect(Math.abs(Math.atan2(Math.sin(turn - want), Math.cos(turn - want))) * x.r).toBeLessThan(0.15 * x.ageMyr + 0.3); seen++;
    }
    expect(seen).toBeGreaterThan(1000);
  });
  it('has old regions larger and thinner than young ones', () => {
    const med = (a: number[]) => a.sort((p, q) => p - q)[a.length >> 1]!, of = (lo: number, hi: number) => c.regions.filter(r => r.ageMyr > lo && r.ageMyr < hi && r.q < 1e49), a = of(0.5, 2), b = of(7, 12);
    expect(med(b.map(r => r.radiusPc))).toBeGreaterThan(1.3 * med(a.map(r => r.radiusPc))); expect(med(b.map(r => r.n))).toBeLessThan(0.6 * med(a.map(r => r.n)));
  });
  it('explodes at the rate its star formation gives', () => { expect(c.ccRate / (c.sfr * 100 * L.HEAVY_PER_MSUN)).toBeCloseTo(1, 0); });
  it('leaves about a third of its clouds without stars yet, as M33 has (0.32)', () => {
    const big = c.clouds.filter(x => x.msun > 3e4), idle = big.filter(x => !x.active).length / big.length;
    expect(idle).toBeGreaterThan(0.22); expect(idle).toBeLessThan(0.36);
  });
  it('hands its light to maps and mean without loss, and its own stars to the regions', () => {
    const h = hiiClusters(gas, c);
    for (const x of h.clusters.slice(0, 200)) expect(regionPhotons(x) / x.held).toBeCloseTo(1, 3);
    expect(h.usedQ + h.clusters.reduce((a, x) => a + x.leak, 0) + h.smoothQ * 0.65).toBeCloseTo(absorbedRate(gas, activity), -48);
    const s = clusterStars(h.clusters[0]!, gas.frame.params.seed >>> 0, 1000 * gas.kpcPerUnit);
    expect(s.stars.length).toBeGreaterThan(5); expect(s.share).toBeLessThanOrEqual(1);
  });
  it('leaves remnants where its stars died, in the numbers of M33', () => {
    const r = remnants(ctx, gas, sceneDust(ctx), c, discMean(ctx, gas));
    expect(r.optical).toBeGreaterThan(110); expect(r.optical).toBeLessThan(430);
    expect(new Set(r.shells.map(s => s.id)).size).toBe(r.shells.length);
  });
});

it('gives a dead elliptical planetary nebulae and Type Ia but no star-forming region', () => {
  const { ctx, activity } = discs('elliptical', 1)[0]!, c = drawCensus(ctx, ctx.gas!, activity);
  expect(c.regions.length).toBe(0); expect(c.ccRate).toBe(0); expect(c.iaRate).toBeGreaterThan(0.1);
});
