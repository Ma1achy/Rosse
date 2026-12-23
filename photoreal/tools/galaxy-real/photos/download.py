"""python3 -I download.py IMG_DIR  -- needs network access to the hosts. Saves page text first and refuses any page whose TITLE names a banned object."""
import sys,os,re,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
import targets as t
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
BAN=re.compile(r'(?:NGC\s*(?:628|1300|891|5457|3034|3031|4676|3351|4321|2403|4594|5907|5055|4736|5236|5474)|(?:M|Messier)\s*(?:74|101|82|81|95|100|104|63|94|83))(?!\d)|Sombrero|Mice|PHANGS|THINGS|HERACLES|SINGS|SPARC|ELVES|GHOSTS')
def curl(u,p,cap): 
    r=subprocess.run(['curl','-fsSL','-m','120','--max-filesize',str(cap),'-A','image-research-client/1.0','-o',p,u],capture_output=True,text=True)
    if r.returncode and os.path.exists(p): os.remove(p)
    return r.returncode==0
def get(x):
    n,ra,dec,kind,h,i,_=x
    if not t.check(n,ra,dec)[2]: return n,'REFUSED position'
    pg=f'{out}/{n}_{i}.html'
    if not curl(t.page(h,i),pg,5e6.__int__()): return n,'page failed'
    s=open(pg,errors='replace').read(); body=re.sub(r'<(script|style).*?</\1>|<[^>]+>',' ',s,flags=re.S)
    title=(re.search(r'<title>(.*?)</title>',s,re.S) or [0,''])[1]
    if BAN.search(title): return n,'REFUSED title: '+title
    hit=sorted(set(m[0] for m in BAN.finditer(body)))
    if hit: return n,f'HELD: page text mentions {hit}; read the text, then fetch by hand if the target itself is clean'
    for size in (('screen',) if n=='M31' else ('large','publicationjpg','screen')):
        if curl(t.img(h,i,size),f'{out}/{n}_{i}_{size}.jpg',15_000_000): return n,'ok '+size
    return n,'image failed'
def leg(x):
    n,ra,dec,k,sc=x
    if not t.check(n,ra,dec)[2]: return n,'REFUSED position'
    return n+' legacy', 'ok' if curl(t.legacy(ra,dec,sc),f'{out}/{n}_legacy.jpg',15_000_000) else 'failed'
with ThreadPoolExecutor(6) as ex:
    for r in list(ex.map(get,t.T))+list(ex.map(leg,t.LEGACY)): print(*r)
