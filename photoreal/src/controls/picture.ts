/** Small drawn pictures of keys and buttons, and their names: our own drawings, one bit a pixel, for hints that follow the device in the hand. */
import { drawable, letters } from '../share/font';
import { deviceOf, type Binding, type Device } from './inputs';
import type { Family } from './pads';

/** Rows from the top; bit x set: a filled pixel. */
export class Bits {
  readonly dots: Uint8Array;
  constructor(readonly w: number, readonly h: number) { this.dots = new Uint8Array(w * h); }
  put(x: number, y: number, on: 0 | 1 = 1) { if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.dots[y * this.w + x] = on; }
  at(x: number, y: number) { return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.dots[y * this.w + x]! : 0; }
  box(x: number, y: number, w: number, h: number, on: 0 | 1 = 1) { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.put(x + i, y + j, on); return this; }
  /** An empty box with its corners off. */
  frame(x: number, y: number, w: number, h: number) { this.box(x + 1, y, w - 2, 1).box(x + 1, y + h - 1, w - 2, 1).box(x, y + 1, 1, h - 2).box(x + w - 1, y + 1, 1, h - 2); return this; }
  draw(rows: string, x: number, y: number, on: 0 | 1 = 1) { rows.split('/').forEach((r, j) => [...r].forEach((c, i) => { if (c === '#') this.put(x + i, y + j, on); })); return this; }
  join(o: Bits, gap = 2) { const out = new Bits(this.w + gap + o.w, Math.max(this.h, o.h)); for (const [b, x] of [[this, 0], [o, this.w + gap]] as const) for (let j = 0; j < b.h; j++) for (let i = 0; i < b.w; i++) if (b.at(i, j)) out.put(x + i, j + ((out.h - b.h) >> 1)); return out; }
}
const SIGNS: Record<string, string> = {
  // Beside a U the usual V is hard to tell at this size.
  V: '#...#/#...#/#...#/.#.#./.#.#./..#../..#..',
  '/': '....#/...#./...#./..#../.#.../.#.../#....', '\\': '#..../.#.../.#.../..#../...#./...#./....#', ',': '..../..../..../..../.##./.##./.#..', ';': '..../.##./.##./..../.##./.##./.#..', ':': '..../.##./.##./..../.##./.##./....',
  '[': '###/#../#../#../#../#../###', ']': '###/..#/..#/..#/..#/..#/###', '=': '...../...../#####/...../#####/...../.....', '+': '...../..#../..#../#####/..#../..#../.....', '`': '#./.#/../../../../..', '?': '.###./#...#/....#/...#./..#../...../..#..', '<': '...#/..#./.#../#.../.#../..#./...#', '>': '#.../.#../..#./...#/..#./.#../#...', '#': '.#.#./.#.#./#####/.#.#./#####/.#.#./.#.#.', '*': '...../#.#.#/.###./#####/.###./#.#.#/.....', '(': '..#/.#./#../#../#../.#./..#', ')': '#../.#./..#/..#/..#/.#./#..', '!': '#/#/#/#/#/./#', '%': '##..#/##.#./...#./..#../.#.../.#.##/#..##', '×': '...../#...#/.#.#./..#../.#.#./#...#/.....', '·': '../../../##/##/../..', '"': '#.#/#.#/.../.../.../.../...',
  '←': '...../..#../.#.../#####/.#.../..#../.....', '→': '...../..#../...#./#####/...#./..#../.....', '↑': '..#../.###./#.#.#/..#../..#../..#../..#..', '↓': '..#../..#../..#../..#../#.#.#/.###./..#..', '⇧': '...#.../..#.#../.#...#./##...##/..#.#../..#.#../..###..', '↵': '......#/......#/..#...#/.#....#/#######/.#...../..#....', '⌫': '..#####/.#....#/#..#.##/#...#.#/#..#.##/.#....#/..#####', '↺': '..#..../.##.../####.../.##.#../..#..#./.....#./.####..', 'Ø': '.###./#..##/#.#.#/#.#.#/#.#.#/##..#/.###.',
};
/** Marks over and under a letter, so that Ä is not A. */
const MARKS: Record<string, [string, number]> = { '\u0308': ['.#.#.', -2], '\u0301': ['...#./..#..', -3], '\u0300': ['.#.../..#..', -3], '\u0302': ['..#../.#.#.', -3], '\u0303': ['.##.#/#.##.', -3], '\u030a': ['..#../.#.#./..#..', -4], '\u0327': ['..#../.#...', 7], '\u030c': ['.#.#./..#..', -3] };
const pieces = (s: string) => [...s.normalize('NFC')].map(c => c.toUpperCase()).join('');
export const widthOf = (s: string) => write(undefined, s, 0, 0);
/** Writes capitals; signs have drawings of their own. Gives the width. */
export function write(to: Bits | undefined, s: string, x: number, y: number, on: 0 | 1 = 1): number {
  let at = 0;
  for (const c of pieces(s)) {
    const sign = SIGNS[c];
    if (sign) { to?.draw(sign, x + at, y, on); at += sign.indexOf('/') + 1; continue; }
    at += letters(c, (i, j) => to?.put(x + at + i, y + j, on)) || (c === ' ' ? 3 : 0);
    const mark = /\p{L}/u.test(c) ? MARKS[c.normalize('NFD')[1] ?? ''] : undefined; if (mark) to?.draw(mark[0], x + at - 5, y + mark[1], on);
    at += 1;
  }
  return Math.max(0, at - 1);
}
/** Letters we have no drawing for are other scripts: the key then shows the letter of its place on the usual board. */
export const canDraw = (s: string) => [...pieces(s)].every(c => c === ' ' || !!SIGNS[c] || /^[A-Z0-9\-'._]+$/.test(drawable(c)));
export function line(s: string): Bits { const b = new Bits(Math.max(1, widthOf(s)), 11); write(b, s, 0, 3); return b; }

const H = 15;
export function cap(label: string): Bits {
  const w = Math.max(H - 2, widthOf(label) + 8), b = new Bits(w, H); b.frame(0, 0, w, H).box(1, H - 3, w - 2, 1); write(b, label, (w - widthOf(label)) >> 1, 3 + (/[ÄÖÜÅÉÈÊÑÇ]/.test(pieces(label)) ? 1 : 0)); return b;
}
const DISC = '....#####..../..##.....##../.#.........#./.#.........#./#...........#/#...........#/#...........#/#...........#/#...........#/.#.........#./.#.........#./..##.....##../....#####....';
const disc = () => new Bits(13, H).draw(DISC, 0, 1);
const SHAPES = ['#.....#/.#...#./..#.#../...#.../..#.#../.#...#./#.....#', '..###../.#...#./#.....#/#.....#/#.....#/.#...#./..###..', '#######/#.....#/#.....#/#.....#/#.....#/#.....#/#######', '...#.../...#.../..#.#../..#.#../.#...#./.#...#./#######'];
const FACES: Record<Exclude<Family, 'plain'>, readonly string[]> = { letters: ['A', 'B', 'X', 'Y'], swapped: ['B', 'A', 'Y', 'X'], shapes: ['Cross', 'Circle', 'Square', 'Triangle'] };
const SIDES: Record<Family, readonly string[]> = { letters: ['LB', 'RB', 'LT', 'RT'], plain: ['L1', 'R1', 'L2', 'R2'], shapes: ['L1', 'R1', 'L2', 'R2'], swapped: ['L', 'R', 'ZL', 'ZR'] };
const PLACES = ['Lowest button', 'Right button', 'Left button', 'Top button'], CROSS = ['Cross up', 'Cross down', 'Cross left', 'Cross right'];
function face(n: number, family: Family): Bits {
  if (family === 'plain') {                                                  // four rings, the one that is meant filled
    const b = new Bits(H, H); [[5, 10], [10, 5], [0, 5], [5, 0]].forEach(([x, y], i) => b.draw(i === n ? '.###./#####/#####/#####/.###.' : '.###./#...#/#...#/#...#/.###.', x!, y!)); return b;
  }
  const b = disc(); if (family === 'shapes') b.draw(SHAPES[n]!, 3, n === 3 ? 3 : 4); else write(b, FACES[family][n]!, 4, 4); return b;
}
function shoulder(label: string, trigger: boolean, left: boolean): Bits {
  const w = widthOf(label) + 8, b = new Bits(w, H); b.frame(0, trigger ? 0 : 2, w, trigger ? H : H - 2);
  if (trigger) b.box(left ? 0 : w - 3, 0, 3, 2, 0).draw(left ? '..#/.#.' : '#../.#.', left ? 0 : w - 3, 0);
  write(b, label, 4, 4); return b;
}
const ARROW = { up: '..#../.###./#####', down: '#####/.###./..#..', left: '..#/.##/###/.##/..#', right: '#../##./###/##./#..' };
type Way = keyof typeof ARROW;
function cross(n: number): Bits {
  const b = new Bits(H, H); b.frame(5, 0, 5, H).frame(0, 5, H, 5).box(6, 5, 3, 5, 0).box(5, 6, 5, 3, 0);
  const [x, y] = [[6, 1], [6, 10], [1, 6], [10, 6]][n]!; b.box(x!, y!, n < 2 ? 3 : 4, n < 2 ? 4 : 3); return b;
}
/** A stick from above: the ring, the knob, and which way. */
function knob(side: string, way?: Way | 'in' | 'all'): Bits {
  const b = new Bits(23, H); b.draw(DISC, 5, 1);
  write(b, side, 9, 4);
  if (way === 'all' || way === 'left') b.draw(ARROW.left, 0, 5); if (way === 'all' || way === 'right') b.draw(ARROW.right, 20, 5);
  if (way === 'up') b.box(9, 0, 5, 3, 0).draw(ARROW.up, 9, 0); if (way === 'down') b.box(9, 12, 5, 3, 0).draw(ARROW.down, 9, 12);
  if (way === 'in') {                                                         // pressed: the knob is filled
    const c = new Bits(13, H); DISC.split('/').forEach((r, j) => { const a = r.indexOf('#'), z = r.lastIndexOf('#'); c.box(a, j + 1, z - a + 1, 1); }); write(c, side, 4, 4, 0); c.box(3, 12, 7, 1, 0); return c;
  }
  return b;
}
function mouse(part: string): Bits {
  const b = new Bits(23, H); b.draw('...#####.../..#..#..#../.#...#...#./#....#....#/#....#....#/###########/#.........#/#.........#/#.........#/#.........#/#.........#/#.........#/.#.......#./..#.....#../...#####...', 6, 0);
  const left = '.##/###/###/###', right = '##./###/###/###';
  if (part === '0' || part === 'drag0' || part === 'double') b.draw(left, 8, 1); if (part === '2' || part === 'drag2') b.draw(right, 12, 1); if (part === '1' || part === 'drag1') b.box(10, 1, 3, 5);
  if (part === 'double') write(b, '2', 9, 7);
  if (part.startsWith('drag') || part === 'move') b.draw(ARROW.left, 0, 7).draw(ARROW.right, 20, 7);
  const wheel = /^wheel:(\w+)$/.exec(part)?.[1] as Way | undefined; if (wheel) { b.box(10, 1, 3, 4); if (wheel === 'up' || wheel === 'down') b.draw(ARROW[wheel], 9, 8); else b.draw(ARROW[wheel], 10, 7); }
  return b;
}
const TIP = '.###./#####/#####/#####/.###.';
function touch(part: string): Bits {
  if (part[0] === 'k') { const b = new Bits(H, H); b.frame(0, 0, H, H); write(b, part[1]!, 5, 4); return b; }
  const b = new Bits(23, H), tips = (n: number) => { for (let i = 0; i < n; i++) b.draw(TIP, 9 + 7 * i - ((n - 1) * 7 >> 1), 5); };
  if (part === 'drag' || part === 'thumb') { tips(1); b.draw(ARROW.left, 3, 5).draw(ARROW.right, 17, 5); if (part === 'thumb') b.draw(ARROW.up, 9, 0).draw(ARROW.down, 9, 12); }
  else if (part === 'drag2') { tips(2); b.draw(ARROW.left, 0, 5).draw(ARROW.right, 20, 5); }
  else if (part === 'out' || part === 'in') { b.draw(TIP, 5, 5).draw(TIP, 13, 5); const [l, r] = part === 'out' ? [ARROW.left, ARROW.right] : [ARROW.right, ARROW.left]; b.draw(l, 0, 5).draw(r, 20, 5); }
  else if (part === 'double') { tips(1); b.draw('...#####.../.##.....##./#.........#', 6, 1).draw('#.........#/.##.....##./...#####...', 6, 11); }
  else tips(part === 'tap2' ? 2 : part === 'tap3' ? 3 : 1);
  return b;
}
const LONG: Record<string, string> = { Shift: '⇧', Space: 'Space', Enter: '↵', Backspace: '⌫', Delete: 'Del', Insert: 'Ins', PageUp: 'PgUp', PageDown: 'PgDn', Escape: 'Esc', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Home: 'Home', End: 'End', NumpadEnter: 'Num ↵', NumpadAdd: 'Num +', NumpadSubtract: 'Num -', NumpadMultiply: 'Num *', NumpadDivide: 'Num /', NumpadDecimal: 'Num .', Tab: 'Tab' };
const WORDS: Record<string, string> = { '⇧': 'Shift', '↵': 'Enter', '⌫': 'Backspace', '↑': 'Up arrow', '↓': 'Down arrow', '←': 'Left arrow', '→': 'Right arrow' };
const US: Record<string, string> = { Minus: '-', Equal: '=', BracketLeft: '[', BracketRight: ']', Semicolon: ';', Quote: "'", Backquote: '`', Backslash: '\\', Comma: ',', Period: '.', Slash: '/', IntlBackslash: '<', IntlRo: '\\', IntlYen: '\\' };

/**
 * The letters printed on the user's own board. Chromium tells them; elsewhere they are learnt as keys are pressed, and until then the place's
 * usual letter is shown.
 */
export class Layout {
  private known = new Map<string, string>(); onChange?: () => void;
  constructor(readonly mac = false) {}
  tell(code: string, letter: string): void { const l = letter.normalize('NFC'); if ([...l].length === 1 && l.trim() && this.known.get(code) !== l && /^(Key|Digit|Minus|Equal|Bracket|Semi|Quote|Back[qs]l?|Comma|Period|Slash|Intl)/.test(code)) { this.known.set(code, l); this.onChange?.(); } }
  /** From a key that went down with nothing held. */ learn(e: { code: string; key: string; shiftKey: boolean; ctrlKey: boolean; metaKey: boolean; altKey: boolean }): void { if (!e.shiftKey && !e.ctrlKey && !e.metaKey && !e.altKey) this.tell(e.code, e.key); }
  label(code: string): string {
    if (code === 'Mod') return this.mac ? 'Cmd' : 'Ctrl'; if (code === 'Alt') return this.mac ? 'Opt' : 'Alt';
    const own = this.known.get(code); if (own && canDraw(own)) return own === 'ß' ? 'SS' : own.toUpperCase();
    return LONG[code] ?? US[code] ?? code.replace(/^(Key|Digit)/, '').replace(/^Numpad/, 'Num ');
  }
  word(code: string) { const l = this.label(code); return WORDS[l] ?? l; }
}
const HALF: Record<string, Way> = { '-x': 'left', '+x': 'right', '-y': 'up', '+y': 'down' };
export function picture(input: string, layout: Layout, family: Family): Bits {
  const part = input.slice(input.indexOf(':') + 1);
  switch (deviceOf(input)) {
    case 'keys': return cap(layout.label(input));
    case 'mouse': return input.startsWith('pinch') ? touch(part) : mouse(input.startsWith('wheel') ? input : part);
    case 'touch': return touch(part);
    case 'pad': {
      if (part.length > 1 && part[1] === 's') return knob(part[0]!.toUpperCase(), part.length > 2 ? HALF[part.slice(2)] : 'all');
      const n = Number(part);
      if (n < 4) return face(n, family); if (n < 8) return shoulder(SIDES[family][n - 4]!, n > 5, n % 2 === 0);
      if (n === 10 || n === 11) return knob(n === 10 ? 'L' : 'R', 'in'); if (n > 11 && n < 16) return cross(n - 12);
      const b = new Bits(H, H); b.frame(0, 3, H, 9); if (n === 8) return new Bits(H, H).frame(0, 2, 10, 8).box(5, 6, 10, 7, 0).frame(5, 6, 10, 7).box(6, 7, 8, 5); else b.box(4, 5, 7, 1).box(4, 7, 7, 1).box(4, 9, 7, 1); return b;
    }
  }
}
const MOUSE: Record<string, string> = { 'mouse:0': 'Left click', 'mouse:1': 'Middle click', 'mouse:2': 'Right button', 'mouse:drag0': 'Drag', 'mouse:drag1': 'Middle drag', 'mouse:drag2': 'Right drag', 'mouse:move': 'Move (pointer held)', 'mouse:double': 'Double click', 'wheel:up': 'Wheel up', 'wheel:down': 'Wheel down', 'wheel:left': 'Wheel left', 'wheel:right': 'Wheel right', 'pinch:out': 'Pinch open', 'pinch:in': 'Pinch closed',
  'touch:drag': 'One finger', 'touch:drag2': 'Two fingers', 'touch:thumb': 'Left thumb', 'touch:out': 'Pinch open', 'touch:in': 'Pinch closed', 'touch:tap': 'Tap', 'touch:double': 'Double tap', 'touch:tap2': 'Two-finger tap', 'touch:tap3': 'Three-finger tap' };
export function word(input: string, layout: Layout, family: Family): string {
  if (deviceOf(input) === 'keys') return layout.word(input);
  if (MOUSE[input]) return MOUSE[input]; const part = input.slice(input.indexOf(':') + 1);
  if (input.startsWith('touch:k')) return `Screen key ${part[1]}`;
  if (part[1] === 's') return `${part[0] === 'l' ? 'Left' : 'Right'} stick${part.length > 2 ? ` ${HALF[part.slice(2)]}` : ''}`;
  const n = Number(part); return n < 4 ? family === 'plain' ? PLACES[n]! : FACES[family][n]! : n < 8 ? SIDES[family][n - 4]! : ['Left middle button', 'Right middle button', 'Left stick pressed', 'Right stick pressed', ...CROSS, 'Middle button'][n - 8]!;
}
export const words = (b: Binding, l: Layout, f: Family) => (b.mod ? `${word(b.mod, l, f)} + ` : '') + word(b.input, l, f);
export function drawing(b: Binding, l: Layout, f: Family): Bits { const main = picture(b.input, l, f); return b.mod ? picture(b.mod, l, f).join(line('+'), 3).join(main, 3) : main; }

/** Hard pixels as an SVG path: runs of dots, no smoothing at any size. */
export function svg(b: Bits, scale: number, label = ''): string {
  let d = ''; for (let y = 0; y < b.h; y++) for (let x = 0; x < b.w; x++) if (b.at(x, y)) { let n = 1; while (b.at(x + n, y)) n++; d += `M${x} ${y}h${n}v1h-${n}z`; x += n; }
  const safe = label.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
  return `<svg class="bits" width="${b.w * scale}" height="${b.h * scale}" viewBox="0 0 ${b.w} ${b.h}" shape-rendering="crispEdges" ${label ? `role="img" aria-label="${safe}"` : 'aria-hidden="true"'}><path d="${d}"/></svg>`;
}
/** The first binding of a slot on the device in the hand, for a hint. */
export const hintFor = (list: readonly Binding[], device: Device) => list.find(b => deviceOf(b.input) === device) ?? (device === 'mouse' ? list.find(b => deviceOf(b.input) === 'keys') : device === 'keys' ? list.find(b => deviceOf(b.input) === 'mouse') : undefined);
