import re
s=open('ten.ts').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:60],s.count(a)); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# veil: longer drape
rep("[[0.8, -86, 0], [0.9, -91, 0], [0.7, -97, 0]], [0.013, 0.010, 0.008, 0.006, 0.010]","[[1.0, -86, 0], [1.1, -91, 0], [0.8, -97, 0]], [0.015, 0.011, 0.009, 0.007, 0.012]")
rep("L: [0.62, 0.92, 1.12, 1.22, 1.20, 1.10, 0.95, 0.80, 0.60]","L: [0.60, 0.95, 1.10, 1.14, 1.10, 1.00, 0.86, 0.72, 0.52]")
# grove: blades lie in the plane of the wheel
rep("void SUN;","""void SUN;
/** Lean that lays a blade in the plane of the wheel, seen from its own axis. */
const flat = (p: number, y: number): number => { const r = Math.PI / 180, t: [number, number, number] = [Math.cos(p * r) * Math.cos(y * r), Math.cos(p * r) * Math.sin(y * r), Math.sin(p * r)], n: [number, number, number] = [Math.sin(tilt * r), 0, Math.cos(tilt * r)], X = (a: number[], b: number[]) => [a[1]! * b[2]! - a[2]! * b[1]!, a[2]! * b[0]! - a[0]! * b[2]!, a[0]! * b[1]! - a[1]! * b[0]!], D = (a: number[], b: number[]) => a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!, U = (a: number[]) => a.map(v => v / Math.hypot(...a)), z = Math.abs(t[2]) > 0.80 ? (t[2] > 0 ? [-1, 0, 0] : [1, 0, 0]) : [0, 0, 1], u = U(z.map((v, i) => v - D(z, t) * t[i]!)), s = X(u, t), w = U(X(n, t)); return Math.atan2(D(w, s), D(w, u)) / r; };
const blades = [0, 1].flatMap(t => Array.from({ length: t ? 7 : 11 }, (_, i) => { const n = t ? 7 : 11, a = (i + (t ? 0.5 : 0.25)) / n * 2 * Math.PI, f = 0.5 + 0.5 * Math.cos(a); return { id: `blade${t}_${i}`, a: spoke(a, t ? 0.30 : 0.10), b: spoke(a, t ? 0.12 : 0.02), c: spoke(a, t ? 0.02 : -0.10), L: (t ? 0.60 : 1) * (1 + 0.10 * Math.sin(7.3 * i + t)) * (1 - 0.18 * f) }; }));""")
i=s.index("  ...[0, 1].flatMap(t => Array.from({ length: t ? 7 : 11 }, (_, i): Axis =>"); j=s.index("\n",i)
s=s[:i]+"  ...blades.map((q): Axis => ax(q.id, 'sail', 'hub', 0.55, [[1.35 * q.L, ...q.a], [1.35 * q.L, ...q.b], [1.15 * q.L, ...q.c]], [0.110, 0.070, 0.050, 0.032, 0.010], { soft: 1, k: 0.05, join: 0.14, hide: 'rib' })),"+s[j:]
i=s.index("sheets: [...Array.from({ length: 18 }"); j=s.index("] };",i)
s=s[:i]+"sheets: blades.flatMap((q, i) => [0, 180].map(h => sheet(q.id + '/' + h, { on: q.id, from: 0.14, to: 1, h: [0.05, 0.40, 0.78, 0.98, 0.92, 0.45], lean: flat(...q.b) + h, pleats: 0, wave: 0.05 + 0.02 * (i % 3), curl: h ? 0.16 : -0.16, sweep: -0.12, thick: 0.02, hide: 'crown' })))"+s[j:]
s=s.replace("sheets: blades.flatMap","sheets: [...blades.flatMap").replace("hide: 'crown' })))] };","hide: 'crown' })))] };")
# fanhand
rep("[[0.045, 90, 0], [0.035, 90, 0]], [0.085, 0.120, 0.100, 0.045]","[[0.030, 90, 0], [0.026, 90, 0]], [0.090, 0.118, 0.092, 0.040]"); rep("ax('arm', 'bear', 'body', 0.45, [[0.13, 34, 22], [0.17, -14, 4], [0.05, -40, -14]]","ax('arm', 'hold', 'body', 0.35, [[0.15, 30, 34], [0.19, -16, 2], [0.05, -40, -22]]")
rep("does","does") if 0 else None
# bell: a cloak that parts in front, uneven
i=s.index("  ax('rib', 'sail', 'body', 0.10, [[0.10, 6, 0]"); j=s.index("\n",i)
s=s[:i]+"  ...Array.from({ length: 12 }, (_, i): Axis => { const y = 26 + i * 28, b = 0.5 + 0.5 * Math.cos(y * Math.PI / 180), k = 1 + 0.07 * Math.sin(5.1 * i); return ax('rib' + i, 'sail', 'body', 0.10, [[0.085 * k, 14, y], [0.12, -38 - 8 * b, y], [0.17 * k, -72 - 8 * b, y], [0.17, -88, y], [0.10, -112 + 30 * b, y]], [0.012, 0.008, 0.006, 0.0055, 0.005, 0.003], { out: [0, 0.1], soft: 1, k: 0.005, join: 0.014, hide: 'rib' }); }),"+s[j:]
rep("sheet('bell', { row: 'rib', from: 0.02, to: 0.985, hollow: 0.05, sag: 0.10, close: true,","sheet('bell', { over: Array.from({ length: 12 }, (_, i) => 'rib' + i), from: 0.02, to: 0.985, hollow: 0.05, sag: 0.12,")
# scroll: a rod with a curled finial, no neck
i=s.index("  ax('post', 'neck', 'foot'"); j=s.index("\n",i)
s=s[:i]+"  ax('post', 'neck', 'foot', 0.03, [[0.30, 92, 0], [0.36, 93, 0], [0.30, 88, 0], [0.17, 66, 0], [0.12, 8, 0], [0.10, -62, 0], [0.08, -140, 0], [0.05, -215, 0]], [0.122, 0.112, 0.092, 0.082, 0.078, 0.070, 0.058, 0.046, 0.036, 0.024], { d: [0.132, 0.124, 0.100, 0.086, 0.078, 0.066, 0.052, 0.042, 0.032, 0.020], soft: 1, k: 0.03, join: 0.10, hide: 'body' }),"+s[j:]
rep("eye('post', 0.85, 74, 0.021, { ahead: 22, open: 0.62 })","eye('post', 0.66, 78, 0.023, { ahead: 6, open: 0.62 })"); rep("{ on: 'post', at: 0.86, r: 0.16, k: 2.4 }","{ on: 'post', at: 0.70, r: 0.20, k: 2.4 }")
rep("[0.48, 0.12, 0.058]","[0.42, 0.10, 0.058]")
rep("[[0.20, 0, 180], [0.24, 0, 196], [0.26, 0, 214], [0.26, 0, 236], [0.24, 0, 264], [0.20, 0, 300], [0.16, 0, 345], [0.13, 0, 395], [0.10, 0, 450]]","[[0.20, 0, 170], [0.26, 0, 186], [0.28, 0, 206], [0.28, 0, 232], [0.26, 0, 264], [0.21, 0, 304], [0.17, 0, 352], [0.14, 0, 405], [0.11, 0, 465]]")
rep("{ out: [0, 0.5], soft: 1, k: 0.010, join: 0.024, row: { n: 13, to: 0.985,","{ out: [0, 0.5], soft: 1, k: 0.010, join: 0.024, row: { n: 15, to: 0.985,"); rep("ax('rib', 'sail', 'foot', 0.05,","ax('rib', 'sail', 'foot', 0.045,")
# dabble pits: fewer, slits
rep("[[0.035, 20, 0]], [0.016, 0.012], { out: [-0.72, 0.42], carve: true, row: { n: 6, to: 0.78, yaw: [0, 40] }, k: 0.010 }","[[0.045, -6, 86], [0.045, -8, 92]], [0.004, 0.011, 0.004], { d: [0.003, 0.006, 0.003], out: [-0.80, 0.40], carve: true, soft: 1, row: { n: 4, to: 0.70, yaw: [0, 36] }, k: 0.012 }")
# cortege: seven walkers, each holding the tail of the last
i=s.index("export const cortege"); j=s.index("  ax('head', 'head', 'b0'",i)
s=s[:i]+"""export const cortege: Plan = { name: 'cortege', density: 930, cell: 0.0105, fine: [{ on: 'head', at: 0.5, r: 0.2, k: 2.4 }], axes: [
  ...Array.from({ length: N7 }, (_, i): Axis[] => { const s = big7[i]!, r = i ? { out: [0, 0] as [number, number] } : { root: [2.55, 0, 0.98] as [number, number, number] }; return [
    ...(i ? [ax('cord' + i, 'none', `b${i - 1}`, 0.97, [[0.15, -46, 180], [0.13, -8, 180], [0.13, 26, 180], [0.13, 56, 180]], [0.040, 0.022, 0.018, 0.020, 0.036], { soft: 1, k: 0.020, apart: true, rings: { n: 14, deep: 0.10, sharp: 0.3 }, hide: 'body' })] : []),
    ax('b' + i, 'trunk', i ? 'cord' + i : undefined, 0.98, [[0.10 * s, 50, 180], [0.15 * s, 14, 180], [0.16 * s, -22, 180], [0.12 * s, -62, 180]], [0.040 * s, 0.105 * s, 0.150 * s, 0.145 * s, 0.095 * s, 0.036 * s], { ...r, d: [0.045 * s, 0.150 * s, 0.225 * s, 0.215 * s, 0.130 * s, 0.040 * s], soft: 1, k: 0.030, apart: true, hide: 'body' })]; }).flat(),
  ...Array.from({ length: N7 }, (_, i): Axis[] => { const s = big7[i]!, y = [38, 58, 80, 98, 114, 130, 150][i]!;
    if (i === 6) return [ax('leg6', 'bear', 'b6', 0.45, [[0.24, 40, y], [0.50, -52, y], [0.46, -62, y + 14]], [0.054, 0.040, 0.030, 0.026, 0.014], { pair: true, out: [0.65, 0], soft: 0.3, k: 0.02, join: 0.05, hide: 'leg' })];
    return [ax('leg' + i, 'bear', 'b' + i, 0.44, [[0.26 * s, 48, y], [0.66 * s, -74, y], [0.62 * s, -98, y], [0.04, -40, y]], [0.066 * s, 0.050 * s, 0.034 * s, 0.027 * s, 0.027 * s, 0.021 * s, 0.021 * s, 0.027 * s], { pair: true, out: [0.65, 0.1], soft: 0.08, k: 0.02, join: 0.06, hide: 'leg' }), toes('leg' + i, 0.15 * s, 0.015, { yaw: i < 3 ? 0 : 180 })]; }).flat(),
  ax('antler', 'feel', 'head', 0.30, [[0.30, 62, 24], [0.55, 26, 18], [0.55, -26, 12], [0.40, -56, 8]], [0.018, 0.013, 0.010, 0.008, 0.006, 0.003], { pair: true, out: [0.4, 0.6], soft: 1, k: 0.010, join: 0.025, hide: 'leg' }),
"""+s[j:]
rep("ax('head', 'head', 'b0', 0.10, [[0.12, 30, 0], [0.16, -10, 0], [0.12, -36, 0]]","ax('head', 'head', 'b0', 0.08, [[0.13, 36, 0], [0.16, 4, 0], [0.12, -30, 0]]")
rep("eye(`b${i + 1}`, 0.20, 58, 0.017,","eye(`b${i + 1}`, 0.22, 62, 0.017,")
rep("from: 0.18, to: 0.82, h: [0.01, 0.12, 0.17, 0.13, 0.01]","from: 0.15, to: 0.80, h: [0.01, 0.17, 0.25, 0.18, 0.01]")
open('ten.ts','w').write(s)
g=open('grey.ts').read()
g=g.replace("import { PERSON }","import { POSES } from './poses.ts';\nimport { strike } from '../life-core/stance.ts';\nimport { PERSON }").replace("L = limbs(P), lo","L = strike(P, limbs(P), POSES[process.argv[2]!]?.[opt.pose ?? 'stand'] ?? {}), lo")
open('grey.ts','w').write(g)
