// Real things the engine shows by name. They keep their names and get no number of ours; `scene`
// is the preset that shows them (they are not yet objects of the seeded universe).
export interface Real { names: string[]; kind: string; scene?: string }
export const REAL: readonly Real[] = [
  { names: ['Milky Way', 'the Galaxy'], kind: 'barred spiral galaxy', scene: 'milky_way' },
  { names: ['Sun', 'Sol'], kind: 'sunlike star', scene: 'milky_way' }, { names: ['Earth'], kind: 'ocean world' },
  { names: ['Sagittarius A*', 'Sgr A*'], kind: 'black hole', scene: 'milky_way' },
  { names: ['Andromeda Galaxy', 'M31', 'NGC 224'], kind: 'spiral galaxy', scene: 'real_m31' }, { names: ['Triangulum Galaxy', 'M33', 'NGC 598'], kind: 'spiral galaxy', scene: 'real_m33' },
  { names: ['Large Magellanic Cloud', 'LMC'], kind: 'irregular galaxy', scene: 'real_lmc' }, { names: ['Whirlpool Galaxy', 'M51', 'NGC 5194'], kind: 'spiral galaxy', scene: 'real_m51' },
  { names: ['Needle Galaxy', 'NGC 4565'], kind: 'spiral galaxy', scene: 'real_ngc4565' }, { names: ['M106', 'NGC 4258'], kind: 'barred spiral galaxy', scene: 'real_m106' },
];
