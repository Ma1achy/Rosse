// The test page in a real browser, with real keys, mouse and fingers and made-up pads: node tools/controls/check.mjs [folder for pictures].
// Says what fails and ends with 1. No graphics card is needed.
import { mkdirSync } from 'node:fs';
import { createServer } from 'vite';
import { chromium } from '@playwright/test';
import { softBrowser } from '../soft-browser.mjs';
import { freePort } from '../free-port.mjs';

const out = process.argv[2], bad = []; if (out) mkdirSync(out, { recursive: true });
const server = await createServer({ server: { port: await freePort(), strictPort: true, host: '127.0.0.1' }, logLevel: 'error' }); await server.listen();
const url = `http://127.0.0.1:${server.httpServer.address().port}/tools/controls/index.html`, browser = await softBrowser(chromium);
const ok = (name, yes, more = '') => { console.log(`${yes ? 'ok  ' : 'BAD '} ${name}${yes ? '' : ` ${JSON.stringify(more)}`}`); if (!yes) bad.push(name); };
const open = async (o = {}) => {
  const c = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: out ? 2 : 1, ...o }), p = await c.newPage(); p.on('pageerror', e => ok('no error on the page', false, String(e)));
  await p.addInitScript(() => { window.pads = [null, null, null, null]; navigator.getGamepads = () => window.pads; window.pad = (id, down = {}, axes = [0, 0, 0, 0], more = {}) => ({ index: 0, id, mapping: 'standard', connected: true, axes, buttons: Array.from({ length: 17 }, (_, i) => ({ pressed: (down[i] ?? 0) > 0.5, value: down[i] ?? 0 })), ...more }); });
  await p.goto(url); await p.waitForFunction(() => window.controlsTest); return p;
};
const state = p => p.evaluate(() => window.controlsTest.state()), wait = (p, ms = 150) => p.waitForTimeout(ms), shot = async (p, name) => { if (out) await p.screenshot({ path: `${out}/${name}.png` }); };
const XBOX = 'Xbox Wireless Controller (STANDARD GAMEPAD Vendor: 045e Product: 0b13)', SONY = 'DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)', NINTENDO = 'Pro Controller (STANDARD GAMEPAD Vendor: 057e Product: 2009)';
/** Sets what is pushed on the pad, and lets go again if a time is given. */
const pad = async (p, down, axes, ms, id = XBOX) => { await p.evaluate(([i, d, a]) => { window.pads = [window.pad(i, d, a ?? undefined)]; }, [id, down, axes ?? null]); if (ms) { await wait(p, ms); await p.evaluate(i => { window.pads = [window.pad(i)]; }, id); await wait(p, 80); } };
const moved = (a, b) => Math.hypot(...a.camera.flyPos.map((x, i) => x - b.camera.flyPos[i]));
const focused = p => p.evaluate(() => document.activeElement?.ariaLabel ?? ''), foot = p => p.evaluate(() => document.querySelector('.cam-menu footer')?.textContent + [...document.querySelectorAll('.cam-menu footer [aria-label]')].map(e => e.getAttribute('aria-label')).join(' '));

const keyboard = async () => {
  const p = await open(); ok('the same flight as in Node, bit for bit', await p.evaluate(() => window.controlsTest.flown()) === '06e79e91');
  // ---- keyboard and mouse
  let a = await state(p); await p.keyboard.down('KeyW'); await wait(p, 400); await shot(p, 'fly-keys'); await p.keyboard.up('KeyW'); await wait(p, 600); let b = await state(p); ok('W flies', moved(a, b) > 1e-3, moved(a, b));
  a = await state(p); await p.mouse.move(600, 300); await p.mouse.down(); await p.mouse.move(700, 330, { steps: 4 }); await p.mouse.up(); await wait(p); b = await state(p); ok('a drag turns', JSON.stringify(a.camera.flyQuat) !== JSON.stringify(b.camera.flyQuat));
  await wait(p, 1500); a = await state(p); await p.keyboard.press('KeyM'); await wait(p, 1400); b = await state(p); ok('M opens the map', b.context === 'orbit' && b.last[0] === 'map', b.last); await shot(p, 'map'); await p.keyboard.press('KeyM'); await wait(p, 1500); b = await state(p); ok('and M again leads back to the same place', JSON.stringify([a.camera.flyPos, a.camera.flyQuat]) === JSON.stringify([b.camera.flyPos, b.camera.flyQuat]) && b.context === 'fly', [a.camera, b.camera]);
  await p.keyboard.press('KeyX'); await wait(p); ok('X walks', (await state(p)).context === 'foot'); await p.keyboard.down('Shift'); await p.keyboard.down('KeyW'); await p.keyboard.down('Space'); await wait(p, 300); await shot(p, 'foot'); for (const k of ['Shift', 'KeyW', 'Space']) await p.keyboard.up(k); await p.keyboard.press('KeyX'); await wait(p);
  await p.getByRole('button', { name: 'Record' }).click(); await p.keyboard.down('KeyW'); await p.keyboard.down('ArrowLeft'); await wait(p, 500); await p.keyboard.up('KeyW'); await p.keyboard.up('ArrowLeft'); await wait(p, 200); await p.getByRole('button', { name: 'Stop' }).click(); await p.getByRole('button', { name: 'Fly again' }).click(); await p.waitForFunction(() => /same/i.test(window.controlsTest.state().told), null, { timeout: 5000 }).catch(() => {}); ok('a flight is flown again', (await state(p)).told.startsWith('The same flight'), (await state(p)).told);
  // ---- the page of bindings by keyboard alone
  await p.keyboard.press('KeyK'); await wait(p); ok('K opens the controls', (await state(p)).menu); await shot(p, 'menu-keys');
  await p.keyboard.press('KeyM'); await wait(p); ok('a key finds its line', /^Map: M/.test(await focused(p)), await focused(p)); await shot(p, 'menu-found');
  await p.keyboard.press('Enter'); await wait(p); await shot(p, 'menu-ask'); await p.keyboard.press('KeyU'); await wait(p); ok('a new key by keyboard alone', /^Map: U/.test(await focused(p)), await focused(p)); await shot(p, 'menu-done');
  await p.keyboard.press('Enter'); await wait(p); await p.keyboard.press('KeyI'); await wait(p); await shot(p, 'menu-clash'); ok('a clash is asked about', /Swap/.test(await focused(p)), await focused(p)); await p.keyboard.press('Enter'); await wait(p); ok('and swapped', /^Map: I/.test(await focused(p)), await focused(p));
  await p.keyboard.press('Enter'); await wait(p); await p.keyboard.press('F5'); await wait(p); await shot(p, 'menu-refused'); ok('F5 is refused and the page stays', (await state(p)).menu); await p.keyboard.press('Alt'); await wait(p); await shot(p, 'menu-refused-long'); await p.keyboard.press('Escape'); await wait(p); ok('Esc keeps the old one', (await state(p)).menu && /^Map: I/.test(await focused(p)), await focused(p));
  for (const n of ['mouse', 'pad', 'touch', 'feel', 'file']) { await p.keyboard.press('PageDown'); await wait(p, 100); if (n !== 'touch') await shot(p, `page-${n}`); }
  await p.reload(); await p.waitForFunction(() => window.controlsTest); ok('it is still so after loading again', await p.evaluate(() => window.controlsTest.hands.profile.list('map', 'keys')[0]) === 'KeyI');
  await p.evaluate(() => localStorage.setItem('rosse.controls', '{broken')); await p.reload(); await p.waitForFunction(() => window.controlsTest); ok('a broken store gives the usual keys', await p.evaluate(() => window.controlsTest.hands.profile.list('map', 'keys')[0]) === 'KeyM' && /could not be read/.test((await state(p)).told));
  await p.context().close();

};
const pads = async () => {
  // ---- a pad alone
  const q = await open(); await pad(q, {}); await wait(q); ok('a pad says its name', /Xbox Series/.test((await state(q)).told), (await state(q)).told); const a = await state(q); await pad(q, { 7: 0.6 }, [0, -1, 0.7, 0]); await wait(q, 400); await shot(q, 'fly-pad');
  await q.evaluate(() => { window.pads = [null]; }); await wait(q, 1500); const b = await state(q); await wait(q, 200); ok('it flies, and pulled out in mid-turn it stops', moved(a, b) > 1e-3 && JSON.stringify((await state(q)).camera) === JSON.stringify(b.camera));
  const go = async n => { await pad(q, { [n]: 1 }, null, 60); };
  await pad(q, {}); await wait(q); await pad(q, { 8: 1 }, null, 0); await wait(q, 60); await pad(q, { 8: 1, 9: 1 }, null, 60); await wait(q); ok('two buttons open the controls', (await state(q)).menu); await shot(q, 'menu-pad'); const first = await focused(q); for (let i = 0; i < 4; i++) await go(13); ok('the cross walks', await focused(q) !== first, first); const line = await focused(q); await go(0); await wait(q); await shot(q, 'menu-pad-ask'); await go(5); await wait(q); const asked = await focused(q); ok('the pad alone asks about a clash', /Swap|Take it/.test(asked), [line, asked]); await shot(q, 'menu-pad-clash'); await go(1); await wait(q); ok('B keeps the old one', await focused(q) === line, await focused(q)); await go(5); await wait(q); await go(1); await wait(q); ok('and closes', !(await state(q)).menu);
  await pad(q, {}, null, 0, SONY); await wait(q); await pad(q, { 8: 1 }, null, 0, SONY); await wait(q, 60); await pad(q, { 8: 1, 9: 1 }, null, 60, SONY); await wait(q); await shot(q, 'menu-pad-shapes'); await pad(q, { 1: 1 }, null, 60, SONY); await pad(q, { 1: 1 }, null, 60, NINTENDO); await q.context().close();

};
const strange = async () => {
  // ---- a pad without the standard layout is asked for its buttons
  const s = await open(), odd = (down, axes = [0, 0, 0, 0]) => s.evaluate(([d, x]) => { window.pads = [window.pad('0079-0006-Generic USB Joystick', d, x, { mapping: '' })]; }, [down, axes]);
  await odd({}); await wait(s); await s.keyboard.press('KeyK'); await wait(s); await s.keyboard.press('PageDown'); await s.keyboard.press('PageDown'); await wait(s); await s.getByRole('button', { name: /^Set up/ }).click(); await wait(s); await shot(s, 'menu-learn');
  const order = [2, 1, 3, 0, 12, 13, 14, 15, 'a0', 'a1', 'a3', 'a2', 4, 5, 6, 7, 8, 9, 10, 11]; for (const n of order) { if (typeof n === 'number') await odd({ [n]: 1 }); else { const x = [0, 0, 0, 0]; x[+n[1]] = 1; await odd({}, x); } await wait(s, 70); await odd({}); await wait(s, 70); }
  await wait(s); await s.keyboard.press('Escape'); await wait(s); await odd({ 2: 1 }); await wait(s); ok('an odd pad is learnt', await s.evaluate(() => !!window.controlsTest.hands.state().down['pad:0']), await s.evaluate(() => window.controlsTest.hands.state().down)); await s.context().close();

};
const fingers = async () => {
  const t = await open({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }); await t.touchscreen.tap(300, 300); await wait(t); await shot(t, 'touch'); await t.getByRole('button', { name: 'All actions' }).tap(); await wait(t); ok('all actions by finger', (await state(t)).all); await shot(t, 'touch-all'); await t.getByRole('button', { name: 'Map', exact: true }).tap(); await wait(t, 1200); ok('one of them does it', (await state(t)).last[0] === 'map', (await state(t)).last); await t.getByRole('button', { name: 'Controls', exact: true }).tap(); await wait(t); await shot(t, 'menu-touch'); await t.context().close();
};
// Two at a time: they do not touch each other, and four would starve the clock of each.
for (const pair of [[keyboard, fingers], [pads, strange]]) await Promise.all(pair.map(f => f().catch(e => ok(`${f.name} to the end`, false, String(e)))));
await browser.close(); await server.close(); console.log(bad.length ? `${bad.length} BAD` : 'all well'); process.exit(bad.length ? 1 : 0);
