"""Audit the archived results, or pass --rerun to rebuild and repeat both searches.
Python 3.10+, standard library. Never use -O (assertions are part of the checker).
"""
import argparse, csv, io, itertools, os, subprocess, tempfile
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
if not __debug__: raise RuntimeError("Run without the -O option")
ROOT=Path(__file__).resolve().parent
# First-run cutoffs. They need only lie below or at the smaller of two achieved values.
CUT=[0,0,1,2,11,33,112,403,1792,10199,61194,271974,1740636,13192076,64722534,367451504,
     2221927301,13404564357,117106435686,848759750656,6114082694760,39986145525760,
     329071778070528,2361588598177792,25102085007605760]
FLIP=str.maketrans('+-','-+')
def val(x): return '-0+'.index(x)-1
def matrix(w):
    n=(len(w)+1)//2
    return [[val(x) for x in w[i:i+n]] for i in range(n)]
@lru_cache(None)
def det(w):
    a=matrix(w);n=len(a);prev=sgn=1
    for k in range(n-1):
        if a[k][k]==0:
            j=next((j for j in range(k+1,n) if a[j][k]),None)
            if j is None: return 0
            a[k],a[j]=a[j],a[k];sgn=-sgn
        p=a[k][k]
        for r in a[k+1:]:
            for j in range(k+1,n):
                r[j],rem=divmod(p*r[j]-r[k]*a[k][j],prev)
                assert rem==0
        prev=p
    return a[-1][-1]*sgn
def berkowitz(w):
    # Characteristic polynomial of every trailing principal submatrix;
    # the Toeplitz column is (1,-a,-R S,-R M S,...).
    a=matrix(w);n=len(a);coef=[1]
    for i in range(n-1,-1,-1):
        row=a[i][i+1:];v=row[:];M=[z[i+1:] for z in a[i+1:]]
        col=[1,-a[i][i]]
        for _ in row:
            col.append(-sum(s*t for s,t in zip(row,v)))
            v=[sum(s*t for s,t in zip(r,v)) for r in M]
        coef=[sum(coef[j]*col[k-j] for j in range(min(len(coef),k+1))) for k in range(len(col))]
    return (-1)**n*coef[-1]
def orbit(w):
    ans=set()
    for u in (w,w[::-1]):
        v=''.join(s.translate(FLIP) if i%2 else s for i,s in enumerate(u))
        ans.update((u,v,u.translate(FLIP),v.translate(FLIP)))
    return ans
def zcount(w):return sum(min(i+1,len(w)-i) for i,c in enumerate(w) if c=='0')
def input_data(n,t,method):
    k=34 if method=='gram' else 32
    if method=='gram':
        cap=max(z for z in range(n*n+1) if (n*n-z)**n>=n**n*t**2)
    else:
        cap=max(z for z in range(n*n+1) if n**n*(n-1)**z>=n**z*t**2)
    levels=[(t*t<<k)*n**j//(n**n*(n-1)**j) for j in range(cap+1)]
    assert min(levels)>0 and max(levels)<2**63
    return cap,' '.join(map(str,[n,cap]+levels))+'\n'
def root_count(n,cap,method):
    # Count parity-normalized words by support. For odd n, Burnside's lemma
    # for reversal on the set of normalized parity orbits.
    mid=(n-1)//2 if method=='gram' else n//2
    costs=[min(mid+j+1,2*n-1-mid-j) for j in range(n)]
    total=fixed=0
    def walk(i,mask,budget):
        nonlocal total,fixed
        if i==n:
            S=[j for j in range(n) if not mask>>j&1]
            total+=2**(len(S)-len({j%2 for j in S}))
            if n%2 and method=='gram' and S==[n-j-1 for j in S[::-1]]:
                exponent=0
                for p in [0,1]:
                    g=[j for j in S if j%2==p]
                    # Every reflected pair allows a free sign; for even |g|>0
                    # the reflection sign is also free. Divide by global parity sign.
                    exponent+=len(g)//2
                fixed+=2**exponent
            return
        walk(i+1,mask,budget)
        if costs[i]<=budget:walk(i+1,mask|(1<<i),budget-costs[i])
    walk(0,0,cap)
    return (total+fixed)//2 if n%2 and method=='gram' else total
def read_search(n,t,method,exe=None,nt=4):
    cap,inp=input_data(n,t,method)
    raw=(ROOT/'logs'/f'{method}{n:02d}.txt').read_text()
    if exe:
        got=subprocess.check_output([str(exe),str(nt)],text=True,input=inp)
        assert got.splitlines()==raw.splitlines(),(method,n,'rerun mismatch')
    lines=raw.splitlines()
    n0,z,seeds=map(int,lines[0].split())
    assert (n0,z,seeds)==(n,cap,root_count(n,cap,method)),(n,z,seeds)
    live=0;nodes=0
    for i in range(1,n+1):
        j,vis,cut,skip=map(int,lines[i].split())
        assert i==j and 0<=cut<=vis and 0<=skip<=live
        assert vis+skip==(seeds if i==1 else 3*live)
        nodes+=vis
        live=vis-cut
    W=lines[n+1:];assert len(W)==live==len(set(W))
    assert all(len(w)==2*n-1 and set(w)<=set('0+-') and zcount(w)<=cap for w in W)
    scores={w:abs(det(w)) for w in W}
    m,s=sorted(set(scores.values()),reverse=True)[:2]
    assert m>s>=t
    if n==23:
        third=sorted(set(scores.values()),reverse=True)[2]
        assert third==2495141432524800 and third>=t and third==2*s-m
        u='+++---+---+-+--+--+---++++---+---+----+--+--+'
        assert [abs(det(u[:-1]+x)) for x in '+0-']==[m,s,third]
        assert abs(det(u[:-2]))==m-s==3299279372288
    return (m,s,*[sorted(set().union(*(orbit(w) for w in W if scores[w]==k))) for k in [m,s]]),nodes
def graph24(M,T):
    for group,allowed in [(M,(2,10)),(T,(4,))]:
        for w in group:
            assert w[24:]==w[:23]
            x=list(map(val,w[:24]))
            c=[sum(t*x[(j+i)%24] for j,t in enumerate(x)) for i in range(24)]
            assert any(c==[24 if j==0 else -4 if j in (s,24-s) else 0 for j in range(24)] for s in allowed)
    for signs,group in [('+++++-+++--++--+-++-+---',M),('+++++-++--++++-+--+-+---',T)]:
        assert signs+signs[:-1] in group and signs.count('+')==14
    assert abs(det(M[0]))==4**12*39200*39204
    assert abs(det(T[0]))==4**12*39200**2
def distance(a,b):return sum(x!=y for x,y in zip(a,b))
def nearest(U,V):
    B=set(U)
    for v in sorted({min(orbit(w)) for w in V}):
        # First check the immediate neighbors of v.
        neighbors={v[:i]+ch+v[i+1:] for i in range(len(v)) for ch in '0+-' if ch!=v[i]} & B
        pool=neighbors if neighbors else U
        u=min(pool,key=lambda w:(distance(w,v),sum(min(i+1,len(v)-i) for i,ch in enumerate(w) if ch!=v[i]),w))
        indices=[i for i,(x,y) in enumerate(zip(u,v)) if x!=y]
        yield u,v,indices,len(orbit(v))
def tab(rows):
    buf=io.StringIO();csv.writer(buf,delimiter='\t',lineterminator='\n').writerows(rows)
    return buf.getvalue()
def generate(args,exe):
    stats=[('n','max_abs','second_abs','ratio','max_count','second_count','max_zero_count:frequency','second_zero_count:frequency','min_word_changes','second_min_word_changes:frequency','gram_nodes','project_nodes')]
    allrows=[('n','rank','word','signed_det','zeros','positive','negative','normalized_orbit')]
    matches=[('n','max_word','second_word','changed_indices_from_0','changed_entries','second_orbit_size')]
    def freq(C):return ','.join('%s:%s'%x for x in sorted(C.items()))
    for n in args.orders:
        levels,a=read_search(n,CUT[n],'gram',exe.get('gram'),args.threads)
        other,b=read_search(n,2495141432524800 if n==23 else levels[1],'project',exe.get('project'),args.threads)
        assert levels==other
        m,t,U,V=levels
        for rank,(score,S) in enumerate([(m,U),(t,V)],1):
            for w in S:
                can=min(orbit(w))
                assert abs(det(w))==score
                if w==can: assert det(w)==berkowitz(w)
                k=zcount(w);p=sum(min(i+1,len(w)-i) for i,c in enumerate(w) if c=='+')
                allrows.append([n,rank,w,det(w),k,p,n*n-k-p,can])
        ds=Counter()
        for u,v,ix,c in nearest(U,V):
            ds[len(ix)]+=c
            if len(ix)==1 and ix[0] in (0,len(v)-1) and v[ix[0]]=='0' and n>1:
                other_side=det(u[2:] if ix[0]==0 else u[:-2])
                assert abs(other_side)==m-t and abs(2*det(v)-det(u))==abs(2*t-m)
            matches.append([n,u,v,','.join(map(str,ix)),sum(min(i+1,len(u)-i) for i in ix),c])
        assert sum(ds.values())==len(V)
        stats.append([n,m,t,Fraction(t,m),len(U),len(V),freq(Counter(map(zcount,U))),freq(Counter(map(zcount,V))),min(ds),freq(ds),a,b])
        if n==24:graph24(U,V)
        print('OK',n,m,t,len(U),len(V),freq(ds),flush=True)
    if args.orders==list(range(22,25)):
        assert len(allrows)-1==1688
        for name,rows in [('summary',stats),('levels',allrows),('pairs',matches)]:
            loc=ROOT/(name+'.tsv')
            if args.build:loc.write_text(tab(rows),encoding='utf-8')
            else:assert loc.read_text(encoding='utf-8')==tab(rows),name
    print('Searches rerun' if args.rerun else 'Saved logs checked, no search rerun')
if __name__=='__main__':
    P=argparse.ArgumentParser()
    P.add_argument('--rerun',action='store_true')
    P.add_argument('--threads',type=int,default=4)
    P.add_argument('--build',action='store_true',help='Recreate the three tables after checking')
    P.add_argument('--orders',type=int,nargs='+',default=list(range(22,25)))
    args=P.parse_args()
    assert all(22<=i<=24 for i in args.orders)
    with tempfile.TemporaryDirectory() as tmp:
        exe={}
        if args.rerun:
            for name,src in [('gram','search.cpp'),('project','project.cpp')]:
                exe[name]=Path(tmp)/name
                subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','-march=native','-pthread',str(ROOT/src),'-o',str(exe[name])],check=True)
        generate(args,exe)
