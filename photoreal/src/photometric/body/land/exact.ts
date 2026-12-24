/** What universe/det.ts lacks for the ground, from + - * / and roots alone, so that the ground is the same to the bit on every machine. */
import { exp, log } from '../../../universe/det';
export { cos, exp, log, pow, sin, turn, two } from '../../../universe/det';

export const sq = (x: number) => x * x;
export const log2 = (x: number) => log(x) / 0.6931471805599453;
export const log10 = (x: number) => log(x) / 2.302585092994046;
export const hypot = (a: number, b: number, c = 0) => Math.sqrt(a * a + b * b + c * c);
export const tanh = (x: number) => { if (x > 20) return 1; if (x < -20) return -1; const e = exp(2 * x); return (e - 1) / (e + 1); };
/** Of 0 to 1. Halved twice, then the series: under 1e-15 off. */
function arc(x: number): number {
  let k = 1;
  for (let n = 0; n < 2; n++) { x = x / (1 + Math.sqrt(1 + x * x)); k *= 2; }
  const z = x * x;
  let s = 0;
  for (let n = 23; n > 0; n -= 2) s = 1 / n - z * s;
  return k * x * s;
}
const HALF = 1.5707963267948966;
export function atan2(y: number, x: number): number {
  const a = Math.abs(x), b = Math.abs(y);
  if (a === 0 && b === 0) return 0;
  let t = b <= a ? arc(b / a) : HALF - arc(a / b);
  if (x < 0) t = 2 * HALF - t;
  return y < 0 ? -t : t;
}
export const asin = (x: number) => atan2(x, Math.sqrt((1 - x) * (1 + x)));
export const acos = (x: number) => atan2(Math.sqrt((1 - x) * (1 + x)), x);
