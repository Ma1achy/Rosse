// How one cell is drawn at each size on screen. Four forms, chosen by its radius in pixels alone; neighbours overlap, and what one gains the other loses.
// mesh: triangles of shell.py at a level that keeps edges near `edge` pixels. ball: one quad, a sphere's own outline, relief read from the shell's normal map. speck: a point of the right area and light. crowd: share of cover only (mat.h, near.h, quarry.cpp).
import { smooth } from './num.ts';
export const EDGE = 4, FORMS = ['crowd', 'speck', 'ball', 'mesh'] as const;
/** Weights of the four forms at a radius of px pixels; `own` 0..1 from the cell's hash moves its changes a little, so no ring shows. */
export function forms(px: number, own = 0.5): [number, number, number, number] { const k = px * (0.85 + 0.3 * own), a = smooth(0.15, 0.4, k), b = smooth(1.2, 2.4, k), c = smooth(14, 24, k); return [1 - a, a * (1 - b), a * b * (1 - c), a * b * c]; }
/** Ball of 20 x 4^level triangles whose edges are about EDGE pixels long; a fraction: move the new corners from the middle of the old edges by the part after the point. */
export const level = (px: number): number => Math.min(8, Math.max(2, Math.log2(1.1 * px / EDGE)));
export const triangles = (px: number): number => 20 * 4 ** Math.ceil(level(px));
/** Most cells that can show as meshes on a screen: they hide each other, so the screen's area bounds them. */
export const mostMeshes = (w: number, h: number, px = 14): number => Math.ceil(w * h / (Math.PI * px * px));
