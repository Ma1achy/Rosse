import { afterEach, expect, it } from 'vitest';
import { SEAS, type SeaPlace, seaLife } from '../../../src/alien-seas/seas';
import old from './alien-seas.old.json';
import { sameLife, type Told } from './sea-told';

/** Written by the old program (cloud/alien-seas-2, `planet-ocean alien …` at its full size). A sea takes from a quarter of a minute to a whole one: they are dealt out over four files. */
export function seasOf(part: 0 | 1 | 2 | 3): void {
  afterEach(() => new Promise<void>(r => { setTimeout(r); }));
  if (!part) it('has every sea and study of it', () => expect(Object.keys(old).sort()).toEqual([...SEAS].sort()));
  it.each(Object.entries(old as unknown as Record<string, Told>).filter((_, i) => i % 4 === part))('what lives in %s is as the old program set it out', (name, was) => sameLife(seaLife(name as SeaPlace), was), 600_000);
}
