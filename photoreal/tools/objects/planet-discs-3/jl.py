from look import *; import scenes
s=scenes.make('main',jet(),shape=(400,96,480),octaves=3)
for i,wd,L in ((50,480,None),(85,900,None),(85,900,FILTERS)):
    c=Camera.orbit(20000,i,20,wd,w=640,h=400); a=s.image(c,EYE,passes=1,packets=6e5,bg=sky(c,EYE),lines=L); finish('x',a,s,c,dist=20000,save=False,pct=85).save(f'out/j{i}-{wd}{"f" if L is not None else ""}.png')
