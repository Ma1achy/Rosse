// Does the sea repeat? A long strip straight down, old sea and new, and how much each looks like itself shifted along.
//   node repeat.ts out [old,new,...]     writes strip-old.png, strip-new.png, strip-new-one-tile.png and repeat.json (correlation by shift)
import { mkdirSync, writeFileSync } from 'node:fs';
import { WATER as OLDWATER, at, makeSea, surface, waves } from '../planet-surfaces/sea.ts';
import { writePng } from '../planet-surfaces/png.ts';
import { BODIES } from '../planet-wind/wind.ts';
import { type Sea, lightOut, measure, planSea, slopes } from './field.ts';
import { fft2 } from './fft.ts';
import { done, parfor } from './pool.ts';
import { WATER } from './spectrum.ts';
import { type Winds, planWinds } from './winds.ts';
const dir = process.argv[2] ?? 'out', only = process.argv[3]?.split(','); mkdirSync(dir, { recursive: true }); const NX = 8192, NY = 512, dx = 1, U = 9, M = (f: string) => new URL(f, import.meta.url).href;   // 8.2 km by 0.5 km
type Read = (x: number, y: number) => number; const out: Record<string, unknown> = { metres: NX * dx };
/** Correlation of the strip with itself, all shifts at once, from its power spectrum; rows are independent samples. */
function correlate(A: Float32Array): Float64Array { const n = NX * 2, P = new Float64Array(n * 1), R = new Float64Array(NX); const rows = 32; void P; for (let r = 0; r < rows; r++) { const j = Math.floor((r + 0.5) * NY / rows), re = new Float64Array(n), im = new Float64Array(n); let m = 0; for (let i = 0; i < NX; i++) m += A[j * NX + i]! / NX; for (let i = 0; i < NX; i++) re[i] = A[j * NX + i]! - m; line(re, im, -1); for (let i = 0; i < n; i++) { re[i] = re[i]! ** 2 + im[i]! ** 2; im[i] = 0; } line(re, im, 1); for (let i = 0; i < NX; i++) R[i]! += re[i]! / n / (NX - i); } const z = R[0]!; return R.map(x => x / z); }
function line(re: Float64Array, im: Float64Array, sg: number): void { const n = re.length; for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { let t = re[i]!; re[i] = re[j]!; re[j] = t; t = im[i]!; im[i] = im[j]!; im[j] = t; } } for (let s = 2; s <= n; s <<= 1) { const h = s / 2; for (let k = 0; k < h; k++) { const a = sg * 2 * Math.PI * k / s, c = Math.cos(a), d = Math.sin(a); for (let i = k; i < n; i += s) { const u = i + h, x = re[u]! * c - im[u]! * d, y = re[u]! * d + im[u]! * c; re[u] = re[i]! - x; im[u] = im[i]! - y; re[i]! += x; im[i]! += y; } } } }
function strip(name: string, f: Read): void { if (only && !only.includes(name)) return; const A = new Float32Array(NX * NY); for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) A[j * NX + i] = f((i - NX / 2) * dx, (j - NY / 2) * dx); let v = 0; for (const x of A) v += x * x; v = Math.sqrt(v / A.length); const img = new Uint8Array(3 * NX / 2 * NY / 2); for (let j = 0; j < NY / 2; j++) for (let i = 0; i < NX / 2; i++) { const g = Math.max(0, Math.min(255, 128 + 45 * (A[2 * j * NX + 2 * i]! + A[2 * j * NX + 2 * i + 1]!) / 2 / v)); img.fill(g, 3 * (j * NX / 2 + i), 3 * (j * NX / 2 + i) + 3); }
  // two rows of 4 km under each other
  const w = NX / 4, h = NY / 2, im2 = new Uint8Array(3 * w * (2 * h + 6)); for (let q = 0; q < 2; q++) for (let j = 0; j < h; j++) im2.set(img.subarray(3 * (j * NX / 2 + q * w), 3 * (j * NX / 2 + (q + 1) * w)), 3 * w * (q * (h + 6) + j)); writePng(`${dir}/strip-${name}.png`, w, 2 * h + 6, im2);
  const R = correlate(A); let far = 0, at0 = 0; for (let i = 500; i < NX * 0.75; i++) if (Math.abs(R[i]!) > far) { far = Math.abs(R[i]!); at0 = i; } let r = 0; for (let i = 500; i < NX * 0.75; i++) r += R[i]! ** 2; out[name] = { highestBeyond500m: +far.toFixed(3), atMetres: at0, rmsBeyond500m: +Math.sqrt(r / (NX * 0.75 - 500)).toFixed(4), curve: Array.from(R).filter((_, i) => i < 6144).map(x => +x.toFixed(3)) }; console.log(name, JSON.stringify({ ...(out[name] as object), curve: undefined })); }
const old = makeSea(U, OLDWATER); for (const count of [90, 900]) { const w = waves(old, 5, count); if (count === 90) strip('old', (x, y) => { surface(w, old, x, y, 3, dx); return at.sx; }); else strip('old-900', (x, y) => { surface(w, old, x, y, 3, 4); return at.sx; }); }
const W: Winds = planWinds({ body: BODIES.earth!, seed: 3, set: { U, dir: 0 }, film: 0 }, [0.5, -0.6, 0.62], 1000, [6000], 192); await parfor(M('winds.ts'), 'fillWinds', W, 192, 8);
const s: Sea = planSea({ liquid: WATER, U, fetch: 3e5, duration: 1e5, depth: 1e9 }, 0, 5); await parfor(M('field.ts'), 'fillBand', { sea: s, t: 3 }, s.bands.length, 1); measure(s);
strip('new', (x, y) => { slopes(s, W, x, y, dx); return lightOut.sx; });
const plain = (x: number, y: number) => { let v = 0; for (const b of s.bands) { if (b.L / b.n * 8 < 0) continue; const lod = Math.max(0, Math.round(Math.log2(dx / (b.L / b.n)))), l = b.lv[Math.min(lod, b.lv.length - 1)]!, i = Math.floor((x / b.L - Math.floor(x / b.L)) * l.n), j = Math.floor((y / b.L - Math.floor(y / b.L)) * l.n); v += b.light[l.l + 8 * (j * l.n + i)]!; } return v; }; strip('new-one-tile', plain);
writeFileSync(`${dir}/repeat${only ? '-' + only.join('-') : ''}.json`, JSON.stringify(out)); done(); void fft2;
