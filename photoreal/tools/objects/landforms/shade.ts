// A lit map of any height grid, for looking at solver output: north up, light from the upper left.
import { writePng } from '../planet-surfaces/png.ts';
export function lit(h: ArrayLike<number>, n: number, dx: number, path: string, colour: (i: number) => [number, number, number] = i => (h[i]! < 0.15 ? [120, 105, 95] : [230, 190, 130]), lift = 1, wrap = true): void {
  const o = new Uint8Array(n * n * 3), w = (i: number) => (wrap ? (i + n) % n : Math.max(0, Math.min(n - 1, i)));
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, a = lift * (h[y * n + w(x + 1)]! - h[y * n + w(x - 1)]!) / (2 * dx), b = lift * (h[w(y + 1) * n + x]! - h[w(y - 1) * n + x]!) / (2 * dx), q = 1.5 * Math.max(0.05, (0.5 + 0.55 * a - 0.55 * b) / Math.hypot(1, a, b)), c = colour(i), d = ((n - 1 - y) * n + x) * 3; for (let k = 0; k < 3; k++) o[d + k] = Math.min(255, c[k]! * q); }
  writePng(path, n, n, o);
}
