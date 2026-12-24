// From a place and a camera to a scene and its view. A view is named world-camera: limn-wide, tethra-dark ...
import { Scene, type V3 } from '../living-ground/kit.ts';
import { type Cam, type Opt, PLACES, type View, num } from './places.ts';
import { type Light, type Wild, wild } from './record.ts';
export const HERE = import.meta.dirname, airOf = (w: Wild): string => `${HERE}/out/${w.air0}.air`;
export const suns = (l: Light[]): number[] => l.flatMap(s => [s.az, s.el, s.teff, s.half, s.flux, s.seen === false ? 0 : 1]);
export const pixOf = (fov: number, size = 1920): number => 2 * Math.tan(fov * Math.PI / 360) / size;
export function view(name: string, o: Opt = {}): View {
  const [n, c0 = 'wide'] = name.split('-') as [string, string?], P = PLACES[n]; if (!P) throw new Error('no place ' + n); const c: Cam = P.cams[c0]!; if (!c) throw new Error(`no camera ${c0} at ${n}`); if (c0 === 'dark') o = { ...o, dark: '1' }; if (c0 === 'flood') o = { ...o, flood: '1' };
  const w = wild(P.world, { imaginedLife: o.bare === undefined, imaginedLand: true }), size = c.size ?? [1920, 1080], fov = num(o, 'fov', c.fov), cam = { ...c, az: num(o, 'az', c.az), el: num(o, 'el', c.el), fov, at: [num(o, 'x', c.at[0]), num(o, 'y', c.at[1]), num(o, 'up', c.at[2])] as [number, number, number] }, L = P.ground(w, o), z = cam.abs ?? Math.max(L.h(cam.at[0], cam.at[1], 0.1), 0) + cam.at[2], eye: V3 = [cam.at[0], cam.at[1], z], sc = new Scene(), pix = pixOf(fov, size[0]);
  const r = P.build(sc, w, { ...cam, eye, pix }, o), a = cam.az * Math.PI / 180, e = cam.el * Math.PI / 180, l = r.lights ?? w.lights; if (o.saz !== undefined || o.sel !== undefined) l[0] = { ...l[0]!, az: num(o, 'saz', l[0]!.az), el: num(o, 'sel', l[0]!.el) };
  return { scene: sc, view: { size, eye, look: [eye[0] + Math.cos(a) * Math.cos(e), eye[1] + Math.sin(a) * Math.cos(e), eye[2] + Math.sin(e)], fov, spp: 48, cloud: 0, even: 1, airfile: airOf(w), suns: suns(l), ...r.view } };
}
