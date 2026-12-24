import sys; from PIL import Image
o,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=[Image.open(f'out/{n}.png') for n in sys.argv[4:]]; h=w*f[0].height//f[0].width; S=Image.new('RGB',(w*c,h*((len(f)+c-1)//c)))
for i,x in enumerate(f): S.paste(x.resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(f'out/{o}.png')
