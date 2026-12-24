// What a picture asks of the machine, as counts at 3024 x 1890, never as time: node cost.ts view[,view]
// Things on screen: triangles as sent (every seen copy at the level it was given), copies, shapes kept once and their size (16 bytes a corner, 6 a triangle: PRIOR).
import { closeSync, openSync, readSync, statSync } from 'node:fs';
import type { Scene } from '../living-ground/kit.ts';
import { keepIn } from '../living-ground/store.ts';
import { HERE, view } from './views.ts';
export const W = 3024, H = 1890;
type V = Record<string, unknown>;
export function count(sc: Scene, v: V): Record<string, number> {
  const e = v.eye as number[], l = v.look as number[], f = l.map((x, i) => x - e[i]!), n = Math.hypot(...f), d = f.map(x => x / n), half = Math.atan(Math.tan((v.fov as number) * Math.PI / 360) * Math.hypot(1, H / W)), used = new Set<number>(); let copies = 0, parts = 0, tris = 0;
  const box = sc.mesh.map(m => { let r = 0; const p = m.p.a, k = Math.max(1, Math.floor(m.nv / 500)); for (let i = 0; i < m.nv; i += k) r = Math.max(r, Math.hypot(p[3 * i]!, p[3 * i + 1]!, p[3 * i + 2]!)); return r; });
  sc.instances((o, m) => { const s = Math.hypot(m[0]!, m[4]!, m[8]!); let any = false; for (const p of sc.obj[o]!) { if (p.mesh === undefined) continue; const at = [0, 1, 2].map(i => m[4 * i]! * p.m[3]! + m[4 * i + 1]! * p.m[7]! + m[4 * i + 2]! * p.m[11]! + m[4 * i + 3]! - e[i]!), r = Math.hypot(...at), b = s * box[p.mesh]! * Math.hypot(p.m[0]!, p.m[4]!, p.m[8]!); if (r > b * 1.05 && Math.acos(Math.max(-1, Math.min(1, at.reduce((q, x, i) => q + x * d[i]!, 0) / r))) - Math.asin(Math.min(1, b / r)) > half) continue; any = true; parts++; tris += sc.mesh[p.mesh]!.nt; used.add(p.mesh); } if (any) copies++; });
  let mem = 0; for (const i of used) mem += sc.mesh[i]!.nv * 16 + sc.mesh[i]!.nt * 6; return { copies, 'triangles M': +(tris / 1e6).toFixed(1), 'triangles a pixel': +(tris / (W * H)).toFixed(1), shapes: used.size, 'shapes MB': +(mem / 1e6).toFixed(0), lamps: sc.lamps.length };
}
/** Reads and steps a pixel that the methods ask, from their own tables: air is one read of a table of the sky and one of the air between (froxels), after planet-air; from orbit the walk through the air is eight steps of four reads each. */
export function look(v: V): Record<string, number | string> { const e = v.eye as number[], high = String(v.deck ?? '').includes('cover') || !!v.plate === false && e[2]! > 12000, deck = v.deck ? String(v.deck).split(' ') : null, size = (p: string) => { try { return statSync(p).size; } catch { return 0; } }; const air = high ? 32 : v.plate ? 1 : 2, cloud = deck ? (high ? 26 : 24) : 0; return { 'air reads': air, 'suns lit': Math.max(0, ((v.suns as number[] | undefined)?.length ?? 0) / 6), 'cloud steps': cloud, 'cloud reads': cloud * (deck && deck.length > 10 ? 2 : 1), 'plate MB': +((['plate', 'pano', 'disc'] as const).reduce((s, k) => s + (v[k] ? size(String(v[k]).split(' ')[0]!) : 0), 0) / 1e6).toFixed(1) }; }
/** Bytes of the air tables of a world. */
export const tables = (name: string): number => { try { const f = openSync(`${HERE}/out/${name}.air`, 'r'), b = Buffer.alloc(8); readSync(f, b, 0, 8, 0); closeSync(f); return statSync(`${HERE}/out/${name}.air`).size; } catch { return 0; } };
if (process.argv[1]?.endsWith('cost.ts')) { keepIn(HERE + '/out/grown'); for (const name of process.argv[2]!.split(',')) { const say = console.log; console.log = () => {}; const r = view(name, name.endsWith('-orbit') ? {} : { size: `${W}x${H}` }), c = count(r.scene, r.view); console.log = say; console.log(JSON.stringify({ view: name, ...c, ...look(r.view), 'air MB': +(tables(name.split('-')[0]!) / 1e6).toFixed(2) })); } }
