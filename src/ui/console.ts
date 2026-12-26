/**
 * The one console for all messages, errors, warnings, hints, loading and commands: bottom left, in the page's own dot letters, with no
 * dark panel. New lines come in below and push older ones up; normal lines fade after a few seconds while errors never vanish unseen.
 * Opened with T or / it shows the whole history, scrolls, accepts / commands, and copies or exports as plain text.
 *
 * Pure state and dot drawing: no DOM and no clock of its own, so tests run it directly.
 */
import { AMBER, DIM, FAINT, GREEN, GREY, RED, WHITE, fit, measure, withAlpha, type Dots } from './screen';
import type { Frame, Laid, Zone } from './paint';

export type MessageKind = 'error' | 'warning' | 'info' | 'debug';

export interface LogOptions {
  /** Hold time before fading, ms (ignored for unseen errors). */
  ms?: number;
  /** Positive confirmation tint for info messages. */
  tone?: 'green';
  /** Optional interactive action (e.g. Retry, Reload, Save report). */
  act?: () => void;
  /** Short label for the action button. */
  label?: string;
  /** Stable zone id for the action button. */
  actionId?: string;
}

export interface Entry {
  readonly id: number;
  readonly text: string;
  readonly kind: MessageKind;
  /** Wall-clock ms (Date.now()) when last logged. */
  when: number;
  /** Monotonic ms (now()) when last logged or when marked seen on close. */
  at: number;
  /** Hold time before fading, ms. */
  ms: number;
  /** Number of times this message occurred. */
  count: number;
  /** Errors start unseen when the console is closed so they never vanish unseen. */
  seen: boolean;
  tone?: 'green';
  act?: () => void;
  label?: string;
  actionId?: string;
}

export interface ConsoleMeta {
  version: () => string;
  graphics: () => string;
}

/** Default hold times before fading, ms. */
export const HOLD_MS: Readonly<Record<MessageKind, number>> = {
  error: 8000,
  warning: 7000,
  info: 5000,
  debug: 4000,
};
/** Duration of the smooth fade-out, ms. */
export const FADE_MS = 1500;
const MAX_HISTORY = 500;
const CLOSED_LINES = 6;
const LINE_H = 11;

/** Strip local file paths and URLs so logs and reports never leak them. */
export const cleanText = (text: string): string =>
  text
    .replace(/\b(?:https?|file|blob|data):[^\s)'"]+/g, '<address>')
    .replace(/(?:[A-Z]:\\|\/(?:Users|home)\/)[^\s)'"]+/gi, '<path>');

/** The build commit/mode, matching the About page. */
export const buildName = (): string => {
  const source = typeof __ALMAGEST_BUILD_SOURCE__ === 'object' ? __ALMAGEST_BUILD_SOURCE__ : null;
  if (!source) return 'Development';
  return source.mode === 'build'
    ? (source.commit?.slice(0, 7) ?? 'unknown') + (source.dirty ? ' and changes' : '')
    : 'Development';
};

/** Full build version string for logs and exports. */
export const buildVersion = (): string => {
  const v = typeof __ALMAGEST_VERSION__ === 'string' && __ALMAGEST_VERSION__ ? __ALMAGEST_VERSION__ : '0.1.0';
  return `${v} (${buildName()})`;
};

const pad2 = (n: number) => String(n).padStart(2, '0');
const pad3 = (n: number) => String(n).padStart(3, '0');
export function formatTime(ms: number): string {
  const d = new Date(ms);
  if (Number.isNaN(d.getTime())) return '0000-00-00 00:00:00.000 UTC';
  return `${d.getUTCFullYear()}-${pad2(d.getUTCMonth() + 1)}-${pad2(d.getUTCDate())} ${pad2(d.getUTCHours())}:${pad2(d.getUTCMinutes())}:${pad2(d.getUTCSeconds())}.${pad3(d.getUTCMilliseconds())} UTC`;
}

/** Display text of one entry, including repetition count when > 1. */
export const entryText = (e: Pick<Entry, 'text' | 'count'>): string =>
  e.count > 1 ? `${e.text} (×${e.count})` : e.text;

export class Console {
  readonly entries: Entry[] = [];
  open = false;
  input = '';
  /** Lines scrolled up from the bottom when open (0 = newest at bottom). */
  scroll = 0;
  /** Maximum scroll offset from the last paint. */
  maxScroll = 0;
  /** Show debug messages even when closed. */
  debugOn = false;
  /** Previously submitted command lines, oldest to newest. */
  readonly sent: string[] = [];
  private sentAt = -1;
  private draft = '';
  private nextId = 1;
  private newlySeen = new Set<number>();
  meta: ConsoleMeta = { version: buildVersion, graphics: () => 'Unknown' };
  onChange?: () => void;

  constructor(
    private readonly now: () => number = () => performance.now(),
    private readonly wall: () => number = () => Date.now(),
  ) {}

  log(text: string, kind: MessageKind = 'info', opts: LogOptions = {}): Entry | null {
    const clean = text.replace(/\r\n?/g, '\n').trim();
    if (!clean) return null;
    const t = this.now(), w = this.wall(), ms = opts.ms ?? HOLD_MS[kind];
    const existing = this.entries.findIndex(e => e.text === clean && e.kind === kind);
    if (existing >= 0) {
      const e = this.entries.splice(existing, 1)[0]!;
      e.count++;
      e.at = t;
      e.when = w;
      e.ms = Math.max(e.ms, ms);
      if (opts.tone !== undefined) e.tone = opts.tone;
      if (opts.act) { e.act = opts.act; e.label = opts.label; e.actionId = opts.actionId; }
      if (kind === 'error' && !this.open) e.seen = false;
      this.entries.push(e);
      this.onChange?.();
      return e;
    }
    const entry: Entry = {
      id: this.nextId++,
      text: clean,
      kind,
      when: w,
      at: t,
      ms,
      count: 1,
      seen: kind !== 'error' || this.open,
      ...(opts.tone ? { tone: opts.tone } : {}),
      ...(opts.act ? { act: opts.act, label: opts.label, actionId: opts.actionId } : {}),
    };
    this.entries.push(entry);
    while (this.entries.length > MAX_HISTORY) {
      const drop = this.entries.findIndex(e => !(e.kind === 'error' && !e.seen));
      if (drop < 0) break;
      this.entries.splice(drop, 1);
    }
    this.onChange?.();
    return entry;
  }

  error(text: string, opts?: LogOptions) { return this.log(text, 'error', opts); }
  warn(text: string, opts?: LogOptions) { return this.log(text, 'warning', opts); }
  info(text: string, opts?: LogOptions) { return this.log(text, 'info', opts); }
  debug(text: string, opts?: LogOptions) { return this.log(text, 'debug', opts); }

  /** Removes an action from matching entries (e.g. once a retry succeeded). */
  clearAction(actionId: string) {
    let changed = false;
    for (const e of this.entries) if (e.actionId === actionId && e.act) { e.act = undefined; e.label = undefined; e.actionId = undefined; changed = true; }
    if (changed) this.onChange?.();
  }

  /** Opacity in [0, 1] at monotonic time `t`. Unseen errors always stay at 1. */
  opacity(e: Entry, t = this.now()): number {
    if (this.open) return 1;
    if (e.kind === 'error' && !e.seen) return 1;
    if (e.kind === 'debug' && !this.debugOn) return 0;
    const age = t - e.at;
    if (age < e.ms) return 1;
    if (age >= e.ms + FADE_MS) return 0;
    return Math.max(0, 1 - (age - e.ms) / FADE_MS);
  }

  /** Unseen error entries that have not yet been viewed in the open console. */
  unseenErrors(): Entry[] {
    return this.entries.filter(e => e.kind === 'error' && !e.seen);
  }

  /** Entries currently visible in the closed overlay, oldest to newest. Unseen errors are never dropped. */
  visible(t = this.now(), onlyErrors = false): Entry[] {
    const live = this.entries.filter(e => (!onlyErrors || e.kind === 'error') && this.opacity(e, t) > 0.02);
    if (this.open) return live;
    if (live.length <= CLOSED_LINES) return live;
    const unseen = live.filter(e => e.kind === 'error' && !e.seen);
    const others = live.filter(e => !(e.kind === 'error' && !e.seen));
    const room = Math.max(0, CLOSED_LINES - unseen.length);
    const keep = new Set([...unseen, ...others.slice(-room)]);
    return live.filter(e => keep.has(e));
  }

  /** Most recent live entry (or null when quiet). */
  latest(t = this.now()): Entry | null {
    const list = this.visible(t);
    return list.length ? list[list.length - 1]! : null;
  }

  /** Fade out active transient messages (unseen errors remain). */
  dismissTransient(t = this.now()) {
    for (const e of this.entries) {
      if (e.kind === 'error' && !e.seen) continue;
      e.at = Math.min(e.at, t - e.ms - FADE_MS - 1);
    }
    this.onChange?.();
  }

  /** Milliseconds until the next fade step, or Infinity when idle. */
  nextTick(t = this.now()): number {
    if (this.open) return Infinity;
    let soon = Infinity;
    for (const e of this.entries) {
      if (e.kind === 'error' && !e.seen) continue;
      if (e.kind === 'debug' && !this.debugOn) continue;
      const age = t - e.at;
      if (age < e.ms) soon = Math.min(soon, Math.max(1, e.ms - age));
      else if (age < e.ms + FADE_MS) soon = Math.min(soon, 50);
    }
    return soon;
  }

  openWith(prefix = '') {
    this.open = true;
    this.input = prefix;
    this.scroll = 0;
    this.sentAt = -1;
    this.draft = prefix;
    this.newlySeen.clear();
    for (const e of this.entries) {
      if (e.kind === 'error' && !e.seen) { e.seen = true; this.newlySeen.add(e.id); }
    }
    this.onChange?.();
  }

  close() {
    if (!this.open) return;
    const t = this.now();
    for (const e of this.entries) {
      if (this.newlySeen.has(e.id)) e.at = t;
    }
    this.newlySeen.clear();
    this.open = false;
    this.input = '';
    this.scroll = 0;
    this.sentAt = -1;
    this.onChange?.();
  }

  scrollBy(lines: number) {
    const next = Math.max(0, Math.min(this.maxScroll, this.scroll + lines));
    if (next !== this.scroll) { this.scroll = next; this.onChange?.(); }
  }

  /** Step through previously sent commands (`-1` older, `+1` newer). */
  recall(delta: number) {
    if (!this.sent.length) { this.scrollBy(-delta * 3); return; }
    if (this.sentAt < 0) {
      if (delta >= 0) return;
      this.draft = this.input;
      this.sentAt = this.sent.length - 1;
    } else {
      const next = this.sentAt + delta;
      if (next >= this.sent.length) { this.sentAt = -1; this.input = this.draft; this.onChange?.(); return; }
      this.sentAt = Math.max(0, next);
    }
    this.input = this.sent[this.sentAt]!;
    this.onChange?.();
  }

  /** Record a submitted line into input history. */
  recordSent(line: string) {
    if (!line) return;
    if (this.sent[this.sent.length - 1] !== line) this.sent.push(line);
    if (this.sent.length > 50) this.sent.shift();
    this.sentAt = -1;
    this.draft = '';
  }

  clear() {
    this.entries.length = 0;
    this.scroll = 0;
    this.maxScroll = 0;
    this.newlySeen.clear();
    this.onChange?.();
  }

  /** Full plain-text history for copy and file export. */
  format(): string {
    const head = [
      `Almagest ${this.meta.version()}`,
      `Graphics: ${cleanText(this.meta.graphics())}`,
    ];
    const lines = this.entries.map(e => {
      const count = e.count > 1 ? ` (×${e.count})` : '';
      return `[${formatTime(e.when)}] [${e.kind.toUpperCase()}] ${cleanText(e.text)}${count}`;
    });
    return [...head, ...lines].join('\n');
  }

  /** Suggested filename for text export. */
  exportFileName(): string {
    const d = new Date(this.wall());
    const stamp = Number.isNaN(d.getTime())
      ? 'log'
      : `${d.getUTCFullYear()}-${pad2(d.getUTCMonth() + 1)}-${pad2(d.getUTCDate())}-${pad2(d.getUTCHours())}${pad2(d.getUTCMinutes())}${pad2(d.getUTCSeconds())}`;
    return `almagest-log-${stamp}.txt`;
  }
}

// ---------------------------------------------------------------- global message sink

interface QueuedNote { text: string; kind: MessageKind; opts?: LogOptions }
const pending: QueuedNote[] = [];
let sink: Console | null = null;

/** Connects the active interface console and flushes all early messages into it. */
export function connectConsole(target: Console | null): void {
  sink = target;
  if (!sink) return;
  for (const n of pending.splice(0)) sink.log(n.text, n.kind, n.opts);
}

/** Sends any message anywhere in the engine or app through the one console. */
export function logMessage(text: string, kind: MessageKind = 'info', opts?: LogOptions): void {
  if (sink) sink.log(text, kind, opts);
  else {
    pending.push({ text, kind, opts });
    if (pending.length > MAX_HISTORY) pending.shift();
  }
}

let errorReportingInstalled = false;
export function installErrorReporting(): void {
  if (errorReportingInstalled || typeof window === 'undefined') return;
  errorReportingInstalled = true;
  window.addEventListener('error', e => {
    if (e.message) logMessage(`Error: ${e.message}${e.filename ? ` (${e.filename.split('/').pop()}:${e.lineno})` : ''}`, 'error');
  });
  window.addEventListener('unhandledrejection', e => {
    logMessage(`Error: ${e.reason instanceof Error ? e.reason.message : String(e.reason)}`, 'error');
  });
}

// ---------------------------------------------------------------- dot-letter rendering (no dark panel)

function wrapText(text: string, maxW: number): string[] {
  const out: string[] = [];
  for (const para of text.split('\n')) {
    if (!para) continue;
    let line = '';
    for (const word of para.split(/\s+/)) {
      if (!word) continue;
      const next = line ? `${line} ${word}` : word;
      if (measure(next) <= maxW) { line = next; continue; }
      if (line) out.push(line);
      line = measure(word) <= maxW ? word : fit(word, maxW);
    }
    if (line) out.push(line);
  }
  return out.length ? out : [''];
}

const colourOf = (e: Entry): number =>
  e.kind === 'error' ? RED : e.kind === 'warning' ? AMBER : e.kind === 'debug' ? GREY : e.tone === 'green' ? GREEN : WHITE;

export interface ConsoleActions {
  copy(): void;
  exportLog(): void;
  clear(): void;
  close(): void;
}

/** Draws the console at bottom left in dot letters with no dark panel. */
export function paintConsole(
  d: Dots,
  c: Console,
  f: Frame,
  laid: Laid,
  actions: ConsoleActions,
  opts: { now?: number; onlyErrors?: boolean; reserveBottom?: number } = {},
): void {
  const t = opts.now, onlyErrors = !!opts.onlyErrors;
  const open = c.open && !onlyErrors;
  const list = open ? c.entries : c.visible(t, onlyErrors);
  if (!open && !list.length) return;

  const x = f.narrow ? 6 : 10;
  const maxW = Math.max(80, Math.min(open ? 380 : 300, (f.narrow ? f.W - 14 : f.cx - 72) - x));
  const bottomMargin = opts.reserveBottom ?? (f.narrow ? Math.max(16, f.H - f.cy + 88) : 16);

  type Visual = { text: string; colour: number; opacity: number; entry: Entry; last: boolean };
  const visuals: Visual[] = [];
  for (const e of list) {
    const op = open ? 1 : c.opacity(e, t);
    if (op <= 0.02) continue;
    const col = colourOf(e);
    const wrapped = wrapText(entryText(e), maxW);
    const shown = open ? wrapped : wrapped.slice(0, 4);
    shown.forEach((line, i) => visuals.push({ text: line, colour: col, opacity: op, entry: e, last: i === shown.length - 1 }));
  }

  if (open) {
    const inputY = Math.min(f.H - 15, Math.max(36, f.H - 17));
    const ctrlY = inputY - 14;
    const topY = 10;
    const histBottom = ctrlY - 12;
    const fits = Math.max(1, Math.floor((histBottom - topY + LINE_H) / LINE_H));
    c.maxScroll = Math.max(0, visuals.length - fits);
    c.scroll = Math.min(c.scroll, c.maxScroll);

    // Slice visible window from bottom upward
    const end = visuals.length - c.scroll;
    const start = Math.max(0, end - fits);
    const shown = visuals.slice(start, end);
    const firstY = histBottom - (shown.length - 1) * LINE_H;

    for (let i = 0; i < shown.length; i++) {
      const v = shown[i]!, y = firstY + i * LINE_H;
      if (y < topY || y + 9 > f.H) continue;
      const endX = d.text(v.text, x, y, v.colour);
      if (v.last && v.entry.act) drawEntryAction(d, v.entry, x, endX, y, maxW, f, laid);
    }

    // Thin dot scrollbar when history overflows
    if (visuals.length > fits) {
      const trackY = topY, trackH = Math.max(12, histBottom - topY + 8);
      const sx = Math.min(f.W - 4, x + maxW + 4);
      const thumbH = Math.max(8, Math.round(trackH * fits / visuals.length));
      const ratio = c.maxScroll ? 1 - c.scroll / c.maxScroll : 1;
      const thumbY = trackY + Math.round((trackH - thumbH) * ratio);
      d.rect(sx, trackY, 1, trackH, FAINT);
      d.rect(sx - 1, thumbY, 3, thumbH, WHITE);
    }

    // Control buttons in dot letters (no dark panel)
    const buttons: [string, string, () => void][] = [
      ['console-copy', 'Copy', actions.copy],
      ['console-export', 'Export', actions.exportLog],
      ['console-clear', 'Clear', actions.clear],
      ['console-close', 'Close', actions.close],
    ];
    let bx = x;
    for (const [id, label, act] of buttons) {
      const bw = measure(label);
      if (bx + bw > x + maxW) break;
      d.text(label, bx, ctrlY, GREY);
      const zx = Math.max(0, bx - 2), zy = Math.max(0, ctrlY - 3);
      laid.zones.push({ id, label, x: zx, y: zy, w: Math.min(f.W - zx, bw + 4), h: Math.min(f.H - zy, 13), act });
      bx += bw + 10;
    }
    if (c.scroll > 0) {
      const tag = `+${c.scroll}`;
      if (bx + measure(tag) <= x + maxW) d.text(tag, bx, ctrlY, DIM);
    }

    // Input line (dot letters + 1px underline + green caret, no dark panel)
    const prompt = c.input.startsWith('/') ? '' : '> ';
    const promptW = prompt ? measure(prompt) + 2 : 0;
    if (prompt) d.text(prompt, x, inputY, GREEN);
    let shownInput = c.input;
    while (measure(shownInput) > maxW - promptW - 10) shownInput = shownInput.slice(1);
    const caretX = shownInput ? d.text(shownInput, x + promptW, inputY, WHITE) : x + promptW;
    d.rect(caretX + 2, inputY - 1, 4, 9, GREEN);
    d.rect(x, inputY + 10, maxW, 1, WHITE);

    const izx = Math.max(0, x), izy = Math.max(0, inputY - 4);
    laid.zones.push({
      id: 'console-input',
      label: 'Console input',
      x: izx,
      y: izy,
      w: Math.min(f.W - izx, maxW),
      h: Math.min(f.H - izy, 16),
      act: () => {},
      field: { text: c.input, hint: 'Type /help' },
    });

    const areaTop = Math.max(0, shown.length ? Math.min(firstY - 4, ctrlY - 4) : ctrlY - 4);
    const area: Zone = {
      id: 'console-area',
      label: 'Console',
      x: Math.max(0, x - 4),
      y: areaTop,
      w: Math.min(f.W - Math.max(0, x - 4), maxW + 10),
      h: Math.min(f.H - areaTop, inputY + 14 - areaTop),
      act: () => {},
    };
    laid.areas.push({ x: area.x, y: area.y, w: area.w, h: area.h });
    laid.list = { x: area.x, y: topY, w: area.w, h: Math.max(16, inputY - topY) };
    laid.scroll = by => c.scrollBy(-by * 2);
    return;
  }

  // Closed mode: newest at bottom pushing older lines up; no dark panel.
  const maxLines = Math.max(1, Math.min(12, Math.floor((f.H - bottomMargin - 16) / LINE_H)));
  const shown = visuals.slice(-maxLines);
  const bottomY = Math.min(f.H - 12, Math.max(12 + (shown.length - 1) * LINE_H, f.H - bottomMargin));
  const firstY = bottomY - (shown.length - 1) * LINE_H;

  for (let i = 0; i < shown.length; i++) {
    const v = shown[i]!, y = firstY + i * LINE_H;
    if (y < 6 || y + 9 > f.H) continue;
    const endX = d.text(v.text, x, y, withAlpha(v.colour, v.opacity));
    if (v.last && v.entry.act) drawEntryAction(d, v.entry, x, endX, y, maxW, f, laid);
  }
}

function drawEntryAction(d: Dots, entry: Entry, leftX: number, endX: number, y: number, maxW: number, f: Frame, laid: Laid) {
  const label = entry.label ?? 'Retry', w = measure(label);
  const gap = 8;
  const ax = endX + gap + w + 6 <= leftX + maxW ? endX + gap : Math.max(leftX, leftX + maxW - w - 6);
  const ay = y;
  if (ax < 2 || ax + w + 4 > f.W || ay < 2 || ay + 11 > f.H) return;
  d.frame(ax - 2, ay - 2, w + 5, 11, WHITE);
  d.text(label, ax + 1, ay, GREEN);
  const zx = Math.max(0, ax - 3), zy = Math.max(0, ay - 3);
  laid.zones.push({
    id: entry.actionId ?? 'console-act-' + entry.id,
    label,
    x: zx,
    y: zy,
    w: Math.min(f.W - zx, w + 7),
    h: Math.min(f.H - zy, 13),
    act: entry.act!,
  });
}
