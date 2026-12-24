import { describe, expect, it } from 'vitest';
import { AIRS, STUFF, aloft, holdWarm, fall, fly, heat, larder, lift, light, live, lofted, rho, vacuum, vacuumSandwich } from '../../tools/objects/cloud-life/air';
import { KINDS } from '../../tools/objects/cloud-life/kinds';
import { graft, pose, record, relative, rnd, skinNumbers } from '../../tools/objects/cloud-life/maker';
import { herd, type Herd } from '../../tools/objects/cloud-life/herd';
import { bloomDepth, herds, niches } from '../../tools/objects/cloud-life/place';
import { SKIES, PIGMENTS } from '../../tools/objects/cloud-life/worlds';
const A = AIRS, on = { imaginedLife: true };
const wind = { speed: 20, to: 60, z0: 0, shear: 1.5, wave: [12, .3, 8] as [number, number, number] };
const H = (way: Herd['way'], more: Partial<Herd> = {}): Herd => ({ kind: 'hollowhill', n: 40, seed: 7, at: [1, 2, 3], way, spread: [20, 10, 4], wind, speed: .02, gap: .2, turn: 1.5, yaw: 30, when: 40, to: [2, 3, 0], ...more });
describe('air', () => {
  it('has the known density of Earth-like and Titan-like air', () => { expect(rho(A.titanian!, 1.45)).toBeCloseTo(5.12, 1); expect(rho(A.venus!, 1)).toBeGreaterThan(1.3); expect(rho(A.venus!, 1)).toBeLessThan(1.7); });
  it('lifts by the difference of weights, and a gas as heavy as the air lifts nothing', () => { expect(lift(A.jovian!, 5)).toBeCloseTo(0, 9); expect(lift(A.venus!, 1, 28.8)).toBeGreaterThan(0); expect(lift(A.titanian!, 1.45, 28.8)).toBeLessThan(0); expect(lift(A.jovian!, 5, 2.016)).toBeLessThan(.12 * lift(A.wetVenus!, 1, 2.016)); });
  it('drops a small ball by Stokes and a large one by drag', () => { const a = A.moon!; const r = 1e-5, v = fall(a, .7, r, 1000); const e = a.eta * (heat(a, .7) / 300) ** .7; expect(v / (2 * 1000 * a.g * r * r / (9 * e))).toBeGreaterThan(.95); expect(v / (2 * 1000 * a.g * r * r / (9 * e))).toBeLessThan(1.1); expect(fall(a, .7, .01, 1000) / fall(a, .7, .0025, 1000)).toBeLessThan(2.4); });
  it('keeps small things up longer than large, and a storm lifts what the storm can', () => { expect(aloft(A.jovian!, 5, 1e-6, 1000)).toBeGreaterThan(aloft(A.jovian!, 5, 1e-3, 1000)); const r = lofted(A.thick!, 3, 1000); expect(fall(A.thick!, 3, r, 1000)).toBeCloseTo(A.thick!.rise, 1); });
  it('lets no bare vacuum cell stand in any of these airs, whatever it is made of', () => { for (const [k, a] of Object.entries(A)) for (const p of a.at) for (const [E, s] of Object.values(STUFF)) expect(vacuum(a, p, E, s, .2), k).toBeGreaterThan(1); expect(vacuumSandwich(A.titanian!, 1.45, ...STUFF.diamond, .2)).toBeLessThan(1); });
  it('cannot be kept up by living heat on a giant: the loss is thousands of times the food', () => { expect(holdWarm(A.jovian!, 5, 8) / larder(A.jovian!, 5).made).toBeGreaterThan(1000); });
  it('flies slower in thicker air and lower gravity', () => { const f = { mass: 90, wing: 6 }; expect(fly(A.titanian!, 1.45, f).speed).toBeLessThan(4); expect(fly(A.thick!, 3, f).power).toBeLessThan(fly(A.wetVenus!, 1, f).power); });
  it('gives no more food than light and lightning bring, and less light further down', () => { for (const a of Object.values(A)) for (const p of a.at) { expect(larder(a, p).made).toBeLessThan(.02 * a.flux + .1 * a.bolts + 1e-2 * a.convect); expect(light(a, p * 1.5)).toBeLessThanOrEqual(light(a, p)); } });
});
describe('placement', () => {
  it('is empty when the setting is off', () => { for (const a of Object.values(A)) expect(niches(a, { imaginedLife: false })).toEqual([]); });
  it('says no to Venus as it is, for want of water, and yes when it is wetter', () => { expect(live(A.venus!, 1).ok).toBe(false); expect(live(A.venus!, 1).why).toMatch(/dry/); expect(niches(A.venus!, on)).toEqual([]); expect(niches(A.wetVenus!, on).length).toBeGreaterThan(2); expect(niches({ ...A.venus!, wet: .8 }, on).length).toBeGreaterThan(2); });
  it('takes away what loses its cause', () => { const a = { ...A.jovian!, flux: 0, bolts: 0, convect: 0 }; expect(niches(a, on)).toEqual([]); expect(niches({ ...A.thick!, drop: '' }, on)).toEqual([]); });
  it('makes great floats only in hydrogen, and heavy fliers only where air is thick for the weight', () => { const w = (k: string, y: string) => niches(A[k]!, on).find(n => n.way === y); expect(w('jovian', 'great float')!.size[0]).toBeGreaterThan(100); expect(w('wetVenus', 'gas float')!.size[1]).toBeLessThan(60); expect(w('jovian', 'flier')!.size[1]).toBeLessThan(1.5); expect(w('thick', 'flier')!.size[1]).toBeGreaterThan(5); });
  it('names no world', () => { expect(niches.toString()).not.toMatch(/jovian|venus|titan|rubicel|tarn/i); });
  it('gives a cell the same herd each time', () => { const n = niches(A.jovian!, on)[1]!; const all = () => Array.from({ length: 400 }, (_, i) => herds(5, i % 20, Math.floor(i / 20), n, 300, .5)); expect(all()).toEqual(all()); });
  it('colours a cloud belt visibly in a rich air only', () => { expect(bloomDepth(larder(A.thick!, 3).makers)).toBeGreaterThan(.5); expect(bloomDepth(larder(A.jovian!, 5).makers)).toBeLessThan(.5); });
});
describe('herds are functions of seed and time', () => {
  const T = 123.5; for (const way of ['drift', 'swim', 'soar', 'stoop'] as const) it(`${way}: waiting, jumping, going back, 30 and 120 a second all meet`, () => {
    const h = H(way), jump = JSON.stringify(herd(h, T)); for (const rate of [30, 120]) { let last = ''; for (let k = Math.round((T - 1) * rate); k <= Math.round(T * rate); k++) last = JSON.stringify(herd(h, k / rate)); expect(last).toBe(jump); } herd(h, 900); expect(JSON.stringify(herd(h, T))).toBe(jump); expect(JSON.stringify(herd({ ...h, n: 12 }, T))).toBe(JSON.stringify(herd(h, T).slice(0, 12))); });
  it('poses do not remember', () => { const p = pose(KINDS.hollowhill!, 77.5, 3); pose(KINDS.hollowhill!, 5, 3); expect(pose(KINDS.hollowhill!, 77.5, 3)).toEqual(p); });
  it('moves without jumps', () => { for (const way of ['drift', 'swim', 'soar', 'stoop'] as const) { const h = H(way); let a = herd(h, 30); for (let k = 1; k < 600; k++) { const b = herd(h, 30 + k / 24); for (let i = 0; i < a.length; i += 7) { const d = Math.hypot(b[i]!.x - a[i]!.x, b[i]!.y - a[i]!.y, b[i]!.z - a[i]!.z) * 1000 * 24; expect(d).toBeLessThan(1500); } a = b; } } });
  it('keeps floats of a herd apart', () => { const a = herd(H('drift'), 10); let m = 1e9; for (let i = 0; i < a.length; i++) for (let j = 0; j < i; j++) m = Math.min(m, Math.hypot(a[i]!.x - a[j]!.x, a[i]!.y - a[j]!.y, a[i]!.z - a[j]!.z)); expect(m).toBeGreaterThan(.6); });
  it('uses no clock and no running dice', () => { for (const f of [herd, pose, record, relative, herds, niches]) expect(f.toString()).not.toMatch(/Math\.random|Date|performance/); });
});
describe('records', () => {
  it('grow the same text from the same seed, and other kin from another', () => { for (const k of Object.values(KINDS)) { expect(record(relative(k, 5))).toBe(record(relative(k, 5))); expect(record(relative(k, 5))).not.toBe(record(relative(k, 6))); expect(relative(k, 0)).toBe(k); } });
  it('have skins and pigments that exist, worlds that exist, and ribs under every cell', () => { for (const k of Object.values(KINDS)) { expect(k.world === 'tarn' || k.world in SKIES).toBe(true); for (const s of Object.values(k.skins)) { for (const p of Object.keys(s.ink)) expect(PIGMENTS[p]).toBeDefined(); expect(skinNumbers(s)).toHaveLength(48); expect(skinNumbers(s).every(Number.isFinite)).toBe(true); } for (const p of k.parts) if (p.kind === 'hull') { expect(p.gores).toBeGreaterThan(4); expect(k.skins[p.skin]).toBeDefined(); expect(p.shape[0]![0]).toBe(0); expect(p.shape.at(-1)![0]).toBe(1); } } });
  it('lend parts by name, with their skins', () => { const g = graft(KINDS.sablecap!, KINDS.glimnet!, 'net', 'ax', 1, .5); expect(g.parts).toHaveLength(KINDS.sablecap!.parts.length + 1); expect(g.skins.xnet).toEqual(KINDS.glimnet!.skins.net); expect(record(g)).toMatch(/skin=xnet/); });
  it('draws even dice', () => { let s = 0; for (let i = 0; i < 4000; i++) s += rnd(i, 3, 9); expect(s / 4000).toBeCloseTo(.5, 1); });
});
