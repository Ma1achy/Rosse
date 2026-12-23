import { describe, expect, it } from 'vitest';
import { noticeable, delaySteady, G_NODES, G_UNITY, gNode, hoverState, lookRound, observerFrame, observing, OBSERVER_OFF, rainState, type ObserverState } from '../../src/photometric/observer/state';
import { bend, carlsonRF, darkEdge } from '../../src/photometric/observer/round';
import { carry, dot, freeCamera, metric, radius, rows, settle } from '../../src/photometric/observer/kerr';
import { Fall, holeAhead, startFall } from '../../src/photometric/observer/fall';
import { defaultCamera, type CameraState } from '../../src/rosse-core/camera';

const camera: CameraState = { ...defaultCamera(800, 500), mode: 'fly', flyPos: [1, 0.2, 0.05], flyQuat: [0, 0, 0, 1] };
const flat = () => [1, 1, 1];
/** Looking down -z; the hole `D` masses straight ahead. */
const withHole = (D: number, more: Partial<ObserverState> = {}, mass = 1e-9) =>
  observerFrame({ ...OBSERVER_OFF, ...more, hole: { at: [1, 0.2, 0.05 - D * mass], mass } }, camera, flat).f32;
const ahead = (x: number) => [Math.sin(x), 0, -Math.cos(x)];

describe('the observer is off by default', () => {
  it('asks for no observer pipeline unless an effect is on', () => {
    expect(observing(undefined)).toBe(false);
    expect(observing(OBSERVER_OFF)).toBe(false);
    expect(observing({ ...OBSERVER_OFF, beta: 0.99 })).toBe(false); // fast, but every switch off
    expect(observing({ ...OBSERVER_OFF, direction: 1, colour: 1, brightness: 1 })).toBe(false); // on, but at rest
    expect(observing({ ...OBSERVER_OFF, beta: 0.5, direction: 1 })).toBe(true);
  });
  it('is the ordinary frame again when the hole is too far to show', () => {
    const o = (D: number): ObserverState => ({ ...OBSERVER_OFF, hole: { at: [1, 0.2, 0.05 - D * 1e-15], mass: 1e-15 } });
    expect(noticeable(o(1e6), camera)).toBe(true);
    expect(noticeable(o(1e9), camera)).toBe(false);
    expect(noticeable({ ...o(1e9), beta: 0.5, direction: 1 }, camera)).toBe(true);
  });
  it('has a colour node exactly at rest', () => {
    expect(gNode(G_UNITY)).toBe(1);
    expect(gNode(0)).toBeLessThan(0.1);
    expect(gNode(G_NODES - 1)).toBeGreaterThan(60);
  });
});

describe('light delay', () => {
  it('solves |x - v t| = t', () => {
    for (const v of [[0.3, 0, 0], [-0.9, 0.2, 0.1], [0.99, 0, 0]] as [number, number, number][]) {
      const x: [number, number, number] = [3, -1, 2], t = delaySteady(x, v);
      expect(Math.hypot(...x.map((c, i) => c - v[i]! * t))).toBeCloseTo(t, 9);
    }
  });
});

describe('light round a hole without spin', () => {
  it('knows R_F', () => {
    expect(carlsonRF(1, 2, 0)).toBeCloseTo(1.3110287771461, 12);
    expect(carlsonRF(2, 3, 4)).toBeCloseTo(0.58408284167715, 12);
  });
  // Reference: fourth-order steps on u'' = 3 u^2 - u, no closed form.
  const stepped = (r: number, x: number) => {
    const v = Math.sqrt(2 / r), E = 1 - v * Math.cos(x), b = r * Math.sin(x) / E, h = 2e-4, f = (u: number) => 3 * u * u - u;
    let u = 1 / r, w = (Math.cos(x) > v ? 1 : -1) * Math.sqrt(Math.max(1 / b / b - u * u + 2 * u ** 3, 0)), phi = 0;
    for (let i = 0; i < 2e5; i++) {
      const u0 = u, a1 = f(u), a2 = f(u + h / 2 * w), a3 = f(u + h / 2 * (w + h / 2 * a1)), a4 = f(u + h * (w + h / 2 * a2));
      u += h * w + h * h / 6 * (a1 + a2 + a3); w += h / 6 * (a1 + 2 * a2 + 2 * a3 + a4); phi += h;
      if (u <= 0) return x - (Math.PI - (phi - h * -u / (u0 - u)));
    }
    return NaN;
  };
  it.each([1000, 30, 6, 3, 2, 1, 0.3])('bends as the stepped path does, camera at r = %f', (r) => {
    const edge = darkEdge(r);
    for (const p of [0.01, 0.1, 0.5, 0.9]) {
      const past = p * (Math.PI - edge);
      expect(bend(r, past)).toBeCloseTo(stepped(r, edge + past), 6);
    }
  });
  it.each([6, 10, 30, 100, 1000])('ring and shadow of a hovering camera at %i masses to 0.1%%', (D) => {
    const f = withHole(D), look = (x: number) => lookRound(f, ahead(x));
    const cut = (lo: number, hi: number, past: (x: number) => boolean) => { for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (past(m)) hi = m; else lo = m; } return hi; };
    // Shadow: sin a = sqrt(27 (1 - 2/D)) / D (Synge). Ring: a source straight behind; the stepped path gives its impact parameter.
    const dark = cut(0, Math.PI / 2, x => !!look(x));
    expect(dark / Math.asin(Math.sqrt(27 * (1 - 2 / D)) / D)).toBeCloseTo(1, 5);
    const ring = cut(dark, 2.5, x => { const l = look(x); return !!l && l.dir[0] > 0 && x > dark * 1.02; });
    const sweep = (x: number) => { // hovering camera: b from the local angle, path stepped from r = D
      const b = D * Math.sin(x) / Math.sqrt(1 - 2 / D), h = 2e-4;
      let u = 1 / D, w = Math.sign(Math.cos(x)) * Math.sqrt(Math.max(1 / b / b - u * u + 2 * u ** 3, 0)), phi = 0;
      let u0 = u; while (u > 0) { u0 = u; const g = (q: number) => 3 * q * q - q, a1 = g(u), a2 = g(u + h / 2 * w), a3 = g(u + h / 2 * (w + h / 2 * a1)), a4 = g(u + h * (w + h / 2 * a2)); u += h * w + h * h / 6 * (a1 + a2 + a3); w += h / 6 * (a1 + 2 * a2 + 2 * a3 + a4); phi += h; if (u > 0.4) return Infinity; }
      return phi - h * -u / (u0 - u);
    };
    const truth = cut(dark * 1.001, 2.5, x => sweep(x) < Math.PI);
    expect(Math.abs(ring / truth - 1)).toBeLessThan(1e-3);
    if (D >= 1000) expect(ring / Math.sqrt(4 / D)).toBeCloseTo(1, 1);
  });
  it('has no edge at the horizon', () => {
    for (const x of [0.9, 1.5, 2.5]) expect(Math.abs(bend(2.0001, x - darkEdge(2.0001)) - bend(1.9999, x - darkEdge(1.9999)))).toBeLessThan(2e-4);
  });
  it('gives no blue straight out in a fall from far: g = 1 / (1 + sqrt(2 / r))', () => {
    for (const r of [6, 2, 1, 0.3]) {
      const f = observerFrame({ ...OBSERVER_OFF, direction: 1, colour: 1, brightness: 1, hole: { at: [0, 0, 0], mass: 1e-9, camera: [...rainState([0, 0, r])] } }, camera, flat).f32;
      expect(lookRound(f, [0, 0, 1])!.g).toBeCloseTo(1 / (1 + Math.sqrt(2 / r)), 5);
      expect(lookRound(f, [1, 0, 0])!.g).toBeCloseTo(1, 5);
    }
  });
  it('keeps the light of a uniform sky: the lit view holds the whole sky once per winding', () => {
    // Integral of sky per view over the first image of every direction is the whole sphere, 4 pi.
    const f = withHole(30), n = 200000, e = Math.log(1e-6);
    let first = 0;
    const dark = Math.asin(Math.sqrt(27 * (1 - 2 / 30)) / 30);
    for (let i = 0; i < n; i++) {
      const s = Math.exp(e * (i + 0.5) / n), x = dark * (1 + 1e-6) + s * (Math.PI - dark), dx = s * -e / n * (Math.PI - dark), l = lookRound(f, ahead(x));
      if (l && l.dir[0] >= 0 && x > 0.25) first += 2 * Math.PI * Math.sin(x) * l.area * dx;
    }
    expect(first / (4 * Math.PI)).toBeCloseTo(1, 2);
  });
});

describe('the carried camera', () => {
  it.each([0, 0.9])('keeps lengths, right angles and its energy, spin %f', (a) => {
    const s = freeCamera(12, 1.4, a);
    const E0 = energy(s, a);
    carry(s, a, 1e9, a ? 0.6 : 0.1);
    const m = metric(s[1]!, s[2]!, s[3]!, a), q = (i: number, j: number) => dot(s.subarray(4 * i, 4 * i + 4), s.subarray(4 * j, 4 * j + 4), m);
    for (let i = 1; i < 5; i++) for (let j = 1; j <= i; j++) expect(q(i, j)).toBeCloseTo(i !== j ? 0 : i === 1 ? -1 : 1, 9);
    expect(energy(s, a)).toBeCloseTo(E0, 4);
  });
  const energy = (s: Float64Array, a: number) => { const m = metric(s[1]!, s[2]!, s[3]!, a), u = s.subarray(4, 8); return -dot([1, 0, 0, 0], u, m); };
  it('falls from rest far away in the known time: 2/3 sqrt(r^3 / 2)', () => {
    const s = freeCamera(6, 1.2), t = carry(s, 0, 1e9, 0.5), T = (r: number) => 2 / 3 * Math.sqrt(r ** 3 / 2);
    expect(radius(s, 0)).toBeCloseTo(0.5, 3);
    expect(t).toBeCloseTo(T(6) - T(radius(s, 0)), 4);
  });
  it('is the rain frame when it falls straight', () => {
    const s = freeCamera(8, Math.PI / 2), r = rainState([s[1]!, s[2]!, s[3]!]);
    for (let i = 4; i < 8; i++) expect(r[i]).toBeCloseTo(s[i]!, 12);
  });
  it('hovers at rest outside and gives up near the horizon', () => {
    const h = hoverState([0, 0, 10]);
    expect([h[5], h[6], h[7]].every(v => Math.abs(v!) < 1e-12)).toBe(true);
    const near = settle(rainState([0, 0, 2.03]), 0, 0);
    expect(near[7]!).toBeLessThan(-0.5);
  });
  it('gives four rows that hold a photon to its energy and axial momentum', () => {
    const s = freeCamera(5, 1.1, 0.7), { e, l } = rows(s, 0.7), d = [0.36, 0.48, 0.8], m = metric(s[1]!, s[2]!, s[3]!, 0.7);
    const p = [0, 1, 2, 3].map(i => s[4 + i]! - d[0]! * s[8 + i]! - d[1]! * s[12 + i]! - d[2]! * s[16 + i]!);
    expect(e[3]! + d[0]! * e[0]! + d[1]! * e[1]! + d[2]! * e[2]!).toBeCloseTo(-dot([1, 0, 0, 0], p, m), 10);
    expect(l[3]! + d[0]! * l[0]! + d[1]! * l[1]! + d[2]! * l[2]!).toBeCloseTo(dot([0, -s[2]!, s[1]!, 0], p, m), 10);
  });
  it('drops from where it hovers, and circles where it is sent round', () => {
    const drop = new Fall(startFall([0, 0, 6], 'here'), 1e-9), before = drop.r;
    drop.step(1);
    // First moments of a drop: r'' = -1 / r^2 in proper time.
    expect(before - drop.r).toBeCloseTo(0.5 / 36, 4);
    const ring = new Fall(startFall([10, 0, 0], 'orbit'), 1e-9);
    ring.step(2 * Math.PI * Math.sqrt(1000) * Math.sqrt(1 - 3 / 10) / 4);
    expect(ring.r).toBeCloseTo(10, 5);
    expect(Math.abs(ring.state[1]!)).toBeLessThan(1e-4); // a quarter turn in proper time (T / 4) sqrt(1 - 3 / r)
  });
  it('puts the hole on the line of sight', () => {
    const h = holeAhead(camera, 1e-9, 30), f = observerFrame({ ...OBSERVER_OFF, hole: h }, camera, flat);
    expect(f.r).toBeCloseTo(30, 5);
    expect(lookRound(f.f32, [0, 0, -1])).toBeNull();
    expect(holeAhead(camera, 1e-9, 1).camera).toHaveLength(20);
  });
});
