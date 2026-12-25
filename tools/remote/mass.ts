/** What the fliers of the old sheet weighed at most: tries weights, says how far each puts the names from where the old sheet has them, pixels of 2400. */
import { type Bred, bred } from '../../src/fauna/cast/cast';
import old from '../../tests/unit/kinds/bred-groups.old.json';
const rad = Math.PI / 180, was = (old as unknown as Record<string, [number, string][]>)['worlds-flier']!.map(q => q[0]);
const look = (a: Bred, fine: number) => { const g = bred(a, { fine }), c = Math.cos(16 * rad), s = Math.sin(16 * rad), lo = [1e9, 1e9], hi = [-1e9, -1e9]; g.scene.mesh.forEach(m => { for (let i = 0; i < m.nv; i++) { const x = m.p.a[3 * i]! * c - m.p.a[3 * i + 1]! * s, z = m.p.a[3 * i + 2]!; lo[0] = Math.min(lo[0]!, x); hi[0] = Math.max(hi[0]!, x); lo[1] = Math.min(lo[1]!, z); hi[1] = Math.max(hi[1]!, z); } }); return { lo, hi, kg: g.mass }; };
function off(mass: number, fine: number): number {
  const P = look({ world: 'sel', seed: 1, group: { is: 'person' } }, fine), at: number[] = [], kg: number[] = [];
  for (const row of [0, 1]) {
    const b = [P, ...[0, 1, 2].map(n => look({ world: 'sel', seed: 1, group: { is: 'worlds', n: 3 * row + n, life: 'flier', mass } }, fine))], wide = b.slice(1).reduce((s, q) => s + q.hi[0]! - q.lo[0]!, 0), gap = 0.022 * wide; let x = 0, high = 0;
    const put = b.map((q, i) => { const p = x - q.lo[0]!; x += q.hi[0]! - q.lo[0]! + gap; if (i) high = Math.max(high, q.hi[1]! - Math.min(q.lo[1]!, 0)); return p; }); let w = x + gap; const tall = Math.max(w * 700 / 2400, high * 1.22); w = tall * 2400 / 700; const mid = 0.5 * (x - gap);
    b.forEach((q, i) => { at.push((((put[i]! + 0.5 * (q.lo[0]! + q.hi[0]!)) - mid) / w + 0.5) * 2400); if (i) kg.push(q.kg); });
  }
  const e = Math.max(...at.map((x, i) => Math.abs(x - was[i]!))); console.error('MASS', mass, 'off', e.toFixed(1), at.map(x => x.toFixed(0)).join(' '), kg.map(x => x.toFixed(2)).join(' ')); return e;
}
let best = [1e9, 0]; for (const m of [1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40]) { const e = off(m, 5); if (e < best[0]!) best = [e, m]; }
for (const m of [0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.2].map(f => f * best[1]!)) { const e = off(m, 3); if (e < best[0]!) best = [e, m]; }
console.log(best[1]);
