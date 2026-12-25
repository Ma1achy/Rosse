/** Life of the alien seas on generated worlds (src/alien-seas/wild.ts, src/kinds/sea-wild): which waters it may be in, and how it stands on a floor that is not its maker's. Growing it takes the core a minute. */
import { describe, expect, it } from 'vitest';
import { grownIn, middleOf, nameOf, turnedBy, wildSea, zoneAt } from '../../../src/alien-seas/wild';
import { cellLevel } from '../../../src/engine/place';
import type { Cell } from '../../../src/engine/kind';
import { inFrame, standing } from '../../../src/engine/stand';
import { seaWild } from '../../../src/kinds/sea-wild/index';
import { direction, faceOf } from '../../../src/photometric/body/land/cube';
import type { Planet } from '../../../src/photometric/body/living/record';

type V3 = [number, number, number];
const world = (o: Partial<Planet> = {}): Planet => ({ seed: 5, gravity: 9, age: 4, water: 0.7, warmth: 293, pressure: 1.2e5, gases: { o2: 0.2 }, haze: 0.1, hazeKind: 'salt', day: 1e5, tilt: 0.3, past: { world: 9, star: 5100, light: 0.9 }, imagined: 1234, ...o });
const dot = (a: readonly number[], b: readonly number[]) => a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!;

describe('the seas a world may have', () => {
  it('are none without a seed of imagined life, without a sea, frozen or too warm', () => {
    expect(wildSea(world({ imagined: undefined } as never))).toBeNull(); for (const o of [{ water: 0 }, { warmth: 262 }, { warmth: 340 }, { pressure: 500 }, { giant: true }, { past: { world: 9, star: 5100, light: 0.002 } }]) expect(wildSea(world(o)), JSON.stringify(o)).toBeNull(); expect(wildSea(world())).not.toBeNull();
  });
  it('follow from star, air and depth', () => {
    const at = (o: Partial<Planet>, deep: number) => zoneAt(wildSea(world(o))!, deep)?.place, red = { past: { world: 9, star: 3100, light: 0.7 } };
    expect([1, 5, 20, 100, 900].map(d => at({}, d))).toEqual([undefined, 'shallows', 'stalks', 'rafts', 'dark']); expect(at(red, 5)).toBe('gaze'); expect([5, 100].map(d => at({ gases: { co2: 0.1 } }, d))).toEqual(['purple', undefined]);
  });
  it('are told to the maker by the world alone, the same each time', () => {
    const s = wildSea(world())!, name = nameOf(s, s.zones[0]!); expect(name).toBe(nameOf(wildSea(world())!, s.zones[0]!)); expect(name).toMatch(/^shallows@seed=1234,star=5100,flux=1224\.9,gravity=9,/); expect(nameOf(wildSea(world({ imagined: 1235 }))!, s.zones[0]!)).not.toBe(name);
  });
});
it('turns by quarters and goes up', () => { const m = [1, 0, 0, 5, 0, 1, 0, 2, 0, 0, 1, -7]; expect(turnedBy(m, 0, 1)).toEqual([1, 0, 0, 5, 0, 1, 0, 2, 0, 0, 1, -6]); expect(turnedBy(m, 1, 0).map(v => v + 0)).toEqual([0, -1, 0, -2, 1, 0, 0, 5, 0, 0, 1, -7]); expect(turnedBy(turnedBy(turnedBy(turnedBy(m, 1, 0), 1, 0), 1, 0), 1, 0).map(v => v + 0)).toEqual(m); });

describe('on a floor of the world', () => {
  const R = 6.3e6, mid: V3 = [0.8, 0.36, 0.48], level = cellLevel(R, 52), n = 2 ** level, f = faceOf(mid), cell = { frame: 'w', level, layer: 0, at: [f.face, Math.floor((f.u + 1) / 2 * n), Math.floor((f.v + 1) / 2 * n)] } as unknown as Cell;
  const middle = direction(f.face, 2 * (cell.at[1] + 0.5) / n - 1, 2 * (cell.at[2] + 0.5) / n - 1), turn = standing(middle), x = inFrame(turn, [1, 0, 0]), y = inFrame(turn, [0, 1, 0]);
  /** Aslant and wavy, `deep` m down in the middle. */
  const floor = (deep: number) => (d: readonly number[]) => -deep + 0.06 * dot(d, x) * R + 1.2 * Math.sin(dot(d, y) * R / 9);
  const items = (planet: Planet, high: (d: readonly number[]) => number, water = (_: readonly number[]) => 1) => [...seaWild.place!.items({ seed: 1, settings: {}, body: { id: 'w', radiusM: R, gravity: 9, land: { planet } }, fields: { at: (id: string, p: { dir: V3 }) => id === 'land.height' ? high(p.dir) : water(p.dir) }, chance: () => 0.3, chanceIn: () => () => 0.3 } as never, cell)];
  it('nothing alien is where there is no sea, or a lake', () => { expect(items(world(), () => 40)).toHaveLength(0); expect(items(world(), () => -5, () => 0)).toHaveLength(0); expect(items(world({ imagined: undefined } as never), () => -5)).toHaveLength(0); });
  it.each([['dark', 760], ['shallows', 7]] as const)('%s: each thing is as high over it as over its maker\'s', (place, deep) => {
    const planet = world(), sea = wildSea(planet)!, zone = zoneAt(sea, deep)!; expect(zone.place).toBe(place); const high = floor(deep), all = items(planet, high), { stood } = grownIn(sea, zone); expect(all.length).toBeGreaterThan(5); expect(all.map(i => i.n)).toEqual([...new Set(all.map(i => i.n))]);
    let count = 0, rocks = 0, worst = 0, square = 0;
    for (const i of all) {
      const { laid, high: maker } = stood[i.n]!; expect(i.data.of).toEqual(laid.shape.of); if ('ask' in i.data.of && 'rock' in (i.data.of.ask as object)) rocks++;
      // Each copy here is one there, turned by one quarter (0.3 of four). Items sort their copies, so it is looked for; where several stand on one spot, the nearest in height.
      const from = laid.copies.map((c, k) => ({ q: middleOf(laid, c.m), k })); for (const c of i.pieces!) {
        const p = middleOf(laid, c.m), same = from.filter(({ q }) => Math.hypot(-q[1]! - p[0], q[0]! - p[1]) < 1e-3); expect(same.length).toBeGreaterThan(0); square = Math.max(square, Math.abs(p[0]), Math.abs(p[1])); expect(p[2]).toBeLessThan(-0.49);
        const v = [0, 1, 2].map(a => middle[a]! * R + p[0] * x[a]! + p[1] * y[a]!), l = Math.hypot(...v), here = high(v.map(a => a / l)); worst = Math.max(worst, Math.min(...same.map(({ q, k }) => Math.abs(p[2] - here - (q[2]! - maker[k]!))))); count++;
      }
    }
    // The floor is read every two metres: waves of 57 m and 1.2 m high are kept to a centimetre or two.
    expect(count).toBeGreaterThan(20); expect(worst).toBeLessThan(0.03); expect(square).toBeLessThan(36.01); expect(rocks > 0).toBe(place === 'shallows'); console.log(`SEA ${place}: ${all.length} shapes, ${count} copies, ${rocks} of rock`);
  }, 900_000);
});
