// The designs of aliens-2, written over into the shared body builder's record, so that one builder, one gait and one tool serve them all.
// node anchors.ts: writes anchors/NAME.body for the thirty-six ideas and the six finished plans.
import { writeFileSync } from 'node:fs';
import { type Limb, type Plan, limbs, where } from '../life-core/anatomy.ts';
import { IDEAS, PERSON } from '../aliens-2/ideas.ts';
import { SIX } from '../aliens-2/six.ts';
type V3 = [number, number, number];
const F = (x: number) => String(+x.toFixed(4)), len = (a: V3, b: V3) => Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
const HEAD: Record<string, string> = { trunk: 'trunk', bear: 'limb', neck: 'neck', head: 'head', steer: 'tail' };
export function record(P: Plan, name = P.name): string {
  const L = limbs(P), by = new Map<Limb, { name: string; at: number[]; pts: V3[]; pair: boolean }>(), out: string[] = [], loft: string[] = [], marks: string[] = [], sided = (l: Limb): boolean => !!l.a.pair || (!!l.parent && sided(l.parent)); let lo = 1e9, hi = -1e9; const used = new Map<string, number>();
  L.forEach((l) => {
    if (l.a.carve || l.a.hidden || l.a.thread) return; const pair = sided(l); if (pair && l.side === -1) return; const soft = (l.a.soft ?? 0.35) > 0.7 && l.a.does !== 'bear', n = l.a.pieces.length * (soft ? 2 : 1), pts: V3[] = [], at: number[] = [];
    if (soft) for (let i = 0; i <= n; i++) { at.push(i / n); pts.push(where(l, i / n).p as V3); } else { const s = [0]; l.joints.slice(1).forEach((p, i) => s.push(s[i]! + len(l.joints[i]! as V3, p as V3))); l.joints.forEach((p, i) => { at.push(s[i]! / s[s.length - 1]!); pts.push(p as V3); }); }
    const base = HEAD[l.a.does] ?? 'arm', k = used.get(base) ?? 0; used.set(base, k + 1); const nm = `${base}${String.fromCharCode(97 + k % 26)}${k >= 26 ? Math.floor(k / 26) : ''}-`, me = { name: nm, at, pts, pair }; by.set(l, me); const par = l.parent ? by.get(l.parent) : undefined; let up = 'root'; if (par) { let i = 0; while (i < par.at.length - 2 && par.at[i + 1]! < l.at) i++; up = `${par.name}${i}`; }
    const range = l.a.does === 'trunk' ? '-10,10,-12,12,-8,8' : l.a.does === 'bear' ? '-110,110,-30,40,-30,30' : '-35,35,-35,35,-25,25', t = pair ? '~' : '', w0 = Math.min(...pts.slice(0, -1).map((_, i) => Math.min(where(l, (at[i]! + at[i + 1]!) / 2).w, where(l, (at[i]! + at[i + 1]!) / 2).d)));
    for (let i = 0; i < pts.length - 1; i++) { const a = pts[i]!, b = pts[i + 1]!, d = len(a, b) || 1e-3, u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d, (b[2] - a[2]) / d]; out.push(`bone ${nm}${i}${t} ${i ? nm + (i - 1) : up} len=${F(d)} dir=${F(Math.atan2(u[2]!, u[0]!) * 180 / Math.PI)} splay=${F(Math.asin(Math.max(-1, Math.min(1, u[1]!))) * 180 / Math.PI)} ${i ? '' : `place=${a.map(F).join(',')} `}r=${F(w0 * 0.3)},${F(w0 * 0.3)} range=${range}`); }
    loft.push(`loft f-${nm}${t} k=${F(Math.max(0.35 * w0, 0.002))}`); for (let i = 0; i < pts.length - 1; i++) for (const f of i ? [0.35, 0.65, 1] : [0, 0.35, 0.65, 1]) { const q = where(l, at[i]! + (at[i + 1]! - at[i]!) * f); loft.push(`  ${nm}${i} ${f} ${F(q.d)} ${F(q.d)} ${F(q.w)}`); }
    if (l.a.does === 'bear') { const j = Math.min(l.a.touch ?? pts.length - 1, pts.length - 1); marks.push(`mark foot-${nm}${t} ${nm}${j - 1} 1 0 0`); } else if (base === 'arm') marks.push(`mark hand-${nm}${t} ${nm}${pts.length - 2} 1 0 0`);
    for (const p of pts) { lo = Math.min(lo, p[2]); hi = Math.max(hi, p[2]); } });
  const web: string[] = []; for (const s of P.sheets ?? []) { const l = [...by.keys()].filter(q => s.row ? q.a.id === s.row : s.over?.includes(q.a.id)); if (s.over) l.sort((a, b) => s.over!.indexOf(a.a.id) - s.over!.indexOf(b.a.id)); if (l.length > 1) { const v = l.map(q => by.get(q)!); web.push(`web ${s.id}${v.every(q => q.pair) ? '~' : ''} ${v.map(q => q.name).join(' ')} hollow=${s.hollow ?? 0} sag=${s.sag ?? 0} from=${s.from ?? 0} to=${s.to ?? 1}`); } else if (s.on) for (const q of by.keys()) if (q.a.id === s.on) web.push(`blade ${s.id} ${by.get(q)!.name} h=${(s.h ?? [0.1]).map(F).join(',')} lean=${s.lean ?? 0} sweep=${s.sweep ?? 0} pair=${s.pair ? 1 : 0}`); }
  const eyes = (P.eyes ?? []).flatMap((e, i) => { const l = [...by.keys()].find(q => q.a.id === e.on); if (!l) return []; const m = by.get(l)!; let k = 0; while (k < m.at.length - 2 && m.at[k + 1]! < e.at) k++; const t = (e.at - m.at[k]!) / (m.at[k + 1]! - m.at[k]!), q = where(l, e.at), a = e.round * Math.PI / 180, r = 0.92; return [`eye eye${i}~ ${m.name}${k} ${F(t)} ${F(Math.cos(a) * q.d * r)} ${F(Math.sin(a) * q.w * r)} r=${F(e.r)} yaw=70 pitch=10`]; });
  return [`# ${name}, from aliens-2. Written by anchors.ts; do not edit.`, `body ${name} cell=${F(Math.max(0.0015, (hi - lo) / 230))}`, 'bone root - from=0,0,0 len=.001 dir=0', ...out, ...marks, ...loft, ...eyes, ...web, `skin * thick=${F((hi - lo) * 0.0015)} gap=${F((hi - lo) * 0.006)} slide=.6 edge=${F((hi - lo) / 110)}`].join('\n') + '\n';
}
const dir = import.meta.dirname + '/anchors/', seen = new Set<string>();
for (const [n, p] of Object.entries(SIX)) { writeFileSync(`${dir}${n}.body`, record(p, n)); seen.add(n); }
for (const i of IDEAS) { const n = i.name.replace(/\s+/g, '-'); if (!seen.has(n)) writeFileSync(`${dir}${n}.body`, record(i.plan, n)); }
writeFileSync(`${dir}person.body`, record(PERSON, 'person'));
