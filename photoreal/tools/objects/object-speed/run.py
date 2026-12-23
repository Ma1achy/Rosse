"""Draws with the shared march in software WebGPU: run([job...]) gives linear pictures and counts. A job is a dict, see `check.mjs`."""
import json, os, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def run(jobs, make=None):
    """A job with `frames` runs through the fewer-rays path and returns `pic` [frame][h][w][light 3, shows].
    Else returns per job: light [h][w][3], shows [h][w][3], depth, reads, places."""
    with tempfile.TemporaryDirectory() as t:
        json.dump(dict(make=make or {}, jobs=jobs), open(t + '/jobs.json', 'w')); g = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
        p = subprocess.run(['node', HERE + '/check.mjs', t], env={**os.environ, 'NODE_PATH': g}, capture_output=True, text=True); print(p.stdout[-3000:], p.stderr[-1500:])
        if p.returncode: raise SystemExit('drawing failed')
        out = []
        for i, j in enumerate(jobs):
            m = json.load(open('%s/%d.json' % (t, i)));
            if 'frames' in j: out.append(dict(pic=np.fromfile('%s/%d.f16' % (t, i), np.float16).reshape(-1, m['h'], m['w'], 4).astype(np.float32), ms=m['ms'])); continue
            a = np.fromfile('%s/%d.f32' % (t, i), np.float32).reshape(m['h'], m['w'], 8); c = a[..., 7]; reads = np.floor(c + 1e-6); out.append(dict(light=a[..., :3], depth=a[..., 3], shows=np.where(a[..., 4:7].sum(-1, keepdims=True) + c[..., None] == 0, 1, a[..., 4:7]), reads=reads, places=np.round((c - reads) * 4096), ms=m['ms']))
        return out
