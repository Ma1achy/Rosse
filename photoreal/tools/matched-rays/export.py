"""export.py <out dir>: the solved tables for one ray per 2 x 2, 4 x 4 and 8 x 8 pixels, as the shader reads them.
With T the tile's side in pixels (16, 16, 32), u32 words: 16 x T^2 x 9 entry words (matched-rays.wgsl), 16 x T^2 coverages (f32), then 512 words of ray positions: u16 per ray, row by row, frame by frame; bits 0..3 x, 4..7 y (half pixels in its block), 8..13 step phase (sixty-fourths)."""
import sys,numpy as np
def pack(t):
    F=16; T=t['m']*t['s']; k,w=t['kr'][...,:5],t['wr'][...,:5]; ka,wa=t['k'][...,:12],t['w'][...,:12]; q=lambda v:np.clip(np.round(v*2047),0,2047).astype('u4')
    e=np.concatenate([k.astype('u4')|(q(w)<<5),ka.astype('u4')|(q(wa)<<5),np.zeros((F,T,T,1),'u4')],-1).astype('<u2'); assert e.shape==(F,T,T,18)
    cover=np.cumsum((q(w)/2047).sum(-1),0).astype('<f4'); pos=(t['x']|(t['y']<<4)|(t['ph']<<8)).astype('<u2').reshape(-1); return e.tobytes()+cover.tobytes()+pos.tobytes().ljust(2048,b'\0')
if __name__=='__main__':
    from compare import table
    for s in (2,4,8): b=pack(table(s,.577)); open(f'{sys.argv[1]}/matched-rays-{s}.bin','wb').write(b); print(s,len(b),'bytes')
