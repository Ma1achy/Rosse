/** The one switch for peoples: towns, stations and ships alike (ObsState.peoples, 0 to 1; absent or 0: none, and nothing is asked). */
import { byName, childOf, draw } from '../core/chain';
import type { Body, StarSystem } from './systems/record';

/** OURS, no measurement: of the worlds where somebody could have come to building, the share where they did with the setting at its most. Its middle is half of that. */
export const MOST_PEOPLED = 0.24;
/** Seed of a world on the chain: its system's, by its own name. */
export const worldSeed = (s: StarSystem, b: Pick<Body, 'id'>): number => byName(s.spec.seed >>> 0, 'world', b.id);
/** Whether a world that could have a people has one. The same for everybody who asks, and a higher setting only adds. */
export const peopled = (world: number, peoples = 0): boolean => peoples > 0 && draw(childOf(world, 'community'), 'people') < MOST_PEOPLED * peoples;
