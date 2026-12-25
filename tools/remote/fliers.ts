import { type Bred, bred } from '../../src/fauna/cast/cast';
import old from '../../tests/unit/kinds/bred-groups.old.json';
const rad = Math.PI / 180, was = (old as any)['worlds-flier'].map((q: any) => q[0].toFixed(0)).join(' '); console.log('was', was);
const look = (a: Bred) => { const g = bred(a, { fine: 6 }), c = Math.cos(16 * rad), s = Math.sin(16 * rad), lo = [1e9, 1e9], hi = [-1e9, -1e9]; g.scene.mesh.forEach(m => { for (let i = 0; i < m.nv; i++) { const x = m.p.a[3 * i]! * c - m.p.a[3 * i + 1]! * s, z = m.p.a[3 * i + 2]!; lo[0] = Math.min(lo[0]!, x); hi[0] = Math.max(hi[0]!, x); lo[1] = Math.min(lo[1]!, z); hi[1] = Math.max(hi[1]!, z); } }); return { lo, hi, kg: g.mass }; };
const P = look({ world: 'sel', seed: 1, group: { is: 'person' } });
for (const ask of process.argv.slice(2)) { const [life, mass, fam] = ask.split(','); const at: string[] = [], kg: string[] = []; try { for (const row of [0, 1]) {
  const b = [P, ...[0, 1, 2].map(n => look({ world: 'sel', seed: 1, group: { is: 'worlds', n: 3 * row + n, life, fam: Number(fam ?? 0), ...Number(mass) && { mass: Number(mass) } } } as never))], wide = b.slice(1).reduce((s, q) => s + q.hi[0]! - q.lo[0]!, 0), gap = 0.022 * wide; let x = 0, high = 0;
  const put = b.map((q, i) => { const p = x - q.lo[0]!; x += q.hi[0]! - q.lo[0]! + gap; if (i) high = Math.max(high, q.hi[1]! - Math.min(q.lo[1]!, 0)); return p; }); let w = x + gap; const tall = Math.max(w * 700 / 2400, high * 1.22); w = tall * 2400 / 700; const mid = 0.5 * (x - gap);
  b.forEach((q, i) => { at.push((((put[i]! + 0.5 * (q.lo[0]! + q.hi[0]!)) - mid) / w * 2400 + 1200).toFixed(0)); if (i) kg.push(q.kg.toFixed(1)); }); } } catch (e) { kg.push(String(e).slice(0, 80)); } console.log(ask, at.join(' '), kg.join(' ')); }
