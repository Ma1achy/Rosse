import { it } from 'vitest';
import { grownIn, middleOf, wildSea } from '../../../src/alien-seas/wild';
import type { Planet } from '../../../src/photometric/body/living/record';
const world = (star: number): Planet => ({ seed: 5, gravity: 9, age: 4, water: 0.7, warmth: 293, pressure: 1.2e5, gases: { o2: 0.2 }, haze: 0.1, hazeKind: 'salt', day: 1e5, tilt: 0.3, past: { world: 9, star, light: 0.9 }, imagined: 1234 });
const q = (l: number[]) => { const s = [...l].sort((a, b) => a - b); return [0, .1, .5, .9, 1].map(f => (s[Math.min(s.length - 1, Math.floor(f * s.length))] ?? 0).toFixed(2)).join(' '); };
it.each([[5100, 0], [5100, 1], [5100, 2], [5100, 3], [3100, 0]])('star %d zone %d', (star, k) => {
  const sea = wildSea(world(star))!, zone = sea.zones[k]!, { stood, lamps } = grownIn(sea, zone), rows: string[] = [], xs: number[] = [], ys: number[] = [];
  for (const { laid, high } of stood) {
    const h = laid.shape.half, w: number[] = [], low: number[] = [], X: number[] = [], Y: number[] = [], Z: number[] = [];
    laid.copies.forEach((c, i) => { const p = middleOf(laid, c.m), e = [0, 1, 2].map(r => Math.abs(c.m[4 * r]!) * h[0] + Math.abs(c.m[4 * r + 1]!) * h[1] + Math.abs(c.m[4 * r + 2]!) * h[2]); w.push(Math.hypot(e[0]!, e[1]!)); low.push(p[2] - e[2]! - high[i]!); X.push(p[0]); Y.push(p[1]); Z.push(2 * e[2]!); });
    xs.push(...X); ys.push(...Y);
    rows.push(`${'ask' in laid.shape.of && 'rock' in (laid.shape.of.ask as object) ? 'ROCK' : 'life'} n${laid.copies.length} parts${'parts' in laid.shape.of ? laid.shape.of.parts.length : 0} | r ${q(w)} | tall ${q(Z)} | low ${q(low)} | x ${q(X)} | y ${q(Y)}`);
  }
  rows.sort(); const same = new Map<string, number>(); for (const r of rows) same.set(r, (same.get(r) ?? 0) + 1);
  console.log(`STAT ${zone.place} star ${star}: shapes ${stood.length} lamps ${lamps.length} x ${q(xs)} y ${q(ys)}\n` + rows.filter((_, i) => rows.length < 140 || i % Math.ceil(rows.length / 140) === 0).join('\n'));
}, 900_000);
