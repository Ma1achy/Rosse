/**
 * Numbers of the settings and of the fields an edit may change. A picture stores the number (the place in the list), so a list only
 * ever grows at its end; a line that is no longer used stays. The lists here are a first proposal in the names of docs/modules.md,
 * section 5; when the engine's own tree of settings exists, they are made from it and frozen at release.
 */
export type Kind = { path: string } & ({ as: 'flag' } | { as: 'whole' | 'real'; least: number; most: number });
const flag = (path: string): Kind => ({ path, as: 'flag' });
const whole = (path: string, least: number, most: number): Kind => ({ path, as: 'whole', least, most });
const real = (path: string, least: number, most: number): Kind => ({ path, as: 'real', least, most });

export const SETTINGS: readonly Kind[] = [
  flag('imagined.on'), flag('life.on'), flag('people.on'), flag('camera.lensing'), flag('camera.observer'), flag('camera.motionBlur'),
  flag('look.grain'), flag('look.spikes'), flag('look.halation'), whole('look.palette', 0, 255), whole('look.film', 0, 255),
  real('look.saturation', 0, 4), real('look.contrast', 0, 4), real('look.warmth', 1000, 40000),
  real('camera.aperture', 1e-4, 1e4), real('camera.focus', 0, 1e30), real('camera.shutter', 1e-9, 1e9), real('camera.iso', 1, 1e7),
  flag('debug.darkMatter'), real('debug.darkMatterMix', 0, 1), flag('universe.skyOn'), real('universe.faintest', -30, 60),
  real('galaxy.asymmetry', 0, 2), flag('galaxy.isolate'), real('planet.clouds', 0, 4), real('planet.seaLevel', -1e5, 1e5),
  real('life.kinship', 0, 1), whole('camera.crop', 0, 255), whole('camera.projection', 0, 15), real('camera.shiftX', -4, 4), real('camera.shiftY', -4, 4),
];
export const EDITS: readonly Kind[] = [
  real('logStars', 0, 16), real('logGas', 0, 16), real('logHalo', 0, 18), whole('kind', 0, 255), whole('arms', 0, 16), real('armStrength', 0, 4), real('pitch', -90, 90),
  real('bar', 0, 4), real('size', 0, 1e30), real('age', 0, 1e12), real('metals', -8, 2), real('dust', 0, 100), real('tilt', -360, 360), real('turn', -360, 360),
  real('mass', 0, 1e60), real('radius', 0, 1e30), real('temperature', 0, 1e12), real('spin', -1e12, 1e12), real('orbit.a', 0, 1e30), real('orbit.e', 0, 1), real('orbit.phase', 0, 1),
  real('air.pressure', 0, 1e12), real('sea.level', -1e6, 1e6), real('rings', 0, 10),
];
