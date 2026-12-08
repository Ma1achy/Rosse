/**
 * What the test stars' halo leaves out (`orbitAuto`, ADR 0124). The live tracers feel their halos as
 * the test stars do: the smooth sphere h d / (d² + rc²) of the share still bound (`tracerHalo`),
 * plus the uniform tide of the halo particles at the core. The particles' own shot noise at each
 * tracer (about 100 particles a galaxy: 4.8, 5.3, 4.9 and 8.6% of a tracer's pull at steps 0, 300,
 * 500 and 700, measured before this) is gone, so what the kernels' model lacks is the tide alone.
 */
import { writeFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { LiveSystem, liveSplit, type LiveGalaxy } from '../../src/sim/live';

const gal = (core: number[]): LiveGalaxy => ({
  mass: 1,
  soft: 0.3,
  rd: 0.37,
  rmax: 1.5,
  halo: 0.6,
  elliptical: false,
  n: [0, 0, 1],
  e1: [1, 0, 0],
  e2: [0, 1, 0],
  core,
});
const RC2 = 0.5;
const { nl, nh } = liveSplit(300, true);

function pass(v: number, steps: number) {
  const S = new LiveSystem([gal([-6, -0.6, 0, v / 2, 0, 0]), gal([6, 0.6, 0, -v / 2, 0, 0])], nl, {
    seed: 7,
    haloRc2: RC2,
    coreSoft2: 0.02,
    friction: 0,
    steps: 600,
    nh,
  });
  const dt = 0.02;
  S.kick(dt / 2);
  for (let i = 0; i < steps; i++) {
    S.drift(dt);
    S.kick(i === steps - 1 ? dt / 2 : dt);
  }
  return S;
}

/** the accelerations with the halo particles as they are, and with them weightless */
function withAndWithout(S: LiveSystem) {
  S.accel();
  const full = Float64Array.from(S.a);
  const masses = Float64Array.from(S.m);
  for (let g = 0; g < S.ng; g++) {
    const f0 = (S.first[g] as number) + nl;
    for (let i = 0; i < nh; i++) S.m[f0 + i] = 0;
  }
  S.accel();
  const bare = Float64Array.from(S.a);
  S.m.set(masses);
  return { full, bare };
}

const at = (a: Float64Array, p: number) =>
  [a[3 * p] as number, a[3 * p + 1] as number, a[3 * p + 2] as number] as const;

describe('the halo the test stars feel', () => {
  it('leaves 2% of a tracer’s pull out of the kernels’ model at the start, and the halo’s wake after a pass', () => {
    const rows: string[] = [];
    let atStart = 0;
    let worst = 0;
    for (const steps of [0, 300, 500, 700]) {
      const S = pass(1.2, steps);
      const { full, bare } = withAndWithout(S);
      let tide = 0;
      let k = 0;
      for (let g = 0; g < S.ng; g++)
        for (let i = 0; i < nl; i++) {
          const p = (S.first[g] as number) + i;
          const f = at(full, p);
          const b = at(bare, p);
          // the particles' field at the core (full − bare) against the model's there: the halo's
          // offset, wake and shape, which the kernels' model leaves out
          const th = S.tracerHalo(g);
          tide +=
            Math.hypot(f[0] - b[0] - th[0], f[1] - b[1] - th[1], f[2] - b[2] - th[2]) /
            Math.hypot(f[0], f[1], f[2]);
          k++;
        }
      rows.push(`steps ${String(steps)}: left out ${(tide / k).toFixed(4)} of a tracer's pull`);
      if (steps === 0) atStart = tide / k;
      worst = Math.max(worst, tide / k);
    }
    if (process.env.HALO_OUT) writeFileSync(process.env.HALO_OUT, rows.join('\n') + '\n');
    // the shot noise of the particles is gone (it was 4.8% here before); what the model lacks after
    // the pass is the halo's own offset, wake and stripping: measured 10, 23 and 20% of a tracer's
    // pull at steps 300, 500 and 700 (ADR 0124), carried by the live tracers, not by the kernels
    expect(atStart).toBeLessThan(0.025);
    expect(worst).toBeLessThan(0.3);
  });

  it('shows a disc the same tide over its whole extent', () => {
    const S = pass(1.2, 300);
    const { full, bare } = withAndWithout(S);
    for (let g = 0; g < S.ng; g++) {
      const p0 = S.first[g] as number;
      const a = at(full, p0);
      const b = at(bare, p0);
      const c = at(full, p0 + nl - 1);
      const d = at(bare, p0 + nl - 1);
      for (let k = 0; k < 3; k++)
        expect((c[k] as number) - (d[k] as number)).toBeCloseTo(
          (a[k] as number) - (b[k] as number),
          9,
        );
    }
  });

  it('gives the tracers the smooth pull the kernels evaluate', () => {
    const S = pass(1.2, 300);
    const th = S.tracerHalo(S.first[0] as number);
    expect(Math.hypot(th[0], th[1], th[2])).toBeGreaterThan(0);
    // the share that scales it is the same one the track hands the kernels
    expect(S.haloBound(0)).toBeLessThanOrEqual(1);
  });

  it('keeps the halo particles’ own pull on the cores', () => {
    const S = pass(1.2, 300);
    const { full, bare } = withAndWithout(S);
    const f = at(full, 0);
    const b = at(bare, 0);
    expect(
      Math.hypot(f[0] - b[0], f[1] - b[1], f[2] - b[2]) / Math.hypot(b[0], b[1], b[2]),
    ).toBeGreaterThan(0.01);
  });
});
