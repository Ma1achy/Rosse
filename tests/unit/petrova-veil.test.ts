/** The veils of the Petrova line: near and far are one thing, and all that moves goes by the clock. */
import { describe, expect, it } from 'vitest';
import { makeArc, POINTS, strands, type ArcAsk } from '../../src/star-life/arc';
import { askOf, fieldOf } from '../../src/star-life/life';
import { petrovaLine, STAR_LIFE_PLACES } from '../../src/star-life/places';
import { CLOTH, NET, rowsFor, VEIL, Waves } from '../../src/star-life/veil';
import { CLOTH_LOOK, VeilRows } from '../../src/star-life/petrova';
import { steps } from '../../src/universe/clock';
import veil from '../../src/shaders/photometric/petrova-veil.wgsl?raw';

const given = askOf(petrovaLine())!, ask: ArcAsk = { ...given, field: fieldOf(given.field) }, made = makeArc(ask), many = made.cloths.length / 4 / CLOTH.rows, out = strands(ask, true);
describe('the veils', () => {
  it('are the tufts of the strands: their paths, and all their cells', () => {
    const tufts = new Set(out.map(s => s.own)); expect(many).toBeGreaterThan(tufts.size); expect(made.paths.length).toBe(4 * POINTS * many);
    const first = out.filter(s => s.own === Math.min(...tufts)), at = 60; expect(made.paths[4 * at]).toBeCloseTo(first.reduce((a, s) => a + s.W[3 * at]![0], 0) / first.length, 3);
    for (const way of [1, 0]) { let sum = 0; for (let c = 0; c < many; c++) if (made.cloths[4 * CLOTH.rows * c + 3 + 0 * 4] === way) sum += made.cloths[4 * CLOTH.rows * c]!; expect(sum).toBeCloseTo(1, 4); }
  });
  it('close up into the thin line at both ends', () => { for (let c = 0; c < many; c++) { const wide = (i: number) => made.paths[4 * (c * POINTS + i) + 3]!; expect(wide(POINTS - 1)).toBeLessThan(.03); expect(wide(POINTS - 1)).toBeLessThan(wide(POINTS >> 1) / 5); } });
  it('swing by the clock, the same however a moment was reached, and still after a thousand years', () => {
    const w = new Waves(made.cloths), a = [...w.at(0n)], hour = [...w.at(steps(3600))]; expect(a.some((x, i) => Math.abs(Math.sin(x) - Math.sin(hour[i]!)) > .1)).toBe(true); w.at(steps(3.15576e10)); expect([...w.at(steps(3600))]).toEqual(hour);
    const late = [...w.at(steps(3.15576e10))], later = [...w.at(steps(3.15576e10 + 1))]; expect(Math.max(...late.map((x, i) => Math.min(Math.abs(x - later[i]!), 2 * Math.PI - Math.abs(x - later[i]!))))).toBeLessThan(.02);
  });
  it('have their rows close where the eye is', () => {
    const eye = [61.9, -28.1, 13.8], { at, near } = rowsFor(made.middle, eye); expect(at[0]).toBe(0); expect(at[NET.rows - 1]).toBeCloseTo(1, 6); for (let i = 1; i < at.length; i++) expect(at[i]!).toBeGreaterThanOrEqual(at[i - 1]!); expect(near).toBeGreaterThan(2); expect(near).toBeLessThan(15);
    const steps_ = Array.from(at).slice(1).map((x, i) => x - at[i]!); expect(Math.min(...steps_)).toBeLessThan(1 / NET.rows / 2);
  });
  it('are read in the shader where they are written', () => {
    for (const [k, v] of [['SWAYS', CLOTH.sways], ['FOLDS', CLOTH.folds], ['STREAKS', CLOTH.streaks], ['GUSTS', CLOTH.gusts], ['BLAZES', CLOTH.blazes], ['MOST', NET.cols]] as const) expect(veil).toContain(`const ${k} = ${v}u;`); expect(veil).toContain(`${VeilRows.rows === 9 ? 'net: vec4f, flow: vec4f' : 'x'}`); expect(VEIL.blaze).toBeGreaterThan(0); expect(CLOTH_LOOK.one[0]).toBe(1);
    expect(STAR_LIFE_PLACES.filter(p => p.make().life!.veils && p.make().filter).length).toBe(3);
  });
});
