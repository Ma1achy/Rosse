import sys; from compare import *
world=sys.argv[1]; els=E4 if world=="earth" else [40.,5.]; T,e=reference(world,els,I3)
for o in sys.argv[2:]:
    P,n=ours(world,els,o); print(f'{o:36s}',score(P,T,e),n)
