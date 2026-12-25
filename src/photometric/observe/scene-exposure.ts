/**
 * The exposure of an old picture in the look its scene opens in. The old program (planet-clouds develop.py) had a fixed one: 28,000 cd/m2 is 1.30 before its film curve
 * 1 - exp(-x^1.38), times 2 to the picture's own EV. The look's curve (sky-and-lensing/look.wgsl) has two values the meter sets for each picture, its white level and its stretch.
 * Here they are the ones that lay the look "eye" over that film curve: 1.8 of 255 apart from 1 % to 120 % of a white card (tests/unit/scene-exposure.test.ts). No picture has a factor of its own.
 */
import { LUMA, OLD_FILMS, lookMatrix, LOOKS, type Look, type LookId } from '../../graph/looks';
import type { Bands } from '../body/frame';
import { radiance } from '../body/planck';
import type { BodyScene } from '../body/scene';

/** White level over the light of a white card in full sun at EV 0, and the stretch. */
export const FILM = { eye: { white: 0.5905, stretch: 0.6188 } } as const;
const SR_PER_ARCSEC2 = (Math.PI / 648000) ** 2;
/** A white matte card that faces the sun sends back the sun's own radiance, thinned by how small it stands in the sky: its light in the picture's channels. */
function cardOf(scene: BodyScene, bands: Bands): [number, number, number] | null {
  const world = scene.spheres.find(s => s.albedo !== undefined), suns = scene.spheres.filter(s => s.albedo === undefined && s.temperatureK > 0); if (!world || !suns.length) return null;
  return [0, 1, 2].map(c => suns.reduce((t, s) => t + bands.channels[c]!.reduce((a, [um, w]) => a + w * radiance(s.temperatureK, um, bands.z), 0) * (s.radiusM / Math.hypot(...s.position.map((x, i) => x - world.position[i]!))) ** 2, 0)) as [number, number, number];
}
const starWhite = (scene: BodyScene, bands: Bands) => { const card = cardOf(scene, bands); return card && card.every(x => x > 0) ? { card } : null; };
/** The look in use, with the white and the film of the old picture where the scene names one and is seen in the look it is for. */
export const sceneLook = (scene: BodyScene | null, look: Look | undefined, id: LookId | undefined, bands: Bands): Look | undefined => look && scene && id === scene.seenIn && (scene.white !== undefined || scene.film || scene.drew) ? { ...look, white: scene.white === 'star' ? starWhite(scene, bands) ?? look.white : scene.white ?? look.white, ...(scene.film ? { film: OLD_FILMS[scene.film] } : {}), ...(scene.drew ? { even: true as const } : {}) } : look;
/** The meter's white, in its surface brightness (nMgy an arcsec2), and the stretch; null where the scene names no exposure, or another look is in use than the one it is for. */
export function sceneLevels(scene: BodyScene | null, look: LookId | undefined, bands: Bands): { white: number; stretch: number } | null {
  const ev = scene?.exposed; if (!scene || ev === undefined || !look || look !== scene.seenIn || !(look in FILM)) return null;
  const card = cardOf(scene, bands); if (!card) return null;
  const luma = lookMatrix(sceneLook(scene, LOOKS[look], look, bands)!.white).reduce((t, row, i) => t + LUMA[i]! * row.reduce((a, m, c) => a + m * card[c]!, 0), 0), film = FILM[look as keyof typeof FILM];
  // With the old film the unit is that film's own; without, the look is laid over its curve.
  return { white: (scene.film ? 1 / OLD_FILMS[scene.film].card : film.white) * luma * SR_PER_ARCSEC2 / 2 ** ev, stretch: film.stretch };
}
