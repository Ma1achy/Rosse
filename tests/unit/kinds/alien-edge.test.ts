import { expect, it } from 'vitest';
import { landOf } from '../../../src/alien/wild/claim';
import { Ground, Growth, HERBS } from '../../../src/flora/sites/grown';
import { WORLDS } from '../../../src/photometric/body/living/record';
import { globeOf } from '../../../src/photometric/body/living/relief';

const R = 6e6, planet = WORLDS.wet, globe = globeOf(planet, R), level = { high: () => 0, deep: () => 0 };
const seed = Array.from({ length: 400 }, (_, i) => 1000 + 37 * i).find(s => landOf(s, { ...planet, imagined: s }, 5772))!;
const plain = new Growth({ planet, radiusM: R, globe }), other = new Growth({ planet: { ...planet, imagined: seed }, radiusM: R, globe });
/** A spot whose ground is theirs by about so much. */
function spot(from: number, to: number) { for (let k = 0; k < 6000; k++) { const face = k % 6, x = ((k * 0.61803) % 1 - 0.5) * 1.5 * R, y = ((k * 0.41421) % 1 - 0.5) * 1.5 * R, h = plain.causes.at(face, x, y); if (h.h < 10 || h.bank < 30 || h.grass < 0.4) continue; const c = other.claimed(face, x, y); if (c >= from && c <= to) return { face, x, y }; } throw new Error(`No ground with a claim of ${from} to ${to}`); }
const list = (g: Growth, { face, x, y }: ReturnType<typeof spot>) => { const G = new Ground(g, face, level), all = new Set<string>(); for (const t of G.trees(x, y, x + 40, y + 40)) all.add(`${t.stem.S.name} ${t.x} ${t.y} ${t.size}`); HERBS.forEach((n, q) => { for (const p of G.plants(q, 0, x, y, x + 8, y + 8)) all.add(`${n} ${p.x} ${p.y} ${p.size}`); }); return all; };

it('a world without imagined life claims nothing', () => { expect(plain.alien).toBeNull(); expect(plain.claimed(0, 1e5, 1e5)).toBe(0); expect(seed).toBeDefined(); expect(other.alien).not.toBeNull(); });
it('where that land has no ground everything ordinary stands as it stood, colour and all', () => {
  const s = spot(0, 0), was = list(plain, s); expect(was.size).toBeGreaterThan(10); expect(list(other, s)).toEqual(was);
  for (let k = 0; k < 40; k++) expect(new Ground(other, s.face, level).ground(s.x + k, s.y, 0.2)).toEqual(new Ground(plain, s.face, level).ground(s.x + k, s.y, 0.2));
}, 240000);
it('where it has ground the ordinary plants thin out, and no tree moves or is new', () => {
  const s = spot(0.7, 1), was = list(plain, s), now = list(other, s); expect(was.size).toBeGreaterThan(10); expect(now.size).toBeLessThan(0.6 * was.size); /* Under fewer trees there is more light, in which a small plant may rightly be new. */ for (const p of now) if (!HERBS.includes(p.split(' ')[0]!)) expect(was.has(p), p).toBe(true);
}, 240000);
