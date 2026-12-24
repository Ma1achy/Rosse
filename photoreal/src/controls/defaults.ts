/** What each slot answers to before anyone changes it, and the one-handed sets. Reasons are in docs/controls.md. */
import { DEVICES, type Device } from './inputs';

export type Set4 = Partial<Record<Device, readonly string[]>>;
export type Bindings = Record<string, Set4>;
const row = (keys = '', mouse = '', pad = '', touch = ''): Set4 => {
  const out: Set4 = {}; [keys, mouse, pad, touch].forEach((s, i) => { if (s) out[DEVICES[i]!] = s.split(' '); }); return out;
};
/** pad: LB is 4, held for the second layer; the left middle button is 8, held for the third. */
export const DEFAULTS: Bindings = {
  'turn:whole': row('', 'mouse:drag0 mouse:move', 'pad:rs', 'touch:drag'),
  'turn:left': row('ArrowLeft'), 'turn:right': row('ArrowRight'), 'turn:up': row('ArrowUp'), 'turn:down': row('ArrowDown'),
  'move:whole': row('', '', 'pad:ls', 'touch:thumb'),
  'move:left': row('KeyA'), 'move:right': row('KeyD'), 'move:up': row('KeyW'), 'move:down': row('KeyS'),
  'rise:-': row('Shift', '', 'pad:6', 'touch:k2'), 'rise:+': row('Space', '', 'pad:7', 'touch:k1'),
  'roll:-': row('KeyQ', '', 'pad:4&pad:6'), 'roll:+': row('KeyE', '', 'pad:4&pad:7'),
  'speed:-': row('BracketLeft', 'wheel:down pinch:in', 'pad:13', 'touch:in'), 'speed:+': row('BracketRight', 'wheel:up pinch:out', 'pad:12', 'touch:out'),
  cruise: row('KeyB', '', 'pad:4&pad:10'), look: row('KeyZ', 'mouse:2', 'pad:11'),
  'pan:whole': row('', 'mouse:drag2 Shift&mouse:drag0', 'pad:ls', 'touch:drag2'),
  'pan:left': row('KeyA'), 'pan:right': row('KeyD'), 'pan:up': row('KeyW'), 'pan:down': row('KeyS'),
  'dolly:-': row('KeyQ', 'wheel:down pinch:in', 'pad:6', 'touch:in'), 'dolly:+': row('KeyE', 'wheel:up pinch:out', 'pad:7', 'touch:out'),
  centre: row('KeyC', 'mouse:double', 'pad:4&pad:11', 'touch:double'), circle: row('KeyF', '', 'pad:10', 'touch:k3'), land: row('KeyX', '', 'pad:3', 'touch:k4'),
  run: row('Shift', '', 'pad:10', 'touch:k2'), jump: row('Space', '', 'pad:0', 'touch:k1'), crouch: row('KeyC', '', 'pad:1', 'touch:k3'),
  'zoom:-': row('Minus', 'Alt&wheel:down', 'pad:8&pad:13'), 'zoom:+': row('Equal', 'Alt&wheel:up', 'pad:8&pad:12'),
  'focus:-': row('Digit1', '', 'pad:4&pad:14'), 'focus:+': row('Digit2', '', 'pad:4&pad:15'),
  'exposure:-': row('Digit3', '', 'pad:4&pad:13'), 'exposure:+': row('Digit4', '', 'pad:4&pad:12'),
  'wave:-': row('Digit5', 'KeyF&wheel:down', 'pad:8&pad:14'), 'wave:+': row('Digit6', 'KeyF&wheel:up', 'pad:8&pad:15'),
  shutter: row('KeyP Shift&KeyP', '', 'pad:5', 'touch:tap3'), wheel: row('KeyV', '', 'pad:8'),
  find: row('Slash', '', 'pad:4&pad:0'), inspect: row('KeyI', '', 'pad:2'), measure: row('KeyM', '', 'pad:4&pad:2'),
  pullback: row('KeyU', '', 'pad:4&pad:1'), journey: row('KeyG', 'Shift&mouse:double', 'pad:8&pad:0'), warp: row('KeyJ', '', 'pad:4&pad:3'),
  slower: row('Comma', '', 'pad:14'), faster: row('Period', '', 'pad:15'), stop: row('KeyT', '', 'pad:4&pad:5'),
  settings: row('KeyO Shift&KeyH', '', 'pad:9'), controls: row('KeyK', '', 'pad:8&pad:9'), all: row('KeyL', '', 'pad:4&pad:8', 'touch:tap2'),
  help: row('Shift&Slash', '', 'pad:4&pad:9'), hide: row('KeyH', '', 'pad:8&pad:1'), leave: row('Escape', '', 'pad:8&pad:2', 'touch:tap'),
  lock: row('Backquote', '', 'pad:8&pad:10'), surprise: row('KeyR', '', 'pad:8&pad:3'), link: row('Shift&KeyC', '', 'pad:8&pad:11'),
  undo: row('Mod&KeyZ', '', 'pad:8&pad:4'), redo: row('Mod&KeyY', '', 'pad:8&pad:5'),
  menuup: row('ArrowUp', '', 'pad:12 pad:ls-y'), menudown: row('ArrowDown', '', 'pad:13 pad:ls+y'), menuleft: row('ArrowLeft', '', 'pad:14 pad:ls-x'), menuright: row('ArrowRight', '', 'pad:15 pad:ls+x'),
  pageback: row('PageUp', '', 'pad:4'), pagenext: row('PageDown', '', 'pad:5'), erase: row('Delete Backspace', '', 'pad:2'),
  accept: row('Enter', '', 'pad:0'), back: row('Escape', '', 'pad:1'),
};
/** These stay whatever is changed, so that nobody can shut themselves out. */
export const FIXED: Record<string, readonly string[]> = {
  menuup: ['ArrowUp', 'pad:12'], menudown: ['ArrowDown', 'pad:13'], menuleft: ['ArrowLeft', 'pad:14'], menuright: ['ArrowRight', 'pad:15'],
  accept: ['Enter', 'pad:0'], back: ['Escape', 'pad:1'], leave: ['Escape'], settings: ['pad:9'],
};

/** Changes over the defaults for one hand on the board, or one on the pad. The rest is one press away in the list of all actions. */
const LEFT: Bindings = {
  'turn:left': row('Digit1'), 'turn:right': row('Digit3'), 'turn:up': row('Digit2'), 'turn:down': row('KeyX'),
  land: row('KeyV'), circle: row('KeyF'), 'pan:whole': row('', 'mouse:drag2 Shift&mouse:drag0', 'pad:4&pad:ls', 'touch:drag2'),
  'focus:-': row('Shift&Digit1'), 'focus:+': row('Shift&Digit2'), 'exposure:-': row('Shift&Digit3'), 'exposure:+': row('Shift&Digit4'),
  'speed:-': row('Digit4', 'wheel:down', 'pad:13', 'touch:in'), 'speed:+': row('Digit5', 'wheel:up', 'pad:12', 'touch:out'), 'wave:-': row(), 'wave:+': row(),
  'zoom:-': row('Shift&KeyA', 'Alt&wheel:down', 'pad:8&pad:13'), 'zoom:+': row('Shift&KeyD', 'Alt&wheel:up', 'pad:8&pad:12'),
  shutter: row('Shift&KeyR'), wheel: row('Shift&KeyV'), find: row('Shift&KeyF'), pullback: row('KeyR'), settings: row('Shift&Backquote', '', 'pad:9'), all: row('Backquote', '', 'pad:8'), surprise: row(),
  lock: row('Shift&KeyT'), stop: row('KeyT'), look: row('KeyZ', 'mouse:2', 'pad:4'), centre: row('KeyC', 'mouse:double', 'pad:8&pad:10', 'touch:double'),
  'turn:whole': row('', 'mouse:drag0 mouse:move', 'pad:4&pad:ls', 'touch:drag'), 'roll:-': row('KeyQ', '', 'pad:8&pad:14'), 'roll:+': row('KeyE', '', 'pad:8&pad:15'),
  'rise:-': row('Shift', '', 'pad:4&pad:6', 'touch:k2'), 'rise:+': row('Space', '', 'pad:6', 'touch:k1'),
  'dolly:-': row('KeyQ', 'wheel:down pinch:in', 'pad:13', 'touch:in'), 'dolly:+': row('KeyE', 'wheel:up pinch:out', 'pad:12', 'touch:out'),
  jump: row('Space', '', 'pad:6', 'touch:k1'), crouch: row('KeyC', '', 'pad:13', 'touch:k3'),
};
LEFT['pan:whole'] = row('', 'mouse:drag2 Shift&mouse:drag0', 'pad:8&pad:ls', 'touch:drag2'); LEFT.look = row('KeyZ', 'mouse:2');
const RIGHT: Bindings = {
  'move:left': row('KeyJ'), 'move:right': row('KeyL'), 'move:up': row('KeyI'), 'move:down': row('KeyK'), 'pan:left': row('KeyJ'), 'pan:right': row('KeyL'), 'pan:up': row('KeyI'), 'pan:down': row('KeyK'),
  'roll:-': row('KeyU'), 'roll:+': row('KeyO'), 'dolly:-': row('KeyU', 'wheel:down pinch:in', 'pad:6', 'touch:in'), 'dolly:+': row('KeyO', 'wheel:up pinch:out', 'pad:7', 'touch:out'),
  cruise: row('KeyB'), look: row('Comma', 'mouse:2'), centre: row('KeyM', 'mouse:double', 'pad:9&pad:11', 'touch:double'), crouch: row('KeyM', '', 'pad:1', 'touch:k3'), circle: row('KeyH', '', 'pad:9&pad:0'), land: row('KeyN', '', 'pad:3', 'touch:k4'),
  'turn:whole': row('', 'mouse:drag0 mouse:move', 'pad:5&pad:rs', 'touch:drag'), 'move:whole': row('', '', 'pad:rs', 'touch:thumb'), 'pan:whole': row('', 'mouse:drag2 Shift&mouse:drag0', 'pad:rs', 'touch:drag2'),
  'rise:-': row('Shift', '', 'pad:5&pad:7', 'touch:k2'), run: row('Shift', '', 'pad:11', 'touch:k2'), 'dolly:x': row(),
  'focus:-': row('Digit7'), 'focus:+': row('Digit8'), 'exposure:-': row('Digit9'), 'exposure:+': row('Digit0'), 'wave:-': row(), 'wave:+': row(),
  shutter: row('KeyP Shift&KeyP', '', 'pad:9&pad:2', 'touch:tap3'), wheel: row('KeyY'), inspect: row('Semicolon', '', 'pad:2'), measure: row('Shift&KeyM'), pullback: row('Backslash', '', 'pad:9&pad:1'), journey: row('Quote', 'Shift&mouse:double', 'pad:9&pad:3'), warp: row('Shift&KeyJ'),
  slower: row('Shift&Comma'), faster: row('Period'), stop: row('Shift&Period'), settings: row('Shift&KeyO', '', 'pad:9'), controls: row('Shift&KeyK'), all: row('Shift&KeyL', '', 'pad:9&pad:5', 'touch:tap2'), hide: row('Shift&KeyH'), lock: row('Shift&KeyN'), surprise: row(), link: row(),
};
delete RIGHT['dolly:x']; RIGHT['dolly:-'] = row('KeyU', 'wheel:down pinch:in', 'pad:5&pad:7', 'touch:in');
/** For the pad, what one thumb and one finger on the far side would need is taken away. */
const far = (own: Bindings, side: RegExp): Bindings => {
  const out: Bindings = { ...own };
  for (const [id, set] of Object.entries(DEFAULTS)) {
    const mine = out[id] ?? set, pad = (mine.pad ?? []).filter(b => b.split('&').every(i => side.test(i)));
    out[id] = { ...mine, ...(mine.pad ? { pad } : {}) };
  }
  return out;
};
export const SETS: Record<'left' | 'right', Bindings> = { left: far(LEFT, /^pad:(ls.*|4|6|8|9|10|12|13|14|15)$/), right: far(RIGHT, /^pad:(rs.*|0|1|2|3|5|7|9|11)$/) };
