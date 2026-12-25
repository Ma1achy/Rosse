// The one list of finished things: made from the records, shown when accepted, opened by its id.
import { expect, it } from 'vitest';
import { LIST } from '../../../src/ui/listed';
import { rig } from './rig';

const begun = (all = false) => { const r = rig(720, 450); r.engine.all = all; r.m.attach(r.engine); r.run(1); r.m.settings.first = false; r.m.wake(); r.m.open('find'); const on = (tab: string) => { r.m.tab(0, r.m.tabs().indexOf(tab)); r.m.touch(); return r.m.rows(); }; return { r, on }; };
it('shows what is accepted and nothing else, in its tab and by name', () => {
  const { r, on } = begun(), names = (l: { name: string }[]) => l.map(x => x.name); expect(r.m.tabs()).toEqual(['Near', 'Galaxies', 'Planets', 'Nebulae', 'Visited']); for (const tab of ['Galaxies', 'Planets']) { const ids = new Set(on(tab).map(x => x.id)); for (const x of LIST) expect(ids.has('scene-' + x.id), x.id).toBe(x.accepted && x.tab === tab); }
  r.m.typed('hoodoos'); expect(names(r.m.rows())).not.toContain('Hoodoos'); r.m.typed('cratered moon'); const row = r.m.rows()[0]!; expect(row.name).toBe('Cratered moon'); row.run!(); expect(r.engine.system!.frame.id).toBe('moon-globe'); expect(r.m.page).toBeNull();
});
it('shows all of them to who judges them, and says which are not accepted', () => {
  const { r, on } = begun(true); expect(r.m.tabs()).toContain('Places'); const l = on('Places'); expect(l.length).toBe(LIST.filter(x => x.tab === 'Places').length); expect(l.every(x => /not accepted$/.test(x.lead!))).toBe(true); r.draw(); l.find(x => x.name === 'Hoodoos')!.run!(); expect(r.engine.system!.frame.id).toBe('dry-hoodoos');
});
