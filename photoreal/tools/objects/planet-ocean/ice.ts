// Broken pack ice: floes of three sizes with rounded rims, leads between them, ridges and snow. Shares are set by the ice cover.
import { cell, cells, noise, smooth } from '../planet-surfaces/core.ts';
export const iceOut = { h: 0, on: 0, blue: 0, melt: 0 };
/** Ice at rest place x, y for a cover 0..1. on: share of ice over the footprint; h: height above the water, m; blue: bare or drowned ice near a rim. */
export function ice(cover: number, x: number, y: number, fp: number): void {
  const O = iceOut; O.h = O.on = O.blue = O.melt = 0; const wx = 0.22 * noise(x / 33, y / 33, 4, 90), wy = 0.22 * noise(x / 33, y / 33, 7, 91); let on = 0, h = 0, bl = 0;
  for (const [L, p] of [[75, 0.78], [19, 0.8], [4.6, 0.75]] as const) { if (on > 0.999) break; const u = x / L + wx * 20 / L, v = y / L + wy * 20 / L; cells(u, v, 0.5, 60 + L | 0); const id = cell.id & 1023, d = cell.edge * L, have = id / 1023 < p * cover * 1.12 ? 1 : 0, gap = (0.05 + 0.10 * (1 - cover)) * L * (0.5 + ((cell.id >>> 10) & 255) / 255), rim = 0.05 * L ** 0.6 + fp; const a = have * smooth(gap - rim * 0.5, gap + rim * 0.5, d + 0.12 * L * 0.25 * noise(x / (0.2 * L), y / (0.2 * L), 1, 92)), k = a * (1 - on); if (k <= 0) continue;
    const thick = 0.12 + 0.05 * Math.sqrt(L) * (0.5 + ((cell.id >>> 18) & 255) / 255), ridge = L > 40 && fp < 6 ? Math.max(0, 0.09 - Math.abs(noise(x / 26, y / 26, 2, 93) + 0.05 * noise(x / 2, y / 2, 2, 96))) * 2.8 * Math.max(0, noise(x / 1.3, y / 1.3, 2, 94) * 0.7 + 0.45 + 0.4 * noise(x / 0.5, y / 0.5, 2, 97)) : 0; h += k * (thick * smooth(gap - rim * 0.5, gap + rim * 1.5, d) + ridge + (fp < 2 ? 0.016 * noise(x / 1.7, y / 3.3, 2, 95) : 0)); bl += k * (1 - smooth(gap, gap + 2.2 * rim + 0.4, d)); on += k; }
  O.h = h; O.on = on; O.blue = bl;
}
