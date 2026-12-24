"""bands.py OUT.png : four worlds in visible light, near infrared (red 1.65, green .85, blue .64 um) and heat (12, 10.5, 8.5 um; own warmth only)."""
import subprocess, sys, os
from prints import show, read, font
from PIL import Image, ImageDraw
h = os.path.dirname(os.path.abspath(__file__)); W = ['here', 'regret', 'further', 'goodness', 'bath']; B = [('vis', 'visible', {}), ('near', 'near infrared: 1.65, .85, .64 um', {}), ('thermal', 'heat: 12, 10.5, 8.5 um', {})]; n = 420; s = Image.new('RGB', (n * len(W), n * 3 + 120), (0, 0, 0)); q = ImageDraw.Draw(s); EV = dict(vis=dict(here=1, regret=2.2, further=1.4, goodness=.7, bath=1), near=dict(here=.6, regret=1.2, further=.8, goodness=3.5, bath=.8), thermal=dict(here=6.0, regret=6.2, further=7.6, goodness=17.5, bath=6.2))
for j, (b, t, _) in enumerate(B):
    y = j * (n + 40); q.text((14, y + 8), t, fill=(210, 210, 205), font=font(22))
    for i, w in enumerate(W): f = f'{h}/../out/b-{b}-{w}.f32'; subprocess.run([h + '/target/release/little-draw', 'orb', f, 'id=' + w, 'phase=40', 'sunup=10', 'lat=10', f'w={n}', f'h={n}', 'spp=8', 'bounces=0', 'stars=0', 'band=' + b], stderr=subprocess.DEVNULL); s.paste(show(read(f), [f'ev={EV[b][w]}', 'label=0'])[0], (i * n, y + 40)); q.text((i * n + 14, y + 44), w.capitalize(), fill=(150, 150, 150), font=font(18))
t = 'offline drawing; each picture exposed for itself'; q.text((s.width - q.textlength(t, font(18)) - 14, s.height - 30), t, fill=(200, 200, 195), font=font(18)); s.save(sys.argv[1])
