import { AllActions, ScreenKeys } from '../controls/tray';
import { ControlsMenu } from '../controls/menu';
import { Pilot } from '../controls/pilot';
import type { ActionId, Context } from '../controls/actions';
import type { Said } from '../controls/hands';
import { axis } from '../controls/hands';
import { listenKeys, listenPointer } from '../controls/browser';
import { hands, keep, layout, loadNote, pads, setContext } from '../controls/shared';
import { focus, stops, walk } from '../controls/nav';
import { line, svg } from '../controls/picture';
import { filmCamera } from '../photometric/film/camera';
import { exposureLimits, shutter } from '../photometric/observe/exposure';
import type { CameraControlMode } from '../rosse-core/camera';
import { instrumentFor } from '../rosse-core/camera-state';
import { setFocalLength, optics } from '../rosse-core/optical-zoom';
import type { RendererSession } from '../session/renderer-session';

/** Named in controls.md, but nothing in this engine answers them yet. */
const IDLE: ReadonlySet<ActionId> = new Set(['inspect', 'measure', 'warp', 'focus', 'land', 'run', 'jump', 'crouch']);

/** Gives the hands to the camera and to the page: what each action does here. No key is named in this file. */
export function installCameraControls(session: RendererSession, canvas: HTMLCanvasElement, actions: {
  syncModeUi(): void;
  toggleAllGui(): void;
  toggleHelp(): void;
  setAllGuiVisible(visible: boolean): void;
  setInspectorOpen(open: boolean, focus: boolean): void;
  switchCameraMode(mode: CameraControlMode): void;
  runSurprise(): void;
  presenting(): boolean;
  /** Undo keeps the view as it was before this. */ remember(): void;
  undo(): void; redo(): void; share(): void; save(): void;
}) {
  const { camera, renderer, obs } = session;
  const viewportRoot = document.getElementById('viewport-root') as HTMLDivElement, panel = document.getElementById('imgui-hud') as HTMLElement;
  const markDirty = () => session.markDirty();
  const pilot = new Pilot({
    view: c => { const id = obs.filmDevice; return id && id !== 'telescope' ? filmCamera(c, id, obs.filmCrop, obs.filmPresentation) : c; },
    anchors: () => renderer.getStructureAnchors(), frames: () => session.flightFrames(),
    zoom: (c, by) => { const lens = optics(c, obs); if (!lens.adjustable) return false; setFocalLength(c, obs, lens.resolve(lens.focal * Math.exp(by))); return true; },
  });

  // ---- one short line at the bottom, when something came or cannot be done
  const noteBox = document.createElement('div'); noteBox.className = 'pixel-note'; noteBox.hidden = true; noteBox.setAttribute('role', 'status'); document.body.append(noteBox);
  let noteTimer = 0;
  const note = (s: string) => { noteBox.innerHTML = svg(line(s), 2, s); noteBox.hidden = false; clearTimeout(noteTimer); noteTimer = window.setTimeout(() => { noteBox.hidden = true; }, 2600); };

  const world = (): Context => camera.mode === 'fly' ? 'fly' : 'orbit';
  const menu = new ControlsMenu({ hands, pads, layout, changed: () => { listenPointer.doubleMs = hands.profile.feel.doubleMs; actions.syncModeUi(); return keep(); }, idle: IDLE });
  const all = new AllActions({ hands, pads, layout, idle: IDLE });
  const screen = new ScreenKeys(hands, world, () => openAll());
  /** The pad is walking through the settings. Keys use them as any page. */ let inPanel = false;
  const otherDialog = () => [...document.querySelectorAll<HTMLDialogElement>('dialog[open]')].filter(d => d !== menu.root && d !== all.root).at(-1);
  const inMenu = () => menu.open || all.open || !!otherDialog();
  setContext(d => inMenu() || (d === 'pad' && inPanel && !panel.hidden) ? 'menu' : world());
  listenPointer.doubleMs = hands.profile.feel.doubleMs;
  const openMenu = () => { if (document.pointerLockElement) document.exitPointerLock(); hands.let(); all.hide(); menu.show(); };
  const openAll = () => { if (all.open) { all.hide(); return; } if (document.pointerLockElement) document.exitPointerLock(); hands.let(); all.show(world()); };

  const togglePointerLock = (): void => {
    if (camera.mode !== 'fly') actions.switchCameraMode('fly');
    if (document.pointerLockElement === canvas) document.exitPointerLock();
    else void canvas.requestPointerLock?.();
  };
  document.addEventListener('pointerlockchange', () => actions.syncModeUi());
  window.addEventListener('resize', () => {
    camera.width = Math.max(256, window.innerWidth);
    camera.height = Math.max(256, window.innerHeight);
    markDirty();
  });
  canvas.addEventListener('pointerdown', () => {
    inPanel = false; if (all.open) all.hide();
    if (document.activeElement instanceof HTMLElement && document.activeElement !== document.body) document.activeElement.blur();
  });
  listenPointer(canvas, e => hands.say(e), {
    thumb: () => camera.mode === 'fly',
    place: (x, y) => { const r = canvas.getBoundingClientRect(); return [(x - r.left) / Math.max(r.width, 1) * camera.width, (y - r.top) / Math.max(r.height, 1) * camera.height]; },
  });
  listenKeys({ hands, layout, context: () => inMenu() ? 'menu' : world() });
  // On the page of keys, a key that means nothing there shows where it is used.
  window.addEventListener('keydown', e => { if (menu.open && !e.repeat && !e.ctrlKey && !e.metaKey && !e.altKey && !hands.grab && !hands.uses(e.code, 'menu') && !/^(Tab|Space|Shift|Alt|Control|Meta|F\d)/.test(e.code)) menu.seek(e.code, e.shiftKey ? 'Shift' : undefined); });
  pads.onChange = (what, p) => note(what === 'came' ? p.name : `${p.name} has gone`);
  if (loadNote) note(loadNote);

  // ---- what each action does
  const openPanel = () => { if (viewportRoot.classList.contains('ui-cinema-hidden')) actions.setAllGuiVisible(true); actions.setInspectorOpen(true, true); };
  const tab = (name: string) => { openPanel(); const b = panel.querySelector<HTMLButtonElement>(`[data-panel="${name}"]`); b?.click(); b?.focus(); if (hands.device === 'pad') inPanel = true; };
  const DOES: Partial<Record<ActionId, () => void>> = {
    circle: () => actions.syncModeUi(), journey: () => actions.syncModeUi(), centre: () => actions.syncModeUi(), map: () => { if (document.pointerLockElement) document.exitPointerLock(); actions.syncModeUi(); },
    shutter: () => actions.save(), wheel: () => tab('observation'),
    find: () => { openPanel(); const s = document.getElementById('viewer-search') as HTMLInputElement; s.focus(); s.select(); if (hands.device === 'pad') inPanel = true; },
    settings: () => {
      if (viewportRoot.classList.contains('ui-cinema-hidden')) openPanel(); else actions.setInspectorOpen(panel.hidden, true);
      inPanel = hands.device === 'pad' && !panel.hidden; if (inPanel) focus(panel.querySelector<HTMLElement>('[data-panel]') ?? stops(panel)[0]);
    },
    controls: openMenu, all: openAll, help: () => actions.toggleHelp(), hide: () => actions.toggleAllGui(),
    leave: () => { if (actions.presenting()) actions.toggleAllGui(); if (document.pointerLockElement) document.exitPointerLock(); },
    lock: togglePointerLock, surprise: () => actions.runSurprise(), link: () => actions.share(), undo: () => actions.undo(), redo: () => actions.redo(),
    stop: () => { if (!session.hasTimeline()) { note('Time stands still here'); return; } session.timelinePlaying = !session.timelinePlaying; actions.syncModeUi(); },
    slower: () => pace(0.5), faster: () => pace(2),
  };
  const pace = (by: number) => { if (!session.hasTimeline()) { note('Time stands still here'); return; } session.timelineRate = Math.min(16, Math.max(1 / 16, session.timelineRate * by)); note(`Time ${session.timelineRate < 1 ? `1/${1 / session.timelineRate}` : session.timelineRate}×`); };
  /** Exposure as each instrument has it: the shutter where it is set by hand, else the brightness of the print. */
  let light = 0;
  const expose = (ev: number) => {
    const program = obs.exposureProgram, film = obs.filmDevice && obs.filmDevice !== 'telescope';
    if (!film && (program === 'M' || program === 'Tv')) {
      // The shutter has steps of its own, so what is asked for is gathered until it makes one.
      const c = instrumentFor(obs), was = obs.exposureTimeSec ?? c.exposureTimeSec; light += ev; const to = shutter(c, Math.min(exposureLimits(c).max, was * 2 ** light)); if (to !== was) { obs.exposureTimeSec = to; light = 0; markDirty(); }
    } else { obs.displayGainMult = Math.min(4, Math.max(0.15, (obs.displayGainMult ?? 1) * 2 ** ev)); markDirty(); }
  };
  const inMenuDo = (id: ActionId) => {
    if (menu.open) { menu.act(id); return; }
    if (all.open) { all.act(id); return; }
    const d = otherDialog();
    if (d) { if (id === 'back') { if (d.dispatchEvent(new Event('cancel', { cancelable: true })) && d.open) d.close(); } else walk(d, id); return; }
    if (id === 'back') { inPanel = false; if (document.activeElement instanceof HTMLElement) document.activeElement.blur(); return; }
    if (id === 'pageback' || id === 'pagenext') { const t = [...panel.querySelectorAll<HTMLButtonElement>('[data-panel]')], n = t.findIndex(b => b.ariaPressed === 'true'), b = t[(n + (id === 'pagenext' ? 1 : t.length - 1)) % t.length]; b?.click(); b?.focus(); return; }
    walk(panel, id);
  };
  const MENU: ReadonlySet<ActionId> = new Set(['menuup', 'menudown', 'menuleft', 'menuright', 'pageback', 'pagenext', 'erase', 'accept', 'back']);
  function each(s: Said) {
    for (const id of s.struck) {
      if (MENU.has(id)) inMenuDo(id);
      else if (IDLE.has(id)) note(`${id === 'land' ? 'Walking' : id[0]!.toUpperCase() + id.slice(1)} is not built yet`);
      else DOES[id]?.();
    }
    const wave = axis(s, 'wave'), ev = axis(s, 'exposure');
    if (wave) session.applyContinuousWavelength(obs.bandWavelengthsUm[1] * Math.exp(wave));
    if (ev) expose(ev);
    if (wave || ev || s.axes.zoom) turned = true;
  }
  const before = (s: Said) => { if (s.struck.includes('circle')) { if (camera.mode === 'fly' && document.pointerLockElement === canvas) document.exitPointerLock(); actions.remember(); } };
  let turned = false;

  let touchWas = false;
  /** Everything the hands did since the last frame. The camera has moved when it returns; `settle` belongs after the drawing. */
  function frame(now: number): void {
    if (window.__galaxyBenchmark?.running) { hands.let(); hands.frame(now, () => undefined); return; }
    pads.read(navigator.getGamepads?.() ?? [], now - 1);
    if (pilot.frame(camera, hands, now, each, before)) markDirty();
    if (turned) { turned = false; actions.syncModeUi(); }
    const touch = hands.device === 'touch' && !inMenu() && !actions.presenting();
    if (touch !== touchWas || touch) { touchWas = touch; screen.update(touch); }
  }
  // While nothing is drawn (the graphics device is lost, or not there yet), menus, help and settings must still answer.
  let drawn = 0;
  setInterval(() => { const now = performance.now(); if (now - drawn > 200 && !document.hidden) { frame(now); pilot.settle(camera); } }, 50);
  return { togglePointerLock, frame: (now: number) => { drawn = performance.now(); frame(now); }, settle: () => pilot.settle(camera), openMenu };
}
