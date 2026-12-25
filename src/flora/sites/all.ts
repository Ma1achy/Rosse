/** Every place where things grow, by name. */
import { CAUSED, CausedPlace } from './caused';
import { NICHES, NichePlace, nicheSky } from './niche';
import { LivingPlace, PLACES, type Living, type OldSky } from './places';

export type LivingId = `${'p' | 'c' | 's' | 'l' | 'n'}-${string}` | 'meadow' | 'autumn wood' | 'mangrove' | 'bog';
export const LIVING = [...new Set([...Object.keys(PLACES), ...Object.keys(CAUSED), ...NICHES])] as readonly LivingId[];
/** How far such a place goes, m. */
export const LIVING_REACH = 1200;
const made = new Map<LivingId, Living>();
export function livingPlace(id: LivingId): Living { let p = made.get(id); if (!p) made.set(id, p = id.startsWith('n-') ? new NichePlace(id) : id in PLACES ? new LivingPlace(id) : new CausedPlace(id)); return p; }
/** The light of its old picture, without waiting for the place. */
export const livingSky = (id: LivingId): OldSky => id.startsWith('n-') ? nicheSky(id) : livingPlace(id).sky;
