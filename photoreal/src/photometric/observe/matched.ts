import type { Kernel } from './psf';

export type MatchedSpacing = 2 | 4 | 8;

/**
 * Matched rays (docs/matched-rays.md): off unless the page asks. ?matchedRays=S
 * draws one ray per S x S pixels (2, 4 or 8) with steps so much shorter that a
 * frame costs no more than today's; ?matchedStep sets the step scale by hand.
 */
export function matchedRaysWanted(): { spacing: MatchedSpacing; step: number } | null {
  if (typeof location === 'undefined') return null;
  const q = new URLSearchParams(location.search), spacing = Number(q.get('matchedRays'));
  if (spacing !== 2 && spacing !== 4 && spacing !== 8) return null;
  const step = Number(q.get('matchedStep'));
  return { spacing, step: step > 0 && step <= 1 ? step : 4 / spacing ** 2 };
}

const SPLINE = [1 / 6, 2 / 3, 1 / 6] as const;
// Beyond this many pixels a point spread is smooth enough that taking the
// spline out of it changes nothing that shows.
const REACH = 24;

/**
 * The blur that remains once light is already spread by the star spline
 * (tile-radiative-raster.wgsl stellar_weight; variance 1/3 px²): B >= 0 of the
 * kernel's own sum, with spline * B nearest the kernel. No true inverse: where
 * the kernel is narrower than the spline, B stops at a spike and the light
 * stays wider than the kernel. Richardson-Lucy steps keep B >= 0.
 */
export function finishingKernel(kernel: Kernel, steps = 60): Kernel {
  const r = Math.min(kernel.radius, REACH), pad = r + 1, n = 2 * pad + 1, side = 2 * kernel.radius + 1;
  const target = new Float64Array(n * n);
  for (let y = -r; y <= r; y++)
    for (let x = -r; x <= r; x++)
      target[(y + pad) * n + x + pad] = kernel.flux[(y + kernel.radius) * side + x + kernel.radius]!;
  const rows = new Float64Array(n * n);
  const blur = (src: Float64Array, out: Float64Array) => {
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const i = y * n + x;
        rows[i] = SPLINE[1] * src[i]! + SPLINE[0] * ((x ? src[i - 1]! : 0) + (x < n - 1 ? src[i + 1]! : 0));
      }
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const i = y * n + x;
        out[i] = SPLINE[1] * rows[i]! + SPLINE[0] * ((y ? rows[i - n]! : 0) + (y < n - 1 ? rows[i + n]! : 0));
      }
  };
  const b = target.slice(), model = new Float64Array(n * n), ratio = new Float64Array(n * n), gain = new Float64Array(n * n);
  for (let k = 0; k < steps; k++) {
    blur(b, model);
    for (let i = 0; i < ratio.length; i++) ratio[i] = model[i]! > 1e-30 ? target[i]! / model[i]! : 0;
    blur(ratio, gain);
    for (let i = 0; i < b.length; i++) b[i]! *= gain[i]!;
  }
  // Only the core is worked on. Fade back to the kernel at the seam, and give
  // back the core's own light so the total holds.
  const flux = kernel.flux.slice();
  let before = 0, after = 0;
  for (let y = -r; y <= r; y++)
    for (let x = -r; x <= r; x++) {
      const i = (y + kernel.radius) * side + x + kernel.radius;
      const t = kernel.radius > REACH ? Math.min(1, (r - Math.max(Math.abs(x), Math.abs(y))) / 6) : 1;
      before += flux[i]!;
      flux[i] = flux[i]! * (1 - t) + b[(y + pad) * n + x + pad]! * t;
      after += flux[i]!;
    }
  const gainAll = after > 0 ? before / after : 1;
  for (let y = -r; y <= r; y++)
    for (let x = -r; x <= r; x++) flux[(y + kernel.radius) * side + x + kernel.radius]! *= gainAll;
  return { radius: kernel.radius, flux };
}
