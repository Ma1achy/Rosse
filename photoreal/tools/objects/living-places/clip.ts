// Moving pictures: node clip.ts OUT name from to [key=value ...]. Frames OUT/name-0000.png; ffmpeg joins them. The still part of a scene is made once; the flight makes each frame anew.
import { mkdirSync, existsSync } from 'node:fs';
import { Breeze } from '../living-ground/sway.ts';
import { mix, smooth, type V3 } from '../living-ground/kit.ts';
import { type Built, type Placed, build } from './build.ts';
import { PLACES } from './places.ts';
import './more.ts';
import { picture } from './run.ts';
const [, , out, name, from, to, ...rest] = process.argv, more = rest.map(x => x.split('=')), FPS = 24; mkdirSync(out!, { recursive: true });
const air = (o: ConstructorParameters<typeof Breeze>[0]) => { const b = new Breeze(o); return (x: number, y: number, t: number) => b.at(x, y, t); };
export const CLIPS: Record<string, { frames: number; at: () => Placed; view?: Record<string, number | number[]>; fly?: (f: number) => { P: Placed } }> = {
  wind: { frames: 96, at: () => { const p = PLACES.meadow!(); return { ...p, breeze: air({ mean: 6.5, size: 320, cell: 5, seed: 3, rough: 0.05, centre: [30, 60] }), trees: 200, end: 3500, high: 1.7, to: [78, -5], living: { ...p.living, down: 0.02, butterflies: 3, bees: 4 } }; } },
  insects: { frames: 96, at: () => { const p = PLACES.pinewood!(); return { ...p, ground: { ...p.ground }, breeze: air({ mean: 1.0, size: 240, cell: 6, seed: 5 }), trees: 110, end: 1200, living: { midges: 4, butterflies: 4, pollen: 1.6, bees: 5, dragonflies: 2 } }; }, view: { sun: [64, 9], mist: 0.006, haze: 0.2 } },
  rise: { frames: 144, at: () => PLACES['spring-wood']!(), fly: f => { const p = PLACES['spring-wood']!(), z = Math.exp(mix(Math.log(1.6), Math.log(10000), f ** 0.92)), look = mix(2, -52, smooth(0.30, 0.95, f)), hi = z > 45; return { P: { ...p, at: undefined, look: {}, herbs: z < 60 ? ['fern', 'moss', 'fescue', 'twigs', 'seedling', 'sorrelwood'] : [], much: { fern: 1.4, moss: 0.4, fescue: 1.2, sorrelwood: 1.4, seedling: 2 }, open: 5, high: z, to: [75, look], trees: 150, end: 26000, living: z < 60 ? { pollen: 0.6 } : {}, near: hi ? [1, 40, 160, 700] : [15, 42, 95, 260], view: { ...p.view, sun: [150, 46], mist: z < 60 ? 0.0026 * smooth(60, 20, z) : 0, haze: 0.13 } } }; } },
};
const C = CLIPS[name!]!; let S: Built | null = null; for (let i = +from!; i < +to!; i++) { const f = `${out}/${name}-${String(i).padStart(4, '0')}`; if (existsSync(f + '.png')) continue; const t = 40 + i / FPS; if (C.fly) S = build(C.fly(i / (C.frames - 1)).P, t); else if (!S) S = build(C.at(), t); else S.again(t); picture(`${name} ${i}`, { ...S, view: { ...S.view, size: [960, 540], spp: 8, ...C.view } }, f, more); }
export type { V3 };
