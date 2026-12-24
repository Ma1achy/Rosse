// The bare test page: one line in, plain rows out. All text goes in as text.
import { SearchClient, type Port } from '../../src/search/worker';
import { Book } from '../../src/search/book';
import { farSaid, type Hit, type Told } from '../../src/search/finder';
import type { Address, Vec3 } from '../../src/universe/interface';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, KEY = 'names-test-book';
const worker = new Worker(new URL('../../src/search/worker.ts', import.meta.url), { type: 'module' }), client = new SearchClient(worker as unknown as Port, { seed: 1, imagined: { life: true, people: true } });
let saved: unknown = null;
try { saved = JSON.parse(localStorage.getItem(KEY) ?? 'null'); } catch { /* begins empty */ }
const book = Book.load(saved).book;
const here: { galaxy: Address; at: Vec3 } = { galaxy: { level: 10, cell: [107, 334, 77], path: [0] }, at: [7000, 30, 5] };
const keep = () => { client.book(book); localStorage.setItem(KEY, JSON.stringify(book.save())); $('book').textContent = `${book.size} in the book`; };
const go = async () => { client.move(here); const g = await client.about({ galaxy: here.galaxy }); $('where').textContent = `${g?.title ?? g?.number ?? '?'}, ${farSaid(Math.hypot(...here.at))} from its centre`; };
async function ask() {
  const text = $<HTMLInputElement>('q').value, table = $('rows'), t = performance.now();
  table.replaceChildren(); $('state').textContent = text ? 'looking' : '';
  if (!text.trim()) { client.stop(); return; }
  let n = 0, last: Hit | Told | undefined;
  try {
    for await (const h of client.ask(text, { max: 30 })) {
      last = h; const tr = document.createElement('tr'), cell = (s: string) => { const td = document.createElement('td'); td.textContent = s; tr.append(td); return td; };
      if ('note' in h) cell(h.note).colSpan = 5;
      else {
        n++; cell(h.title ?? (h.name ? `(${h.name})` : '')).title = h.full ?? ''; cell(h.number ?? ''); cell(h.kind); cell(h.facts.join(', ')); const end = cell(h.distance === undefined ? '' : farSaid(h.distance));
        if (h.where) { const w = h.where, act = (label: string, f: () => void) => { const b = document.createElement('button'); b.textContent = label; b.onclick = f; end.append(' ', b); }; act('Mark', () => { book.mark(w); keep(); }); act('Rename', () => { const v = prompt('New name; empty gives the old one back', h.title ?? ''); if (v !== null) { book.rename(w, v); keep(); void ask(); } }); }
      }
      table.append(tr); $('state').textContent = `${n} so far`;
    }
  } catch (e) { $('state').textContent = e instanceof Error ? e.message : String(e); return; }
  if ($<HTMLInputElement>('q').value === text) $('state').textContent = `${n} in ${(performance.now() - t).toFixed(0)} ms${last && 'note' in last ? '' : ', done'}`;
}
$('q').addEventListener('input', () => void ask());
$('undo').onclick = () => { if (book.undo()) { keep(); void ask(); } }; $('redo').onclick = () => { if (book.redo()) { keep(); void ask(); } };
keep(); void go();
