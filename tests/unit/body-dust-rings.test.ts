// A system can have dust between its planets and rings round one: the trace holds both, each with bindings of its own.
import { expect, it } from 'vitest';
import { bodyTraceCode } from '../../src/photometric/body/pass';
import { ringPart } from '../../src/photometric/body/ring';
import { dustPart } from '../../src/photometric/body/zodiac';

it('puts dust and rings into one trace, the dust behind', () => {
  const both = bodyTraceCode([dustPart, ringPart]), own = [...both.matchAll(/^@group\(0\) @binding\((\d+)\)/gm)].map(m => m[1]);
  expect(new Set(own).size).toBe(own.length);
  expect(both.indexOf('zodi_free = ')).toBeGreaterThan(both.lastIndexOf('rings_upto(1e37'));
});
