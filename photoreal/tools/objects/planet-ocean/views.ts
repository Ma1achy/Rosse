// The named pictures: a sea, a sky and a place to stand. Azimuths in degrees from local x; the wind blows toward `wind`.
import { type LiquidName } from './scene.ts';
import type { CloudLayer } from './sky.ts';
import type { Beach } from './surf.ts';
import type { Isle } from './isles.ts';
import type { Swell } from './spectrum.ts';
export interface ViewSpec { U: number; fetch?: number; hours?: number; depth?: number; liquid?: LiquidName; wind: number; swells?: Swell[]; film?: number; z: number; ride?: boolean; az: number; pitch: number; fov: number; sunEl: number; sunAz: number; layers?: CloudLayer[]; haze?: number; C?: number; silt?: number; t: number; seed: number; ev?: number; warm?: number; body?: string; pools?: { x: number; y: number; age: number; life: number; jump: number; reach: number }[]; storm?: boolean; spray?: number; /** wait for a trough */ low?: boolean; /** share of the white balance done */ wb?: number; weather?: boolean; /** a hurricane set by hand: place, radius of strongest wind, m, that wind, m/s */ vortex?: { x: number; y: number; rm: number; vm: number }; lonlat?: [number, number]; isles?: Isle[]; deck?: number; ice?: number; beach?: Omit<Beach, 'g' | 'seed'>; W?: number; H?: number; mesh?: boolean; note: string }
const rad = Math.PI / 180, cu = (cover: number, o: Partial<CloudLayer> = {}): CloudLayer => ({ base: 900, top: 2700, cover: cover - 0.05, size: 2300, ext: 0.03, kind: 0, seed: 11, dx: 0, dy: 0, ...o }), sheet = (cover: number, o: Partial<CloudLayer> = {}): CloudLayer => ({ base: 700, top: 1500, cover, size: 2600, ext: 0.02, kind: 1, seed: 21, dx: 0, dy: 0, ...o }), ci = (cover: number): CloudLayer => ({ base: 8000, top: 9000, cover, size: 9000, ext: 0.0009, kind: 2, seed: 31, dx: 0, dy: 0 });
const far = (Hs: number, L: number, d: number): Swell => ({ Hs, L, dir: d * rad, spread: 0.14, width: 0.11 });
const calm = { U: 0.9, fetch: 1e4, wind: 60, swells: [far(0.45, 95, 200)], film: 1, layers: [cu(0.42, { base: 1100, top: 1900 }), ci(0.5)], sunEl: 38, C: 0.12, t: 40, seed: 5 };
const breeze = { U: 7, fetch: 3e5, wind: 200, swells: [far(0.8, 120, 150)], film: 0.4, layers: [cu(0.5), ci(0.4)], sunEl: 42, C: 0.1, t: 60, seed: 7 };
const gale = { U: 21, fetch: 6e5, hours: 30, wind: 175, swells: [far(2, 190, 140)], layers: [cu(0.56, { base: 800, top: 2600, size: 3000, seed: 23 }), ci(0.45)], sunEl: 27, haze: 1.6, ev: 0.1, C: 0.4, t: 80, seed: 9 };
const cane = { U: 42, fetch: 3e5, hours: 14, wind: 185, swells: [far(5, 280, 130)], layers: [sheet(1.15, { base: 400, top: 2400, ext: 0.014, size: 3400 })], sunEl: 35, haze: 9, C: 0.4, t: 120, seed: 13, storm: true, spray: 1.8, ev: 0.35 };
export const VIEWS: Record<string, ViewSpec> = {
  'calm-boat': { ...calm, z: 2.4, ride: true, az: 20, pitch: -5, fov: 48, sunAz: 65, note: 'Light air, old swell' },
  'calm-cliff': { ...calm, z: 60, az: 20, pitch: -9, fov: 45, sunAz: 50, note: '' },
  'calm-plane': { ...calm, z: 2600, az: 20, pitch: -24, fov: 50, sunAz: 40, layers: [ci(0.5)], note: '' },
  'breeze-boat': { ...breeze, z: 3.2, ride: true, az: 20, pitch: -5, fov: 50, sunAz: 80, note: 'Fresh breeze' },
  'breeze-cliff': { ...breeze, z: 60, az: 20, pitch: -9, fov: 45, sunAz: 60, note: '' },
  'breeze-plane': { ...breeze, z: 1500, az: 20, pitch: -17, fov: 55, sunAz: 28, sunEl: 34, layers: [cu(0.45, { base: 2600, top: 3800, size: 2600 }), ci(0.4)], note: '' },
  'gale-boat': { ...gale, low: true, z: 4, ride: true, az: 5, pitch: -3, fov: 52, sunAz: 60, note: 'Gale' },
  'gale-cliff': { ...gale, z: 60, az: 5, pitch: -9, fov: 45, sunAz: 60, note: '' },
  'gale-plane': { ...gale, z: 700, az: 5, pitch: -17, fov: 55, sunAz: 40, note: '' },
  'hurricane-boat': { ...cane, low: true, z: 6, ride: true, az: 10, pitch: -2, fov: 55, sunAz: 60, note: 'Hurricane' },
  'hurricane-cliff': { ...cane, z: 60, az: 10, pitch: -10, fov: 48, sunAz: 60, note: '' },
  'hurricane-plane': { ...cane, z: 380, az: 10, pitch: -22, fov: 55, sunAz: 60, note: '' },
  'sunset': { U: 5.5, fetch: 2e5, wind: 150, swells: [far(0.9, 110, 185)], film: 0.5, layers: [ci(0.42), cu(0.27, { base: 1500, top: 2700, seed: 14 })], sunEl: 3.4, wb: 0.2, warm: 1.12, haze: 1.1, C: 0.1, t: 50, seed: 17, z: 6, az: 40, pitch: -4, fov: 40, sunAz: 42, note: 'Sunset glitter' },
  'surf': { U: 4, fetch: 2e4, wind: 250, swells: [], layers: [cu(0.36, { base: 1300, top: 2100 }), ci(0.4)], sunEl: 33, sunAz: 100, C: 0.5, silt: 0.6, t: 47, seed: 21, z: 8, az: 12, pitch: -6, fov: 45, beach: { at: 10, out: 70 * rad, slope: 0.026, H: 1.7, T: 10.5, ang: 0.28 }, note: 'Surf beach' },
  'gust-front': { U: 2.4, fetch: 4e4, wind: 200, swells: [far(0.5, 100, 170)], film: 0.7, layers: [ci(0.35)], sunEl: 40, sunAz: 62, C: 0.12, t: 60, seed: 23, z: 180, az: 20, pitch: -9, fov: 55, pools: [{ x: 9600, y: 3500, age: 2600, life: 6000, jump: 11, reach: 14000 }], note: 'Gust front coming' },
  'cross': { U: 9.5, fetch: 1.5e5, hours: 8, wind: 255, swells: [far(3.2, 230, 160)], layers: [cu(0.42), ci(0.5)], sunEl: 27, sunAz: 65, C: 0.15, t: 70, seed: 25, z: 40, az: 10, pitch: -8, fov: 50, note: 'Swell crossing wind sea' },
  'titan': { body: 'titan', liquid: 'methane', U: 1.15, fetch: 2e5, hours: 400, wind: 170, sunEl: 32, sunAz: 40, C: 0.1, wb: 0.25, t: 60, seed: 27, z: 3, ride: true, az: 10, pitch: -5, fov: 50, note: 'Methane sea on Titan (theoretical)' },
  'orbit': { U: 6.5, wind: 255, film: 1, weather: true, lonlat: [-60, 15], sunEl: 33, sunAz: 27, C: 0.08, t: 0, seed: 29, z: 4e5, az: 32, pitch: -46, fov: 21, isles: [{ x: 3.1e5, y: 2.0e5, r: 2.1e4, h: 1500, seed: 3 }, { x: 3.55e5, y: 1.62e5, r: 1.2e4, h: 1100, seed: 9 }, { x: 2.8e5, y: 2.45e5, r: 9e3, h: 700, seed: 15 }], deck: 0.02, ev: -0.5, note: 'Sun glitter from orbit, wind shadows behind islands' },
  'ice': { U: 3, fetch: 3e3, wind: 200, swells: [far(0.35, 140, 160)], film: 0.4, layers: [ci(0.45)], sunEl: 11, sunAz: 55, wb: 0.65, C: 0.5, t: 30, seed: 31, z: 22, az: 10, pitch: -9, fov: 50, ice: 0.72, note: 'Broken pack ice' },
  'calm-orbit': { U: 2.2, wind: 60, fetch: 1e5, swells: [far(0.5, 100, 200)], film: 1, sunEl: 36, sunAz: 24, C: 0.1, t: 0, seed: 41, z: 4e5, az: 32, pitch: -46, fov: 21, deck: -0.1, note: 'Light air from orbit' },
  'gale-orbit': { U: 20, wind: 175, sunEl: 36, sunAz: 24, C: 0.3, t: 0, seed: 43, z: 4e5, az: 32, pitch: -46, fov: 21, deck: 0.3, note: 'Gale from orbit' },
  'hurricane-orbit': { U: 30, wind: 185, weather: true, lonlat: [-60, 18], vortex: { x: 4.2e5, y: 2.4e5, rm: 3e4, vm: 58 }, sunEl: 40, sunAz: 26, C: 0.3, t: 0, seed: 45, z: 4e5, az: 30, pitch: -42, fov: 42, note: 'The sea under a hurricane, cloud taken away' },
  'strip': { ...breeze, z: 3000, az: 20, pitch: -89, fov: 60, sunAz: 28, sunEl: 34, layers: [], note: 'Straight down, for repeats' },
};
