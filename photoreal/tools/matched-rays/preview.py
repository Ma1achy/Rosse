import sys; from scene import *; from tone import Tone; from PIL import Image
texts()
for v in sys.argv[1:]:
    a=grid(v,1280,800,2+4*np.arange(320),2+4*np.arange(200),np.random.default_rng(0).random((200,320)),fp=4)[...,1:4]; Image.fromarray(np.clip(Tone(a).codes(a),0,255).astype('u1')).resize((960,600)).save(f'{D}/prev-{v}.png'); print(v,a.mean((0,1)))
