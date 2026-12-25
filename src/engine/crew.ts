/**
 * Workers for jobs.ts. Each holds two jobs, so that it need not wait for the page between them; one that hangs is stopped and replaced. One worker is always free of late work (Crew.takes):
 * a job cannot be broken off, and near ground would wait behind a minute of far wood. Where there is one worker only, a second starts when near work comes while that one is at late work.
 */
import { arraysOf, type Crew, type JobSource } from './jobs';

export interface CrewCall { id: number; source: string; job: string; data: unknown }
/** Something to know, in place of a call. */
export interface CrewNews { topic: string; value: unknown }
export type CrewReply = { id: number; made: object } | { id: number; error: string };
interface Call { source: string; job: string; data: unknown; estimateMs: number; alone?: string | undefined; late: boolean; yes: (made: object) => void; no: (e: Error) => void }
interface Hand { worker: Worker; calls: Map<number, Call>; /** Whose jobs all come here (Job.alone). */ holds: Set<string>; timer?: ReturnType<typeof setTimeout> }

const EACH = 2;
/** Longer than this, or than twenty times its own estimate, and a job is taken for hung. */
const LONGEST_MS = 20000;

export function workerCrew(make: () => Worker, hands = Math.max(1, Math.min(4, (globalThis.navigator?.hardwareConcurrency ?? 4) - 3))): Crew {
  const all: Hand[] = [], news: { topic: string; name: string; value: unknown }[] = [];
  const most = Math.max(2, hands), late = (h: Hand) => [...h.calls.values()].some(c => c.late), least = (l: Hand[]) => l.reduce<Hand | undefined>((a, b) => a && a.calls.size <= b.calls.size ? a : b, undefined);
  let next = 1;
  /** The worker for such work now; 'new' for one that is still to start, undefined where it has to wait. */
  const place = (slow: boolean, alone?: string): Hand | 'new' | undefined => {
    const own = alone === undefined ? undefined : all.find(h => h.holds.has(alone)), at = all.filter(late), clear = all.filter(h => !at.includes(h)), room = (h?: Hand) => h && h.calls.size < EACH ? h : undefined;
    const more = !slow || at.length < most - 1;
    if (own) return !slow || at.includes(own) || more ? room(own) : undefined;
    if (!slow) return clear.find(h => !h.calls.size) ?? (all.length < hands || !clear.length && all.length < most ? 'new' : room(least(clear)));
    return more && (clear.find(h => !h.calls.size) ?? (all.length < hands ? 'new' : undefined)) || room(least(at)) || (more ? room(least(clear)) : undefined);
  };
  const lose = (h: Hand, why: string) => {
    clearTimeout(h.timer); h.worker.terminate();
    const at = all.indexOf(h); if (at >= 0) all.splice(at, 1);
    const [first, ...rest] = h.calls.values();
    h.calls.clear();
    first?.no(new Error(why));
    // The one behind it did nothing wrong: another worker takes it.
    for (const c of rest) give(c);
  };
  // The one being worked on is the oldest; the other waits its turn.
  const watch = (h: Hand) => {
    clearTimeout(h.timer);
    const c = h.calls.values().next().value;
    if (c) { const ms = Math.max(LONGEST_MS, 20 * c.estimateMs); h.timer = setTimeout(() => lose(h, `no answer after ${ms} ms`), ms); }
  };
  const start = (): Hand => {
    const h: Hand = { worker: make(), calls: new Map(), holds: new Set() };
    h.worker.onmessage = ({ data: r }: MessageEvent<CrewReply>) => {
      const c = h.calls.get(r.id);
      h.calls.delete(r.id); watch(h);
      if ('made' in r) c?.yes(r.made); else c?.no(new Error(r.error));
    };
    h.worker.onerror = e => lose(h, e.message || 'the worker did not start');
    all.push(h);
    for (const { topic, value } of news) h.worker.postMessage({ topic, value } satisfies CrewNews);
    return h;
  };
  const give = (c: Call) => {
    try {
      const own = c.alone === undefined ? undefined : all.find(x => x.holds.has(c.alone!)), at = place(c.late, c.alone);
      // Whoever gives without having asked, and the second job of a worker that was lost, go where the fewest wait.
      const h = at === 'new' ? start() : at ?? own ?? least(all) ?? start(), id = next++;
      if (c.alone !== undefined) h.holds.add(c.alone);
      h.calls.set(id, c);
      if (h.calls.size === 1) watch(h);
      h.worker.postMessage({ id, source: c.source, job: c.job, data: c.data } satisfies CrewCall);
    } catch (e) { c.no(e instanceof Error ? e : new Error(String(e))); }
  };
  return {
    size: most * EACH,
    takes: (slow, alone) => !!place(slow, alone),
    know: (topic, name, value) => {
      if (news.some(n => n.topic === topic && n.name === name)) return;
      const old = news.filter(n => n.topic === topic); if (old.length > 1) news.splice(news.indexOf(old[0]!), 1);
      news.push({ topic, name, value });
      for (const h of all) h.worker.postMessage({ topic, value } satisfies CrewNews);
    },
    run: (source, job, data, estimateMs, alone, late = false) => new Promise((yes, no) => give({ source, job, data, estimateMs, alone, late, yes, no })),
    stop: () => { for (const h of all.splice(0)) { clearTimeout(h.timer); h.worker.terminate(); } },
  };
}

/** The worker's side. The list of sources is handed in: the engine names none. */
export function answer(sources: readonly JobSource[]): (call: CrewCall) => { reply: CrewReply; move: Transferable[] } {
  return ({ id, source, job, data }) => {
    try {
      const work = sources.find(k => k.id === source)?.jobs?.[job];
      if (!work) throw new Error(`No job '${job}' of '${source}'`);
      const made = work.run(data);
      return { reply: { id, made }, move: arraysOf(made) };
    } catch (e) { return { reply: { id, error: e instanceof Error ? e.stack ?? e.message : String(e) }, move: [] }; }
  };
}
