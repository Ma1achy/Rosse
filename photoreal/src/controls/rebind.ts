/**
 * Changing one binding, without a page: whichever interface draws it asks this. `start` listens for the next key or button; then either the change
 * is made (`ended` with a sentence), or `ask` says why not, or who has it already and what a swap would give them.
 */
import type { Slot } from './actions';
import { Capture } from './capture';
import type { Hands } from './hands';
import { ON_SCREEN, binding, kept, unfit, type Binding, type Device } from './inputs';

/** How long an unanswered question stays, ms: with a pad alone, waiting is the way to say no. */
export const PATIENCE = 8000;
const NAME: Record<Device, string> = { keys: 'a key', mouse: 'the mouse', pad: 'the pad', touch: 'the screen' };
export interface Ask {
  slot: Slot; device: Device; /** First or second. */ place: number; began: number; /** False: nothing is listened for, only `give` and `cancel` count. */ listens: boolean;
  /** Why the last try would not do. */ note?: string;
  /** What was pressed belongs to `has` already. `swap` gives them the old one, if it fits. */ clash?: { b: Binding; has: readonly { slot: Slot; got?: string }[] };
}
export interface RebindOptions {
  hands: Hands; /** A binding in words. */ words: (b: Binding) => string;
  /** `ask` is another one, or says something new. */ asked: (a: Ask) => void;
  /** It is over. `note`: what was changed; empty if nothing was. */ ended: (note: string, was: Ask) => void;
}
export class Rebind {
  ask?: Ask;
  constructor(private o: RebindOptions) {}
  start(slot: Slot, device: Device, place = 0, now = performance.now()): void {
    this.ask = { slot, device, place, began: now, listens: false };
    // Fingers pick from a list: a gesture shown here would also press what is under it.
    if (device !== 'touch') this.listen(now); this.o.asked(this.ask);
  }
  private listen(now = performance.now()): void {
    const a = this.ask!; delete a.clash; a.began = now; a.listens = true;
    const c = new Capture(a.slot, a.device, b => this.give(b), d => { a.note = `That is ${NAME[d]}. This page is for ${NAME[a.device]}`; a.began = performance.now(); this.o.asked(a); }, Object.keys(this.o.hands.state().down));
    this.o.hands.grab = e => c.take(e);
  }
  private quiet(a: Ask): void { if (a.listens) { a.listens = false; this.o.hands.grab = undefined; } }
  private end(note: string): void { const a = this.ask; if (!a) return; this.quiet(a); this.ask = undefined; this.o.ended(note, a); }
  /** Pressed, or chosen from a list. */
  give(b: Binding | 'cancel'): void {
    const a = this.ask, p = this.o.hands.profile; if (!a) return;
    if (b === 'cancel') { this.end(''); return; }
    const why = p.refuse(a.slot.id, b);
    if (why) { a.note = why; if (a.device !== 'touch') this.listen(); this.o.asked(a); return; }
    if (!p.clashes(a.slot.id, b).length) { p.bind(a.slot.id, b, a.place); this.end(`${a.slot.label} is now ${this.o.words(b)}`); return; }
    this.quiet(a); delete a.note; a.clash = { b, has: p.swap(a.slot.id, b, a.place, true) }; this.o.asked(a);
  }
  swap(): void {
    const a = this.ask; if (!a?.clash) return; const { b, has } = a.clash, to = has.find(h => h.got);
    this.o.hands.profile.swap(a.slot.id, b, a.place); this.end(to ? `Swapped with ${to.slot.label}` : `${has.map(h => h.slot.label).join(', ')} has none now`);
  }
  cancel(): void { this.end(''); }
  /** Leaves this place empty. */
  clear(): void { const a = this.ask; if (!a) return; const p = this.o.hands.profile, had = p.list(a.slot.id, a.device)[a.place]; p.clear(a.slot.id, a.device, a.place); this.end(had ? `${a.slot.label} cleared` : ''); }
  /** Share of the patience used, 0 to 1. Once a frame: at 1 the old one stays. */
  tick(now: number): number { const a = this.ask; if (!a?.listens) return 0; const x = Math.min(1, Math.max(0, (now - a.began) / PATIENCE)); if (x >= 1) this.end(''); return x; }
  /** What the slot has now in the place that is asked about. */
  get old(): Binding | undefined { const a = this.ask, t = a && this.o.hands.profile.list(a.slot.id, a.device)[a.place]; return t ? binding(t) : undefined; }
}
/** What can be picked from a list where showing it by hand is awkward: gestures and mouse. */
export const choices = (s: Slot, d: Device): Binding[] => (d === 'touch' ? [...Array.from({ length: ON_SCREEN }, (_, i) => `touch:k${i + 1}`), 'touch:double', 'touch:tap2', 'touch:tap3', 'touch:out', 'touch:in', 'touch:drag', 'touch:drag2', 'touch:thumb']
  : d === 'mouse' ? ['mouse:drag0', 'mouse:drag1', 'mouse:drag2', 'mouse:move', 'mouse:1', 'mouse:2', 'mouse:double', 'wheel:up', 'wheel:down'] : []).map(input => ({ input })).filter(b => !unfit(s, b.input) && !kept(b));
