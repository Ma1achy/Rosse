// Every picture of the image branch.
import { type View } from './render.ts';
import { F, find, globe, heading, stand } from './views.ts';

export interface Sheet { view: () => View; exposure?: number; pct?: number; colour?: (light: Float32Array, n: number, rgb: Float32Array) => void; note: string }
export const SHEETS: Record<string, Sheet> = {
  'earth-globe': { view: () => globe('earth', 18, 60, 38, { clouds: true }), note: '' },
  'mars-globe': { view: () => globe('mars', 5, 245, 35), note: '' },
  'moon-globe': { view: () => globe('moon', 8, -35, 48), note: '' },
  'ice-globe': { view: () => globe('ice', 10, 20, 35), note: '' },
  'lava-globe': { view: () => globe('lava', 12, 100, 100), note: '' },
  'ocean-globe': { view: () => globe('ocean', 15, 40, 35, { clouds: true }), note: '' },
  'rock-globe': { view: () => globe('rock', 20, 60, 50), note: '' },
};
void F; void find; void heading; void stand;
