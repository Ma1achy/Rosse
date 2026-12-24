import { SLOTS, type Context } from '../controls/actions';
import { deviceOf, type Binding } from '../controls/inputs';
import { identify } from '../controls/pads';
import { drawing, hintFor, svg, words } from '../controls/picture';
import { hands, layout, pads } from '../controls/shared';

const HOW: Record<Context, readonly (readonly [string, string])[]> = {
  orbit: [['turn:whole', 'to turn'], ['pan:whole', 'to slide'], ['dolly:+', 'to come closer']],
  fly: [['turn:whole', 'to look around'], ['move:up', 'to fly ahead'], ['speed:+', 'to go faster']], foot: [], menu: [], typing: [],
};
/** The help is written from the bindings as they are now, for the device in the hand. */
export function refreshHelp(context: Context, locked: boolean): void {
  const device = hands.device, family = pads.latest ? identify(pads.latest.id).family : 'letters', hint = document.getElementById('controls-hint'), list = document.querySelector<HTMLElement>('.shortcut-list');
  const of = (id: string): Binding | undefined => hintFor(hands.profile.all(id), device);
  if (hint) hint.textContent = (locked ? 'The pointer is held. ' : '') + HOW[context].flatMap(([id, what]) => { const b = of(id) ?? (id === 'move:up' ? of('move:whole') : undefined); return b ? [`${words(b, layout, family)} ${what}.`] : []; }).join(' ');
  list?.replaceChildren(...SLOTS.filter(s => s.action.in.includes(context)).flatMap(s => {
    const all = hands.profile.all(s.id), near = all.filter(b => device === 'pad' || device === 'touch' ? deviceOf(b.input) === device : deviceOf(b.input) === 'keys' || deviceOf(b.input) === 'mouse'); if (!near.length) return [];
    const dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = s.label;
    for (const b of near.slice(0, 2)) { const e = document.createElement('span'); e.innerHTML = svg(drawing(b, layout, family), 1.5, words(b, layout, family)); dd.append(e); }
    return [dt, dd];
  }));
}
