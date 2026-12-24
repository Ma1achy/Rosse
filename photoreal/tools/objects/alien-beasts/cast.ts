// Puts animals of life-core into a scene: grown skins are kept on disk, detail follows size on screen, materials come from the form's own pigments.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { deserialize, serialize } from 'node:v8';
import { type Affine, Rand, Scene, type V3, cross, scale, unit } from '../living-ground/kit.ts';
import type { Form } from '../life-core/form.ts';
import type { Ask, Skel } from '../life-core/bones.ts';
import { stand } from '../life-core/bones.ts';
import { type Hull, hull } from '../life-core/body.ts';
import { flesh } from '../life-core/flesh.ts';
import { carry, coat, meshOf } from '../life-core/carry.ts';
import { pigment, tones } from '../life-core/paint.ts';
const core = import.meta.dirname + '/../life-core', dir = import.meta.dirname + '/out/grown'; mkdirSync(dir, { recursive: true });
const code = createHash('sha1'); for (const f of ['bones.ts', 'flesh.ts', 'body.ts', 'paint.ts']) code.update(readFileSync(`${core}/${f}`)); const tag = code.digest('hex'), mem = new Map<string, Hull>();
/** The grown skin of a form, made once. The key holds the numbers and the code that answers. */
export function grown(f: Form, seed: number, cell: number): Hull { const key = createHash('sha1').update(tag + JSON.stringify(f) + seed + '/' + cell.toFixed(6)).digest('hex').slice(0, 24); let h = mem.get(key); if (h) return h; const file = `${dir}/${key}`; if (existsSync(file)) { const o = deserialize(readFileSync(file)) as Hull; h = { ...o, body: flesh(f) }; } else { h = hull(f, seed, cell); const { body: _, ...o } = h; writeFileSync(`${file}.${process.pid}`, serialize(o)); renameSync(`${file}.${process.pid}`, file); } mem.set(key, h); return h; }
/** An animal: its form at real size. */
export interface Beast { f: Form; seed: number; size: number }
export function hides(sc: Scene, b: Beast, glow: V3 | null = null): number[] {
  const f = b.f, k = f.hide, t = tones(f), id = `${b.seed}/${b.size.toFixed(3)}/${k.dark.toFixed(3)}/${k.warm.toFixed(3)}/${k.gloss.toFixed(2)}`, thin = pigment(0.05 + 0.35 * k.dark, 0.25 + 0.6 * k.warm, 0.5 * k.cool, 0.6), R = new Rand(b.seed + 19); for (let i = 0; i < 4; i++) R.u(); const hue = f.face.iris, iris: V3 = hue < 0.3 ? [0.36, 0.19, 0.05] : hue < 0.5 ? [0.30, 0.26, 0.09] : hue < 0.7 ? [0.10, 0.18, 0.14] : hue < 0.85 ? [0.14, 0.078, 0.045] : [0.24, 0.075, 0.045];
  return [sc.material('hide ' + id, () => ({ kind: 9, refl: [1, 1, 1], rough: 0.6, f0: 0.03, nv: k.scale, spot: k.gloss, bump: 1, moss: b.size, lichen: 0.0016 })),
    sc.material('web ' + id, () => ({ kind: 12, vein: 1, refl: f.ways.bag ? thin : t.base.map((v, i) => 0.6 * v + 0.4 * t.sign[i]!) as V3, tran: [Math.min(0.5, thin[0] * 0.95 + 0.06), thin[1] * 0.62, thin[2] * 0.42], rough: 0.5, f0: 0.03, nv: k.scale, spot: k.gloss, bump: 0.6, moss: b.size, lichen: 0.001 })),
    sc.material('horn ' + id, () => ({ kind: 9, refl: [1, 1, 1], rough: 0.5, f0: 0.04, nv: k.scale * 0.5, spot: 0.75, bump: 0.8, moss: b.size, lichen: 0.001 })),
    sc.material('eye ' + id, () => ({ kind: 10, refl: iris, tran: iris.map((v, i) => Math.min(0.6, v * [1.5, 1.7, 1.2][i]!)) as V3, rough: 0.08, f0: 0.03, nv: f.face.pupil, spot: 0.5, vein: 1 })),
    sc.material('frond ' + id, () => ({ kind: 0, refl: pigment(0.42, 0.95, 0.75, 0.6, 0.5), tran: [0.085, 0.15, 0.018], rough: 0.55, f0: 0.035, vein: 2, nv: 5, spot: 0.35 })),
    sc.material('spark ' + id, () => ({ kind: 0, refl: [0.4, 0.42, 0.4], tran: [0.2, 0.2, 0.2], rough: 0.4, ...(glow ? { emit: glow, held: true } : {}) })), sc.material('hair', () => ({ kind: 11, refl: [1, 1, 1], rough: 0.4 })), sc.material('bag ' + id, () => ({ kind: 12, vein: 0, refl: [1, 1, 1], tran: [0.46, 0.40, 0.32], rough: 0.5, f0: 0.03, nv: k.scale, spot: 0.55, bump: 0.7, moss: b.size, lichen: 0.002 }))]; }
/** Matrix for a body at p that faces fwd with its back toward up. */
export const place = (p: V3, fwd: V3, s: number, up: V3 = [0, 0, 1]): Affine => { const y = unit(cross(up, fwd)), z = cross(fwd, y); return [fwd[0] * s, y[0] * s, z[0] * s, p[0], fwd[1] * s, y[1] * s, z[1] * s, p[1], fwd[2] * s, y[2] * s, z[2] * s, p[2]]; };
/** Cell of the skin for a body this many pixels long, and how many hairs. */
export const detail = (px: number): { cell: number; hairs: number } => ({ cell: px > 1000 ? 1 / 250 : px > 450 ? 1 / 190 : px > 200 ? 1 / 135 : px > 90 ? 1 / 85 : px > 40 ? 1 / 48 : 1 / 22, hairs: px > 900 ? 420000 : px > 420 ? 200000 : px > 160 ? 60000 : px > 70 ? 14000 : 0 });
export interface Shown { sk: Skel; tri: number; hairs: number }
/** Draws an animal in a pose. px: its length on screen. share: which part of the samples or which picture of a film sees it. */
export function show(sc: Scene, b: Beast, at: Affine, px: number, ask: Ask & { breath?: number; sway?: V3 } = {}, o: { share?: [number, number]; cell?: number; glow?: V3 | null; hairs?: number } = {}): Shown { const d = detail(px), H = grown(b.f, b.seed, o.cell ?? d.cell), sk = stand(b.f, ask), P = carry(H, sk, { breath: ask.breath, sway: ask.sway }), m = hides(sc, b, o.glow ?? null), M = meshOf(H, P, m), hair = coat(H, P, b.seed, o.hairs ?? d.hairs, 0.32 / px), parts: { mesh?: number; rods?: number; m: Affine }[] = [{ mesh: sc.add(M), m: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0] }]; if (hair) { sc.rods.push({ ...hair, mat: m[6]! }); parts.push({ rods: sc.rods.length - 1, m: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0] }); } sc.put(sc.object(parts), at, [1, 1, 1], o.share ?? [0, 1]); return { sk, tri: M.nt, hairs: hair?.n ?? 0 }; }
export { scale };
