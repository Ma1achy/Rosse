/** Choosing a camera, a film or a look never moves the eye, and putting it down again leaves the view as it was. */
import { describe, expect, it } from 'vitest';
import { cameraEye, cameraFocalPx, enterFlyFromOrbit, type CameraState } from '../../src/core/camera';
import { filmCamera } from '../../src/photometric/film/camera';
import { filmDevice, type FilmId } from '../../src/photometric/film/device';
import { presetDocuments } from '../../src/photometric/film/device';
import type { RendererSession } from '../../src/session/renderer-session';
import type { Device } from '../../src/graph/observe';
import { choices } from '../../src/ui/device-picker';
import { currentGraph } from '../../src/graph/observe';
import * as film from '../../src/ui/film-parts';
import { fakeSession } from './interface/rig';

const onFilm = (s: RendererSession) => film.onFilm(s) ? s.obs.filmDevice as FilmId : null;
/** As it is drawn: film cameras see through their own gate. */
const seen = (s: RendererSession): CameraState => { const id = onFilm(s); return id ? filmCamera(s.camera, id, s.obs.filmCrop, s.obs.filmPresentation) : s.camera; };
const reach = (c: CameraState) => cameraFocalPx(c) * (c.digitalZoom ?? 1);
const all = (s: RendererSession): Device[] => [...choices(s.obs.surveyPreset, currentGraph(s.obs).device), ...presetDocuments.map(d => ({ name: d.id, film: d.id as FilmId }))];
const nearly = (a: number, b: number) => Math.abs(a / b - 1) < 1e-9;
const scenes: [string, () => RendererSession][] = [
  ['a galaxy from afar', () => fakeSession('spiral')], ['turned and off its middle', () => { const s = fakeSession('barred'); s.setCamera({ panGal: [.4, -.1, .03], azDeg: 33, inclDeg: 60 }); return s; }],
  ['in flight', () => { const s = fakeSession('spiral'); enterFlyFromOrbit(s.camera); return s; }], ['from inside', () => fakeSession('milky_way')],
  ['zoomed in afterwards', () => { const s = fakeSession('spiral'); s.setCamera({ digitalZoom: 6 }); return s; }], ['at the zoom of the wide surveys', () => { const s = fakeSession('spiral'); s.setCamera({ zoom: .22 }); return s; }],
];
describe.each(scenes)('%s', (_, begin) => {
  it('keeps the eye with every camera, and shows as much of what was in view', () => {
    const wrong: string[] = [], first = begin(), eye = JSON.stringify(cameraEye(first.camera)), was = reach(first.camera);
    for (const d of all(first)) {
      const s = begin(); film.useDevice(s, d); if (JSON.stringify(cameraEye(s.camera)) !== eye) wrong.push(d.name + ' moved the eye');
      const k = reach(seen(s)) / was; if (!(k > 1 / 8.001)) wrong.push(`${d.name} sees ${(1 / k).toFixed(0)} times too wide`);
    }
    expect(wrong).toEqual([]);
  }, 60000);
  it('is back as it was once the first camera is taken again', () => {
    const wrong: string[] = [], list = all(begin()), hubble = list.find(d => d.name === 'Hubble ACS')!;
    for (const start of [hubble, list.find(d => d.name === 'Ideal space camera')!]) for (const d of list) {
      const s = begin(); film.useDevice(s, start); const eye = cameraEye(s.camera), before = [reach(s.camera), s.camera.digitalZoom ?? 1]; film.useDevice(s, d); film.useDevice(s, start);
      if (JSON.stringify(cameraEye(s.camera)) !== JSON.stringify(eye)) wrong.push(`${start.name}, ${d.name}: eye`); if (!nearly(reach(s.camera), before[0]!) || (s.camera.digitalZoom ?? 1) !== before[1]) wrong.push(`${start.name}, ${d.name}: lens ${before[0]} to ${reach(s.camera)}`);
    }
    expect(wrong).toEqual([]);
  }, 120000);
  it('stays so through all of them one after another', () => {
    const s = begin(), list = all(s), eye = JSON.stringify(cameraEye(s.camera)), hubble = list.find(d => d.name === 'Hubble ACS')!; film.useDevice(s, hubble); const was = reach(s.camera);
    for (const d of list) film.useDevice(s, d); film.useDevice(s, hubble); expect(JSON.stringify(cameraEye(s.camera))).toBe(eye); expect(reach(s.camera) / was).toBeCloseTo(1, 7);
  }, 60000);
});
it('says which lens a film camera needs for a far galaxy, and keeps its own near by', () => {
  const s = fakeSession('spiral'); film.useFilm(s, 'portra'); expect(s.camera.filmFocalMm).toBeGreaterThan(8 * 50); expect(reach(seen(s))).toBeCloseTo(reach(s.camera), 6);
  s.camera.filmFocalMm = undefined; s.camera.mode = 'fly'; s.camera.fovYDeg = 45; s.camera.focalLength_mm = s.camera.sensorShortMm = undefined; film.useDevice(s, { name: '', film: 'portra' }); expect(s.camera.filmFocalMm).toBeUndefined(); expect(seen(s).focalLength_mm).toBe(filmDevice('portra').lens.focalMm);
});
it('leaves alone what somebody has zoomed since', () => {
  const s = fakeSession('spiral'), list = all(s); film.useDevice(s, list.find(d => d.name === 'WISE')!); s.setCamera({ zoom: s.camera.zoom * 1.7 }); const eye = JSON.stringify(cameraEye(s.camera)), k = reach(s.camera);
  film.useDevice(s, list.find(d => d.name === 'Hubble ACS')!); expect(JSON.stringify(cameraEye(s.camera))).toBe(eye); expect(reach(s.camera) / k).toBeCloseTo(1, 6);
});
