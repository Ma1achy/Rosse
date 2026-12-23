"""Three short clips: `python clips.py OUT burst|pulsar|binary [part parts]`. Every frame is a function of its time alone, so
frames can be drawn in any order and by several processes; `python clips.py OUT NAME join` encodes them with ffmpeg."""
import subprocess
os_env = __import__('os').environ; os_env.setdefault('W', '960'); os_env.setdefault('SPP', '1')
import ns_scenes as N, feed_scenes as F
from common import *
COUNT = dict(burst=72, pulsar=72, binary=72)


def frame(name, i):
    if name == 'burst':                              # 2.4 s of burst at true speed; the 300 Hz spin is averaged out, only the front moves
        im, w = N.burst(.08 + i / 30., N.cam(N.polar(6.4, 70, 28), 40)); return im, w
    if name == 'pulsar': return N.pulsar_wind(2 * np.pi * i / 72)       # one turn: 33 ms shown in 2.4 s, 73 times slower than real
    s = F.hole(2 * np.pi * i / 72 * .5) ; return F.shot(s, F.view(3.4, 66, -118 + 180 * i / 72., 36), 23000)     # half an orbit in 2.4 s; camera at rest in space


if __name__ == '__main__':
    o, name = sys.argv[1:3]; d = '%s/%s' % (o, name); os.makedirs(d, exist_ok=True)
    if sys.argv[3:] == ['join']:
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', d + '/%03d.png', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '%s/%s.mp4' % (o, name)]); sys.exit()
    k, n = (int(v) for v in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
    for i in range(k, COUNT[name], n):
        f = '%s/%03d.png' % (d, i)
        if not os.path.exists(f): im, w = frame(name, i); save(f, develop(im, w, scale=N.W_ / 1600))
