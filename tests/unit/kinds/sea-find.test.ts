import { expect, it } from 'vitest';
import { middleOf, wildSea, zoneAt } from '../../../src/alien-seas/wild';
import { fieldsWith, groundOfCell } from '../../../src/engine/fields/near';
import type { Cell } from '../../../src/engine/kind';
import { cellLevel, cellMiddle, placeContext, type NearGround } from '../../../src/engine/place';
import { growthOf } from '../../../src/flora/sites/grown';
import { seaWild } from '../../../src/kinds/sea-wild/index';
import { faceOf } from '../../../src/photometric/body/land/cube';
import { landOf as groundLand } from '../../../src/photometric/body/living/record';
import { globeOf } from '../../../src/photometric/body/living/relief';
import { livingPlanet } from '../../../src/photometric/body/system';
import { withLife } from '../../../src/universe/common';
import { makeSystem } from '../../../src/universe/systems/make';
type V3 = [number, number, number];
void middleOf;
it.each([[241, 0.21, 'A2'], [335, 0.17, 'A1'], [142, 1.03, 'A4'], [552, 0.81, 'A6'], [188, 0.94, 'A3'], [302, 1.17, 'A4'], [1013, 1.2, 'A2'], [794, 1.53, 'A4-a']] as const)('%d %d %s', (seed, mass, id) => {
  const s = withLife(makeSystem({ seed, mass, age: 4.6, metals: 0 }), { imagined: 1, peoples: 0 }), body = s.bodies.find(b => b.id === id)!; expect(body).toBeTruthy(); const planet = livingPlanet(s, body), sea = wildSea(planet), R = body.radius, deg = 180 / Math.PI;
  console.log(`FIND ${seed} ${mass} ${id}: star ${planet.past?.star.toFixed(0)} K, ${(planet.warmth - 273.15).toFixed(0)} C, o2 ${planet.gases.o2 ?? 0}, sea ${sea ? sea.zones.map(z => z.place).join() : 'none'}`); if (!sea) return;
  const land = { ...groundLand(planet)!, grown: true }, g = growthOf({ planet, radiusM: R, globe: globeOf(planet, R), grown: true }), near: NearGround = { body: 'w', frame: 'w', radiusM: R, gravity: planet.gravity, seed: planet.seed, eyeM: [0, 0, 0], land } as never, level = cellLevel(R, 52), n = 2 ** level, found = new Map<string, { d: V3; h: number; bank: number; slope: number }[]>();
  for (let i = 0; i < 9000; i++) { const z = 1 - (2 * i + 1) / 9000, r = Math.sqrt(1 - z * z), a = i * 2.399963, d: V3 = [r * Math.cos(a), r * Math.sin(a), z], f = faceOf([...d]), [x, y] = g.causes.onFace(f.face, f.u, f.v), h = g.causes.at(f.face, x, y); if (!(h.h < -2)) continue; const zone = zoneAt(sea, -h.h); if (zone) (found.get(zone.place) ?? found.set(zone.place, []).get(zone.place)!).push({ d, h: h.h, bank: h.bank, slope: Math.hypot(h.gx, h.gy) }); }
  for (const [place, l] of found) {
    // Warm and lit: near the equator; gentle; near a shore.
    l.sort((a, b) => Math.abs(a.d[2]) + 3 * a.slope - Math.abs(b.d[2]) - 3 * b.slope); let told = 0;
    for (const q of l) {
      if (told >= 3) break; const f = faceOf([...q.d]), cell = { frame: 'w', level, layer: 0, at: [f.face, Math.floor((f.u + 1) / 2 * n), Math.floor((f.v + 1) / 2 * n)] } as unknown as Cell, fields = fieldsWith([seaWild], groundOfCell(near.land, R, cell)), m = cellMiddle(cell, R).dir, high = fields.at('land.height', { body: 'w', dir: m, radiusM: R } as never), water = fields.at('water.depth', { body: 'w', dir: m, radiusM: R } as never);
      if (!(water > 0) || zoneAt(sea, -high)?.place !== place) continue; told++; const t = performance.now(), items = told === 1 && (seed === 302 || seed === 241) ? [...seaWild.place!.items(placeContext(seaWild, cell, near, fields, {}), cell)] : null;
      console.log(`FIND   ${place} at ${(Math.asin(m[2]) * deg).toFixed(5)}, ${(Math.atan2(m[1], m[0]) * deg).toFixed(5)}: floor ${high.toFixed(1)} m, water ${water.toFixed(1)} m, slope ${q.slope.toFixed(2)}, shore ${q.bank.toFixed(0)} m off${items ? `; ${items.length} shapes, ${items.reduce((s, i) => s + i.pieces!.length, 0)} copies, ${((performance.now() - t) / 1000).toFixed(0)} s` : ''}`);
    }
  }
}, 900_000);
