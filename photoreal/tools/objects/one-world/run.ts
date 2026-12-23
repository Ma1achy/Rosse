/** npx vite-node tools/objects/one-world/run.ts COMMAND ... (see README.md) */
import { mkdirSync, readFileSync } from 'node:fs';
import { galaxy, type V3 } from './galaxy';
import type { Region } from './shots';
const [cmd, ...a] = process.argv.slice(2).filter(x => !x.endsWith('run.ts'));
const g0 = () => galaxy(4711);
const load = (dir: string) => { const b = readFileSync(`${dir}/tables.f32`); return { tables: new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)), regions: JSON.parse(readFileSync(`${dir}/regions.json`, 'utf8')) as Region[] }; };
if (cmd === 'export') { const { exportGalaxy } = await import('./export'); exportGalaxy(galaxy(+(a[1] ?? 4711)), a[0]!); }
else if (cmd === 'around') {                    // around GAL OUT x y z(pc): six faces of the sky from a place
  const { writeShot, lookAt } = await import('./shots'), { galaxyFrame } = await import('./address'), { at } = await import('../../../src/rosse-core/frames');
  const g = galaxy(4711), { tables, regions } = load(a[0]!), eye = [a[2], a[3], a[4]].map(x => +x! / g.pc) as V3; mkdirSync(a[1]!, { recursive: true });
  const F: [V3, V3][] = [[[1, 0, 0], [0, 0, 1]], [[-1, 0, 0], [0, 0, 1]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0]], [[0, 0, -1], [1, 0, 0]]];
  F.forEach(([f, u], i) => console.log(i, writeShot(g, tables, regions, { name: `f${i}`, eye: at(galaxyFrame(g), eye), ...lookAt(f, u), fov: Math.PI / 2, size: [+(a[5] ?? 512), +(a[5] ?? 512)], sub: 2, mag: 7.5 }, a[1]!)));
}
else if (cmd === 'scout') {                     // scout GAL OUT: small pictures of each good nebula from places 0.6 to 1.3 kpc off
  const { writeShot, lookAt } = await import('./shots'), { galaxyFrame } = await import('./address'), { at } = await import('../../../src/rosse-core/frames');
  const g = galaxy(4711), { tables, regions } = load(a[0]!); mkdirSync(a[1]!, { recursive: true });
  // young and compact: photons over radius squared is what makes a nebula bright to look at
  const good = regions.filter(r => { const R = Math.hypot(r.centre[0], r.centre[1]) * g.pc; return r.q49 > 15 && R > 5000 && R < 10500; }).sort((x, y) => y.q49 / y.radius ** 2 - x.q49 / x.radius ** 2).slice(0, 12);
  for (const r of good) for (let k = 0; k < 12; k++) {
    const an = 2 * Math.PI * k / 12, d = [330, 480, 700][k % 3]! / g.pc, eye: V3 = [r.centre[0] + d * Math.cos(an), r.centre[1] + d * Math.sin(an), r.centre[2] + [25, -30, 45, -55][k % 4]! / g.pc], f = r.centre.map((x, i) => x - eye[i]!) as V3;
    writeShot(g, tables, regions, { name: `s_${r.i}_${k}`, eye: at(galaxyFrame(g), eye), ...lookAt(f, [0, 0, 1]), fov: 12 * Math.PI / 180, size: [96, 96], sub: 1, spp: 1, mag: 6.5, tau: true }, a[1]!);
  }
}
else if (cmd === 'pick') {                      // pick REGION x y z(pc) [n]: Sun-like stars near a place, and sites where a mountain stands under the nebula at night
  const { ladder, starsFrom, lumOf } = await import('./ladder'), { system } = await import('./address'), { findSite } = await import('./site');
  const g = galaxy(4711), eye = [a[1], a[2], a[3]].map(x => +x! / g.pc) as V3, dist = (p: V3) => Math.hypot(p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]) * g.pc; void ladder;
  const region = g.ctx.hii!.clusters[+a[0]!]!, near = starsFrom(g, eye, lumOf(5.6) / (14 / g.pc) ** 2).filter(q => q.M > 4 && q.M < 5.5 && dist(q.at) < 14).sort((x, y) => dist(x.at) - dist(y.at)).slice(+(a[4] ?? 0), +(a[4] ?? 0) + +(a[5] ?? 1));
  for (const q of near) { const s = system(g, q); console.log(q.id, 'M', q.M.toFixed(2), 'T', q.T.toFixed(0), 'pc', dist(q.at).toFixed(1), 'R', s.world.R.toFixed(0), 'flux', s.world.star.flux.toFixed(0), 'planets', s.planets.map(p => p.kind).join(',')); for (const f of findSite(g, s, region.centre)) console.log('   ', JSON.stringify(f)); }
}
else if (cmd === 'views') { const { stills } = await import('./journey'); stills(load(a[0]!), a[1]!, a[2], +(a[3] ?? 1)); }     // views GAL OUT [name,name] [scale]
else if (cmd === 'clip') { const { clip } = await import('./journey'); clip(load(a[0]!), a[1]!, +a[2]!, +a[3]!, +a[4]!, [+(a[5] ?? 640), +(a[6] ?? 400)], +(a[7] ?? 1)); }     // clip GAL OUT frames from to [w h step]
else if (cmd === 'stand') {                     // the best standing place within 40 km of the home address: low, open in front, a peak under the nebula
  const { heightAt } = await import('../planet-surfaces/height'), { resolve, latlon } = await import('./address'), { HOME, TARGET } = await import('./journey'), { regions } = load(a[0]!), { eastNorth, skyAt, altAz } = await import('./site');
  const p = resolve(a[2] ?? HOME), w = p.system.world, u0 = latlon(p.lat, p.lon), day = 2 * Math.PI / p.system.planets[p.system.home]!.spin, T = +(a[1] ?? 20893259.8), res: { s: number; t: string; u: V3; az: number; al: number }[] = [], seen = new Set<string>();
  const step = (u: V3, x: number, y: number): V3 => { const [e, n] = eastNorth(u), v = u.map((q, i) => q + (e[i]! * x + n[i]! * y) / w.R) as V3, l = Math.hypot(...v); return v.map(q => q / l) as V3; };
  const N = 41, G = 2000, H = new Float64Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) H[j * N + i] = heightAt(w, step(u0, (i - 20) * G, (j - 20) * G), 700).h;
  const at = (x: number, y: number) => { const X = Math.min(39.99, Math.max(0, x / G + 20)), Y = Math.min(39.99, Math.max(0, y / G + 20)), i = X | 0, j = Y | 0, f = X - i, g = Y - j; return (H[j * N + i]! * (1 - f) + H[j * N + i + 1]! * f) * (1 - g) + (H[j * N + N + i]! * (1 - f) + H[j * N + N + i + 1]! * f) * g; };
  for (let d = 0; d < 366; d += 3) for (let k = 0; k < 24; k++) {                       // hours of the year when it is dark, moonless and the nebula stands well
    const t = T + (d + k / 24) * day, sky = skyAt(p.galaxy, p.system, t, regions[+(a[3] ?? TARGET)]!.centre), [sa] = altAz(u0, sky.sun), [ma] = altAz(u0, sky.moon), [al, az] = altAz(u0, sky.target); if (sa > -20 || ma > -5 || al < 12 || al > 34) continue;
    const c = Math.cos(az / 57.29578), q = Math.sin(az / 57.29578);
    for (let y = -26e3; y <= 26e3; y += 1000) for (let x = -26e3; x <= 26e3; x += 1000) {
      const h = at(x, y); if (h < 5) continue; let top = 0, pk = 0, near = -9, dist = 0; for (let r = 1000; r < 32e3; r += 1000) { const z = at(x + q * r, y + c * r), e = Math.atan((z - h - r * r / 2 / w.R) / r) * 57.3; if (r <= 4000) near = Math.max(near, e); if (e > top) { top = e; pk = z; dist = r; } }
      if (near > 1.2 || dist < 9000) continue; const s = top - 0.12 * Math.abs(al - top - 10) - 0.4 * Math.max(near, 0) - h / 2500; if (s > (res[0]?.s ?? -99) - 5 && !seen.has(`${x},${y}`)) { seen.add(`${x},${y}`); const v = step(u0, x, y); res.push({ s, u: v, az, al, t: `score ${s.toFixed(2)} @${(Math.asin(v[2]) * 57.29578).toFixed(4)},${(Math.atan2(v[1], v[0]) * 57.29578).toFixed(4)} t ${t.toFixed(0)} h ${h.toFixed(0)} peak ${pk.toFixed(0)} at ${dist} elev ${top.toFixed(1)} near ${near.toFixed(1)} nebula ${al.toFixed(1)}/${az.toFixed(0)}` }); res.sort((a, b) => b.s - a.s); res.length = Math.min(res.length, 4000); }
    }
  }
  // the walker's own ground, on 40 m texels: level underfoot, open in front, and the nebula clear of the ridge
  const fine = (u: V3, az: number, d: number, tx: number) => heightAt(w, step(u, d * Math.sin(az / 57.29578), d * Math.cos(az / 57.29578)), tx).h, m = new Float64Array(8), { macro } = await import('../planet-surfaces/worlds'); let shown = 0;
  for (const r of res.slice(0, 260)) {
    const h = fine(r.u, 0, 0, 40), s1 = Math.hypot(fine(r.u, 0, 60, 40) - fine(r.u, 180, 60, 40), fine(r.u, 90, 60, 40) - fine(r.u, 270, 60, 40)) / 120; if (s1 > 0.14 || h < 5) continue;
    let near = -9, bad = false, sky = 0; for (const o of [-22, -11, 0, 11, 22]) for (const d of [80, 200, 450, 900, 1800, 3500, 6000, 9000, 13000]) { const e = Math.atan((fine(r.u, r.az + o, d, Math.max(40, d / 20)) - h) / d) * 57.3; if (d <= 1800) near = Math.max(near, e); else if (o === 0) sky = Math.max(sky, e); } bad = near > 5 || r.al < sky + 4; if (bad) continue;
    macro(w, r.u, m); console.log(r.t, `| slope ${s1.toFixed(2)} near ${near.toFixed(1)} skyline ${sky.toFixed(1)} rain ${m[3]!.toFixed(2)} T ${(m[2]! - 273).toFixed(0)}`); if (++shown >= 6) break;
  }
}
else if (cmd === 'light') {                     // light GAL OUT: the nebula from many distances, for measure.py
  const { writeShot } = await import('./shots'), { line, along, kit, TARGET } = await import('./journey'), { lookAt } = await import('./shots'), d = load(a[0]!), k = kit(d, a[1]!), l = line(k), r = d.regions[TARGET]!;
  // six numbers a row: name, pc, and the field in radians, wide enough for the whole region
  for (const pc of [600, 1250, 2500, 5000]) { const wide = 3.4 * Math.max(r.radius * 2.6, 60) / pc; writeShot(g0(), d.tables, d.regions, { name: `l${pc}`, eye: along(k, l, l.total - pc * 3.0856775814913673e16), ...lookAt(l.nG, [0, 0, 1]), fov: wide, size: [240, 240], sub: 1, spp: 2, mag: 5 }, a[1]!); }
}
else if (cmd === 'outlook') {                   // outlook GAL OUT: the dust round each bright nebula, looking out from its stars: where it can be seen from
  const { writeShot, lookAt } = await import('./shots'), { galaxyFrame } = await import('./address'), { at } = await import('../../../src/rosse-core/frames');
  const g = galaxy(4711), { tables, regions } = load(a[0]!); mkdirSync(a[1]!, { recursive: true });
  const good = regions.filter(r => { const R = Math.hypot(r.centre[0], r.centre[1]) * g.pc; return r.q49 > 12 && R > 4800 && R < 11000; }).sort((x, y) => y.q49 / y.radius ** 2 - x.q49 / x.radius ** 2).slice(0, 26);
  for (const r of good) [[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0]].forEach((f, i) => writeShot(g, tables, regions, { name: `o_${r.i}_${i}`, eye: at(galaxyFrame(g), r.centre), ...lookAt(f as V3, [0, 0, 1]), fov: Math.PI / 2, size: [64, 64], sub: 1, spp: 1, mag: 2, tau: true }, a[1]!));
}
else if (cmd === 'peek') {                      // peek GAL OUT NAME REGION x y z(pc) fov [size] [aim share]: a region from any place
  const { writeShot, lookAt } = await import('./shots'), { galaxyFrame } = await import('./address'), { at } = await import('../../../src/rosse-core/frames');
  const g = galaxy(4711), { tables, regions } = load(a[0]!), eye = [a[4], a[5], a[6]].map(x => +x! / g.pc) as V3, n = +(a[8] ?? 640); mkdirSync(a[1]!, { recursive: true });
  console.log(writeShot(g, tables, regions, { name: a[2]!, eye: at(galaxyFrame(g), eye), ...lookAt(regions[+a[3]!]!.centre.map((x, i) => x - eye[i]!) as V3, [0, 0, 1]), fov: +a[7]! * Math.PI / 180, size: [n, Math.round(n * 0.625)], sub: 1, spp: 2, mag: 9 }, a[1]!));
}
else if (cmd === 'field') {                     // field DIR SHOT [write|check]: the shader's dust field against dustField, along lines from the eye
  const { readFileSync: rd, writeFileSync } = await import('node:fs'), { dustField } = await import('../../../src/photometric/physics/dust/field'), { sceneDust } = await import('../../../src/photometric/physics/gas/birthplace');
  const g = galaxy(4711), eye = rd(`${a[0]}/${a[1]}.txt`, 'utf8').split('\n')[0]!.split(' ').slice(1).map(Number) as V3, pts: number[] = [];
  for (let i = 0; i < 4000; i++) { const z = 0.4 * Math.sin(i * 12.9898), q = i * 2.399963, d = 3 * 500 ** ((i * 0.61803) % 1) / g.pc; pts.push(d * Math.cos(q), d * Math.sin(q), d * z, (i % 2 ? 4 : 0.5) / g.pc); }
  const F = Float32Array.from(pts); if (a[2] === 'write') writeFileSync(`${a[0]}/points.f32`, Buffer.from(F.buffer));
  else { const b = rd(`${a[0]}/${a[1]}.field.f32`), o = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)), D = sceneDust(g.ctx), sh = g.ctx.gas!.tables.shear!, kpc = g.ctx.gas!.tables.kpcPerUnit, turn = (r: number): readonly [number, number] => { const u = Math.min(15, 15 * Math.sqrt(r * kpc / sh.maxR)), i = Math.min(14, Math.floor(u)), q = sh.turn[i + 1]! - sh.turn[i]!; return [g.ctx.winding * (sh.turn[i]! + q * (u - i)), 0.5 * u * Math.abs(q)]; }; const err: number[] = []; for (let i = 0; i < 4000; i++) { const t = dustField(D, null, [eye[0] + F[4 * i]!, eye[1] + F[4 * i + 1]!, eye[2] + F[4 * i + 2]!], F[4 * i + 3]!, turn); err.push(Math.abs(Math.log(o[i]! / t))); if (i < 8) console.log(o[i], t); } err.sort((x, y) => x - y); console.log('ln ratio: median', err[2000], '99 %', err[3960], 'max', err[3999]); }
}
else if (cmd === 'hand') {                      // hand GAL OUT: the planet as ground and as a disc at the distance where one takes over, at three phases (hand.py adds up)
  const { kit, NIGHT } = await import('./journey'), { writeView } = await import('./view'), { bodyFrame } = await import('./address'), { skyAt } = await import('./site'), { at } = await import('../../../src/rosse-core/frames'), k = kit(load(a[0]!), a[1]!), s = k.place.system, sun = skyAt(k.place.galaxy, s, NIGHT, [0, 0, 0]).sun, b = bodyFrame(s, NIGHT), l = Math.hypot(sun[0], sun[1]), side: V3 = [-sun[1] / l, sun[0] / l, 0];
  for (const ph of [30, 80, 120]) for (const ground of [true, false]) { const c = Math.cos(ph / 57.29578), q = Math.sin(ph / 57.29578), d = sun.map((x, i) => x * c + side[i]! * q) as V3; writeView(k, { name: `h${ph}${ground ? 'g' : 'd'}`, eye: at(b, d.map(x => x * 299 * s.world.R) as V3), fwd: d.map(x => -x) as V3, up: [0, 0, 1], fov: 0.012, t: NIGHT, size: [48, 48], spp: 4, mag: 2, ground }); }
}
else throw new Error(`no command ${cmd}`);
