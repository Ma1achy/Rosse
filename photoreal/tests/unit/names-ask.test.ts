import { describe, expect, it } from 'vitest';
import { read } from '../../src/search/ask';
import { Book, clean } from '../../src/search/book';
import { slipsBetween, Finder, type Hit } from '../../src/search/finder';
import { SearchClient, serveSearch, type Port, type ToSearch } from '../../src/search/worker';
import type { Where } from '../../src/names/pack';

const W: Where = { galaxy: { level: 10, cell: [107, 334, 77], path: [0] } }, V: Where = { ...W, inner: { family: 'red dwarf', cell: [1, 2, 3], index: 0 } };
const q = (t: string) => { const r = read(t); return r.rest ? null : r.question; };
describe('questions', () => {
  it('are read as meant', () => {
    expect(q('barred spiral')).toMatchObject({ aim: { of: 'galaxy', kinds: ['barred spiral'] }, order: 'near' });
    expect(q('ringed planet')).toMatchObject({ aim: { of: 'world' }, ringed: true });
    expect(q('ocean world with two suns')).toMatchObject({ aim: { of: 'world', kinds: ['ocean world'] }, range: { suns: [2, 2] } });
    expect(q('nearest black hole')).toMatchObject({ aim: { families: ['black hole'] }, order: 'near' });
    expect(q('biggest galaxy')).toMatchObject({ aim: { of: 'galaxy' }, order: 'big' });
    expect(q('the brightest stars')).toMatchObject({ aim: { of: 'thing' }, order: 'bright' });
    expect(q('planets warmer than 300 K')!.range.kelvin).toEqual([300, Infinity]); expect(q('planet between 0 and 30 °C')!.range.kelvin).toEqual([273.15, 303.15]);
    expect(q('stars within 100 light years')!.range.distance![1]).toBeCloseTo(30.66, 1);
    expect(q('gas giants with at least five moons')!.range.moons).toEqual([5, Infinity]); expect(q('moon bigger than earth')!.range.radius).toEqual([1, Infinity]);
    expect(q('nebulae')).toMatchObject({ aim: { of: 'thing' } }); expect(q('biggest cluster of galaxies')).toMatchObject({ aim: { cluster: true }, order: 'big' }); expect(q('my bookmarks')).toMatchObject({ book: 'mark' });
    expect(q('volcano')).toMatchObject({ aim: { of: 'place', kind: 'fire mountain' } });
  });
  it('leave names alone', () => { for (const t of ['Tolvane', 'Sarreth 41', 'Old Grunda', 'Teacup Nebula', 'Starling', 'planet of dreams']) expect(q(t), t).toBeNull(); });
  it('stand any text', () => { let s = 9; const r = (n: number) => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s % n; }; const bits = ['star', ' ', 'with', '1e99', 'K', '\u0000', '((', '-', 'warmer than', '9'.repeat(40), 'suns', '%', '🜂', 'x', 'nearest', 'UnS ', ',']; for (let i = 0; i < 5000; i++) { const t = Array.from({ length: r(12) }, () => bits[r(bits.length)]).join(r(2) ? ' ' : ''); const a = read(t); for (const v of Object.values(a.question?.range ?? {})) expect(v.some(Number.isNaN)).toBe(false); } });
});
describe('slips', () => it('are counted', () => { const d = (a: string, b: string, s = false) => slipsBetween(a, b, 3, s); expect(d('tolvane', 'tolvane')).toBe(0); expect(d('tolvnae', 'tolvane')).toBe(1); expect(d('tolvne', 'tolvane')).toBe(1); expect(d('talvena', 'tolvane')).toBe(3); expect(d('tolv', 'tolvane', true)).toBe(0); expect(d('tilv', 'tolvane', true)).toBe(1); expect(d('abcdefgh', 'x')).toBe(4); }));
describe('the book', () => {
  it('undoes, redoes and is saved as plain data', () => {
    const b = new Book(); b.rename(W, 'Home'); b.rename(W, 'Old Home'); b.mark(V); b.visit(V);
    b.undo(); expect(b.get(V)).toMatchObject({ visit: 1 }); expect(b.get(V)!.mark).toBeUndefined(); b.undo(); expect(b.get(W)!.name).toBe('Home'); b.redo(); expect(b.get(W)!.name).toBe('Old Home'); b.undo(); b.undo(); expect(b.get(W)).toBeUndefined(); expect(b.undo()).toBe(false); b.redo();
    const { book, dropped } = Book.load(JSON.parse(JSON.stringify(b.save()))); expect(dropped).toBe(0); expect(book.save()).toEqual(b.save()); book.rename(W, '  '); expect(book.get(W)).toBeUndefined();
  });
  it('takes nothing ill formed', () => { expect(Book.load(null).book.size).toBe(0); expect(Book.load({ format: 1, notes: [{ at: 'zz' }, { at: 'ff'.repeat(50) }, null, { at: '00', name: 'x' }, 7] })).toMatchObject({ dropped: 5 }); expect(clean('a\u202eb\n\u0000 <b>  c')).toBe('a b <b> c'); expect(clean('é'.repeat(200)).length).toBe(60); });
});
describe('a worker', () => it('answers the same as the finder, and drops an old question for a new one', async () => {
  const port: Port = { postMessage: () => {}, onmessage: null }, serve = serveSearch(m => queueMicrotask(() => port.onmessage?.({ data: structuredClone(m) })));
  port.postMessage = m => void serve(structuredClone(m) as ToSearch);
  const c = new SearchClient(port), f = new Finder(), at = { galaxy: W.galaxy, at: [7000, 30, 5] as [number, number, number] }; c.move(at); f.move(at);
  const old = (async () => { const o: unknown[] = []; for await (const h of c.ask('biggest planet', { reach: 500 })) if (!('note' in h)) o.push(h); return o; })();
  await new Promise(r => setTimeout(r, 30));
  const got: Hit[] = []; for await (const h of c.ask('ringed planet', { max: 5 })) got.push(h as Hit);
  expect(await old).toEqual([]);
  expect(got).toEqual([...f.walk('ringed planet', { max: 5 })].filter(Boolean)); expect(got.length).toBe(5);
  expect((await c.about(got[0]!.where!))!.number).toBe(got[0]!.number);
}));
