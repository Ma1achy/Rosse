/**
 * What a hand can ask for: every action by name (docs/controls.md). The rest of the code knows these names and never a key or a button. A new
 * action is one line here and one in defaults.ts.
 */
/** Where the hand is: round a thing, flying, on foot, in a menu, in a text field. */
export const CONTEXTS = ['orbit', 'fly', 'foot', 'menu', 'typing'] as const;
export type Context = typeof CONTEXTS[number];
/** press: happens once. hold: while it is down. axis: between two ends. pair: two axes at once, x to the right and y DOWN, as screens and sticks have it. */
export type Kind = 'press' | 'hold' | 'axis' | 'pair';

export interface Action {
  id: string; label: string; kind: Kind; in: readonly Context[];
  /** Names of the ends: [-, +], or [left, right, up, down]. */ ends?: readonly string[];
  /** How the value is given. Absent: a level, -1 to 1. Else an amount for each step: `rate` a second at full push, `pixel` for each pixel of a pointer or wheel. */
  rate?: number; pixel?: number;
  /** Most that pointer and wheel may give in one step; the rest follows in the next ones. */ most?: number;
  /** Seconds over which the wheel's push is spread. */ glide?: number;
  /** The level is handed on as it is: what moves has its own inertia. */ raw?: true;
  /** Asked for again while held, as a list is walked. */ repeat?: true;
  /** One plain sentence. */ help?: string;
}
const HERE: readonly Context[] = ['orbit', 'fly', 'foot'], AIR: readonly Context[] = ['fly'], FOOT: readonly Context[] = ['foot'], MENU: readonly Context[] = ['menu'], SKY: readonly Context[] = ['orbit', 'fly'];
const TABLE = [
  { id: 'turn', label: 'Turn', kind: 'pair', in: HERE, ends: ['Turn left', 'Turn right', 'Turn up', 'Turn down'], rate: 2.4, pixel: 0.0024, most: 0.12, help: 'Turn the view, or the thing you circle.' },
  { id: 'move', label: 'Move', kind: 'pair', in: ['fly', 'foot'], ends: ['Move left', 'Move right', 'Move ahead', 'Move back'], raw: true },
  { id: 'rise', label: 'Rise', kind: 'axis', in: AIR, ends: ['Sink', 'Rise'], raw: true },
  { id: 'roll', label: 'Roll', kind: 'axis', in: AIR, ends: ['Roll left', 'Roll right'] },
  { id: 'speed', label: 'Speed', kind: 'axis', in: AIR, ends: ['Fly slower', 'Fly faster'], rate: 1.4, pixel: 0.00138 },
  { id: 'cruise', label: 'Keep going', kind: 'press', in: ['fly', 'foot'], help: 'Goes ahead by itself until pressed again.' },
  { id: 'look', label: 'Look about', kind: 'hold', in: AIR, help: 'Turns your eyes and not your way. Let go to look ahead again.' },
  { id: 'pan', label: 'Slide the view', kind: 'pair', in: ['orbit'], ends: ['Slide left', 'Slide right', 'Slide up', 'Slide down'], rate: 700, pixel: 1 },
  { id: 'dolly', label: 'Distance', kind: 'axis', in: ['orbit'], ends: ['Farther', 'Nearer'], rate: 1.5, pixel: 0.00145, glide: 0.085 },
  { id: 'centre', label: 'Centre on this', kind: 'press', in: SKY, help: 'Makes the thing you point at the middle.' },
  { id: 'circle', label: 'Circle or fly', kind: 'press', in: SKY },
  { id: 'land', label: 'Walk or fly', kind: 'press', in: ['fly', 'foot'] },
  { id: 'run', label: 'Run', kind: 'hold', in: FOOT },
  { id: 'jump', label: 'Jump', kind: 'hold', in: FOOT, help: 'Also up, in water.' },
  { id: 'crouch', label: 'Crouch', kind: 'hold', in: FOOT, help: 'Also down, in water.' },
  { id: 'zoom', label: 'Lens', kind: 'axis', in: HERE, ends: ['Wider', 'Closer'], rate: 1.2, pixel: 0.00145 },
  { id: 'focus', label: 'Focus', kind: 'axis', in: HERE, ends: ['Focus near', 'Focus far'], rate: 1, pixel: 0.002 },
  { id: 'exposure', label: 'Exposure', kind: 'axis', in: HERE, ends: ['Darker', 'Brighter'], rate: 2, pixel: 0.004 },
  { id: 'wave', label: 'Wavelength', kind: 'axis', in: HERE, ends: ['Bluer light', 'Redder light'], rate: 0.8, pixel: 0.0008 },
  { id: 'shutter', label: 'Take picture', kind: 'press', in: HERE },
  { id: 'wheel', label: 'Mode wheel', kind: 'press', in: HERE },
  { id: 'find', label: 'Find', kind: 'press', in: HERE },
  { id: 'inspect', label: 'Inspect', kind: 'press', in: HERE },
  { id: 'measure', label: 'Measure', kind: 'press', in: HERE },
  { id: 'map', label: 'Map', kind: 'press', in: HERE, help: 'Up and away, to see where you are. Again: back to where you stood.' },
  { id: 'journey', label: 'Go there', kind: 'press', in: HERE, help: 'Travels to what you point at.' },
  { id: 'warp', label: 'Warp', kind: 'press', in: HERE },
  { id: 'slower', label: 'Time slower', kind: 'press', in: HERE },
  { id: 'faster', label: 'Time faster', kind: 'press', in: HERE },
  { id: 'stop', label: 'Stop time', kind: 'press', in: HERE },
  { id: 'settings', label: 'Settings', kind: 'press', in: HERE },
  { id: 'controls', label: 'Controls', kind: 'press', in: HERE },
  { id: 'all', label: 'All actions', kind: 'press', in: HERE, help: 'A list of everything you can do here.' },
  { id: 'help', label: 'Help', kind: 'press', in: HERE },
  { id: 'hide', label: 'Hide interface', kind: 'press', in: HERE },
  { id: 'leave', label: 'Step out', kind: 'press', in: HERE, help: 'Ends a journey, frees the pointer, shows the interface.' },
  { id: 'lock', label: 'Hold the pointer', kind: 'press', in: ['fly', 'foot'] },
  { id: 'surprise', label: 'Surprise', kind: 'press', in: SKY },
  { id: 'link', label: 'Copy link', kind: 'press', in: SKY },
  { id: 'undo', label: 'Undo', kind: 'press', in: SKY },
  { id: 'redo', label: 'Redo', kind: 'press', in: SKY },
  { id: 'menuup', label: 'Up', kind: 'press', in: MENU, repeat: true },
  { id: 'menudown', label: 'Down', kind: 'press', in: MENU, repeat: true },
  { id: 'menuleft', label: 'Left', kind: 'press', in: MENU, repeat: true },
  { id: 'menuright', label: 'Right', kind: 'press', in: MENU, repeat: true },
  { id: 'pageback', label: 'Page before', kind: 'press', in: MENU },
  { id: 'pagenext', label: 'Next page', kind: 'press', in: MENU },
  { id: 'erase', label: 'Clear', kind: 'press', in: MENU },
  { id: 'accept', label: 'Accept', kind: 'press', in: ['menu', 'typing'] },
  { id: 'back', label: 'Back', kind: 'press', in: ['menu', 'typing'] },
] as const satisfies readonly Action[];

export type ActionId = typeof TABLE[number]['id'];
export const ACTIONS: readonly (Action & { id: ActionId })[] = TABLE;
const byId = new Map<string, Action & { id: ActionId }>(ACTIONS.map(a => [a.id, a]));
export const action = (id: ActionId) => byId.get(id)!;

/** What one binding drives: a whole action, or one end of it. `whole`: a stick or a pointer drives both axes. */
export type End = '' | '-' | '+' | 'left' | 'right' | 'up' | 'down' | 'whole';
export interface Slot { id: string; action: Action & { id: ActionId }; end: End; label: string; /** Along which axis and which way it pushes. */ axis: 0 | 1; sign: -1 | 1 }
/** As in `ends`. In lists ahead and up come first. */
const PAIR: readonly End[] = ['left', 'right', 'up', 'down'];
export const SLOTS: readonly Slot[] = ACTIONS.flatMap((a): Slot[] => {
  const slot = (end: End, label: string, axis: 0 | 1 = 0, sign: -1 | 1 = 1): Slot => ({ id: end ? `${a.id}:${end}` : a.id, action: a, end, label, axis, sign });
  if (a.kind === 'axis') return [slot('-', a.ends![0]!, 0, -1), slot('+', a.ends![1]!)];
  if (a.kind === 'pair') return [slot('whole', a.label), ...[2, 3, 0, 1].map(i => slot(PAIR[i]!, a.ends![i]!, i > 1 ? 1 : 0, i % 2 ? 1 : -1))];
  return [slot('', a.label)];
});
const slotById = new Map(SLOTS.map(s => [s.id, s]));
export const slot = (id: string) => slotById.get(id);
export const meet = (a: Action, b: Action) => a.in.some(c => b.in.includes(c));
export const isAmount = (a: Action) => a.rate !== undefined;

/** Headings of the page of bindings. */
export const GROUPS: readonly { name: string; in: readonly Context[] }[] = [
  { name: 'Everywhere', in: HERE }, { name: 'Flying', in: AIR }, { name: 'Flying and on foot', in: ['fly', 'foot'] }, { name: 'On foot', in: FOOT },
  { name: 'Circling', in: ['orbit'] }, { name: 'Circling and flying', in: SKY }, { name: 'Menu', in: MENU }, { name: 'Menu and text', in: ['menu', 'typing'] },
];
export const groupOf = (a: Action) => GROUPS.findIndex(g => g.in.length === a.in.length && g.in.every(c => a.in.includes(c)));
