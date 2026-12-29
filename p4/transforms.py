"""Signed row and column maps, with one-based signed indices."""
from readback import *
from math import gcd
from itertools import combinations
def neg(c):return c.translate(FLIP)
def twist(w):return ''.join(neg(c) if j%2 else c for j,c in enumerate(w))
def times(x,s):return x if s>0 else neg(x)
def order(w):return (len(w)+1)//2
def wraps(w,e):return w[order(w):]==times(w[:order(w)-1],e)
def wrap(w):
    return next((e for e in (1,-1) if wraps(w,e)),0)
def distance(w,e):
    n=order(w)
    return sum(x!=y for x,y in zip(w[n:],times(w[:n-1],e)))
def combine(P,Q):
    """Q after P."""
    return tuple(tuple((1 if j>0 else -1)*a[abs(j)-1] for j in b) for a,b in zip(P,Q))
def test(P,w,v):
    n=order(w);row,col=P
    return (len(w)==len(v) and sorted(map(abs,row))==sorted(map(abs,col))==list(range(1,n+1)) and
      all(times(w[abs(i)+abs(j)-2],i*j)==v[a+b] for a,i in enumerate(row) for b,j in enumerate(col)))
def basic(w):
    n=order(w)
    for rev in range(2):
        for alt in range(2):
            h=w[::-1] if rev else w
            if alt:h=twist(h)
            v=tuple((-1 if alt and i%2 else 1)*(n-i if rev else i+1) for i in range(n))
            for sign in (1,-1):
                yield times(h,sign),(v,tuple(sign*i for i in v))
def cyclic(w,corner=False):
    # If corner=True, w is a conference example whose (0,0) zero was filled.
    n=order(w);x='0'+w[1:] if corner else w
    q=wrap(x)
    assert q and n>1
    for a in range(1,2*n,2):
        if gcd(a,n)!=1:continue
        def idx(j):return (1+j%n)*q**(j//n)
        row=tuple(idx(a*j) for j in range(n))
        for b in range(1 if corner else n):
            col=tuple(idx(a*j+b) for j in range(n))
            y=''.join(times(x[(a*j+b)%n],q**((a*j+b)//n)) for j in range(2*n-1))
            if corner:y=w[0]+y[1:]
            for v,Q in basic(y):
                yield v,combine((row,col),Q)
def blocks(S):
    # A fixed, unambiguous partition. Special small orders use only basic maps.
    S=set(S)
    while S:
        x=min(S);n=order(x)
        if n>=4 and wrap(x):gen=cyclic(x)
        elif n in [8,20] and x.count('0')==1 and '0' in (x[n],x[n-2]):
            if x[n]!='0':x=x[::-1]
            assert wraps('0'+x[1:],-1)
            gen=cyclic(x,True)
        else:gen=basic(x)
        B=dict(gen)
        assert x in B and B.keys()<=S
        S.difference_update(B)
        yield x,B
def adj(A):
    n=len(A)
    a=[r+[int(i==j) for j in range(n)] for i,r in enumerate(A)]
    d=1
    for k in range(n):
        if a[k][k]==0:
            j=next(j for j in range(k+1,n) if a[j][k])
            a[k],a[j]=a[j],a[k]
        p=a[k][k]
        for i in range(n):
            if i==k:continue
            v=a[i][k]
            a[i]=[(p*u-v*t)//d for u,t in zip(a[i],a[k])]
        d=p
    return [[u if d>0 else -u for u in r[n:]] for r in a]
@lru_cache(None)
def prof(w):
    A=matrix(w);n=len(A)
    if w=='0':return ((0,),)
    U=adj(A)
    assert all(sum(x*y for x,y in zip(a,u))==abs(det(w))*(i==j) for i,a in enumerate(A) for j,u in enumerate(U))
    return tuple(tuple(sorted((abs(a),abs(b),a*b) for a,b in zip(r,s))) for r,s in zip(A,U))
def four(w):
    return Counter(abs(sum(a*b*c*d for a,b,c,d in zip(*rows))) for rows in combinations(matrix(w),4))
def invariant(w):
    return tuple(sorted(prof(w))),tuple(sorted(four(w).items())) if order(w)==15 else ()
def fit(x,y):
    """Backtrack over signed columns. Every partial row multiset must match up to signs."""
    if invariant(x)!=invariant(y):return
    A=matrix(x);B=matrix(y);n=len(A);px,py=prof(x),prof(y)
    sig={b:i for i,b in enumerate(sorted(set(px)))}
    def descriptor(mat,p,perm):
        d=defaultdict(list)
        for i,row in enumerate(mat):
            u=tuple((1 if j>0 else -1)*row[abs(j)-1] for j in perm)
            s=next((a for a in u if a),1)
            d[sig[p[i]],tuple(a*s for a in u)].append((i+1)*s)
        return d
    orderB=sorted(range(n),key=lambda i:py.count(py[i]))
    targets=[descriptor(B,py,[i+1 for i in orderB[:k+1]]) for k in range(n)]
    def explore(perm):
        k=len(perm)
        for t in range(n):
            if px[t]!=py[orderB[k]] or t+1 in perm or -t-1 in perm:continue
            for sign in ((1,-1) if k else (1,)):
                v=perm+[sign*(t+1)]
                d=descriptor(A,px,v)
                goal=targets[k]
                if len(d)!=len(goal) or any(len(goal.get(i,()))!=len(j) for i,j in d.items()):continue
                if k==n-1:
                    r=[0]*n;c=[0]*n
                    for a,b in zip(orderB,v):c[a]=b
                    for key in d:
                        for i,j in zip(goal[key],d[key]):r[abs(i)-1]=j*(1 if i>0 else -1)
                    return tuple(r),tuple(c)
                ans=explore(v)
                if ans:return ans
    return explore([])
def classify(S):
    C={}
    for x,B in blocks(S):
        t=invariant(x)
        if t not in C:C[t]=(x,B)
        else:
            y,D=C[t]
            A=fit(y,x)
            assert A and test(A,y,x),(x,y)
            D.update({v:combine(A,Q) for v,Q in B.items()})
    return list(C.values())
if __name__=='__main__':
    for rank in [1,2]:
        tot=0
        for n,S in data(rank).items():
            groups=classify(S)
            print(rank,n,[(x,len(D)) for x,D in groups] if len(groups)>1 else [len(S)],flush=True)
            for x,D in groups:
                for v,P in D.items():assert test(P,x,v)
            tot+=len(groups)
        print('TOTAL',tot)
