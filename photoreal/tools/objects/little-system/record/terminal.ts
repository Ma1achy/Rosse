import { PI } from './num.ts';
/** Falling speed of a ball in air, m/s: drag .47. */
export const terminal = (m: number, g: number, air: number, width: number) => Math.sqrt(8 * m * g / (.47 * air * PI * width * width));
