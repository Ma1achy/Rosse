import sys,collections
old,new,names=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
for n in names:
    R=lambda f:[l.split('\t') for l in open(f).read().split('\n')]
    try: a,b=R(f'{old}/{n}.old'),R(f'{new}/{n}.new')
    except OSError as e: print(n,'missing',e); continue
    D=collections.Counter(); ex={}; far=collections.Counter(); most=0
    for p,q in zip(a,b):
        if p[1]!=q[1]: D[(q[14],p[1],q[1])]+=1; ex[q[14]]=q[15]
        e=max(abs(float(x)-float(y)) for x,y in zip(p[2:14],q[2:14])); most=max(most,e)
        if e>1e-6: far[q[14].split(' ')[0]]+=1
    S=[sum(int(l[1]) for l in x) for x in (a,b)]
    print('COMPARE',n,'things',len(a),len(b),'triangles',*S,'share',S[1]/S[0]-1,'other shapes',len(D),'farthest',most,'moved',far.most_common(8))
    for k,c in D.most_common(12): print('   ',k,c,ex[k[0]][:260])
