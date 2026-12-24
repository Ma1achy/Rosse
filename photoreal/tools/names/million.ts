// A million names, read back and checked. Run: see README.md. Takes the share [i, n] as arguments.
import { Lexicon, mix, TONGUES } from '../../src/names/sounds';
import { KNOWN, why } from '../../src/names/refuse';
import { Namer } from '../../src/names/name';
import type { Sky } from '../../src/universe/catalogue';

const [i = 0, n = 1] = process.argv.slice(2).map(Number), known = new Set(KNOWN), N = new Namer(null as unknown as Sky, 1);
const out = { names: 0, none: 0, wrongWay: 0, refused: 0, knownInside: 0, twoWordsRude: 0, lengths: [] as number[] }, odd: string[] = [];
let last = "", lex = new Lexicon(TONGUES[0]!, 1);
const look = (w: string | null, back: () => boolean) => {
  if (!w) { out.none++; return; }
  out.names++; out.lengths[w.length] = (out.lengths[w.length] ?? 0) + 1;
  if (!back()) out.wrongWay++;
  if (why(w)) out.refused++;
  // a second look, looser: a long known name anywhere inside, and what two names in a row spell
  for (let a = 0; a + 6 <= w.length; a++) for (let b = a + 6; b <= w.length; b++) if (known.has(w.slice(a, b).toLowerCase())) { out.knownInside++; if (odd.length < 40) odd.push(w); }
  if (why(`${last}, ${w}`) === 'rude') out.twoWordsRude++;
  last = w;
};
const each = Math.floor(1e6 / n);
for (let q = 0; q < each; q++) {
  const s = q * n + i;
  if (q % 10 === 0) { const r = [mix(s, 1) % 111 - 55, mix(s, 2) % 111 - 55, mix(s, 3) % 111 - 55] as [number, number, number], w = N.regionWord(r); look(w, () => N.regionOf(w!)?.join() === r.join()); continue; }
  if (q % 200 === 1) lex = new Lexicon(TONGUES[mix(s, 4) % TONGUES.length]!, mix(s, 5));
  // numbers as they are used: most are small
  const v = Math.floor(2 ** (17 * ((mix(s, 6) + 0.5) / 2 ** 32))), w = lex.word(v); look(w, () => lex.index(w!) === v);
}
console.log(JSON.stringify({ ...out, odd }));
