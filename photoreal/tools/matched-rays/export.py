"""export.py <spread name> <out.bin>: the solved table for one ray per 2 x 2 pixels, as the shader reads it.
u32 words: 16 x 256 x 9 entry words (matched-rays.wgsl), 16 x 256 coverages (f32), then 512 words of ray positions: u16 per ray, frame x 64 + row x 8 + column; bits 0..1 x, 2..3 y (half pixels in the 2 x 2 block), 4..9 step phase (sixty-fourths)."""
import sys,numpy as np
def pack(t):
    F,T=16,16; k,w=t['kr'][...,:5],t['wr'][...,:5]; ka,wa=t['k'][...,:12],t['w'][...,:12]; q=lambda v:np.clip(np.round(v*2047),0,2047).astype('u4')
    e=np.concatenate([k.astype('u4')|(q(w)<<5),ka.astype('u4')|(q(wa)<<5),np.zeros((F,T,T,1),'u4')],-1).astype('<u2'); assert e.shape==(F,T,T,18)
    cover=np.cumsum((q(w)/2047).sum(-1),0).astype('<f4'); pos=(t['x']|(t['y']<<2)|(t['ph']<<4)).astype('<u2').reshape(-1); return e.tobytes()+cover.tobytes()+pos.tobytes().ljust(2048,b'\0')
if __name__=='__main__':
    import methods as M, solve as S; from compare import KD,table
    P=S.load(KD+sys.argv[1]+'.f32'); b=pack(table('gpu',P,2,.577,.3)); open(sys.argv[2],'wb').write(b); print(len(b),'bytes')
