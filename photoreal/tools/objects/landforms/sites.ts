// Every named picture: a ground and a camera.
import { type Kind } from '../planet-surfaces/worlds.ts';
import { type Cam, type Ground } from './scene.ts';
import { SandSea } from './dunes.ts';
export interface Site { world: Kind; ground: () => Ground; cam: Cam | ((g: Ground) => Cam); note: string; exposure?: number; pct?: number }
const memo = new Map<string, Ground>(); const once = (k: string, f: () => Ground) => () => { let g = memo.get(k); if (!g) memo.set(k, g = f()); return g; };
const gold = { sand: [['sand', 1], ['redRock', 0.22]] as any, floor: [['gravel', 1], ['soil', 0.45]] as any }, namib = { sand: [['sand', 1], ['redRock', 0.55]] as any, floor: [['limestone', 1], ['soil', 0.35]] as any };
const trans = once('trans', () => new SandSea({ regime: 'transverse', ...gold })), barchan = once('barchan', () => new SandSea({ regime: 'barchan', ...gold })), linear = once('linear', () => new SandSea({ regime: 'linear', size: 2, ...namib })), star = once('star', () => new SandSea({ regime: 'star', size: 3, ...namib }));
const mars = once('mars', () => new SandSea({ regime: 'barchan', size: 1.6, turn: 25, sand: [['marsSand', 1], ['marsDust', 0.08]], floor: [['marsRock', 1], ['marsDust', 0.7]], ripple: 2.6, soil: true, seed: 9 }));
/** The highest ground in a window, and a camera set `back` metres from it on the side `from` (azimuth), looking at it. */
export function facing(g: Ground, w: { x: number; y: number; r: number }, from: number, back: number, up: number, o: { fov: number; sunAz: number; sunEl: number; el?: number; aim?: number }): Cam {
  let b = -1e9, X = w.x, Y = w.y; const s = w.r / 60; for (let y = w.y - w.r; y <= w.y + w.r; y += s) for (let x = w.x - w.r; x <= w.x + w.r; x += s) { const h = g.height(x, y, 2 * s); if (h > b) { b = h; X = x; Y = y; } }
  const a = from * Math.PI / 180, x = X + back * Math.sin(a), y = Y + back * Math.cos(a), h = g.height(x, y, 0.3); return { x, y, up, az: from + 180 + (o.aim ?? 0), el: o.el ?? Math.atan2(b * 0.6 - h - up, back) * 180 / Math.PI, fov: o.fov, sunAz: o.sunAz, sunEl: o.sunEl };
}
const para = once('para', () => new SandSea({ regime: 'parabolic', ...gold, floor: [['soil', 1]], green: [['dryGrass', 1], ['forest', 0.35]] }));
export const SITES: Record<string, Site> = {
  'dunes-transverse-air': { world: 'earth', ground: trans, cam: { x: 1500, y: 300, up: 120, az: 318, el: -11, fov: 50, sunAz: 238, sunEl: 17 }, note: '' },
  'dunes-barchan-one': { world: 'earth', ground: barchan, cam: g => facing(g, { x: 600, y: 600, r: 400 }, 65, 230, 38, { fov: 50, sunAz: 140, sunEl: 24 }), note: '' },
  'dunes-star-ground': { world: 'earth', ground: star, cam: g => facing(g, { x: 2500, y: 2500, r: 1500 }, 215, 620, 1.8, { fov: 58, sunAz: 120, sunEl: 17, el: 6 }), note: '' },
  'dunes-parabolic-air': { world: 'earth', ground: para, cam: g => facing(g, { x: 1000, y: 1000, r: 600 }, 235, 560, 210, { fov: 52, sunAz: 330, sunEl: 26 }), note: '' },
  'dunes-mars': { world: 'mars', ground: mars, cam: g => facing(g, { x: 900, y: 900, r: 600 }, 60, 300, 30, { fov: 55, sunAz: 330, sunEl: 22 }), note: '' },
  'dunes-transverse-ground': { world: 'earth', ground: trans, cam: { x: 420, y: 300, up: 1.7, az: 20, el: -3, fov: 55, sunAz: 285, sunEl: 17 }, note: '' },
  'dunes-barchan-air': { world: 'earth', ground: barchan, cam: g => facing(g, { x: 600, y: 600, r: 400 }, 110, 520, 230, { fov: 50, sunAz: 330, sunEl: 22 }), note: '' },
  'dunes-linear-air': { world: 'earth', ground: linear, cam: { x: 300, y: 200, up: 500, az: 70, el: -14, fov: 50, sunAz: 170, sunEl: 20 }, note: '' },
  'dunes-star-air': { world: 'earth', ground: star, cam: { x: 300, y: 200, up: 500, az: 30, el: -10, fov: 45, sunAz: 110, sunEl: 17 }, note: '' },
};
