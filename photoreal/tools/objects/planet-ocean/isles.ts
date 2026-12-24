// Small islands for views from high up: enough land to throw a wind shadow and give a coast. Real land belongs to planet-land.
import { noise, smooth } from '../planet-surfaces/core.ts';
export interface Isle { x: number; y: number; r: number; h: number; seed: number }
/** Height above the sea, m, on the flat map around the view; below zero is sea bed. */
export function isleHeight(I: Isle[], x: number, y: number, tx: number): number { let H = -400; for (const q of I) { const dx = (x - q.x) / q.r, dy = (y - q.y) / q.r, d = Math.hypot(dx, dy); if (d > 2) continue; let n = 0, a = 0.42, f = 1.4; for (let o = 0; o < 7 && q.r / f > 1.5 * tx; o++, a *= 0.52, f *= 2.05) n += a * noise(dx * f, dy * f, 0.3, q.seed + o); const body = 1 - d + 0.36 * n; let v = body > 0 ? q.h * body ** 1.35 * (1 - 0.45 * Math.abs(n)) : body * 900; v = Math.max(v, -400); H = Math.max(H, v); } return H; }
void smooth;
