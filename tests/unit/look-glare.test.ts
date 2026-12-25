/** The glare of a look round a sun far over white: the pyramid of look.wgsl done over in numbers. */
import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { LOOKS, lookLevels, lookWeights } from '../../src/graph/looks';

const most = Number(/const GLARE_MOST = ([\d.]+)/.exec(readFileSync(new URL('../../src/shaders/photometric/look.wgsl', import.meta.url), 'utf8'))![1]);
interface Level { w: number; h: number; v: Float64Array }
const level = (w: number, h: number, f: (x: number, y: number) => number): Level => { const v = new Float64Array(w * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) v[y * w + x] = f(x, y); return { w, h, v }; };
/** One bilinear tap at shares of the picture. */
const tap = (t: Level, u: number, v: number) => { const x = Math.min(t.w - 1, Math.max(0, u * t.w - .5)), y = Math.min(t.h - 1, Math.max(0, v * t.h - .5)), a = Math.floor(x), b = Math.floor(y), c = Math.min(t.w - 1, a + 1), d = Math.min(t.h - 1, b + 1), f = x - a, g = y - b, at = (i: number, j: number) => t.v[j * t.w + i]!; return (at(a, b) * (1 - f) + at(c, b) * f) * (1 - g) + (at(a, d) * (1 - f) + at(c, d) * f) * g; };
/** Glare a unit of white gives, `radius` dots of sun at (cx, cy). */
function glare(cx: number, cy: number, radius: number, W = 1512, H = 945) {
  const look = LOOKS.signature, n = lookLevels(H), weights = lookWeights(look, H).map(x => x[0]), k = [.125, .375, .375, .125], sun = (x: number, y: number) => (x - cx) ** 2 + (y - cy) ** 2 <= radius * radius ? 1 : 0, w2 = Math.ceil(W / 2), h2 = Math.ceil(H / 2), down: Level[] = [];
  down.push(level(w2, h2, (x, y) => { if (Math.abs(2 * x - cx) > radius + 4 || Math.abs(2 * y - cy) > radius + 4) return 0; let s = 0; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) s += k[i]! * k[j]! * sun(2 * x + i - 1, 2 * y + j - 1); return s; }));
  for (let i = 1; i < n; i++) { const s = down[i - 1]!, w = Math.max(1, w2 >> i), h = Math.max(1, h2 >> i), dx = .75 / s.w, dy = .75 / s.h; down.push(level(w, h, (x, y) => { const u = (x + .5) / w, v = (y + .5) / h; return .25 * (tap(s, u - dx, v - dy) + tap(s, u + dx, v + dy) + tap(s, u + dx, v - dy) + tap(s, u - dx, v + dy)); })); }
  let sum: Level | null = null;
  for (let i = n - 2; i >= 0; i--) { const here = down[i]!, before: Level = sum ?? { ...down[n - 1]!, v: down[n - 1]!.v.map(v => v * weights[n - 1]!) }; sum = level(here.w, here.h, (x, y) => tap(before, (x + .5) / here.w, (y + .5) / here.h) + weights[i]! * here.v[y * here.w + x]!); }
  return (x: number, y: number) => look.glare * tap(sum!, (x + .5) / W, (y + .5) / H);
}
/** How far from the middle the glare still shows, along the sides and across the corners. */
const reaches = (at: ReturnType<typeof glare>, light: number, cx: number, cy: number) => { const far = (dx: number, dy: number) => { let r = 0; while (r < 400 && at(cx + dx * r, cy + dy * r) * light > .1) r++; return r; }, q = Math.SQRT1_2; return { sides: [far(1, 0), far(-1, 0), far(0, 1), far(0, -1)], corners: [far(q, q), far(-q, q), far(q, -q), far(-q, -q)] }; };
it('is small and round about a sun however bright, wherever it stands', () => {
  for (const [cx, cy] of [[784, 531], [756, 472], [700, 300]] as const) {
    const at = glare(cx, cy, 3), now = reaches(at, most, cx, cy), all = [...now.sides, ...now.corners];
    expect(Math.max(...all)).toBeLessThan(32); expect(Math.max(...all) / Math.min(...all)).toBeLessThan(1.3);
  }
  // As it was, with all the light a half float holds.
  const old = reaches(glare(784, 531, 3), 6e4, 784, 531); expect(Math.max(...old.sides)).toBeGreaterThan(90); expect(Math.max(...old.corners)).toBeGreaterThan(1.15 * Math.max(...old.sides));
});
it('leaves the glare of what is less than that over white as it was', () => { expect(most).toBeGreaterThanOrEqual(300); });
