// The visible print: the place's name, its short code and a code for machines, in hard pixels, below the
// picture or in a corner of it. Off unless the person asks for it. Works on plain arrays, in a worker too.
import { letters } from './font';
import { link, shortHash } from './link';
import { qr, type Matrix } from './qr';
import { shortCode, spaced, type ShortPlace } from './short';
import { strip } from './strip';

export interface Picture { w: number; h: number; /** RGBA, 8 bits each. */ data: Uint8ClampedArray }
type Ink = readonly [number, number, number];
const AMBER: Ink = [255, 158, 26], WHITE: Ink = [240, 240, 236], BLACK: Ink = [8, 8, 9], DIM: Ink = [166, 96, 18], GREEN: Ink = [158, 171, 138], SLATE: Ink = [28, 34, 26];
export const DESIGNS = {
  edge: 'Black strip below, amber, dots at the right', 'edge-white': 'The same in white', wide: 'Black strip below, dots over the whole width', stamp: 'Amber on the picture, lower right, no ground',
  plate: 'Amber on a small black plate, lower right', corner: 'White on the picture with a dark edge, lower left', lcd: 'Grey-green strip below, dark dots', qr: 'Amber QR code over a black plate, lower right',
} as const;
export type Design = keyof typeof DESIGNS;
/** The ones worth offering, best first: a strip in two colours, one for the hardest treatment, one that a phone's camera can follow. */
export const OFFERED: readonly Design[] = ['edge', 'edge-white', 'wide', 'qr'];

class Page {
  constructor(readonly p: Picture) {}
  box(x: number, y: number, w: number, h: number, c: Ink): void {
    const { p } = this, x1 = Math.min(p.w, x + w), y1 = Math.min(p.h, y + h);
    for (let j = Math.max(0, y); j < y1; j++) for (let i = Math.max(0, x); i < x1; i++) { const k = 4 * (j * p.w + i); p.data[k] = c[0]; p.data[k + 1] = c[1]; p.data[k + 2] = c[2]; p.data[k + 3] = 255; }
  }
  text(s: string, x: number, y: number, u: number, c: Ink): number { return letters(s, (i, j) => this.box(x + i * u, y + j * u, u, u, c)) * u; }
  /** Dots keep a hair of ground between them where there is room for one; the square targets stay whole. */
  dots(m: Matrix & { width?: number; height?: number }, x: number, y: number, u: number, c: Ink, gap = u >= 12 ? Math.round(u / 9) : 0): void {
    const w = m.width ?? m.size, h = m.height ?? m.size;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (m.dark[j * w + i]) { const e = i < 7 || i >= w - 7 ? 0 : gap; this.box(x + i * u, y + j * u, u - e, u - e, c); }
  }
}
const wide = (s: string) => letters(s, () => { /* only its width */ });
function grown(p: Picture, extra: number): Page {
  const data = new Uint8ClampedArray(4 * p.w * (p.h + extra));
  data.set(p.data.subarray(0, 4 * p.w * p.h));
  return new Page({ w: p.w, h: p.h + extra, data });
}
const cut = (s: string, room: number) => { let t = s; while (t && wide(t) > room) t = [...t].slice(0, -1).join('').trimEnd(); return t; };

/** A code in lines of whole groups, each at most `room` letter pixels wide. */
function broken(code: string, room: number): string[] {
  const per = Math.max(1, Math.floor((room + 7) / 30));
  return code.split('-').reduce<string[]>((a, g, i) => { if (i % per) a[a.length - 1] += '-' + g; else a.push(g); return a; }, []);
}
/** A new picture with the print. `base` is the page's address, needed by the QR design alone. */
export function print(p: Picture, o: { design: Design; name: string; short: ShortPlace; base?: string }): Picture {
  const { design, name } = o, code = spaced(shortCode(o.short)), dots = strip(o.short), W = p.w, short = Math.min(W, p.h * 1.6);
  if (design === 'edge' || design === 'edge-white' || design === 'lcd') {
    // One pixel of the letters is h. The dots come first and take up to 45 % of the width; a long code is broken into lines.
    const h = Math.max(1, Math.floor(W / 440)), pad = 4 * h, u = Math.max(1, Math.min(3 * h, Math.floor(0.45 * W / dots.width))), x = W - 2 * pad - dots.width * u, room = Math.floor((x - 4 * pad) / h);
    const lines = broken(code, room), words = (lines.length + 1) * 9 * h - 2 * h, high = Math.max(words, 7 * u), tall = high + 2 * pad, page = grown(p, tall), y = p.h + pad + ((high - words) >> 1);
    const [ground, ink, faint] = design === 'edge' ? [BLACK, AMBER, DIM] : design === 'lcd' ? [GREEN, SLATE, SLATE] : [BLACK, WHITE, [150, 150, 146] as Ink];
    page.box(0, p.h, W, tall, ground);
    page.text(cut(name, room), 2 * pad, y, h, ink);
    lines.forEach((s, i) => page.text(s, 2 * pad, y + (9 + 9 * i) * h, h, faint));
    page.dots(dots, x, p.h + pad + ((high - 7 * u) >> 1), u, ink);
    return page.p;
  }
  if (design === 'wide') {
    const u = Math.max(1, Math.floor(W / (dots.width + 4))), h = Math.max(1, Math.round(W / 560)), tall = 9 * u + 11 * h, page = grown(p, tall), x = Math.floor((W - dots.width * u) / 2);
    page.box(0, p.h, W, tall, BLACK);
    page.dots(dots, x, p.h + u, u, AMBER);
    page.text(code, W - x - wide(code) * h, p.h + 8 * u + 2 * h + Math.round(u / 2), h, DIM);
    page.text(cut(name, (W - 2 * x) / h - wide(code) - 12), x, p.h + 8 * u + 2 * h + Math.round(u / 2), h, AMBER);
    return page.p;
  }
  const page = grown(p, 0);
  if (design === 'qr') {
    const m = qr(link(o.base ?? 'https://example.github.io/Rosse/', shortHash(o.short)), 'M'), u = Math.max(2, Math.floor(short / 300)), h = Math.max(1, Math.round(u / 2)), side = (m.size + 8) * u, lines = broken(code, m.size * u / h);
    const tall = side + 14 * h + lines.length * 9 * h, x = W - side - 6 * u, y = p.h - tall - 6 * u;
    page.box(x, y, side, tall, BLACK);
    page.box(x, y, side, side, AMBER);                 // dark on bright, as phone readers want it
    page.dots(m, x + 4 * u, y + 4 * u, u, BLACK, 0);
    page.text(cut(name, m.size * u / h), x + 4 * u, y + side + 4 * h, h, AMBER);
    lines.forEach((s, i) => page.text(s, x + 4 * u, y + side + (13 + 9 * i) * h, h, DIM));
    return page.p;
  }
  const h = Math.max(1, Math.round(short / 560)), u = 2 * h, w = Math.max(dots.width * u, wide(code) * h), left = design === 'corner' ? 8 * u : W - w - 8 * u, top = p.h - 16 * h - 14 * h - 8 * u;
  const draw = (dx: number, dy: number, a: Ink, b: Ink) => {
    page.text(cut(name, w / h), left + dx, top + dy, h, a); page.dots(dots, left + dx, top + 10 * h + dy, u, a, 0); page.text(code, left + dx, top + 26 * h + dy, h, b);
  };
  if (design === 'plate') { page.box(left - 4 * h, top - 4 * h, w + 8 * h, 41 * h, BLACK); draw(0, 0, AMBER, DIM); }
  else { const e = Math.max(1, Math.round(h / 2)); if (design === 'corner') for (const [a, b] of [[e, 0], [-e, 0], [0, e], [0, -e], [e, e]] as const) draw(a, b, BLACK, BLACK); draw(0, 0, design === 'corner' ? WHITE : AMBER, design === 'corner' ? WHITE : AMBER); }
  return page.p;
}
