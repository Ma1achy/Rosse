/** The small galaxies beside a galaxy, as the first engine picked their drawings (model/sky.ts there, ownCatalogue): which, how large, how it lies. Where they stand is ours (scene.ts). */
import type { CompanionPick } from './parts';
import { Draws } from './rng';
import { Stream } from './streams';

const f = Math.fround;
const unit3 = (r: Draws): [number, number, number] => {
  const z = f(f(2 * r.f32()) - 1);
  const t = f(r.f32() * f(6.28318));
  const q = f(Math.sqrt(f(1 - f(z * z))));
  return [f(q * f(Math.cos(t))), f(q * f(Math.sin(t))), z];
};

export function ownCompanions(c: { companions: number }, nTiles: { companions: number }, key: number, auto = true): CompanionPick[] {
  const companions: CompanionPick[] = [];
  for (let i = 0; i < c.companions; i++) {
    const r = new Draws(key, Stream.sky, (2 << 24) + i);
    const u = unit3(r);
    // `skyAuto`: satellites lie 5–10 units out (1.7–3.5 host radii), stretched along the polar axis
    const ud = r.f32();
    const rad = auto ? f(5 + f(5 * ud)) : f(3.4 + f(1.2 * ud));
    const n = unit3(r);
    const tile = Math.min(nTiles.companions - 1, Math.floor(r.f32() * nTiles.companions));
    // a real satellite is 0.03–0.3 of its host's size, not 0.4–0.8 (`skyAuto`)
    const us2 = r.f32();
    const scale = auto ? f(0.2 + f(0.3 * us2)) : f(0.8 + f(0.8 * us2));
    const spin = f(r.f32() * f(6.28));
    companions.push({
      w: [f(u[0] * rad), f(u[1] * rad), f(f(u[2] * rad) * f(auto ? 1.4 : 0.7))],
      n,
      tile,
      scale,
      spin,
    });
  }
  return companions;
}
