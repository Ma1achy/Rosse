/** Ready scenes of the studied nebulae: which one, and in which light the old picture shows it. Light without an entry is the look in force. */
import type { BandColour } from '../observe/band-colours';
import type { StudyId } from './index';

type Channel = { um: number; width: number };
export interface NebulaScene { id: string; name: string; kind: 'Nebula'; study: StudyId;
  /** Three channels, red first: a centre (um) and a width in ln(wavelength). */ channels?: readonly [Channel, Channel, Channel];
  /** Registered bands and their colours. */ palette?: readonly BandColour[] }

// Oxygen, neon, magnesium and iron's L lines red to yellow, silicon green, sulphur to calcium blue: the old sheets' colours by energy.
const XRAY: NebulaScene['channels'] = [{ um: 1.31e-3, width: 1.12 }, { um: 7.5e-4, width: .58 }, { um: 4.1e-4, width: .62 }];
// Warm new dust orange, [Si II] of the debris that still coasts teal.
const INFRARED: NebulaScene['channels'] = [{ um: 21, width: .3 }, { um: 34.81, width: .08 }, { um: 34.81, width: .05 }];
const NARROW: readonly BandColour[] = [{ band: 'hst.wfc3.f657n', colour: [1, .35, .1] }, { band: 'hst.acs.f555w', colour: [.05, .45, 1] }];
const NEAR: readonly BandColour[] = [{ band: 'jwst.nircam.f335m', colour: [1, 0, 0] }, { band: 'jwst.nircam.f212n', colour: [0, 1, 0] }, { band: 'jwst.nircam.f187n', colour: [0, 0, 1] }];
const scene = (id: string, name: string, study: StudyId, light: Pick<NebulaScene, 'channels' | 'palette'> = {}): NebulaScene => ({ id, name, kind: 'Nebula', study, ...light });

export const NEBULAE: readonly NebulaScene[] = [
  scene('remnant-elements-xray', 'Young remnant by element, X-rays', 'cassiopeia', { channels: XRAY }), scene('remnant-elements-infrared', 'Young remnant by element, infrared', 'cassiopeia', { channels: INFRARED }),
  scene('remnant-elements-visible', 'Young remnant by element, visible', 'cassiopeia'), scene('old-collapse', 'Old remnant of a massive star', 'old_cc'),
  scene('young-white-dwarf-remnant', 'Young remnant of a white dwarf, X-rays', 'tycho', { channels: XRAY }), scene('old-white-dwarf-remnant', 'Old remnant of a white dwarf', 'old_ia'),
  scene('planetary-ring', 'Planetary nebula, a ring', 'planetary-70'), scene('planetary-ring-narrow', 'Planetary nebula, a ring in narrow bands', 'planetary-70', { palette: NARROW }),
  scene('planetary-lobes', 'Planetary nebula, two lobes', 'planetary-17'), scene('planetary-many', 'Planetary nebula, many lobes', 'planetary-21'),
  scene('pulsar-nebula', 'Pulsar nebula', 'pulsar-late'), scene('pulsar-nebula-younger', 'Pulsar nebula, younger', 'pulsar-middle'),
  scene('cloud-edge', 'Lit edge of a cloud, near infrared', 'cloud-edge', { palette: NEAR }), scene('cloud-edge-visible', 'Lit edge of a cloud, visible', 'cloud-edge'),
];
