"""level.py RECORD...: puts every sole of a resting body on the ground. Moves the root (hind feet) and the height at which the foreleg hangs on the trunk; prints what it changed."""
import re, subprocess, sys
B = '../body/target/release/body'
def marks(p):
    t = subprocess.run([B, p, 'fine=9', 'list=1'], capture_output=True, text=True).stdout
    return {m[0]: float(m[1]) for m in re.findall(r'mark (foot\S*\.l)\s+\S+ \S+ (\S+)', t)}
for n in sys.argv[1:]:
    p = f'records/{n}.body'
    for _ in range(3):
        m = marks(p); s = open(p).read(); hind = m.get('foot-hind.l', m.get('foot.l')); fore = m.get('foot-fore.l'); print(n, m)
        r = re.search(r'(bone root - from=0,0,)([\d.]+)', s); s = s.replace(r[0], f'{r[1]}{float(r[2]) - hind:.4f}', 1)
        if fore is not None: h = re.search(r'(bone (?:scapula|humerus)~ trunk\d from=[-\d.]+,)([-\d.]+)', s); s = s.replace(h[0], f'{h[1]}{float(h[2]) - (fore - hind):.4f}', 1)
        open(p, 'w').write(s)
        if abs(hind) < .002 and (fore is None or abs(fore) < .002): break
