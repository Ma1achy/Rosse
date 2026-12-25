/** Craft that a visitor meets (src/craft/round.ts): few, by causes, the same at the same world, on ways that hold. */
import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { makeDefaultObs } from '../../../src/session/defaults';
import { homely, room, roundsLaid, roundsOf } from '../../../src/craft/round';
import { MOST_PEOPLED, peopled, worldSeed } from '../../../src/universe/peoples';
import { placeAt } from '../../../src/engine/way';
import { outward, placed, systemFrame } from '../../../src/photometric/body/system';
import { sceneFrame } from '../../../src/photometric/scene/frames';
import { KINDS } from '../../../src/kinds/index';
import { steps } from '../../../src/universe/clock';
import { makeSystem } from '../../../src/universe/systems/make';
import { places } from '../../../src/universe/systems/orbit';

const all = Array.from({ length: 2500 }, (_, i) => makeSystem({ seed: 77 + 104729 * i, mass: 0.75 + (i % 6) / 12, age: 4.6, metals: 0 }));
const met = all.flatMap(s => s.bodies.filter(b => b.kind !== 'star' && roundsOf(s, b, 0.5).length).map(b => ({ s, b })));
it('go round few worlds: those where somebody could have come to building, and their neighbours', () => {
  const homes = all.reduce((a, s) => a + s.bodies.filter(b => homely(s, b)).length, 0), stations = met.filter(({ s, b }) => roundsOf(s, b, 0.5).some(r => r.kind === 'space-station'));
  console.log('homely worlds', homes, 'with stations', stations.length, 'worlds with craft', met.length, 'systems', all.length);
  expect(stations.length / homes).toBeGreaterThan(MOST_PEOPLED / 5); expect(stations.length / homes).toBeLessThan(MOST_PEOPLED * 0.8); for (const { s, b } of stations) expect(homely(s, b)).toBe(true); expect(met.length).toBeGreaterThan(stations.length);
});
it('are the same when asked again, and lie over the air and inside the hold of their world', () => {
  for (const { s, b } of met) {
    const again = makeSystem(s.spec); expect(roundsOf(again, again.bodies.find(x => x.id === b.id)!, 0.5)).toEqual(roundsOf(s, b, 0.5)); const [low, high] = room(s, b)!;
    for (const r of roundsOf(s, b, 0.5)) { expect(r.heightM).toBeGreaterThanOrEqual(low); expect(r.heightM).toBeLessThanOrEqual(high); expect(r.shade).toBeGreaterThan(0); expect(r.shade).toBeLessThan(0.5); expect(r.sunWm2).toBeGreaterThan(0); if (b.ring) expect(b.radius + r.heightM).toBeLessThan(b.ring.inner); }
  }
});
it('are off by default, and more peoples only add worlds', () => {
  for (const { s, b } of met.slice(0, 40)) { expect(roundsOf(s, b, 0)).toEqual([]); const w = worldSeed(s, b); expect(peopled(w)).toBe(false); if (peopled(w, 0.5)) expect(peopled(w, 1)).toBe(true); }
  const { s, b } = met[0]!, at = outward(s)(places(s, 0n).get(b.id)!); expect(placed(s, systemFrame(s, sceneFrame(1), [0, 0, 0]), 0n, [at[0] + 5 * b.radius, at[1], at[2]]).laid?.filter(l => l.kind !== 'made-thing') ?? []).toEqual([]);
});
it('come into the scene of the world one is at, and their kinds set them on their way', () => {
  const { s, b } = met.find(m => roundsOf(m.s, m.b, 0.5).some(r => r.kind === 'space-station'))!, frame = systemFrame(s, sceneFrame(1), [0, 0, 0]), at = outward(s)(places(s, 0n).get(b.id)!), eye = [at[0] + 5 * b.radius, at[1], at[2]] as [number, number, number];
  const scene = placed(s, frame, 0n, eye, undefined, undefined, 0.5), laid = roundsLaid(s, b, 0.5, outward(s)); expect(scene.laid!.filter(l => l.kind !== 'made-thing')).toEqual(laid); expect(placed(s, frame, 0n, [at[0] + 5000 * b.radius, at[1], at[2]], undefined, undefined, 0.5).laid?.some(l => l.body === b.id) ?? false).toBe(false);
  for (const id of ['space-station', 'space-ship']) {
    const kind = KINDS.find(k => k.id === id)!, wants = kind.wanted!(scene), mine = laid.filter(l => l.kind === id); if (!mine.length) { expect(wants).toBeNull(); continue; }
    const items = [...kind.place!.items({ seed: 1, settings: wants, body: { id: b.id, radiusM: b.radius, gravity: 9 } } as never, { frame: `${frame.id}/${b.id}/ground`, level: 0, at: [0, 0, 0] })]; expect(items).toHaveLength(mine.length);
    for (const [i, it] of items.entries()) { expect(it.place.frame).toBe(`${frame.id}/${b.id}`); const p = placeAt(it.place, steps(1000), 1), r = roundsOf(s, b, 0.5).filter(x => x.kind === id)[i]!; expect(Math.hypot(...p.offset) / (b.radius + r.heightM)).toBeCloseTo(1, 9); expect((it.data as { seed: number }).seed).toBe(r.seed); }
    expect([...kind.place!.items({ seed: 1, settings: wants, body: { id: b.id, radiusM: b.radius, gravity: 9 } } as never, { frame: `${frame.id}/${b.id}/ground`, level: 0, at: [3, 0, 0] })]).toHaveLength(0);
  }
});
it('are kept in every link and picture with their setting', () => { const obs = { ...makeDefaultObs(), peoples: 0.5, senseCold: -20, senseWarm: 40 }, text = readFileSync('src/photometric/export.ts', 'utf8'); for (const k of ['peoples', 'senseCold', 'senseWarm'] as const) { expect(obs[k]).toBeDefined(); expect(text).toContain(`'${k}'`); } expect(makeDefaultObs().peoples).toBeUndefined(); });
