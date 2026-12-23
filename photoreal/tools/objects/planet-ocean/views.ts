// The named pictures: a sea, a sky and a place to stand. Azimuths in degrees from local x; the wind blows toward `wind`.
import { type LiquidName } from './scene.ts';
import type { CloudLayer } from './sky.ts';
import type { Swell } from './spectrum.ts';
export interface ViewSpec { U: number; fetch?: number; hours?: number; depth?: number; liquid?: LiquidName; wind: number; swells?: Swell[]; film?: number; z: number; ride?: boolean; az: number; pitch: number; fov: number; sunEl: number; sunAz: number; layers?: CloudLayer[]; haze?: number; C?: number; silt?: number; t: number; seed: number; ev?: number; warm?: number; body?: string; pools?: { x: number; y: number; age: number; life: number; jump: number; reach: number }[]; storm?: boolean; W?: number; H?: number; mesh?: boolean; note: string }
const rad = Math.PI / 180, cu = (cover: number, o: Partial<CloudLayer> = {}): CloudLayer => ({ base: 900, top: 2100, cover, size: 1500, ext: 0.035, kind: 0, seed: 11, dx: 0, dy: 0, ...o }), sheet = (cover: number, o: Partial<CloudLayer> = {}): CloudLayer => ({ base: 700, top: 1500, cover, size: 2600, ext: 0.02, kind: 1, seed: 21, dx: 0, dy: 0, ...o }), ci = (cover: number): CloudLayer => ({ base: 8000, top: 9000, cover, size: 9000, ext: 0.0009, kind: 2, seed: 31, dx: 0, dy: 0 });
const far = (Hs: number, L: number, d: number): Swell => ({ Hs, L, dir: d * rad, spread: 0.14, width: 0.11 });
const calm = { U: 1.8, fetch: 3e4, wind: 60, swells: [far(0.45, 95, 200)], film: 1, layers: [cu(0.42, { base: 1100, top: 1900 }), ci(0.5)], sunEl: 38, C: 0.12, t: 40, seed: 5 };
const breeze = { U: 7, fetch: 3e5, wind: 200, swells: [far(0.8, 120, 150)], film: 0.4, layers: [cu(0.5), ci(0.4)], sunEl: 42, C: 0.1, t: 60, seed: 7 };
const gale = { U: 19, fetch: 6e5, hours: 30, wind: 175, swells: [far(2, 190, 140)], layers: [sheet(0.62, { base: 900, top: 2000 }), sheet(0.5, { base: 3500, top: 4300, size: 6000, ext: 0.004, seed: 23 })], sunEl: 24, haze: 2, C: 0.4, t: 80, seed: 9 };
const cane = { U: 42, fetch: 3e5, hours: 14, wind: 185, swells: [far(5, 280, 130)], layers: [sheet(0.95, { base: 400, top: 2400, ext: 0.014, size: 3400 })], sunEl: 35, haze: 9, C: 0.4, t: 120, seed: 13, storm: true };
export const VIEWS: Record<string, ViewSpec> = {
  'calm-boat': { ...calm, z: 2.4, ride: true, az: 20, pitch: -5, fov: 48, sunAz: 65, note: 'Light air, old swell' },
  'calm-cliff': { ...calm, z: 60, az: 20, pitch: -9, fov: 45, sunAz: 50, note: '' },
  'calm-plane': { ...calm, z: 2600, az: 20, pitch: -24, fov: 50, sunAz: 40, layers: [ci(0.5)], note: '' },
  'breeze-boat': { ...breeze, z: 3.2, ride: true, az: 20, pitch: -5, fov: 50, sunAz: 80, note: 'Fresh breeze' },
  'breeze-cliff': { ...breeze, z: 60, az: 20, pitch: -9, fov: 45, sunAz: 60, note: '' },
  'breeze-plane': { ...breeze, z: 1500, az: 20, pitch: -17, fov: 55, sunAz: 28, sunEl: 34, layers: [cu(0.45, { base: 2600, top: 3800, size: 2600 }), ci(0.4)], note: '' },
  'gale-boat': { ...gale, z: 5, ride: true, az: 5, pitch: -3, fov: 52, sunAz: 60, note: 'Gale' },
  'gale-cliff': { ...gale, z: 60, az: 5, pitch: -9, fov: 45, sunAz: 60, note: '' },
  'gale-plane': { ...gale, z: 700, az: 5, pitch: -17, fov: 55, sunAz: 40, note: '' },
  'hurricane-boat': { ...cane, z: 7, ride: true, az: 10, pitch: -2, fov: 55, sunAz: 60, note: 'Hurricane' },
  'hurricane-cliff': { ...cane, z: 60, az: 10, pitch: -10, fov: 48, sunAz: 60, note: '' },
  'hurricane-plane': { ...cane, z: 380, az: 10, pitch: -22, fov: 55, sunAz: 60, note: '' },
  'sunset': { U: 5.5, fetch: 2e5, wind: 150, swells: [far(0.9, 110, 185)], film: 0.5, layers: [ci(0.62), cu(0.36, { base: 1500, top: 2300 })], sunEl: 3.2, haze: 1.1, C: 0.1, t: 50, seed: 17, z: 6, az: 40, pitch: -4, fov: 40, sunAz: 42, note: 'Sunset glitter' },
  'strip': { ...breeze, z: 3000, az: 20, pitch: -89, fov: 60, sunAz: 28, sunEl: 34, layers: [], note: 'Straight down, for repeats' },
};
