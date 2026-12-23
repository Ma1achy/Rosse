// Life for other seas. Off unless a world is said to have life; then forms and pigments follow from its star, its gravity and its water. INVENTED: no measurement can exist.
import { Rand } from '../living-ground/kit.ts';
import { type Coral, CORALS } from './coral.ts';
import { PIG, type Spec, band } from './stuff.ts';
export interface Sea { life?: boolean; /** K */ star: number; /** Earth = 1. */ gravity: number; seed: number }
/** A pigment that takes what the star gives most of under water: dark all over by a red star, pale and yellow by a white one. */
export const harvest = (star: number): Spec => { const peak = 2.898e6 / star, c = Math.min(640, Math.max(430, 0.55 * peak + 0.45 * 480)), w = 45 + 90 * Math.exp(-(((star - 3000) / 1400) ** 2)); return band(l => 0.5 + 2.7 * Math.exp(-(((l - c) / w) ** 2))); };
export function builders(s: Sea, n = 6): Coral[] { if (!s.life) return []; const R = new Rand(s.seed), from = Object.values(CORALS), key = `harvest${s.star}` as keyof typeof PIG; (PIG as Record<string, Spec>)[key] = harvest(s.star); return Array.from({ length: n }, (_, i) => { const c = from[Math.floor(R.u() * from.length)]!, t = s.gravity ** -0.5, v = () => Math.exp(0.35 * R.n()); return { ...c, name: `other-${s.seed}-${i}-${c.name}`, latin: '', tall: c.tall * t * v(), fork: c.fork && Math.min(80, c.fork * v()), gap: c.gap && c.gap * v(), up: c.up !== undefined ? c.up * v() : undefined, wander: c.wander && c.wander * 1.6, hues: [{ algae: 0.10, host: key, all: 0.7 + 0.4 * R.u(), pale: 0.7, fluo: R.u() < 0.4 ? 'orange' : 'none', glow: 1 }] } as Coral; }); }
