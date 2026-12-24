/** Walks through whatever can be pressed on a page with up, down, left, right, accept and back: for the camera's menu, and for every other panel. */
import type { ActionId } from './actions';

const WHAT = 'button:not([disabled]),a[href],input:not([disabled]):not([type=hidden]),select:not([disabled]),summary,[tabindex="0"]';
const seen = (e: Element) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
export const stops = (root: Element) => [...root.querySelectorAll<HTMLElement>(WHAT)].filter(e => e.tabIndex >= 0 && seen(e));
/** The next stop in a direction: up and down to the nearest line and there to the nearest place, left and right within the line. */
export function next<T>(all: readonly { it: T; x: number; y: number; w: number; h: number }[], from: { x: number; y: number; w: number; h: number }, way: 'up' | 'down' | 'left' | 'right'): T | undefined {
  const mid = (b: { y: number; h: number }) => b.y + b.h / 2, line = (b: { y: number; h: number }) => Math.abs(mid(b) - mid(from)) < Math.min(from.h, b.h) / 2, cx = (b: { x: number; w: number }) => b.x + b.w / 2;
  if (way === 'left' || way === 'right') { const s = way === 'left' ? -1 : 1, l = all.filter(b => line(b) && s * (cx(b) - cx(from)) > 1).sort((a, b) => s * (cx(a) - cx(b))); return l[0]?.it; }
  const s = way === 'up' ? -1 : 1, l = all.filter(b => !line(b) && s * (mid(b) - mid(from)) > 1); if (!l.length) return undefined;
  const near = Math.min(...l.map(b => s * (mid(b) - mid(from)))), row = l.filter(b => s * (mid(b) - mid(from)) < near + Math.max(6, b.h / 2));
  return row.sort((a, b) => Math.abs(a.x - from.x) - Math.abs(b.x - from.x))[0]!.it;
}
export function focus(e: HTMLElement | undefined): void { e?.focus({ preventScroll: true }); e?.scrollIntoView({ block: 'nearest' }); }
/** Does what an action means inside `root`. False: nothing here for it. */
export function walk(root: Element, id: ActionId): boolean {
  const way = ({ menuup: 'up', menudown: 'down', menuleft: 'left', menuright: 'right' } as Partial<Record<ActionId, 'up' | 'down' | 'left' | 'right'>>)[id], here = document.activeElement instanceof HTMLElement && root.contains(document.activeElement) ? document.activeElement : undefined;
  if (id === 'accept') { if (!here) return false; if (here instanceof HTMLSelectElement) here.showPicker?.(); else here.click(); return true; }
  if (!way) return false;
  if (here && (way === 'left' || way === 'right')) {
    const up = way === 'right';
    if (here instanceof HTMLInputElement && here.type === 'range') { if (up) here.stepUp(Math.max(1, Math.round(steps(here) / 40))); else here.stepDown(Math.max(1, Math.round(steps(here) / 40))); here.dispatchEvent(new Event('input', { bubbles: true })); here.dispatchEvent(new Event('change', { bubbles: true })); return true; }
    if (here instanceof HTMLSelectElement) { const n = here.selectedIndex + (up ? 1 : -1); if (n >= 0 && n < here.options.length) { here.selectedIndex = n; here.dispatchEvent(new Event('change', { bubbles: true })); } return true; }
  }
  const all = stops(root); if (!all.length) return false;
  if (!here) { focus(all[0]); return true; }
  const box = (e: HTMLElement) => { const r = e.getBoundingClientRect(); return { it: e, x: r.x, y: r.y, w: r.width, h: r.height }; }, to = next(all.filter(e => e !== here).map(box), box(here), way);
  if (to) focus(to); return !!to;
}
const steps = (r: HTMLInputElement) => (Number(r.max || 100) - Number(r.min || 0)) / (Number(r.step) || 1);
