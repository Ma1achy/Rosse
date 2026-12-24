// The one hash (same bits as draw/z.h and matter.py) and sums that are the same on every machine: only + - * / and square root.
export function hash(...w: number[]): number { let h = 0x9e3779b9; for (const v of w) { h = Math.imul(h ^ (v | 0), 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; } h = Math.imul(h ^ (h >>> 15), 0x2c1b3c6d); return (h ^ (h >>> 13)) >>> 0; }
export const u01 = (...w: number[]): number => (hash(...w) + 0.5) / 4294967296;
export const clamp = (x: number, a: number, b: number): number => Math.min(b, Math.max(a, x));
export const smooth = (a: number, b: number, x: number): number => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const LN2 = 0.6931471805599453, PI = 3.141592653589793;
export function exp(x: number): number { if (x > 709) return Infinity; if (x < -745) return 0; const k = Math.round(x / LN2), r = x - k * LN2; let s = 1; for (let i = 14; i > 0; i--) s = 1 + s * r / i; let p = 1, n = Math.abs(k); const b = k < 0 ? 0.5 : 2; while (n--) p *= b; return s * p; }
export function ln(x: number): number { if (!(x > 0)) return -Infinity; let k = 0; while (x > 1.4142135623730951) { x /= 2; k++; } while (x < 0.7071067811865476) { x *= 2; k--; } const y = (x - 1) / (x + 1), z = y * y; let s = 0; for (let i = 23; i > 0; i -= 2) s = s * z + 1 / i; return 2 * y * s + k * LN2; }
export function sin(x: number): number { x -= 2 * PI * Math.round(x / (2 * PI)); if (x > PI / 2) x = PI - x; if (x < -PI / 2) x = -PI - x; const z = x * x; let s = 1; for (let i = 21; i > 1; i -= 2) s = 1 - s * z / (i * (i - 1)); return x * s; }
export const cos = (x: number): number => sin(x + PI / 2);
/** Bell curve bounded at 6, by twelve draws. */
export const bell = (...w: number[]): number => { let s = -6; for (let i = 0; i < 12; i++) s += u01(...w, 7000 + i); return s; };
