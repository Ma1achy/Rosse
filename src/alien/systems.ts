/** The imagined worlds by name, for a list that shows them only when they are asked for (as SYSTEMS of photometric/body/living/scenes.ts). None is met otherwise. */
import type { CameraState } from '../core/camera';
import type { BodyScene } from '../photometric/body/scene';
import { readPlace } from './old/studio-life/place.ts';
import { ANIMAL_PLACES, type AlienId, type AlienView, LIFE, OF_HOLM, STUDIO, alienSoon } from './places';
import studio from './studio.json';
import { ORBITS } from './globe';
import { ISLES } from '../alien-seas/isles';
import { DARK } from './rock-world';
import { alienCamera, alienWorld } from './worlds';

export interface AlienSystem { id: string; name: string; /** The place as a picture was made of it. */ view: AlienView; /** Until its land can be asked. */ soon(): Promise<void>; make(): BodyScene; camera(scene: BodyScene, kpcPerUnit?: number): Partial<CameraState> }
const big = (s: string) => s[0]!.toUpperCase() + s.slice(1).replaceAll('-', ' ');
const one = (id: AlienId, name: string, cam?: string): AlienSystem => { const view: AlienView = { id, ...cam && { cam } }; return { id: `alien-${id}${cam ? `-${cam}` : ''}`, name, view, soon: () => alienSoon(id), make: () => alienWorld(view), camera: (scene, k) => alienCamera(scene, view, k) }; };
const HOLM: Record<string, string> = { 'floor-day': 'Great forest by day', 'floor-night': 'Great forest by night', fungus: 'Fungus wood', patch: 'Log at night', dawn: 'Floating land at dawn', below: 'Under floating land', stand: 'On floating land', falls: 'Fall from floating land', wide: 'The Sundered Table', bridge: 'Bridge between floating rocks', ledge: 'Ledge of a floating rock', close: 'Plants on a bridge', evening: 'The Sundered Table in the evening', life: 'Hanging gardens' };
const ISLE_NAMES: Record<string, string> = { air: 'Sea island from the air', shore: 'Shore of a sea island', below: 'Under a sea island', group: 'Sea islands', storm: 'Sea island in a storm', cave: 'Cave in a sea island', night: 'Under a sea island by night', 'close-quill': 'Quill of a sea island', 'close-root': 'Roots of a pumice raft', sinking: 'Sinking island', raft: 'Pumice raft', bog: 'Reed bog afloat', old: 'Old living island', leaning: 'Leaning island', 'old-below': 'Under the old living island', line: 'At the waterline', side: 'Sea island from the side, under water', split: 'Half under water', cross: 'Fringe of a sea island', swell: 'Sea island in a swell' };
export const ALIEN_SYSTEMS: readonly AlienSystem[] = [
  ...(['tethra', 'limn', 'mere', 'dyad', 'halyard', 'salina', 'nox', 'ebb', 'sel', 'vesper', 'keel', 'umbra', 'rove', 'lyre', 'pane'] as const).map(id => one(id, big(id), id === 'halyard' ? 'close' : undefined)),
  ...Object.entries(OF_HOLM).flatMap(([id, cams]) => cams.map(cam => one(id as AlienId, (id === 'table' && cam === 'below' ? 'Under the Sundered Table' : HOLM[cam]!), cam))),
  ...STUDIO.map(id => one(id, studio[id].name)), ...LIFE.map(id => one(id, readPlace(id).name.split(':')[0]!)), ...Object.keys(ORBITS).map(id => one(id as AlienId, `${big(id)} from orbit`, 'orbit')), one('flood', 'Ebb at flood'), ...ANIMAL_PLACES.map(id => one(id, big(id))), ...ISLES.map(v => one(`isle-${v}`, ISLE_NAMES[v] ?? big(v))), ...DARK.map((id, k) => one(id, `Dark world ${k + 1}`)),
];
