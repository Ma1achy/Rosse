// The wind over a place as numbers: node wind.ts OUT.f32 [mean=5 seed=5 start=0 seconds=12 size=240 cell=6 rough=0.5 x=0 y=0]
// It is the very Breeze that ../living-ground/sway.ts bends trees and grass with, which is ../planet-wind's shared field; nothing is added here.
import { writeFileSync } from 'node:fs';
import { Breeze } from '../living-ground/sway.ts';
const o = Object.fromEntries(process.argv.slice(3).map(x => x.split('='))) as Record<string, string>, g = (k: string, d: number) => +(o[k] ?? d);
export const breeze = (g: (k: string, d: number) => number) => new Breeze({ mean: g('mean', 5), seed: g('seed', 5), size: g('size', 240), cell: g('cell', 6), rough: g('rough', 0.5), centre: [g('x', 0), g('y', 0)] });
const b = breeze(g), n = Math.round(g('size', 240) / g('cell', 6)) + 1, dt = 0.25, k = Math.round(g('seconds', 12) / dt) + 1, t0 = g('start', 0), out = new Float32Array(10 + 2 * n * n * k); b.at(0, 0, 0); out.set([n, k, g('cell', 6), dt, t0, g('x', 0), g('y', 0), b.mean[0], b.mean[1], b.left]);
for (let q = 0, p = 10; q < k; q++) for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const v = b.at(g('x', 0) + (i - (n - 1) / 2) * g('cell', 6), g('y', 0) + (j - (n - 1) / 2) * g('cell', 6), t0 + q * dt); out[p++] = v[0]; out[p++] = v[1]; }
writeFileSync(process.argv[2]!, Buffer.from(out.buffer)); console.log(`mean ${Math.hypot(b.mean[0], b.mean[1]).toFixed(1)} m/s toward ${(Math.atan2(b.mean[1], b.mean[0]) * 57.3).toFixed(0)} degrees, finer gusts ${b.left.toFixed(2)}`);
