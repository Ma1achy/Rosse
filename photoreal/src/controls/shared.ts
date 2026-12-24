/** The one set of hands of the page. Elements with keys of their own, such as a number field, ask here what a key means. */
import type { ActionId, Context } from './actions';
import { Hands } from './hands';
import { keyInput, type Device } from './inputs';
import { Pads } from './pads';
import { Layout } from './picture';
import { load, save } from './profile';

const shelf = () => localStorage;
const loaded = load(shelf);
export const loadNote = loaded.note;
let context: (d: Device) => Context = () => 'orbit';
export const setContext = (f: typeof context) => { context = f; };
export const hands = new Hands(loaded.profile, d => context(d));
export const pads = new Pads(e => hands.say(e), () => hands.profile.pads);
export const layout = new Layout(typeof navigator !== 'undefined' && /mac|iphone|ipad/i.test(navigator.platform));
export const keep = () => save(shelf, hands.profile);
/** What a key means in a text field or a list: accept, back, up, down... */
export const meaning = (e: { code: string; key?: string }, where: Context = 'menu'): ActionId | undefined => hands.meaning(keyInput(e.code), where);
