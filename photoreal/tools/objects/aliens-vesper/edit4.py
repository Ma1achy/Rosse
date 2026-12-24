s=open('ten.ts').read()
def rep(a,b):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,1)
rep("  ax('gape', 'none', 'body'","  // broken off and hollow: what looks like rot is where it breathes\n  ax('hollow', 'none', 'body', 0.95, [[0.50, 50, 0], [0.70, 50, 0]], [0.335, 0.375, 0.42], { d: [0.27, 0.30, 0.34], carve: true, soft: 1, k: 0.025 }),\n  ax('gape', 'none', 'body'")
rep("'none', 'body', 0.93, [[L, 50 + 10 * c, 14 * q], [L * 0.7, 52 + 14 * c, 18 * q]], [0.115, 0.085, 0.050, 0.008], { d: [0.060, 0.045, 0.028, 0.006], out: [0.80 * q, 0.80 * c]","'none', 'body', 0.90, [[0.34 + L, 50 + 4 * c, 5 * q], [L * 0.8, 52 + 10 * c, 9 * q]], [0.105, 0.110, 0.085, 0.050, 0.008], { d: [0.045, 0.045, 0.038, 0.024, 0.006], out: [0.88 * q, 0.88 * c]")
open('ten.ts','w').write(s)
v=open('views.ts').read()
v=v.replace("spp: 32 } }; };","spp: 32 }, develop: day ? {} : { warm: 0.35, ...(n === 'fanhand' ? { stops: -1.6 } : {}) } }; };")
open('views.ts','w').write(v)
