s=open('ten.ts').read()
def line(start,new):
    global s
    i=s.index(start); j=s.index("\n",i); s=s[:i]+new+s[j:]; return
# antler after head
i=s.index("  ax('antler'"); j=s.index("\n",i)+1; a=s[i:j]; s=s[:i]+s[j:]; i=s.index("  ax('head', 'head', 'b0'"); j=s.index("\n",i)+1; s=s[:j]+a+s[j:]
# fanhand: a flat body
i=s.index("export const fanhand"); k=s.index("  ax('body'",i); j=s.index("\n",k)
s=s[:k]+"  ax('body', 'trunk', undefined, 0, [[0.09, 4, 0], [0.09, 0, 0], [0.07, -6, 0]], [0.050, 0.098, 0.112, 0.100, 0.050], { root: [-0.125, 0, 0.050], d: [0.022, 0.040, 0.050, 0.044, 0.022], soft: 1, k: 0.03 }),"+s[j:]
s=s.replace("ax('arm', 'hold', 'body', 0.35,","ax('arm', 'hold', 'body', 0.50,").replace("ax('neck', 'neck', 'body', 0.92, [[0.06, 60, 0], [0.06, 20, 0]], [0.034, 0.028, 0.026], { soft","ax('neck', 'neck', 'body', 0.72, [[0.06, 64, 0], [0.06, 24, 0]], [0.034, 0.027, 0.025], { out: [0, 0.4], soft")
s=s.replace("ax('cord', 'steer', 'body', 0.5,","ax('cord', 'steer', 'body', 0.04,").replace("m(['body', 0.4, 0, 0], ['arm', 0.22, 0, 0.2], 0.036, 0.034","m(['body', 0.5, 0, 0], ['arm', 0.22, 0, 0.2], 0.040, 0.032")
# glider: two half moons that close into one round leaf
i=s.index("  ax('spar', 'sail', 'body', 0.84, [[0.17"); j=s.index("  ax('hind', 'hold'",i)
s=s[:i]+"  ax('ray', 'sail', 'body', 0.82, [[0.18, 12, 0], [0.22, 3, 0], [0.21, -8, 0]], [0.019, 0.012, 0.008, 0.006, 0.002], { out: [0.6, 0.35], row: { n: 9, to: 0.22, yaw: [28, 46, 64, 82, 100, 117, 134, 150, 166], L: [0.86, 0.99, 1.06, 1.09, 1.08, 1.05, 1.0, 0.94, 0.86], w: [1.5, 1.05, 1, 0.95, 0.9, 0.85] }, soft: 1, k: 0.006, join: 0.018, hide: 'rib' }),\n"+s[j:]
i=s.index("], flesh: [m(['body', 0.70, 0.2, 0.3], ['spar'"); j=s.index("\n",i)
s=s[:i]+"], flesh: [m(['body', 0.78, 0.2, 0.4], ['ray', 0.18, 0, 0], 0.024, 0.020, { k: 0.015 }), m(['body', 0.55, 0.1, -0.5], ['ray', 0.16, 0, -0.4], 0.022, 0.018, { k: 0.015 })],"+s[j:]
i=s.index("  sheets: [sheet('cloak'"); j=s.index("\n",i)
s=s[:i]+"  sheets: [sheet('cloak', { row: 'ray', from: 0.02, to: 0.985, hollow: 0.05, sag: 0.09, thick: 0.0012, hide: 'web' })] };"+s[j:]
s=s.replace("[[0.14, 2, 184], [0.18, -4, 176], [0.18, 0, 164], [0.14, 4, 148]]","[[0.16, 2, 180], [0.22, -4, 188], [0.24, 0, 176], [0.20, 4, 160]]")
open('ten.ts','w').write(s)
p='../life-core/anatomy.ts'; q=open(p).read(); old="(l.side === sd || (!l.a.pair && !l.parent?.a.pair))"; assert old in q
q=q.replace(old,"(l.side === sd || !L.some(o => o.a.id === id && o.side === -1))"); open(p,'w').write(q)
