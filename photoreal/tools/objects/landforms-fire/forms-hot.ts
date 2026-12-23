// Hot water at the surface: pools, runoff with living mats, silica terraces, mud, sulphur, geysers.
import { fbm, mix, n3, rnd, sat, smooth } from '../planet-lava/fast.ts';
import { MAT, NOWATER, type Patch, each, newPatch } from '../landforms/patch.ts';
void rnd;
/** One great spring on its own low shield of silica. Water leaves over the whole rim in sheets and fingers, cooling as it spreads. heat holds water temperature, K. */
export function spring(o: { seed: number; size: number; R: number }): Patch {
  const s = o.seed, R = o.R, rad = (x: number, y: number) => { const a = Math.atan2(y, x); return Math.hypot(x, y * 1.12) / (R * (1 + 0.10 * n3(Math.cos(a) * 1.2, Math.sin(a) * 1.2, s) + 0.045 * n3(Math.cos(a) * 3.3, Math.sin(a) * 3.3, s) + 0.012 * n3(Math.cos(a) * 14, Math.sin(a) * 14, s))); };
  const p = newPatch(1536, o.size, (x, y) => { const d = rad(x, y), mound = 0.055 * R * Math.exp(-(((d - 1) / 1.6) ** 2)) * (d > 1 ? 1 : 1) - 0.004 * y; if (d < 1) { const v = Math.hypot(x + 0.12 * R, y - 0.06 * R) / R, shelf = 1.1 * smooth(1, 0.86, d) + 0.75 * smooth(0.9, 0.6, d), shaft = 0.55 * R * smooth(0.50, 0.08, v + 0.05 * n3(x / (0.2 * R), y / (0.2 * R), s)); return 0.055 * R - 0.12 - shelf - 0.09 * R * smooth(0.8, 0.45, v) - shaft; } return mound - 0.10 * smooth(1.0, 1.02, d) * 0 + 0.06 * fbm(x, y, s, 9, 6, 0.55, 0.15) * smooth(1, 1.4, d); });
  each(p, (x, y, q) => { const d = rad(x, y), a = Math.atan2(y, x); p.mat[q] = MAT.sinter; p.age[q] = 0; if (d < 1.0) { p.water[q] = 0.055 * R - 0.05; p.heat[q] = mix(338, 352, smooth(1.0, 0.88, d + 0.02 * fbm(x, y, s, 6, 4, 0.6, 0.2))); return; }
    // fingers of runoff: long where the rim is low
    if (Math.hypot(x, y) > 0.40 * o.size + 0.09 * o.size * fbm(x, y, s + 8, 0.25 * o.size, 6, 0.6, 0.3)) { p.mat[q] = MAT.soil; p.age[q] = 1e5; }
    const wx = x + 0.10 * R * fbm(x, y, s + 2, 0.5 * R, 5, 0.55, 0.2), wy = y + 0.10 * R * fbm(x, y, s + 5, 0.5 * R, 5, 0.55, 0.2), b = Math.atan2(wy, wx), f = sat(0.42 + 0.75 * n3(Math.cos(b) * 2.1, Math.sin(b) * 2.1, s) + 0.75 * Math.max(0, n3(Math.cos(b) * 7.5, Math.sin(b) * 7.5, s + 1 + d * 0.10)) + 0.25 * n3(Math.cos(b) * 21, Math.sin(b) * 21, s + 2 + d * 0.2)), reach = 0.10 + 1.25 * f * f, t = (d - 1) / reach; p.heat[q] = Math.max(296, 340 - 36 * t ** 0.62 + 2.5 * fbm(x, y, s, 2.2, 4, 0.6, 0.15)); void a; });
  return p;
}
/** Silica or travertine terraces: rimmed pools stepping down a slope (rims build where water thins and degasses). */
export function terraces(o: { seed: number; size: number; H: number }): Patch {
  const s = o.seed, p = newPatch(1536, o.size, (x, y) => o.H * smooth(0.42 * o.size, -0.34 * o.size, -y + 0.1 * o.size * n3(x / (0.3 * o.size), y / (0.3 * o.size), s)) + 0.02 * o.H * fbm(x, y, s, 0.2 * o.size, 4, 0.5, 0.2)); const src = Float32Array.from(p.h); p.water.fill(NOWATER);
  const step = 0.065 * o.H; each(p, (x, y, q) => { const w = src[q]! + step * (1.0 * n3(x / (0.085 * o.size), y / (0.085 * o.size), s) + 0.32 * n3(x / (0.032 * o.size), y / (0.032 * o.size), s + 2) + 0.05 * n3(x / (0.012 * o.size), y / (0.012 * o.size), s + 3)), u = w / step, i = Math.floor(u), f = u - i, rim = 0.10; // f runs from the foot of a rim up to its lip
    const F = 0.30, pool = f > F, h = i * step + (pool ? step * (1 - rim) - step * 0.42 * smooth(F, 0.46, f) * smooth(1.0, 0.86, f) * 0.9 + 0 : step * (smooth(0, F, f) * (1 - rim) - rim * 0) + 0) + step * rim * smooth(0.22, F, f) * smooth(0.38, F, f); const on = smooth(0.02, 0.10, src[q]! / o.H) * smooth(1.0, 0.95, src[q]! / o.H) * smooth(0.49 * o.size, 0.46 * o.size, Math.max(Math.abs(x), Math.abs(y))); p.h[q] = mix(src[q]!, h, on); if (pool && on > 0.9) p.water[q] = i * step + step * (1 - rim * 0.35); p.mat[q] = MAT.sinter; p.heat[q] = 0; p.age[q] = 0; p.tint[q] = 0.35 * smooth(0.1, 0.5, fbm(x, y, s, 0.25 * o.size, 6, 0.6, 0.1)) * (pool ? 0.3 : 1); }); return p;
}
