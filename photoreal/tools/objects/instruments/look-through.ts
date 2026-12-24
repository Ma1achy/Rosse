/**
 * Looks through the instruments with the simulator of cloud/observe, so that the views given by `instruments views` are proved to be enough.
 *   OBSERVE=<photoreal folder of cloud/observe> npx tsx look-through.ts views.json OUT
 * The sky is that branch's own stand-in for a glowing cloud with its stars. One field, one night, one place; only the instrument changes.
 */
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const root = process.env.OBSERVE!, [views, out] = process.argv.slice(2);
const at = (f: string) => import(`${root}/${f}.ts`);
const [{ silicon, area, fNumber }, { night }, { fromUnixMs }, eph, { realStars, madeUpStars }, { expose }, { develop }, { orion }, { png }] = await Promise.all(['src/observe/gear', 'src/observe/night', 'src/universe/clock', 'src/observe/ephemeris', 'src/observe/stars', 'src/observe/expose', 'src/observe/develop', 'tools/observe/standins', 'tools/observe/png'].map(at));
const V = JSON.parse(readFileSync(views!, 'utf8')); mkdirSync(out!, { recursive: true });
const place = { latDeg: 28.25, lonDeg: -16.6, heightM: 2400 }, jd = eph.julian(fromUnixMs(Date.parse('2027-01-07T23:30:00Z'))), M42 = { raDeg: 83.822, decDeg: -5.391 };
const q = eph.precess(M42, eph.centuries(jd)), size = 560, field = 13 / 60, arcsec = field * 3600 / size;
const stars = [...realStars(), ...madeUpStars(M42, .4, 6.5, 19)].map((s: any) => ({ ...s, ...eph.precess(s, eph.centuries(jd)) }));
const facts: unknown[] = [];
for (const [id, seconds] of [['hand-lens', .1], ['mast-lens', .1], ['ladder-mirror', .1], ['great-lens', .1], ['horseshoe-mirror', 1800], ['hex-ten', 20], ['tube-eye', 600]] as const) {
  const v = V[id], o = v.optics, eye = !v.sensor, qe = silicon(eye ? .05 : v.sensor.yield), px = o.focalM * arcsec / 206265 * 1e6;
  // an eye at the eyepiece: a tenth of a second for one look, and no noise but the light's own; a machine: the record's sensor, its pixels taken together to the size drawn
  const gear = { name: id, longestS: v.longestS, optics: { apertureM: o.apertureM, focalM: o.focalM, obstruction: o.obstruction || undefined, transmission: o.transmission, vanes: o.vanes ? { ...o.vanes, turnDeg: 20 } : undefined, blurUm: o.blurUm }, mount: { kind: v.mount.kind === 'space' ? 'space' : 'tracked', errorArcsec: v.mount.errorArcsec }, sensor: { name: 'as the record says', width: size, height: size, pixelUm: px, qe: [qe], gains: [{ label: 'one', readE: eye ? 0 : v.sensor.readE, fullE: eye ? 1e6 : 8e4 * Math.max(1, (px / v.sensor.pixelUm) ** 2), ePerStep: 1 }], bits: 24, offset: 100, darkE: eye ? 0 : v.sensor.darkE, darkAtC: 0, darkDoublesC: 6, cooledC: 0 } };
  const n = night({ place, jd, air: { heightM: place.heightM, haze: .05 }, solarFlux: 130 }), count = eye ? 1 : Math.max(1, Math.ceil(seconds / 5));
  const raw = expose({ gear, exposure: { seconds: seconds / count, count }, night: n, place, jd, aim: q, stars, glows: [orion(q.raDeg, q.decDeg)], airC: 0, seeing: v.mount.kind === 'space' ? 0 : Math.max(v.sharpArcsec, id === 'hex-ten' ? .3 : .8) } as any);
  const pic = develop(raw, { airC: 0, middle: .10, lift: 4 } as any); png(`${out}/${id}.png`, pic.width, pic.height, pic.rgb); const f = { id, areaM2: +area(gear.optics).toFixed(4), fNumber: +fNumber(gear.optics).toFixed(1), seconds, skyElectrons: +(raw.sky[0] * seconds).toPrecision(3), starsDrawn: raw.stars }; facts.push(f); console.log(JSON.stringify(f));
}
writeFileSync(`${out}/facts.json`, JSON.stringify(facts, null, 1));
