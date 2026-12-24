"""All raw ideas with the scientist's and the twin hunter's verdicts, as one table. python3 table.py > all.md ; python3 table.py kept: only what is new and could stand."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: [json.loads(l) for l in open(os.path.join(H, f)) if l.strip()]
raw = [dict(r, by=b.upper()) for b in 'abc' for r in rd(f'raw-{b}.jsonl')]; sci, tw = rd('science.jsonl'), rd('twins.jsonl')
assert len(raw) == len(sci) == len(tw) == 120 and all(a['name'].lower() == b['name'].lower() == c['name'].lower() for a, b, c in zip(raw, sci, tw))
DRAWN = {f[:-5] for f in os.listdir(os.path.join(H, '..', 'records')) if not f.startswith('tmp-')}; seen = set(); n = 0; out = []
for r, s, t in zip(raw, sci, tw):
    name = r['name'][0].upper() + r['name'][1:]; twin = t['status'] == 'twin' and t['keep'].split(' ')[0].lower() != r['name'].lower() or r['name'] == 'Viridel' and r['by'] == 'B'
    r.update(Name=name, new=not twin and t['status'] != 'seen', drawn=name.lower() in DRAWN)
    if len(sys.argv) > 1 and not r['new']: continue
    n += 1; body = r['body'] if isinstance(r['body'], str) else '; '.join(f'{k} {v}' for k, v in r['body'].items()); m = s['mend'] or ''
    out.append(f"| {name} | {r['kind']} | {r['cause']} | {r['first']} | {body} | {s['verdict']}{': ' + m if m else ''} | {t['status']}{' (' + t['of'] + ')' if t['of'] else ''} | {'drawn' if r['drawn'] else ''} |")
print(f'{n} ideas.\n\n| Place | Kind | What made it | Seen first | Body | Physics | Likeness | |\n|---|---|---|---|---|---|---|---|\n' + '\n'.join(out))
