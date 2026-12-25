/** The dark growth over a star against the first pass's own numbers (mat-old.json: infected.py `Mat` on cloud/star-life). */
import { describe, expect, it } from 'vitest';
import { bodyFrame, lighting } from '../../src/photometric/body/frame';
import { MatLayer, MAT_LAYERS, matPart, SIDE, WorkRows } from '../../src/photometric/body/mat';
import { sunLaws } from '../../src/photometric/body/sun-rows';
import { sunLike, sunNow, sunStar } from '../../src/photometric/body/sun';
import { LAYER_TEXELS } from '../../src/photometric/body/tables';
import { systemOf } from '../../src/photometric/body/living/scenes';
import { keptField } from '../../src/star-life/jobs';
import { cutFor, evenly, MAT, matDepth, matField, matSample, type MatStar } from '../../src/star-life/mat';
import { STAR_LIFE_PLACES } from '../../src/star-life/places';
import mat from '../../src/shaders/photometric/body/mat.wgsl?raw';
import old from './mat-old.json';

const S: MatStar = { field: keptField(), seed: old.star.seed, super: old.star.super, hours: old.star.t };
describe('the dark growth over a star', () => {
  it('has the field of the old program, whole and foundering, at both decks', () => {
    // The old program reckoned in single precision, which tells at a few steep places.
    for (const f of old.fields) for (const [foot, was] of [[.001, f.fine], [.02, f.coarse]] as const) {
      const off = old.points.map((p, i) => Math.abs(matField(S, { seed: MAT.seed, days: f.days, rot: f.rot }, p as [number, number, number], foot) - was[i]!)), told = `day ${f.days}, foundering ${f.rot}, seen at ${foot}`;
      expect(Math.max(...off), told).toBeLessThan(.04); expect(off.reduce((a, x) => a + x, 0) / off.length, told).toBeLessThan(.001);
    }
  }, 60000);
  it('is cut where the old program cut it, so that the mean cover is the record’s', () => {
    // Every eighth of its places: the whole search is a worker's.
    const whole = matSample(S, { seed: MAT.seed, days: 0, rot: 0 }, 0, 5000, 5000), broken = matSample(S, { seed: MAT.seed, days: 0, rot: 1 }, 0, 5000, 5000);
    for (const s of old.stages) { const sample = s.name.startsWith('collapse') ? broken : whole, cut = cutFor(sample, s.cover, s.soft); expect(Math.abs(cut - s.cut), s.name).toBeLessThan(.06); expect(sample.reduce((a, f) => a + 1 - Math.exp(-matDepth(f, cut, s.soft)), 0) / sample.length).toBeCloseTo(s.cover, 4); }
  }, 60000);
  it('stands on the first pass’s star', () => {
    const scene = systemOf('astrophage-bloom')!, star = MatLayer.star(scene)!; expect(sunLike(star)).toBe(true); const laws = sunLaws(sunStar(star)), now = sunNow(star, scene.time);
    expect(laws.super / old.star.super).toBeCloseTo(1, 2); expect(now.poles.length).toBe(500); expect(now.t0 / old.star.t0).toBeCloseTo(1, 2); expect(laws.mm / old.star.mm).toBeCloseTo(1, 3);
    expect(scene.life!.hours).toBe(old.star.t);
  });
  it('dims all that its star lights by the cover of the record, and nothing before it is there', () => {
    const bands = { channels: [[[.6, 1]], [[.55, 1]], [[.45, 1]]] as [number, number][][], z: 0 }, light = (id: string) => lighting(systemOf(id)!, bands).stars[0]!.flux[1], none = light('astrophage-none');
    expect(light('astrophage-bloom') / none).toBeCloseTo(1 - .36, 3); expect(light('astrophage-early') / none).toBeCloseTo(1 - .012, 3); expect(MatLayer.wanted(systemOf('astrophage-none')!)).toBe(false);
    const warm = (id: string) => lighting(systemOf(id)!, bands).days[0]!.day.suns[0]!.watts; expect(warm('astrophage-bloom') / warm('astrophage-none')).toBeCloseTo(1 - .36, 2);
    expect(bodyFrame).toBeTypeOf('function');
  });
  it('says the same in the shader as on the processor', () => {
    expect(mat).toContain(`const MAT_THICK = ${MAT.thick};`); expect(mat).toContain(`select(${MAT.decks[0].toFixed(3)}, ${MAT.decks[1].toFixed(3)}, k == 1)`); expect(mat).toContain('0.055 * v * v / (1.0 + v * v)');
    expect(4 * LAYER_TEXELS * MAT_LAYERS).toBeGreaterThanOrEqual(6 * SIDE * SIDE); expect(matPart.tables).toBeLessThan(200); expect(WorkRows.rows).toBe(4); expect(evenly(3).every(p => Math.abs(Math.hypot(...p) - 1) < 1e-9)).toBe(true);
    for (const p of STAR_LIFE_PLACES) expect(p.make().life).toBeDefined();
  });
});
