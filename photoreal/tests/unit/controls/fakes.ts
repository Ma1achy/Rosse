/** A page without a browser: just enough of window, document and an element for browser.ts, and events with the fields that browsers give. */
class Fake extends EventTarget {
  tagName = 'DIV'; clientWidth = 1000; clientHeight = 500; isContentEditable = false; type = '';
  getBoundingClientRect() { return { left: 0, top: 0, width: this.clientWidth, height: this.clientHeight }; }
}
class FakeInput extends Fake {} class FakeArea extends Fake {} class FakeSelect extends Fake {} class FakeButton extends Fake {}
export interface Page { el: HTMLElement; input(type: string): HTMLElement; button: HTMLElement; now: number; lock(on: boolean): void; hide(): void; fire(to: EventTarget | 'window', type: string, more?: object): Event & { stopped: boolean }; board?: [string, string][] }
export function page(): Page {
  const win = new EventTarget(), el = new Fake() as unknown as HTMLElement, doc = Object.assign(new EventTarget(), { pointerLockElement: null as unknown, hidden: false }), g = globalThis as Record<string, unknown>;
  Object.assign(g, { window: win, document: doc, HTMLElement: Fake, HTMLInputElement: FakeInput, HTMLTextAreaElement: FakeArea, HTMLSelectElement: FakeSelect, HTMLButtonElement: FakeButton,
    addEventListener: win.addEventListener.bind(win), removeEventListener: win.removeEventListener.bind(win), getComputedStyle: () => ({ fontSize: '16px' }) });
  const p: Page = {
    el, button: new FakeButton() as unknown as HTMLElement, now: 1000, input(type) { return Object.assign(new FakeInput(), { type }) as unknown as HTMLElement; },
    lock(on) { doc.pointerLockElement = on ? el : null; doc.dispatchEvent(new Event('pointerlockchange')); }, hide() { doc.hidden = true; doc.dispatchEvent(new Event('visibilitychange')); doc.hidden = false; },
    fire(to, type, more = {}) {
      const e = new Event(type, { cancelable: true }), at = to === 'window' ? win : to, send = (t: EventTarget) => t.dispatchEvent(e);
      for (const [k, v] of Object.entries({ timeStamp: p.now, target: to === 'window' ? win : to, shiftKey: false, ctrlKey: false, metaKey: false, altKey: false, ...more })) Object.defineProperty(e, k, { value: v });
      send(at); if (at !== win) { const again = new Event(type, { cancelable: true }); for (const k of ['timeStamp', 'target', 'shiftKey', 'ctrlKey', 'metaKey', 'altKey', ...Object.keys(more)]) Object.defineProperty(again, k, { value: (e as unknown as Record<string, unknown>)[k] }); win.dispatchEvent(again); return Object.assign(again, { stopped: e.defaultPrevented || again.defaultPrevented }); }
      return Object.assign(e, { stopped: e.defaultPrevented });
    },
  };
  return p;
}
