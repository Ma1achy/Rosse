// node check.ts [way] : builds every use of every way with a coarse hand and says what fails, how large it is and what does not stand.
import { Scene } from '../living-ground/kit.ts';
import { Hands } from '../buildings/solid.ts';
import { raise } from '../buildings/kinds.ts';
import { least, stand } from '../buildings/stand.ts';
import { build, setFigure, USES } from './build.ts';
import { climeOf, ways } from './way.ts';
let bad = 0; for (const w of Object.values(ways())) { if (process.argv[2] && w.id !== process.argv[2]) continue; for (const use of USES) { try { const K = build(w, { use, seed: 3, wealth: 0.6 }), H = new Hands(new Scene(), 3, () => 0.4); setFigure(H, K); raise(H, K, { years: 30 }); let lo = 1e9, hi = -1e9, nan = 0; for (let i = 2; i < 3 * H.M.nv; i += 3) { const z = H.M.p.a[i]!; if (!Number.isFinite(z)) nan++; else { lo = Math.min(lo, z); hi = Math.max(hi, z); } } const l = K.wings.length && use === 'home' ? least(stand({ ...K, more: undefined } as never, climeOf(w))) : null; if (nan || hi > 260 || (l && l.margin < 1) || hi < 0.5) { bad++; console.log(w.id, use, nan ? `NaN ${nan}` : '', `top ${hi.toFixed(1)}`, l ? `${l.part} ${l.what} ${l.margin.toFixed(2)}` : ''); } } catch (e) { bad++; console.log(w.id, use, String((e as Error).stack).split('\n').slice(0, 3).join(' | ')); } } } console.log('bad', bad);
