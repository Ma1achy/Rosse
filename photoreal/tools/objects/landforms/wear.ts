// Ground worn or dried by itself: wind-cut ridges in soft beds, and a salt pan with its polygons.
import { cell, cells, noise, sat, shown, smooth } from '../planet-surfaces/core.ts';
import { DUSTY, type Ground, type Look, mottle } from './scene.ts';

/** Yardangs. Water gullies and joints cut a dry lake bed along the wind; blown sand then wears the gaps low and the prows blunt.
 *  Plan: cells drawn out 3.5 times along the wind (Lut mean; Ward and Greeley's least-drag shape is 4), height from the distance to the gap. */
export class Yardangs implements Ground {
  air = DUSTY; steep = true; stride = 0.16; H: number; W: number; s: number; top: number; age: number;
  constructor(o: { H: number; /** width between gaps, m */ W: number; seed: number; /** 0 fresh .. 1 nearly gone */ age: number }) { this.H = o.H; this.W = o.W; this.s = o.seed; this.age = o.age; this.top = o.H * 1.35 + 8; }
  /** Share of the full height, 0 in the gaps; tail side (+x, down the wind) long and thin. */
  body(x: number, y: number, fp: number): number {
    const W = this.W, s = this.s, X = x + 0.4 * W * noise(x / (3 * W), y / (1.6 * W), 0.5, s), Y = y + 0.28 * W * noise(x / (4.5 * W), y / (2 * W), 3.5, s + 1);
    const u = X / (3.5 * W) + 0.5 * Math.floor(Y / (40 * W)), v = Y / W; cells(u, v, 0.5, s + 2); const id = cell.id, e = cell.edge, keep = ((id >>> 7) & 255) / 255; void fp;
    if (keep < this.age * 0.75) return 0; const big = 0.45 + 0.55 * ((id >>> 15) & 255) / 255, wide = e - 0.10 - 0.16 * this.age; return big * smooth(0, 1, Math.min(1, Math.max(0, wide) / 0.17)) * (0.86 + 0.14 * smooth(0, 0.3, wide));
  }
  height(x: number, y: number, fp: number): number {
    const b = this.body(x, y, fp), H = this.H, s = this.s; let h = H * b; const flank = 4 * b * (1 - Math.min(1, b)) + 0.12;
    // beds stand out as ledges; rain and sand flute the flanks
    if (fp < H / 12) { const t = H / 9, q = h / t + 0.35 * noise(x / 90, y / 90, 0.5, s + 5), f = q - Math.floor(q); h += t * 0.42 * (smooth(0.15, 0.85, f) - f) * Math.min(1, b * 6); }
    for (const [l, a] of [[0.16, 0.05], [0.07, 0.022], [0.03, 0.009]] as const) { const L = l * this.W * 1.4, w = shown(L * 0.7, fp); if (w > 0) h += w * a * H * flank * (0.7 - Math.abs(noise(x / (L * 2.2), y / L, 0.5, s + 60 + l * 100))); }
    for (const [l, a] of [[7, 0.2], [2, 0.07], [0.6, 0.025]] as const) { const w = shown(l, fp); if (w > 0) h += w * a * noise(x / l, y / l, 0.5, s + 80 + l); }
    // sand lies in the lee and along the gaps in long streaks
    return h + 3 + 0.03 * H * noise(x / (9 * this.W), y / (1.2 * this.W), 0.5, s + 9);
  }
  look(x: number, y: number, z: number, steep: number, fp: number, o: Look): void {
    const s = this.s, b = this.body(x, y, fp), low = smooth(0.12, 0.0, b), bed = noise(x / 400, y / 400, z / (this.H / 7), s + 20), thin = shown(this.H / 25, fp) * noise(x / 200, y / 200, z / (this.H / 40), s + 21), m = mottle(x / 4, y, 60, fp, s + 22);
    o.put('limestone', 1); o.put('soil', 0.45 + 0.2 * bed); o.put('sand', 0.35 + 0.2 * thin); o.put('sand', low * sat(0.75 + 0.3 * m)); o.put('gravel', low * smooth(0.2, 1.2, m) * 0.6); o.mul = (1 + 0.1 * thin + 0.08 * bed) * (steep > 1 ? 0.95 : 1); o.rough = 0.04;
  }
}
/** A salt pan. Brine sinking in cells under the crust feeds the ridges between them (Lasser and others 2023: 1 to 2 m, whatever the crust);
 *  crust swells, buckles and overthrusts along the ridges; wetter patches are smooth and dark, old ones dusty. */
export class SaltPan implements Ground {
  air = DUSTY; top = 60; s: number; size: number; constructor(o: { seed: number; size?: number }) { this.s = o.seed; this.size = o.size ?? 1.6; }
  private rim(x: number, y: number, l: number, k: number): number { const w = 0.16 * l; cells((x + w * noise(x / l * 1.7, y / l * 1.7, 0.5, k)) / l, (y + w * noise(x / l * 1.7, y / l * 1.7, 7.5, k)) / l, 0.5, k + 1); return cell.edge; }
  shore(x: number, y: number): number { return (y + 900 * noise(x / 3500, y / 3500, 0.5, this.s + 3) + 200 * noise(x / 700, y / 700, 0.5, this.s + 4) - 5200) / 1000; }
  wet(x: number, y: number, fp: number): number { return smooth(0.35, 1.1, mottle(x, y, 900, fp, this.s + 11, 5, 0.6)); }
  height(x: number, y: number, fp: number): number {
    const s = this.s, L = this.size, out = this.shore(x, y); let h = 1; const old = 1 - 0.85 * this.wet(x, y, fp);
    if (fp < 0.8 * L && out < 0.1) { const e = this.rim(x, y, L, s), id = cell.id, w = shown(0.35 * L, fp), up = Math.max(0, 1 - e / 0.10), vary = 0.5 + 0.5 * Math.min(1.6, noise(x / 2.3, y / 2.3, 0.5, s + 6) ** 2); h += w * old * L * (0.034 * up * up * vary + 0.012 * smooth(0.35, 0, e) + 0.008 * (((id >>> 9) & 255) / 255 - 0.5));
      if (fp < 0.1 * L) { const e2 = this.rim(x, y, 0.3 * L, s + 20); h += shown(0.1 * L, fp) * old * 0.006 * Math.max(0, 1 - e2 / 0.12) * smooth(0.02, 0.14, e); } }
    for (const [l, a] of [[0.4, 0.006], [0.12, 0.004], [0.04, 0.0025]] as const) { const w = shown(l, fp); if (w > 0) h += w * a * (0.3 + old) * noise(x / l, y / l, 0.5, s + 30 + l * 100); }
    if (out > 0) { h += 9 * out ** 1.2; for (const [l, a] of [[600, 20], [230, 9], [80, 3], [25, 0.9], [8, 0.3], [2, 0.09]] as const) { const w = shown(l, fp); if (w > 0) h += w * a * smooth(0, 2.4, out) * (0.9 - Math.abs(noise(x / l, y / l, 0.5, s + 40 + l))); } }
    return Math.min(h, this.top - 3);
  }
  stones(x: number, y: number): number { return this.shore(x, y) > 0.05 ? 3 : 0; }
  look(x: number, y: number, _z: number, steep: number, fp: number, o: Look): void {
    const s = this.s, out = this.shore(x, y), w = this.wet(x, y, fp), m = mottle(x, y, 60, fp, s + 12), edge = smooth(-0.5, 0.04, out + 0.12 * m); o.put('gravel', 1); o.put('soil', 0.4); const e = fp < 0.5 * this.size ? this.rim(x, y, this.size, s) : 0.15, fresh = 0.62 + 0.3 * smooth(0.16, 0.02, e) + 0.1 * m;
    o.put('snow', (1 - edge) * sat(fresh - 0.12 * w)); o.put('soil', (1 - edge) * (0.10 + 0.14 * w + 0.08 * smooth(0.1, 0.4, e))); o.mul = 1 - 0.12 * w - 0.04 * edge; o.rough = 0.02; void steep;
  }
}
