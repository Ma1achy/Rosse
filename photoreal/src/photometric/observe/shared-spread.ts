import type { Kernel } from './psf';

/**
 * One spread for the whole scene (docs/psf-sampling.md), off unless the page asks with ?sharedSpread=1.
 * Marched light is rebuilt with the stars' own spot, every ray at the place it was fired; the telescope's
 * kernels then leave that spot out, so nothing is blurred twice. Rays and march steps stay as they are.
 */
export function sharedSpreadWanted(): boolean {
  return typeof location !== 'undefined' && new URLSearchParams(location.search).get('sharedSpread') === '1';
}

/** The star spot (tile-radiative-raster.wgsl stellar_weight), a cubic B-spline of variance 1/3 px². */
export function starSpot(offset: number): number {
  const x = Math.abs(offset), tail = Math.max(0, 2 - x);
  return (x < 1 ? 4 - x * x * (6 - 3 * x) : tail * tail * tail) / 6;
}

// A faint wider spot beside it, for a pixel no ray has come near yet. The sum is divided by the
// weight that arrived, so it fades as rays land. Keep in step with shared-spread.wgsl.
export const WIDE_SHARE = 0.02;
export const WIDE_SIGMA = 1.19;
export function rayWeight(dx: number, dy: number): number {
  return starSpot(dx) * starSpot(dy) + WIDE_SHARE * Math.exp(-(dx * dx + dy * dy) / (2 * WIDE_SIGMA ** 2));
}

/** Pixels after which the places of the rays repeat: the 64-texel blue-noise mask at two pixels a texel. */
export const PLACE_TILE = 128;

/**
 * Weight that has reached each pixel of the repeating tile after frames 0..j, for every j: the divisor of
 * the running sum. `ranks` are the mask's (generated/blue-noise.ts), `points` the frames' jitter points.
 */
export function spreadCoverage(ranks: ArrayLike<number>, points: readonly (readonly [number, number, number])[]): Float32Array<ArrayBuffer> {
  const n = PLACE_TILE, m = n / 2, out = new Float32Array(points.length * n * n);
  const rank = (x: number, y: number, sx: number, sy: number) =>
    (ranks[((y + sy) % m) * m + (x + sx) % m]! + 0.5) / (m * m);
  points.forEach(([, px, py], j) => {
    const at = j * n * n;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      let sum = j ? out[at - n * n + y * n + x]! : 0;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) {
        const u = (x >> 1) + a, v = (y >> 1) + b, tu = (u + m) % m, tv = (v + m) % m;
        const jx = (px + rank(tu, tv, 23, 41)) % 1, jy = (py + rank(tu, tv, 47, 13)) % 1;
        sum += rayWeight(2 * (u + jx) - x - 0.5, 2 * (v + jy) - y - 0.5);
      }
      out[at + y * n + x] = sum;
    }
  });
  return out;
}

const SPOT = [1 / 6, 2 / 3, 1 / 6] as const;
// Farther out a spread is smooth enough that a third of a square pixel does not show.
const REACH = 24, SEAM = 6;

/**
 * What is left of a kernel once light already carries the star spot: B >= 0 with spot * B nearest the kernel
 * and the same light (Richardson-Lucy steps, no inverse). A kernel narrower than the spot leaves a spike,
 * never a negative ring, so noise is not raised; the light then stays as wide as the spot.
 */
export function finishingKernel(kernel: Kernel, steps = 60): Kernel {
  const side = 2 * kernel.radius + 1, r = Math.min(kernel.radius, REACH), n = 2 * r + 3, mid = r + 1;
  const near = new Float64Array(n * n);
  for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++)
    near[(y + mid) * n + x + mid] = kernel.flux[(y + kernel.radius) * side + x + kernel.radius]!;
  const rows = new Float64Array(n * n);
  const spread = (src: Float64Array, dst: Float64Array) => {
    for (const [from, to, step, coordinate] of [[src, rows, 1, (i: number) => i % n], [rows, dst, n, (i: number) => Math.floor(i / n)]] as const)
      for (let i = 0; i < n * n; i++) {
        const c = coordinate(i);
        to[i] = SPOT[1] * from[i]! + SPOT[0] * ((c > 0 ? from[i - step]! : 0) + (c < n - 1 ? from[i + step]! : 0));
      }
  };
  const b = near.slice(), model = new Float64Array(n * n), gain = new Float64Array(n * n);
  for (let k = 0; k < steps; k++) {
    spread(b, model);
    for (let i = 0; i < n * n; i++) model[i] = model[i]! > 1e-30 ? near[i]! / model[i]! : 0;
    spread(model, gain);
    for (let i = 0; i < n * n; i++) b[i]! *= gain[i]!;
  }
  // Fade into the kernel itself at the seam, then give the core back exactly its own light.
  const flux = kernel.flux.slice(), whole = kernel.radius <= REACH;
  let before = 0, after = 0;
  const core = (visit: (at: number, x: number, y: number) => void) => {
    for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) visit((y + kernel.radius) * side + x + kernel.radius, x, y);
  };
  core((i, x, y) => {
    const t = whole ? 1 : Math.min(1, (r - Math.max(Math.abs(x), Math.abs(y))) / SEAM);
    before += flux[i]!;
    flux[i] = (1 - t) * flux[i]! + t * b[(y + mid) * n + x + mid]!;
    after += flux[i]!;
  });
  if (after > 0) core(i => { flux[i]! *= before / after; });
  return { radius: kernel.radius, flux };
}
