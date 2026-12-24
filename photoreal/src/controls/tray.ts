/** What is on the screen for fingers, and the list of all actions: each a thing that is there only when it is asked for. */
import { SLOTS, type ActionId, type Context, type Slot } from './actions';
import type { Hands } from './hands';
import { ON_SCREEN, type Device } from './inputs';
import { focus, stops, walk } from './nav';
import { identify, type Pads } from './pads';
import { drawing, hintFor, line, svg, type Layout } from './picture';
import './menu.css';

const bits = (s: string, label = s) => { const e = document.createElement('span'); e.className = 'px'; e.innerHTML = svg(line(s), 2, label); return e; };
/** Steps that one press on a turning or sliding thing lasts: a quarter of a second. */
const NUDGE = 30;
/** A button that acts while it is down. */
function holds(b: HTMLElement, hands: Hands, id: () => string | undefined): void {
  let now: string | undefined; const off = () => { if (now) hands.force(now, false); now = undefined; b.classList.remove('down'); };
  b.addEventListener('pointerdown', e => { e.preventDefault(); now = id(); if (!now) return; b.setPointerCapture(e.pointerId); b.classList.add('down'); hands.force(now, true); }); b.addEventListener('pointerup', off); b.addEventListener('pointercancel', off); b.addEventListener('lostpointercapture', off);
}

/** Up to six keys at the lower right, with what they do in words, while fingers are in use. */
export class ScreenKeys {
  readonly root = document.createElement('div'); private keys: HTMLButtonElement[] = []; private was = '';
  constructor(private hands: Hands, private context: () => Context, more: () => void) {
    this.root.className = 'screen-keys'; this.root.hidden = true;
    for (let i = 1; i <= ON_SCREEN; i++) {
      const b = document.createElement('button'), input = `touch:k${i}`; b.type = 'button'; this.keys.push(b); this.root.append(b);
      const say = (kind: 'down' | 'up') => (e: PointerEvent) => { e.preventDefault(); if (kind === 'down') b.setPointerCapture(e.pointerId); b.classList.toggle('down', kind === 'down'); hands.say({ at: e.timeStamp, kind, input }); };
      b.onpointerdown = say('down'); b.onpointerup = say('up'); b.onpointercancel = say('up');
    }
    const all = document.createElement('button'); all.type = 'button'; all.className = 'all'; all.ariaLabel = 'All actions'; all.append(bits('...', '')); all.onclick = more; this.root.append(all); document.body.append(this.root);
  }
  /** `on`: fingers were used last and nothing else is open. */
  update(on: boolean): void {
    const c = this.context(), key = on ? `${c} ${this.hands.profile.version}` : ''; if (key === this.was) return; this.was = key; this.root.hidden = !on; if (!on) return;
    this.keys.forEach((b, i) => { const s = SLOTS.find(x => x.action.in.includes(c) && this.hands.profile.list(x.id, 'touch').includes(`touch:k${i + 1}`)); b.hidden = !s; if (s) { b.ariaLabel = s.label; b.replaceChildren(bits(s.label, '')); } });
  }
}

/** Everything that can be done here, in one narrow list at the side. The world stays in view and moves with it. */
export class AllActions {
  readonly root = document.createElement('dialog'); private where: Context = 'orbit';
  constructor(private o: { hands: Hands; pads: Pads; layout: Layout; idle?: ReadonlySet<ActionId>; closed?: () => void }) { this.root.className = 'cam-menu side'; this.root.setAttribute('aria-label', 'All actions'); document.body.append(this.root); }
  get open() { return this.root.open; }
  show(where: Context): void { this.where = where; this.draw(); this.root.show(); focus(stops(this.root)[0]); }
  hide(): void { if (!this.root.open) return; this.root.close(); this.o.closed?.(); }
  private slots(): Slot[] { return SLOTS.filter(s => s.action.in.includes(this.where) && s.end !== 'whole' && s.action.id !== 'all' && !this.o.idle?.has(s.action.id)); }
  private draw(): void {
    const { hands, layout, pads } = this.o, d: Device = hands.device, family = pads.latest ? identify(pads.latest.id).family : 'letters', list = document.createElement('div'); list.className = 'list';
    for (const s of this.slots()) {
      const b = document.createElement('button'), hint = hintFor(hands.profile.all(s.id), d); b.type = 'button'; b.className = 'row'; b.dataset.slot = s.id; b.ariaLabel = s.label; const name = bits(s.label, ''); name.classList.add('name'); b.append(name);
      if (hint) { const e = document.createElement('span'); e.className = 'px'; e.innerHTML = svg(drawing(hint, layout, family), 2); b.append(e); }
      if (s.action.kind === 'press') b.onclick = () => { this.hide(); hands.ask(s.action.id); };
      else { holds(b, hands, () => s.id); b.onclick = e => { if (!e.detail) this.nudge(s); }; }
      list.append(b);
    }
    const head = document.createElement('header'), x = document.createElement('button'); x.type = 'button'; x.className = 'close'; x.ariaLabel = 'Close'; x.append(bits('×', '')); x.onclick = () => this.hide(); const t = bits('All actions'); t.classList.add('title'); head.append(t, x); this.root.replaceChildren(head, list);
  }
  private on = new Set<string>();
  /** From a key or a pad: a turn goes on for a moment; what is held stays until it is chosen again. */
  private nudge(s: Slot): void { if (s.action.kind !== 'hold') { this.o.hands.force(s.id, NUDGE); return; } const on = !this.on.delete(s.id); if (on) this.on.add(s.id); this.o.hands.force(s.id, on); this.root.querySelector(`[data-slot="${s.id}"]`)?.classList.toggle('on', on); }
  act(id: ActionId): void { if (id === 'back') this.hide(); else walk(this.root, id); }
}
