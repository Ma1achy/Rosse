// What the engine calls. Off by default: with `imaginedLife` false every star is exactly as it was and nothing is worked out.
import { infection, outbreak, outbreaksNear, chooseQuarry, seenAt, type Infection, type Outbreak, type Seeding, type Star } from './rules.ts';
export interface Edit { /** Infect this star at a year. */ star: number; begins: number; line: number }
export interface Region { /** Record of a star at a year of its own clock. */ at(id: number, t: number): Infection | null; /** The same as a watcher at a distance sees it. */ seen(id: number, t: number, parsecs: number): Infection | null; seeded: Seeding[]; outbreaks: Outbreak[] }
/** Works out all that can touch a list of stars about a place. For a worker, not a frame: some ten seconds for a full outbreak today (see the document). `stars(at, r)` gives the engine's own systems. */
export function region(seed: number, at: [number, number, number], r: number, t: number, stars: (at: [number, number, number], r: number) => Star[], o: { imaginedLife?: boolean; edits?: Edit[] } = {}): Region {
  if (!o.imaginedLife) return { at: () => null, seen: () => null, seeded: [], outbreaks: [] };
  const list = outbreaksNear(seed, at, t, r), all = new Map<number, Star>(), out: Outbreak[] = [];
  for (const b of list) { const s = stars(b.at, 60), d = (q: Star) => (q.x - b.at[0]) ** 2 + (q.y - b.at[1]) ** 2 + (q.z - b.at[2]) ** 2; for (const q of s) all.set(q.id, q); const first = s.filter(q => chooseQuarry(q) >= 0).sort((a, c) => d(a) - d(c) || a.id - c.id)[0]; if (first) out.push(outbreak(s, first, b.begins, b.line)); }
  for (const e of o.edits ?? []) { const s = stars(at, r); for (const q of s) all.set(q.id, q); const f = s.find(q => q.id === e.star); if (f) out.push(outbreak(s, f, e.begins, e.line)); }
  // A star reached by two lines keeps the first to land; ties go to the lower line.
  const pick = (id: number) => { let c = null as ReturnType<Outbreak['courses']['get']> | null; for (const b of out) { const x = b.courses.get(id); if (x && (!c || x.t0 < c.t0 || (x.t0 === c.t0 && x.line < c.line))) c = x; } return c; };
  const read = (id: number, y: number) => { const s = all.get(id), c = pick(id); return s && c ? infection(s, c, y) : null; };
  return { at: read, seen: (id, y, pc) => read(id, seenAt(y, pc)), seeded: out.flatMap(b => b.seeded).sort((a, b) => a.year - b.year || a.star - b.star || a.world - b.world), outbreaks: out };
}
