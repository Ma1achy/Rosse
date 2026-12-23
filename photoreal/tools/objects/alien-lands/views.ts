// The pictures of this job. Each view is a world, a place and a camera.
import { Scene, type V3, sat } from '../living-ground/kit.ts';
import { scene } from '../living-ground/scenes.ts';
import { planet } from '../living-ground/sites.ts';
import { clouds, eyeOf, flora, settle } from './isle.ts';
import { isles } from './islands.ts';
import { type World, climate, world } from './world.ts';
import { type Site, wood } from '../living-ground/place.ts';
export interface View { scene: Scene; view: Record<string, number | number[]> }
export const VIEWS: Record<string, (o: Record<string, string>) => View | Promise<View>> = {};
const num = (o: Record<string, string>, k: string, d: number) => o[k] === undefined ? d : +o[k]!;
/** One piece alone, for judging form. */
VIEWS.isle = async o => { const w = world('holm', { imaginedLand: true, imaginedLife: o.bare === undefined }), F = flora(w), I = isles(w, -6000, -6000, 6000, 6000, 40), i = { ...I[num(o, 'n', 6)]!, c: [0, 0, 700] as V3 }, eye: V3 = [0.4 * i.R, -3.6 * i.R, 700 - 0.5 * i.T], look: V3 = [0, 0, 700 - 0.25 * i.T], sc = new Scene(); console.log('R', i.R.toFixed(0), 'T', i.T.toFixed(0)); const m = await settle(sc, [i], { w, F, eye: eyeOf(eye, look, 50, 1600) }); console.log('trees', m[0]!.trees, 'falls', m[0]!.falls.length); return { scene: sc, view: { size: [1600, 1000], eye, look, fov: 50, sun: [235, 38], spp: 32, cloud: 0.2, haze: 0.05 } }; };
/** The land of a world from its own maps, wooded with its own kinds. */
const under = (w: World, lon = 0, wetter = 0.18): Site => { const p = planet({ lon, lat: 0, find: true, seed: 21 }); return { ...p, cover: 0.93, at(x, y) { const s = p.at(x, y); return { ...s, T: w.T - 0.0065 * s.z, wet: sat(s.wet + wetter) }; } }; }, holm = (o: Record<string, string> = {}) => world('holm', { imaginedLand: o.plain === undefined, imaginedLife: o.plain === undefined });
/** Trees of a wide view: only ground in the cone, only classes that a pixel can show. */
const far = (S: Site, kinds: string[], eye: V3, az: number, fov: number, R: number, least: number) => { const a = az * Math.PI / 180, c = Math.cos(a), q = Math.sin(a), k = Math.tan(fov * Math.PI / 360 * 1.15); return wood(S, kinds, eye[0] - R, eye[1] - R, eye[0] + R, eye[1] + R, { about: [eye[0], eye[1], 30], least, seen: (x, y) => { const u = (x - eye[0]) * c + (y - eye[1]) * q, v = Math.abs((y - eye[1]) * c - (x - eye[0]) * q); return u > -60 && v < 70 + u * k && u * u + v * v < R * R; } }); };
/** Dawn from a far hill: the belt marches away, fog lies in the valleys, the low sun picks out the walls. */
VIEWS.dawn = async o => { const w = holm(), F = flora(w), size = 1920, fov = 46, eye: V3 = [num(o, 'x', 0), num(o, 'y', -2600), num(o, 'z', 420)], az = num(o, 'az', 78), el = num(o, 'el', 7.5), a = az * Math.PI / 180, look: V3 = [eye[0] + 1000 * Math.cos(a), eye[1] + 1000 * Math.sin(a), eye[2] + 1000 * Math.tan(el * Math.PI / 180)], E = eyeOf(eye, look, fov, size, num(o, 'err', 1)), I = isles(w, -9000, -4000, 9000, 14000, 14);
  const S = under(w), kinds = F.trees.slice(0, 4), stems = far(S, kinds, eye, az, fov, 2600, 6);
  const r = scene({ site: S, stems, trees: kinds, herbs: [], eye: [eye[0], eye[1]], at: eye, high: 200, to: [az, el], reach: 2600, herb: 0, fov, near: [1, 60, 240, 700], stones: 0, litter: 0, look: { star: F.star }, place: { g: F.g }, view: { size: [size, 1080], eye, look, fov, sun: [num(o, 'sun', 128), num(o, 'sunel', 9)], haze: 0.07, thick: 1.15, cloud: 0.32, spp: 48, stops: -0.75 } });
  const m = await settle(r.scene, I, { w, F, eye: E, wind: [3, 1.5] }); clouds(r.scene, m.map(x => x.i).filter(i => i.R > 90).slice(0, 26), 3, 0.8, [3, 1.5]); r.scene.fog.push({ kind: 2, c: [0, 4000, 60], r: [9000, 9000, 170], dens: 0.003, size: 900, seed: 4 }); console.log('pieces', m.length, 'of', I.length, 'trees up there', m.reduce((q, x) => q + x.trees, 0)); return { scene: r.scene, view: r.view }; };
void climate;
