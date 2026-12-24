// Search off the main thread. One question at a time: a new one stops the last.
import { Book, type SavedBook } from './book';
import { Finder, type AskOptions, type Hit, type Look, type Told } from './finder';
import type { Imagined } from '../contents/systems';
import type { Where } from '../names/pack';

export type ToSearch =
  | { do: 'open'; seed?: number; imagined?: Imagined }
  | { do: 'move'; to: Partial<Look> }
  | { do: 'ask'; id: number; text: string; options?: Omit<AskOptions, 'signal'> }
  | { do: 'stop' }
  | { do: 'book'; saved: SavedBook }
  | { do: 'about'; id: number; where: Where };
/** `done`: no more for this question. */
export type FromSearch = { id: number; hits: (Hit | Told)[]; done: boolean; error?: string };

export function serveSearch(post: (m: FromSearch) => void) {
  let finder: Finder | undefined, stop: AbortController | undefined;
  return async (m: ToSearch) => {
    if (m.do === 'open') { finder = new Finder({ seed: m.seed, imagined: m.imagined }); return; }
    finder ??= new Finder();
    if (m.do === 'stop') { stop?.abort(); return; }
    if (m.do === 'book') { finder.book = Book.load(m.saved).book; return; }
    if (m.do === 'move') { try { finder.move(m.to as Look); } catch (e) { post({ id: 0, hits: [], done: true, error: e instanceof Error ? e.message : String(e) }); } return; }
    if (m.do === 'about') { const h = finder.about(m.where); post({ id: m.id, hits: h ? [h] : [], done: true }); return; }
    stop?.abort();
    const mine = stop = new AbortController();
    try { for await (const h of finder.ask(m.text, { ...m.options, signal: mine.signal })) { if (mine.signal.aborted) break; post({ id: m.id, hits: [h], done: false }); } } catch (e) { post({ id: m.id, hits: [], done: true, error: e instanceof Error ? e.message : String(e) }); return; }
    post({ id: m.id, hits: [], done: true });
  };
}
/** What a page needs of a worker. */
export interface Port { postMessage(m: unknown): void; onmessage: ((e: { data: FromSearch }) => void) | null; terminate?(): void }
/** The page's side: `for await (const hit of client.ask('ringed planet'))`. Asking again ends the question before. */
export class SearchClient {
  private next = 1; private now: { id: number; push(m: FromSearch): void } | undefined; private waits = new Map<number, (h: Hit | null) => void>();
  constructor(private readonly port: Port, o: { seed?: number; imagined?: Imagined } = {}) {
    port.onmessage = ({ data }) => { const w = this.waits.get(data.id); if (w) { this.waits.delete(data.id); w((data.hits[0] as Hit | undefined) ?? null); } else if (this.now?.id === data.id) this.now.push(data); };
    this.send({ do: 'open', ...o });
  }
  private send(m: ToSearch) { this.port.postMessage(m); }
  move(to: Partial<Look>) { this.send({ do: 'move', to }); }
  /** Send after every change of the book. */ book(b: Book) { this.send({ do: 'book', saved: b.save() }); }
  about(where: Where) { return new Promise<Hit | null>(yes => { const id = this.next++; this.waits.set(id, yes); this.send({ do: 'about', id, where }); }); }
  stop() { this.send({ do: 'stop' }); this.now?.push({ id: this.now.id, hits: [], done: true }); }
  async *ask(text: string, options?: Omit<AskOptions, 'signal'>): AsyncGenerator<Hit | Told> {
    this.now?.push({ id: this.now.id, hits: [], done: true });
    const id = this.next++, queue: FromSearch[] = [];
    let wake: (() => void) | undefined;
    this.now = { id, push: m => { queue.push(m); wake?.(); } };
    this.send({ do: 'ask', id, text, options });
    try {
      for (;;) {
        while (!queue.length) await new Promise<void>(r => { wake = r; });
        const m = queue.shift()!;
        yield* m.hits;
        if (m.error) throw new Error(m.error);
        if (m.done) return;
      }
    } finally { if (this.now?.id === id) { this.now = undefined; this.send({ do: 'stop' }); } }
  }
}
const here = globalThis as unknown as { WorkerGlobalScope?: unknown; postMessage(m: unknown): void; onmessage: ((e: { data: ToSearch }) => void) | null };
if (here.WorkerGlobalScope) { const answer = serveSearch(m => here.postMessage(m)); here.onmessage = e => void answer(e.data); }
