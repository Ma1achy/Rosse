import { readFileSync, writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { ACTIONS, SLOTS } from '../../../src/controls/actions';
import { DEVICES, binding } from '../../../src/controls/inputs';
import { Layout, words } from '../../../src/controls/picture';
import { Profile } from '../../../src/controls/profile';

/** The table in docs/controls.md is made from the code: WRITE_DOCS=1 npx vitest run tests/unit/controls/docs.test.ts writes it anew. */
it('the table in the document is the one in the code', () => {
  const p = new Profile(), l = new Layout(), file = 'docs/controls.md', from = '<!-- table -->\n', to = '<!-- end of table -->';
  const cell = (id: string, d: typeof DEVICES[number]) => p.list(id, d).map(t => words(binding(t)!, l, 'letters').replace('|', '\\|')).join(', ');
  const rows = ACTIONS.flatMap(a => SLOTS.filter(s => s.action === a).map((s, i) => `| ${i ? '' : `\`${a.id}\` ${a.kind}`} | ${i ? '' : a.in.join(', ')} | ${s.label} | ${DEVICES.map(d => cell(s.id, d)).join(' | ')} |`));
  const table = ['| Action, kind | Where | Asks for | Keys | Mouse | Pad | Touch |', '|---|---|---|---|---|---|---|', ...rows].join('\n') + '\n', text = readFileSync(file, 'utf8'), a = text.indexOf(from) + from.length, b = text.indexOf(to);
  if (process.env.WRITE_DOCS) writeFileSync(file, text.slice(0, a) + table + text.slice(b)); else expect(text.slice(a, b)).toBe(table);
});
