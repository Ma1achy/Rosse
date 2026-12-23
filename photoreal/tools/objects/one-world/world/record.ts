// The one record every part reads. A shot file is plain `key=value` lines (# starts a remark), later lines win, `use=FILE` takes in another file.
// Units: SI (m, s, W, K, rad only inside code; angles in the file in degrees). Directions are in the turning body frame, +z = spin axis,
// longitude from +x toward +y: the frame of planet-surfaces, planet-clouds and planet-wind alike. Light: W m-2 sr-1 um-1 at planet-air's 16 wavelengths,
// pictures in cd/m2. Local places: x east, y north, metres from the site, equal distances outward (the pages of planet-clouds).
import { existsSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { type V3, unit } from '../../planet-surfaces/core.ts';
import { WORLDS, type Kind, type World } from '../../planet-surfaces/worlds.ts';
export type Rec = Record<string, string>;
export function readRec(file: string, o: Rec = {}): Rec {
  for (const l of readFileSync(file, 'utf8').split('\n')) { const q = l.split('#')[0]!.trim(), i = q.indexOf('='); if (i < 0) continue; const k = q.slice(0, i).trim(), v = q.slice(i + 1).trim(); if (k === 'use') readRec(resolve(dirname(file), v), o); else o[k] = v.replace('$W', process.env.W ?? 'work'); }
  return o;
}
export const num = (r: Rec, k: string, d = NaN): number => { const v = r[k] === undefined ? d : +r[k]!; if (Number.isNaN(v)) throw new Error(`record lacks ${k}`); return v; };
/** Planet radius: planet-clouds works on 6371 km, the land on its World; both take it from here. */
export function worldOf(r: Rec): World { const k = (r.land ?? 'earth') as Kind; const seed = num(r, 'seed', WORLDS[k].seed); return { ...WORLDS[k], seed, name: seed === WORLDS[k].seed ? WORLDS[k].name : `${WORLDS[k].name} ${seed}`, R: num(r, 'R', WORLDS[k].R) }; }
const D = Math.PI / 180;
export const lonlat = (lo: number, la: number): V3 => [Math.cos(la * D) * Math.cos(lo * D), Math.cos(la * D) * Math.sin(lo * D), Math.sin(la * D)];
/** East and north, as planet-clouds has them. */
export function eastNorth(d: V3): [V3, V3] { const r = Math.max(Math.hypot(d[0], d[1]), 1e-9), e: V3 = [-d[1] / r, d[0] / r, 0]; return [e, [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]]; }
/** Direction of the local place x, y m about c. */
export function place(c: V3, e: V3, n: V3, R: number, x: number, y: number): V3 { const l = Math.hypot(x, y) / R, k = l < 1e-12 ? 1 : Math.sin(l) / l, q = Math.cos(l); return unit([0, 1, 2].map(i => c[i]! * q + (e[i]! * x + n[i]! * y) / R * k) as V3); }
void existsSync;
