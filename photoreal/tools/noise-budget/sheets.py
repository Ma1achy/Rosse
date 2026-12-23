"""sheets.py <capture tag> <out dir> [suffix]: picture sheets from the canvases draw.mjs wrote. Each panel is the 1024 x 640 window at one screen pixel per image pixel.
<tag>-moving.png  : today, new and truth on the first frame; <tag>-still.png : after sixteen; <tag>-difference.png : each minus the truth, eight times, mid grey is none; <tag>-detail.png : a quarter of the window, four times."""
import sys
from PIL import Image, ImageDraw, ImageFont
from nb import *
t,o=sys.argv[1:3]; x=sys.argv[3] if len(sys.argv)>3 else ''; c=Cap(t); os.makedirs(o,exist_ok=True); W,Hh=1024,640; x0,y0=(c.W-W)//2,(c.H-Hh)//2
def pic(v): return np.fromfile(f'{c.p}.{v}{x}.rgba','u1').reshape(c.H,c.W,4)[y0:y0+Hh,x0:x0+W,:3].astype('f8')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default(18)
def sheet(n,P,q=None):
    w,h=P[0][1].shape[1],P[0][1].shape[0]; im=Image.new('RGB',(w,(h+30)*len(P)),(24,24,24)); d=ImageDraw.Draw(im)
    for i,(l,a) in enumerate(P): d.text((8,(h+30)*i+4),l,fill=(235,235,235),font=F); im.paste(Image.fromarray(np.clip(np.round(a),0,255).astype('u1')),(0,(h+30)*i+30))
    im.save(f'{o}/{t}{x}-{n}.png',optimize=True)
T=pic('truth'); S=pic('same-step'); M=[('today, camera moving: one frame through the tent',pic('today-moving')),('new, camera moving: one frame, tent only where the budget asks',pic('new-moving'))]; Q=[('today, still: 16 frames everywhere',pic('today-still')),('new, still: frames only where the budget asks',pic('new-still'))]; R=('truth: step 1/8, three frames, same camera noise',T)
sheet('moving',M+[R]); sheet('still',Q+[R]); sheet('difference',[(l+'  -  converged march at the same step, x 8',128+8*(a-S)) for l,a in M+Q]+[('today, still  -  truth, x 8 (brightness error)',128+8*(Q[0][1]-T)),('new, still  -  truth, x 8 (brightness error)',128+8*(Q[1][1]-T))])
b=np.abs(S).mean(-1); k=max(((b[y:y+160,z:z+256].std(),y,z) for y in range(0,Hh-159,80) for z in range(0,W-255,64)))[1:]; z4=lambda a:np.repeat(np.repeat(a[k[0]:k[0]+160,k[1]:k[1]+256],4,0),4,1); sheet('detail',[(l+', x 4',z4(a)) for l,a in M+Q+[R]])
for l,a in M+Q: d=(a-S); print(f'{l[:40]:40s} median |difference| {np.median(np.abs(d)):.2f} levels, rms {np.sqrt((d**2).mean()):.2f}; mean level minus truth {(a-T).mean():+.2f}')
