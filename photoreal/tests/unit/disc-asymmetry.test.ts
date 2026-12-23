import { describe, expect, it } from 'vitest';
import { PRESETS } from '../../src/photometric/procedural';
import { armRow, lopsidedAt, lopsidedWeight, warpHeight } from '../../src/photometric/scene/disc-asymmetry';
import { PATTERN_HEAD, PATTERN_ROW, stellarPattern } from '../../src/photometric/stellar-volume';
import { buildGalaxyStructureContext, evalSpiralKinematics, spiralArmAngleAtR } from '../../src/photometric/subsystems/galaxy-field';
import { observerPose } from '../../src/photometric/dust-metrics';
import { SCENE_RD as rd } from '../../src/photometric/physics/units';

const build = (preset: keyof typeof PRESETS, extra: Record<string, number> = {}) =>
  buildGalaxyStructureContext({ ...PRESETS[preset], ...extra });

describe('shared disc asymmetry', () => {
  it('is absent at zero and leaves every arm lane at unit strength', () => {
    const ctx = build('spiral', { asymmetry: 0 });
    expect(ctx.asym).toBeUndefined();
    const table = stellarPattern(ctx);
    // No forks, no young narrowing; amp, knots, clouds, widths and
    // segments of both arms are unity.
    expect(Array.from(table.slice(36, 40))).toEqual([1, 2, 0, 0]);
    for (let i = 0; i < 256; i += 17) {
      const j = PATTERN_HEAD + i * PATTERN_ROW;
      for (const o of [12, 20, 28, 36, 44]) for (const a of [0, 1]) expect(table[j + o + a]).toBe(1);
    }
  });

  it('keeps the inner disc symmetric and conserves light on every ring', () => {
    for (const seed of [1, 2, 3, 4, 5]) {
      const d = build('spiral', { seed, asymmetry: 2 }).asym!;
      expect(lopsidedAt(d, .9 * rd)[0]).toBe(0);
      for (const r of [1.5 * rd, 3 * rd, 4.5 * rd]) {
        let mean = 0;
        for (let i = 0; i < 360; i++) mean += lopsidedWeight(d, r, i * Math.PI / 180, d.kappaSf) / 360;
        expect(mean).toBeCloseTo(1, 3);
      }
    }
  });

  it('winds the m=1 phase as phi0 + w ln R and only scales amplitudes with the knob', () => {
    const half = build('flocculent', { asymmetry: .5 }).asym!;
    const one = build('flocculent', { asymmetry: 1 }).asym!;
    const two = build('flocculent', { asymmetry: 2 }).asym!;
    expect(two.phi0).toBe(one.phi0);
    expect(two.wind).toBe(one.wind);
    expect(half.a1).toBeCloseTo(one.a1 / 2, 9);
    expect(two.a1).toBeGreaterThan(1.5 * one.a1);
    // Strong moves every disc up the population, not only the lopsided ones.
    for (const seed of [1, 2, 3, 4, 5, 6]) {
      const typical = build('barred', { seed, asymmetry: 1 }).asym!.a1;
      expect(build('barred', { seed, asymmetry: 2 }).asym!.a1).toBeGreaterThan(Math.max(1.5 * typical, .2));
    }
    const [, p3] = lopsidedAt(one, 3 * rd);
    expect(p3).toBeCloseTo(one.phi0 + one.wind * Math.log(3), 9);
  });

  it('offsets bars only in low-mass discs', () => {
    const massive = build('barred', { asymmetry: 2 }).asym!;
    expect(Math.hypot(massive.bar.x, massive.bar.y)).toBe(0);
    const lum = PRESETS.barred.intrinsicLum1e6LsunR / 40;
    const offsets = [1, 2, 3, 4, 5].map(seed => {
      const d = build('barred', { seed, asymmetry: 1, bulge: .05, intrinsicLum1e6LsunR: lum }).asym!;
      return Math.hypot(d.bar.x, d.bar.y);
    });
    expect(Math.max(...offsets)).toBeGreaterThan(0);
  });

  it('puts the stronger arm on the heavy side more often than not', () => {
    let heavier = 0, total = 0;
    for (let seed = 1; seed <= 30; seed++) {
      const ctx = build('spiral', { seed, asymmetry: 2, arms: 2 });
      const d = ctx.asym!;
      if (d.arms.length < 2) continue;
      const r = .7 * d.r25, phase = lopsidedAt(d, r)[1];
      const side = (k: number) => Math.cos(spiralArmAngleAtR(ctx, k, r) - phase);
      const strong = d.arms[0]!.strength > d.arms[1]!.strength ? 0 : 1;
      if (Math.abs(side(0) - side(1)) < .3) continue;
      total++;
      if (side(strong) > side(1 - strong)) heavier++;
    }
    expect(total).toBeGreaterThan(8);
    expect(heavier / total).toBeGreaterThan(.6);
  });

  it('normalises each arm table to unit disc-weighted mean', () => {
    const d = build('spiral', { asymmetry: 1 }).asym!;
    for (const arm of d.arms) for (const table of [arm.young, arm.dust]) {
      let w = 0, s = 0;
      for (let i = 1; i < 256; i++) {
        const r = i / 64, wt = r * Math.exp(-r / rd);
        w += wt; s += wt * armRow(table, r);
      }
      expect(s / w).toBeCloseTo(1, 1);
    }
  });

  it('warps only beyond the onset and bends gas further than stars', () => {
    const d = build('edge_on').asym!;
    expect(d.warp.slope).toBeGreaterThan(0);
    for (let i = 0; i < 12; i++) expect(warpHeight(d, .95 * d.warp.onset, i / 2)).toBe(0);
    const r = 1.4 * d.r25, phi = d.warp.node + Math.PI / 2;
    const stars = warpHeight(d, r, phi), gas = warpHeight(d, r, phi, true);
    expect(Math.abs(stars)).toBeGreaterThan(0);
    expect(Math.abs(gas)).toBeGreaterThan(Math.abs(stars));
  });

  it('writes the shared model into the stellar pattern header', () => {
    const ctx = build('spiral', { asymmetry: 1 });
    const t = stellarPattern(ctx), d = ctx.asym!;
    expect(t[20]).toBeCloseTo(d.a1, 6);
    expect(t[21]).toBeCloseTo(d.phi0, 6);
    expect(t[22]).toBeCloseTo(d.wind, 6);
  });

  it('keeps the registered observer between the drawn dust lanes', () => {
    const pose = { flyPos: [1.88, -0.36, 0.018] as [number, number, number],
      flyQuat: [-0.5424252, -0.4484119, -0.4526484, 0.54755] as [number, number, number, number] };
    // The symmetric disc keeps its calibrated pose.
    expect(observerPose(build('spiral', { asymmetry: 0 }), pose).turn).toBe(0);
    for (const seed of [628, 11, 23, 37]) {
      const ctx = build('spiral', { seed, asymmetry: 1 });
      const p = observerPose(ctx, pose), r = Math.hypot(p.flyPos[0], p.flyPos[1]);
      expect(r).toBeCloseTo(Math.hypot(1.88, .36), 9);
      expect(p.flyPos[2]).toBe(.018);
      const az = Math.atan2(p.flyPos[1], p.flyPos[0]), delta = evalSpiralKinematics(ctx, r).dustPhaseRad;
      const half = Math.PI * Math.LN2 * ctx.params.armWidth / 4.2;
      for (const k of [0, 1]) {
        const t = spiralArmAngleAtR(ctx, k, r) + delta;
        expect(Math.abs(Math.atan2(Math.sin(az - t), Math.cos(az - t)))).toBeGreaterThan(1.5 * half);
      }
    }
  });
});
