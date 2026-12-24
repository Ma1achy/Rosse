// The views of foundation-views.mjs. Scene units; the sun's place as in src/measure/scenes.ts. Regions, remnants and nebulae are looked up, since they follow the seed.
const SUN = [1.7346153846153847, 0, .0044], galaxy = (x, y, z, angleDeg, scale) => ({ centre: [x, y, z], angleDeg, scale });
export const VIEWS = {
  'sun-plane': { eye: SUN, look: [0, 0, 0], fov: 40 },
  'sun-side': { eye: SUN, look: [1.7346, 1, .0044], fov: 60 },
  'sun-pole': { eye: SUN, look: [1.7346, 0, 1], fov: 60 },
  region: { find: 'region', radii: 3, fov: 40 },
  'region-in': { find: 'region', radii: .9, fov: 55 },
  'region-2': { find: 'region', nth: 6, radii: 3, fov: 40 },
  // Kinds: 0 old, 1 Balmer, 2 ejecta, 3 threads, 4 wind, 5 bow (volume/remnants.ts ShellKind).
  'remnant-old': { find: 'shell', kind: 0, radii: 3.5, fov: 40 },
  'remnant-old-2': { find: 'shell', kind: 0, nth: 7, radii: 3.5, fov: 40 },
  'remnant-old-3': { find: 'shell', kind: 0, nth: 30, radii: 3.5, fov: 40 },
  'remnant-young': { find: 'shell', kind: 2, radii: 3.5, fov: 40 },
  'remnant-threads': { find: 'shell', kind: 3, radii: 3.5, fov: 40 },
  'wind-shell': { find: 'shell', kind: 4, radii: 3.5, fov: 40 },
  face: { orbit: [0, 90, .8] },
  tilted: { orbit: [55, 90, 1] },
  edge: { orbit: [90, 145, 1] },
  elliptical: { preset: 'elliptical', orbit: [30, 40, 1] },
  several: { preset: 'spiral', params: { placements: [galaxy(-1, 0, 0, -90, .4), galaxy(0, 0, 0, 0, .4), galaxy(1, 0, 0, 90, .4)] }, orbit: [32, 90, .85] },
  planet: { body: 'near' },
  ground: { body: 'ground' },
};
