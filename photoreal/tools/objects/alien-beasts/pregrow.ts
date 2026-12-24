// Grows the skins of seeds in several processes before a sheet is drawn: node pregrow.ts FROM N CELL [K OF].
import { formed } from '../life-core/form.ts';
import { PLAIN } from './views.ts';
import { grown } from './cast.ts';
const [from, n, cell, k = 0, of = 1] = process.argv.slice(2).map(Number); for (let s = from!; s < from! + n!; s++) if (s % of! === k) grown(formed(PLAIN(s), s).form, s, 1 / cell!);
