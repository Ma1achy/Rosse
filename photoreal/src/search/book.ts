// What a person did with names: renamed, marked, visited. Plain data, stored with the scene;
// renames are edits, laid over the universe, which stays as it is. Every change can be undone.
import { fromBytes, toBytes, whereKey, type Where } from '../names/pack';

export interface Note { where: Where; /** The user's own name. */ name?: string; mark?: true; /** Order of visits; higher is later. */ visit?: number }
type Step = { key: string; before: Note | undefined; after: Note | undefined };
const HEX = (b: Uint8Array) => Array.from(b, v => v.toString(16).padStart(2, '0')).join('');
const unhex = (s: string) => { if (!/^(?:[0-9a-f]{2}){1,300}$/.test(s)) throw new RangeError('Not an address'); return Uint8Array.from(s.match(/../g)!, v => parseInt(v, 16)); };
export const LONGEST = 60, MOST = 100000;
/** A name as typed, without signs that cannot be seen and without line breaks. Shown as text only, never as markup. */
export const clean = (s: string) => Array.from(s.normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}]/gu, ' ').replace(/\s+/g, ' ').trim()).slice(0, LONGEST).join('');

export interface SavedBook { format: 1; notes: { at: string; name?: string; mark?: true; visit?: number }[] }
export class Book {
  private notes = new Map<string, Note>(); private done: Step[] = []; private undone: Step[] = []; private visits = 0;
  /** Changes with every change: for those who keep an index. */ version = 0;
  get(w: Where) { return this.notes.get(whereKey(w)); }
  all(): IterableIterator<Note> { return this.notes.values(); }
  get size() { return this.notes.size; }
  private put(key: string, n: Note | undefined) { if (n && (n.name !== undefined || n.mark || n.visit !== undefined)) this.notes.set(key, n); else this.notes.delete(key); this.version++; }
  private change(w: Where, f: (n: Note) => Note) {
    const key = whereKey(w), before = this.notes.get(key), after = f(before ?? { where: w });
    if (!before && this.notes.size >= MOST) throw new RangeError('The book is full');
    this.put(key, after); this.done.push({ key, before, after }); if (this.done.length > 1000) this.done.shift(); this.undone = [];
  }
  /** An empty name gives the old one back. */
  rename(w: Where, name: string) { const t = clean(name); this.change(w, ({ name: _, ...n }) => t ? { ...n, name: t } : n); }
  mark(w: Where, on = true) { this.change(w, ({ mark: _, ...n }) => on ? { ...n, mark: true } : n); }
  /** Visits are not steps to undo. */
  visit(w: Where) { const key = whereKey(w); if (!this.notes.has(key) && this.notes.size >= MOST) return; this.put(key, { ...(this.notes.get(key) ?? { where: w }), visit: ++this.visits }); }
  undo() { return this.step(this.done, this.undone, 'before'); }
  redo() { return this.step(this.undone, this.done, 'after'); }
  private step(from: Step[], to: Step[], side: 'before' | 'after') {
    const s = from.pop();
    if (!s) return false;
    const now = this.notes.get(s.key), n = s[side];
    // a visit since then stays
    this.put(s.key, now?.visit !== undefined ? { ...(n ?? { where: now.where }), visit: now.visit } : n); to.push(s);
    return true;
  }
  save(): SavedBook { return { format: 1, notes: [...this.notes.values()].map(({ where, ...n }) => ({ at: HEX(toBytes(where)), ...n })) }; }
  /** Takes only what is well formed; the rest is dropped and counted. */
  static load(v: unknown): { book: Book; dropped: number } {
    const book = new Book(), list = (v as SavedBook | null)?.format === 1 && Array.isArray((v as SavedBook).notes) ? (v as SavedBook).notes.slice(0, MOST) : [];
    let dropped = 0;
    for (const n of list) try {
      const where = fromBytes(unhex(String(n.at))), name = typeof n.name === 'string' ? clean(n.name) : '', visit = Number.isSafeInteger(n.visit) && n.visit! >= 0 ? n.visit : undefined;
      book.put(whereKey(where), { where, ...name ? { name } : {}, ...n.mark === true ? { mark: true as const } : {}, ...visit !== undefined ? { visit } : {} });
      book.visits = Math.max(book.visits, visit ?? 0);
    } catch { dropped++; }
    return { book, dropped };
  }
}
