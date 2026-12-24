// Writes docs/worlds/index.html: every world with its mark, by group. node index.ts
import { readFileSync, writeFileSync } from 'node:fs';
import { all, type World } from './record.ts';
import { facts } from './check.ts';
import { mark } from './sketch.ts';
import { fig } from './num.ts';
const ws = all(), esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;'), order = (JSON.parse(readFileSync(new URL('./order.json', import.meta.url), 'utf8')) as [string, string][]);
const G: Record<string, [string, string]> = { quiet: ['Quiet, natural worlds', 'Small differences. Many without life.'], strange: ['Strange, by known physics', 'Nothing here needs a new law; a few need luck.'], life: ['At the limits of life', 'Speculation, marked as such. All under imaginedLife, off by default.'], people: ['Carried by a civilisation', 'From the first shaped stone to movers of stars, living and gone. Under imaginedPeople, off by default.'] };
const hours = (h: number) => h < 1 ? `${fig(h * 60, 2)} min` : h < 72 ? `${fig(h, 3)} h` : `${fig(h / 24, 3)} d`, nums = (w: World) => { const f = facts(w), solid = ['planet', 'moon', 'small'].includes(w.body.kind); return [w.body.kind, solid ? `${fig(f.g / 9.81, 2)} g` : '', Math.abs(w.T) < 1e5 ? `${fig(w.T, 3)} C` : `${w.T.toExponential(1)} C`, w.air.p > 1e-3 ? `${fig(w.air.p, 2)} bar` : 'no air', `day ${hours(w.body.day)}`, w.stars[0] ? w.stars[0].kind : 'no star', f.K !== null && w.people!.power > 1 ? `K ${fig(f.K, 2)}` : ''].filter(Boolean).join(' · '); };
const row = (w: World) => `<tr id="${w.id}"><td>${mark(w)}</td><td><b>${w.name}</b><br><i>${esc(w.title)}</i><br><small>${w.honesty}${w.broken.length ? ', breaks a rule openly' : ''}<br>${esc(nums(w))}</small></td><td>${esc(w.idea)}<br><small><b>First:</b> ${esc(w.see)} <b>Later:</b> ${esc(w.later)}</small></td><td><small>${esc(w.stand.where)}; ${esc(w.stand.when)}</small></td></tr>`;
writeFileSync(new URL('../../../docs/worlds/index.html', import.meta.url), `<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Atlas of worlds</title>
<style>body{font:15px/1.45 Georgia,serif;max-width:1080px;margin:2em auto;padding:0 1em;color:#222;background:#faf8f3}table{border-collapse:collapse;width:100%}td{vertical-align:top;padding:.5em .6em;border-top:1px solid #ddd6c8}td:nth-child(1){width:44px}td:nth-child(2){width:25%}td:nth-child(4){width:18%}small{color:#555}h2{margin-top:2em}</style>
<h1>Atlas of worlds</h1><p>${ws.length} invented worlds, each a record in <code>tools/objects/worlds/records/</code>. Marks and numbers are made from the records. Sketches: branch <code>cloud/world-atlas-images</code>. How it works: README.md.</p>
<p>${Object.keys(G).map(g => `<a href="#${g}">${G[g]![0]}</a> (${ws.filter(w => w.group === g).length})`).join(' · ')} · <a href="#first">Worth building first</a></p>
<h2 id="first">Worth building first</h2><ol>${order.map(([n, y]) => `<li><a href="#${n.toLowerCase()}">${n}</a>: ${esc(y)}</li>`).join('')}</ol>
${Object.keys(G).map(g => `<h2 id="${g}">${G[g]![0]}</h2><p>${G[g]![1]}</p><table>${ws.filter(w => w.group === g).map(row).join('\n')}</table>`).join('\n')}
</html>
`); console.log('index of', ws.length);
