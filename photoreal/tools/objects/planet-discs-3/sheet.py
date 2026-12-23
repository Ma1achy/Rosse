import sys; from PIL import Image
n,w,out,*fs=sys.argv[1:]; n=int(n); w=int(w); ims=[Image.open(f'out/{f}.png').convert('RGB') for f in fs]; h=w*5//8
W=Image.new('RGB',(n*w,-(-len(ims)//n)*h))
for i,a in enumerate(ims): W.paste(a.resize((w,h),3),(i%n*w,i//n*h))
W.save(out)
