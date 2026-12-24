/** The page of bindings in the camera's own menu: a list, one line an action. Nothing else is on it until something is asked. */
import { GROUPS, SLOTS, groupOf, slot, type ActionId, type Slot } from './actions';
import { Capture } from './capture';
import type { Event, Hands } from './hands';
import { ON_SCREEN, binding, kept, text, unfit, type Binding, type Device } from './inputs';
import { focus, next, stops } from './nav';
import { Learn, type Family, type Pads, identify } from './pads';
import { drawing, line, svg, words, type Layout } from './picture';
import { LIMITS, Profile, canHold, type Feel } from './profile';
import './menu.css';

type Page = Device | 'feel' | 'file';
const PAGES: readonly [Page, string][] = [['keys', 'Keys'], ['mouse', 'Mouse'], ['pad', 'Pad'], ['touch', 'Touch'], ['feel', 'Feel'], ['file', 'File']];
const NAME: Record<Device, string> = { keys: 'a key', mouse: 'the mouse', pad: 'the pad', touch: 'the screen' };
/** The order of the headings: what the hands do most comes first. */
const ORDER = ['Flying and on foot', 'Flying', 'On foot', 'Circling', 'Circling and flying', 'Everywhere', 'Menu', 'Menu and text'];
const PATIENCE = 8000;
const TURNS: readonly [keyof Feel, string][] = [['mouseTurn', 'Mouse turns'], ['padTurn', 'Stick turns'], ['keyTurn', 'Keys turn'], ['touchTurn', 'Finger turns'], ['dead', 'Stick middle'], ['curve', 'Stick curve'], ['smooth', 'Softness'], ['doubleMs', 'Double press']];
const FLAGS: readonly [keyof Feel, string][] = [['mouseInvertX', 'Mouse left-right'], ['mouseInvertY', 'Mouse up-down'], ['padInvertX', 'Stick left-right'], ['padInvertY', 'Stick up-down']];
const shown = (k: keyof Feel, v: number) => k === 'doubleMs' ? `${(v / 1000).toFixed(1)} s` : k === 'smooth' ? `${Math.round(v * 1000)} ms` : k === 'dead' ? `${Math.round(v * 100)}%` : k === 'curve' ? v.toFixed(2) : `${v.toFixed(1)}×`;

export interface MenuOptions {
  hands: Hands; pads: Pads; layout: Layout; /** After every change: keep it. False: it could not be kept. */ changed: () => boolean;
  /** Actions that nothing answers yet: they are marked. */ idle?: ReadonlySet<ActionId>; closed?: () => void;
}
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls = '', ...kids: (Node | string)[]) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...kids); return e; };

export class ControlsMenu {
  readonly root = el('dialog', 'cam-menu');
  private page: Page = 'keys'; private ask?: { slot: Slot; device: Device; place: number; began: number; capture?: Capture; note?: string; clash?: Binding };
  private learn?: { of: Learn; id: string }; private note = ''; private scale = 2; private sure = false; private raf = 0; private at = 0;
  constructor(private o: MenuOptions) {
    this.root.setAttribute('aria-label', 'Controls'); document.body.append(this.root);
    this.root.addEventListener('cancel', e => { e.preventDefault(); this.act('back'); });
    this.root.addEventListener('focusin', () => this.foot());
    this.root.addEventListener('pointerdown', e => { if (this.ask?.capture && !(e.target as Element).closest('button')) e.preventDefault(); });
    for (const k of ['pointerdown', 'wheel', 'contextmenu'] as const) this.root.addEventListener(k, e => this.mouse(e), { passive: false });
    o.layout.onChange = () => { if (this.root.open && !this.ask) this.draw(); };
  }
  get open() { return this.root.open; }
  private get p() { return this.o.hands.profile; }
  private get family(): Family { return this.o.pads.latest ? identify(this.o.pads.latest.id).family : 'letters'; }
  show(page?: Page): void {
    if (this.root.open) return;
    this.page = page ?? (this.o.hands.device === 'touch' || this.o.hands.device === 'pad' ? this.o.hands.device : 'keys'); this.note = ''; this.sure = false;
    this.root.showModal(); this.draw(); focus(this.root.querySelector<HTMLElement>('.cell') ?? stops(this.root)[0]);
  }
  hide(): void { this.drop(); this.learn = undefined; if (this.root.open) this.root.close(); this.o.closed?.(); }

  // ---- words and pictures
  private say(s: string, cls = '', label = s) { const e = el('span', `px ${cls}`); e.innerHTML = svg(line(s), this.scale, label); return e; }
  private button(kids: (Node | string)[], label: string, act: () => void, cls = '', key = label) { const b = el('button', cls, ...kids); b.type = 'button'; b.ariaLabel = label; b.dataset.key = key; b.onclick = act; return b; }
  private word(s: string, act: () => void, cls = 'word', key = s) { return this.button([this.say(s, '', '')], s, act, cls, key); }
  private pic(b: Binding) { const e = el('span', 'px'); e.innerHTML = svg(drawing(b, this.o.layout, this.family), this.scale); return e; }
  private title(s: Slot) { return s.label; }

  private draw(): void {
    const key = (document.activeElement as HTMLElement | null)?.dataset.key, top = this.root.querySelector('.list')?.scrollTop ?? 0;
    this.scale = innerWidth < 560 || innerHeight < 420 ? 1.5 : 2;
    const tabs = el('nav', 'tabs', ...PAGES.map(([p, n]) => { const b = this.word(n, () => { this.page = p; this.note = ''; this.sure = false; this.draw(); this.root.querySelector('.list')!.scrollTop = 0; }, 'tab', `tab ${p}`); b.ariaCurrent = String(p === this.page); return b; }));
    const head = el('header', '', this.say('Controls', 'title'), tabs, this.button([this.say('×', '', '')], 'Close', () => this.hide(), 'close', 'close'));
    const list = el('div', 'list', ...(this.page === 'feel' ? this.feel() : this.page === 'file' ? this.file() : this.rows(this.page)));
    const foot = el('footer'); foot.setAttribute('role', 'status');
    this.root.replaceChildren(head, list, foot); list.scrollTop = top; this.foot(); this.question();
    const back = key && [...this.root.querySelectorAll<HTMLElement>('[data-key]')].find(e => e.dataset.key === key); if (back && !this.ask) back.focus({ preventScroll: true });
  }
  /** One line at the bottom: what just happened, else what the hand can do here. */
  private foot(): void {
    const f = this.root.querySelector('footer'); if (!f || this.ask) return; const here = document.activeElement as HTMLElement | null, cell = here?.classList.contains('cell'), d = this.o.hands.device === 'pad' ? 'pad' : 'keys';
    const hint = (id: string, s: string) => { const b = this.p.all(id).find(x => (x.input.startsWith('pad:') ? 'pad' : 'keys') === d); return b ? [el('span', 'hint', this.pic(b), this.say(s, 'dim'))] : []; };
    if (this.note) { f.replaceChildren(this.say(this.note, 'told')); return; }
    f.replaceChildren(...(this.o.hands.device === 'touch' ? [this.say('Tap one to change it', 'dim')] : [...hint('accept', cell ? 'Change' : 'Choose'), ...(cell ? hint('erase', 'Clear') : []), ...hint('back', 'Close')]), ...(this.page === 'keys' && d === 'keys' ? [this.say('Press a key to find it', 'dim last')] : []));
  }

  // ---- the lists
  private rows(d: Device): Node[] {
    const out: Node[] = [];
    if (d === 'pad') {
      for (const s of this.o.pads.strange) if (!this.learn) out.push(this.word(`Set up ${identify(s.id).name}`, () => { this.learn = { of: new Learn(), id: s.id }; this.tick(); this.draw(); }, 'word wide'));
      if (this.learn) return [el('div', 'asking', this.say(this.learn.of.question ?? 'Done', 'big'), this.bar(this.learn.of.left(performance.now()))), this.word('Stop', () => { this.learn = undefined; this.draw(); }, 'word wide')];
      if (!this.o.pads.count) out.push(el('p', 'tell', this.say('Press any button on the pad to wake it', 'dim')));
    }
    for (const name of ORDER) {
      const g = GROUPS.findIndex(x => x.name === name), slots = SLOTS.filter(s => groupOf(s.action) === g && this.fits(s, d)); if (!slots.length) continue;
      out.push(el('h2', '', this.say(name, 'dim')));
      for (const s of slots) out.push(this.row(s, d));
    }
    return out;
  }
  private fits(s: Slot, d: Device) {
    if (this.p.list(s.id, d).length) return true;
    if (s.end === 'whole') return d !== 'keys';
    if (s.action.kind === 'pair') return d === 'keys';
    return d === 'keys' || d === 'pad' || !(s.action.in.length <= 2 && s.action.in.every(c => c === 'menu' || c === 'typing'));
  }
  private row(s: Slot, d: Device) {
    const l = this.p.list(s.id, d), idle = this.o.idle?.has(s.action.id), now = this.ask?.slot === s, r = el('div', `row${now ? ' now' : ''}${idle ? ' idle' : ''}`, this.say(this.title(s), 'name', idle ? `${s.label}, nothing answers this yet` : s.label));
    r.dataset.slot = s.id;
    for (const place of [0, 1]) {
      const t = l[place], b = t ? binding(t)! : undefined; if (place > l.length) continue;
      r.append(this.button([b ? this.pic(b) : this.say(place ? '+' : '-', 'dim', '')], `${s.label}: ${b ? words(b, this.o.layout, this.family) : place ? 'add a second' : 'none'}`, () => this.start(s, d, place), b || !place ? 'cell' : 'cell more', `${s.id} ${place}`));
    }
    if (this.p.changed(s.id, d)) r.append(this.button([this.say('↺', 'dim', '')], `${s.label}: back to the usual`, () => { this.p.reset(s.id, d); this.kept(`${s.label} is as it was`); }, 'undo', `${s.id} undo`));
    return r;
  }
  private feel(): Node[] {
    const f = this.p.feel, out: Node[] = [el('h2', '', this.say('One hand', 'dim'))], set = (n: string, v: 'left' | 'right' | undefined) => { const b = this.word(n, () => { this.p.useSet(v); this.kept(v ? `${n}: the rest is under All actions` : 'Both hands'); }, 'word'); b.ariaPressed = String(this.p.set === v); return b; };
    out.push(el('div', 'row', this.say('Hands', 'name'), set('Both', undefined), set('Left', 'left'), set('Right', 'right')), el('h2', '', this.say('Speed and touch', 'dim')));
    for (const [k, n] of TURNS) {
      const [a, z, by] = LIMITS[k]!, r = el('input'); Object.assign(r, { type: 'range', min: String(a), max: String(z), step: String(by), ariaLabel: n }); r.value = String(f[k]); r.dataset.key = `feel ${k}`;
      const v = el('span', 'value', this.say(shown(k, f[k] as number))); r.oninput = () => { Object.assign(f, { [k]: Number(r.value) }); this.o.changed(); v.replaceChildren(this.say(shown(k, Number(r.value)))); };
      out.push(el('div', 'row', this.say(n, 'name', ''), r, v));
    }
    const flip = (n: string, on: boolean, act: () => void, a: string, b: string, key: string) => el('div', 'row', this.say(n, 'name', ''), this.button([this.say(on ? b : a, on ? 'on' : '', '')], `${n}: ${on ? b : a}`, act, 'word', key));
    out.push(el('h2', '', this.say('Turned round', 'dim')));
    for (const [k, n] of FLAGS) out.push(flip(n, f[k] as boolean, () => { Object.assign(f, { [k]: !f[k] }); this.kept(); }, 'Usual', 'Turned', `feel ${k}`));
    out.push(el('h2', '', this.say('Held or pressed once', 'dim')));
    for (const a of canHold()) out.push(flip(a.label, !!f.toggle[a.id], () => { if (f.toggle[a.id]) delete f.toggle[a.id]; else f.toggle[a.id] = true; this.o.hands.let(); this.kept(); }, 'Hold', 'Press once', `feel ${a.id}`));
    out.push(el('h2', '', this.say('Pad', 'dim')), flip('Shake', f.rumble, () => { f.rumble = !f.rumble; if (f.rumble) this.o.pads.shake(0.6, 180); this.kept(); }, 'Off', 'On', 'feel rumble'));
    return out;
  }
  private file(): Node[] {
    const pick = el('input'); Object.assign(pick, { type: 'file', accept: '.json,application/json', hidden: true, tabIndex: -1 });
    pick.onchange = () => { const file = pick.files?.[0]; if (!file) return; void (file.size > 65536 ? Promise.resolve('') : file.text()).then(t => this.take(t), () => this.kept('That file could not be read')); };
    return [pick, this.word('Save to a file', () => { const a = el('a'); a.href = URL.createObjectURL(new Blob([this.p.file()], { type: 'application/json' })); a.download = 'rosse-controls.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); this.kept('Saved as rosse-controls.json'); }, 'word wide'),
      this.word('Load from a file', () => pick.click(), 'word wide'), this.word(this.sure ? 'Yes, put everything back' : 'Put everything back', () => { if (!this.sure) { this.sure = true; this.note = 'This clears all your changes'; this.draw(); return; } this.p.resetAll(); this.sure = false; this.kept('Everything is as it was'); }, this.sure ? 'word wide hot' : 'word wide', 'reset all')];
  }
  private take(t: string) { const got = Profile.read(t); if (got.broken) { this.kept('That is not a file of controls'); return; } const { hands } = this.o; got.profile.version = this.p.version + 1; hands.profile = got.profile; this.kept(got.dropped ? `Loaded, but ${got.dropped} could not be used` : 'Loaded'); }
  private kept(note = '') { this.note = this.o.changed() ? note : `${note ? `${note}. ` : ''}Lasts until the page closes`; this.draw(); }

  // ---- changing one
  private start(s: Slot, device: Device, place: number): void {
    this.note = ''; this.ask = { slot: s, device, place, began: performance.now() };
    // Fingers pick from a list: a gesture shown here would also press what is under it.
    if (device !== 'touch') this.listen(); this.draw(); this.tick();
  }
  private listen(): void {
    const a = this.ask!; a.clash = undefined; a.began = performance.now();
    a.capture = new Capture(a.slot, a.device, b => this.got(b), d => { a.note = `That is ${NAME[d]}. This page is for ${NAME[a.device]}`; a.began = performance.now(); this.question(); }, Object.keys(this.o.hands.state().down));
    this.o.hands.grab = e => a.capture!.take(e);
  }
  private drop(): void { this.ask = undefined; this.o.hands.grab = undefined; cancelAnimationFrame(this.raf); this.raf = 0; }
  private got(b: Binding | 'cancel'): void {
    const a = this.ask; if (!a) return;
    if (b === 'cancel') { this.end(''); return; }
    const why = this.p.refuse(a.slot.id, b);
    if (why) { a.note = why; if (a.device !== 'touch') this.listen(); this.question(); return; }
    if (!this.p.clashes(a.slot.id, b).length) { this.p.bind(a.slot.id, b, a.place); this.end(`${a.slot.label} is now ${words(b, this.o.layout, this.family)}`); return; }
    a.capture = undefined; this.o.hands.grab = undefined; a.clash = b; a.note = undefined; this.question(); focus(this.root.querySelector<HTMLElement>('.question button') ?? undefined);
  }
  private end(note: string): void {
    const a = this.ask!, key = `${a.slot.id} ${a.place}`; this.drop();
    if (note) { this.kept(note); if (this.p.feel.rumble) this.o.pads.shake(0.4, 80); } else this.draw();
    focus([...this.root.querySelectorAll<HTMLElement>('[data-key]')].find(e => e.dataset.key === key) ?? this.root.querySelector<HTMLElement>('.cell') ?? undefined);
  }
  /** The question is asked in the line itself, so the eye stays where it is. */
  private question(): void {
    const a = this.ask; this.root.classList.toggle('asks', !!a); if (!a) return;
    const row = this.root.querySelector<HTMLElement>(`[data-slot="${a.slot.id}"]`), f = this.root.querySelector('footer')!; if (!row) return;
    this.root.querySelector('.question')?.remove(); const q = el('div', 'question');
    if (a.clash) {
      const b = a.clash, gets = this.p.swap(a.slot.id, b, a.place, true), who = gets.map(g => g.slot.label).join(', '), old = gets.find(g => g.got);
      q.append(this.pic(b), this.say(`is ${who} now`, 'told'));
      const swap = this.word('Swap', () => { this.p.swap(a.slot.id, b, a.place); this.end(old ? `Swapped with ${old.slot.label}` : `${who} has none now`); }, 'word hot'), no = this.word('Cancel', () => this.end(''), 'word');
      row.after(q); q.append(el('span', 'choices', swap, no));
      f.replaceChildren(old ? el('span', 'hint', this.say(`Swap: ${old.slot.label} gets`, 'dim'), this.pic(binding(old.got!)!)) : this.say(`Swap: ${who} is left without one`, 'dim'));
    } else {
      const touch = a.device === 'touch', list = a.device === 'mouse' || touch ? this.choices(a.slot, a.device) : [];
      q.append(this.say(a.note ?? (touch ? 'Pick one' : a.device === 'mouse' ? 'Do it with the mouse here, or pick one' : a.device === 'pad' ? a.slot.end === 'whole' ? 'Push the new stick' : 'Press the new button' : 'Press the new key'), a.note ? 'told' : 'big'));
      if (list.length) q.append(el('div', 'picks', ...list)); if (!touch) q.append(this.bar(0));
      row.after(q); f.replaceChildren(el('span', 'hint', ...(a.device === 'pad' ? [this.say('Wait to keep the old one', 'dim')] : [this.pic({ input: 'Escape' }), this.say('Keep the old one', 'dim')])), ...(this.p.list(a.slot.id, a.device)[a.place] ? [this.word('Clear', () => this.clear(a.slot, a.device, a.place), 'word last')] : []));
      if (touch) focus(q.querySelector<HTMLElement>('button') ?? undefined);
    }
    q.scrollIntoView({ block: 'nearest' });
  }
  private choices(s: Slot, d: Device) {
    const names = d === 'touch' ? [...Array.from({ length: ON_SCREEN }, (_, i) => `touch:k${i + 1}`), 'touch:double', 'touch:tap2', 'touch:tap3', 'touch:out', 'touch:in', 'touch:drag', 'touch:drag2', 'touch:thumb'] : ['mouse:drag0', 'mouse:drag1', 'mouse:drag2', 'mouse:move', 'mouse:1', 'mouse:2', 'mouse:double', 'wheel:up', 'wheel:down'];
    return names.filter(n => !unfit(s, n) && !kept({ input: n })).map(n => this.button([this.pic({ input: n })], words({ input: n }, this.o.layout, this.family), () => this.got({ input: n }), 'cell', `pick ${n}`));
  }
  private clear(s: Slot, d: Device, place: number) { const had = this.p.list(s.id, d)[place]; this.p.clear(s.id, d, place); const key = `${s.id} 0`; this.drop(); this.kept(had ? `${s.label} cleared` : ''); focus([...this.root.querySelectorAll<HTMLElement>('[data-key]')].find(e => e.dataset.key === key)); }
  private bar(share: number) { const b = el('span', 'bar'), i = el('i'); i.style.width = `${100 * (1 - share)}%`; b.append(i); return b; }
  private tick = (): void => {
    cancelAnimationFrame(this.raf); this.raf = 0; const now = performance.now();
    if (this.learn) {
      const p = this.o.pads.strange.find(s => s.id === this.learn!.id), n = this.learn.of.n;
      if (!p) { this.learn = undefined; this.draw(); return; } this.learn.of.read(p, now);
      if (this.learn.of.done) { this.p.pads[p.id] = this.learn.of.map; this.learn = undefined; this.kept('The pad is ready'); return; }
      if (this.learn.of.n !== n) this.draw(); const i = this.root.querySelector<HTMLElement>('.asking i'); if (i) i.style.width = `${100 * (1 - this.learn.of.left(now))}%`;
    } else if (this.ask?.capture) {
      const share = (now - this.ask.began) / PATIENCE; if (share >= 1) { this.end(''); return; }
      const i = this.root.querySelector<HTMLElement>('.question i'); if (i) i.style.width = `${Math.ceil(24 * (1 - share)) / 24 * 100}%`;
    } else return;
    this.raf = requestAnimationFrame(this.tick);
  };
  /** The mouse while a new button is asked for: it is heard on the whole page of the menu, except on what can be clicked. */
  private mouse(e: globalThis.Event): void {
    const c = this.ask?.capture; if (!c || this.ask!.device !== 'mouse' || (e.target as Element).closest('button')) return; e.preventDefault();
    const say = (x: Event) => this.o.hands.say(x), at = e.timeStamp;
    if (e instanceof WheelEvent) { const y = e.deltaY || e.deltaX; if (Math.abs(y) > 2) say({ at, kind: 'step', input: y < 0 ? 'wheel:up' : 'wheel:down', x: Math.abs(y) }); return; }
    if (e.type !== 'pointerdown') return; const b = (e as PointerEvent).button; let { clientX: x, clientY: y } = e as PointerEvent; say({ at, kind: 'down', input: `mouse:${b}` });
    const move = (m: PointerEvent) => { say({ at: m.timeStamp, kind: 'drag', input: `mouse:drag${Math.min(b, 2)}`, x: m.clientX - x, y: m.clientY - y }); x = m.clientX; y = m.clientY; };
    const up = (m: PointerEvent) => { removeEventListener('pointermove', move); removeEventListener('pointerup', up); say({ at: m.timeStamp, kind: 'up', input: `mouse:${b}` }); }; addEventListener('pointermove', move); addEventListener('pointerup', up);
  }

  // ---- from the hands
  /** An action in the menu. */
  act(id: ActionId): void {
    if (!this.root.open || this.ask?.capture) { if (id === 'back' && this.ask) this.end(''); return; }
    if (id === 'back') { if (this.ask) this.end(''); else if (this.learn) { this.learn = undefined; this.draw(); } else this.hide(); return; }
    if (this.learn) return;
    const root = this.root.querySelector<HTMLElement>('.question') ?? this.root, here = document.activeElement instanceof HTMLElement && this.root.contains(document.activeElement) ? document.activeElement : undefined;
    if (id === 'pageback' || id === 'pagenext') { if (this.ask) return; const n = PAGES.findIndex(([p]) => p === this.page), to = PAGES[(n + (id === 'pagenext' ? 1 : PAGES.length - 1)) % PAGES.length]![0]; this.page = to; this.note = ''; this.sure = false; this.draw(); this.root.querySelector('.list')!.scrollTop = 0; focus(this.root.querySelector<HTMLElement>('.list button, .list input:not([hidden])') ?? undefined); return; }
    if (id === 'erase') { const [sid, place] = (here?.dataset.key ?? '').split(' '), s = slot(sid ?? ''); if (s && here!.classList.contains('cell') && !this.ask) this.clear(s, this.page as Device, Number(place)); return; }
    if (id === 'accept') { here?.click(); return; }
    if (here instanceof HTMLInputElement && here.type === 'range' && (id === 'menuleft' || id === 'menuright')) { if (id === 'menuright') here.stepUp(); else here.stepDown(); here.dispatchEvent(new globalThis.Event('input')); return; }
    const way = ({ menuup: 'up', menudown: 'down', menuleft: 'left', menuright: 'right' } as const)[id as 'menuup']; if (!way) return;
    this.note = ''; const box = (e: HTMLElement) => { const r = e.getBoundingClientRect(); return { it: e, x: r.x, y: r.y, w: r.width, h: r.height }; }, all = stops(root);
    focus(here && root.contains(here) ? next(all.filter(e => e !== here).map(box), box(here), way) : all[0]);
  }
  /** On the page of keys a key that is no part of the menu shows where it is used. */
  seek(input: string, mod?: string): void {
    if (this.page !== 'keys' || this.ask || !this.root.open) return; const now = performance.now(); if (now - this.at < 30) return; this.at = now;
    const hit = (want?: string) => SLOTS.find(s => this.p.list(s.id, 'keys').some(t => { const b = binding(t)!; return b.input === input && b.mod === want; })), s = (mod && hit(mod)) || hit(); if (!s) { this.note = `${words({ input }, this.o.layout, this.family)} is free`; this.foot(); return; }
    const place = this.p.list(s.id, 'keys').findIndex(t => text(binding(t)!).endsWith(input)); this.note = ''; const c = [...this.root.querySelectorAll<HTMLElement>('.cell')].find(e => e.dataset.key === `${s.id} ${place}`); c?.scrollIntoView({ block: 'center' }); focus(c); this.foot();
  }
}
