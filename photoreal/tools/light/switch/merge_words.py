"""word-level three-way merge: wm.py ours base theirs out"""
import sys,subprocess,re,tempfile,os
def enc(p):
    t=open(p).read(); q=tempfile.mktemp(); parts=re.split(r'((?<=[;{},()]) )',t.replace('\n','\u23ce\n')); open(q,'w').write(''.join('\u2423\n' if x==' ' else x for x in parts)); return q
a,b,c=[enc(x) for x in sys.argv[1:4]]; n=subprocess.run(['git','merge-file','--diff3','-p',a,b,c],capture_output=True,text=True); o=n.stdout
print(sys.argv[4].split('/')[-1],'conflicts',n.returncode); open(sys.argv[4]+'.raw','w').write(o)
out=o.replace('\u2423\n',' ').replace('\u23ce\n','\u23ce').replace('\u23ce','\n'); open(sys.argv[4],'w').write(out)
