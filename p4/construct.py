"""Low-correlation bases and repairs. The construction does not read the global lists."""
from transforms import *
import math,subprocess
from verify import core_words,shift
def corr(a,q):
    n=len(a)
    v=['-0+'.index(c)-1 for c in (a+times(a,q))]
    return [sum(v[i]*v[i+h] for i in range(n)) for h in range(1,n//2+1)]
def profile(a,q):
    n=len(a)
    if n%2 and q<0:a=twist(a);q=1
    if q!=(-1 if n%4==2 else 1):return False
    r=corr(a,q)
    if n%4==2:return all(abs(v)==2*(i%2==0) for i,v in enumerate(r,1))
    z={0:0,1:1,3:-1}[n%4]
    v=[c-z for c in r if c!=z]
    return len(v)<=3 and len(set(v))<=1 and all(abs(t)==4 for t in v)
def recipe(w):
    n=order(w)
    if n==1:return w,1,()
    if n%4==0 and '0' in w:
        x=w
        if not wraps(w,-1):
            if w[n]=='0':x='0'+w[1:]
            else:x=w[:-1]+'0'
        assert wraps(x,-1) and x[:n].count('0')==1 and not any(corr(x[:n],-1))
        return x[:n],-1,tuple(j for j,c in enumerate(x) if c!=w[j])
    if wrap(w):
        q=wrap(w); assert profile(w[:n],q)
        return w[:n],q,()
    sols=[]
    for q in ([1,-1] if n%2 else [-1] if n%4==2 else [1]):
        # Positions 0 and 2n-2 are the free corners.
        if n==2:continue
        a=list(w[:n])
        a[0]=times(w[n],q)
        dis=[j for j in range(1,n-2) if w[n+j]!=times(w[j],q)]
        if len(dis)>3:continue
        for choices in itertools.product([0,1],repeat=len(dis)):
            for j,t in zip(dis,choices):a[j]=times(w[n+j],q) if t else w[j]
            u=''.join(a)
            if '0' in u or not profile(u,q):continue
            b=u+times(u[:-1],q)
            diff=tuple(j for j,c in enumerate(b) if w[j]!=c)
            sols.append((len(diff),-abs(det(b)),u,q,diff))
    assert sols,w
    return min(sols)[2:]
def restore(a,q,changes):
    x=list(a+times(a[:-1],q))
    for i,c in changes:x[i]=c
    return ''.join(x)
def closure(S):
    # A linear endpoint can be replaced by zero if both signed choices
    # have the same signed determinant.
    X=set(S)
    for j in (0,-1):
        for v in list(X):
            if v[j]!='+':continue
            u=list(v);u[j]='-';w=''.join(u)
            if w in X and det(v)==det(w):
                u[j]='0';X.add(''.join(u))
    return X
def orth(n):
    if n%4:return set()
    return {shift(a,r) for a in core_words(n) for r in range(1,n+1)}
def generate(n,exe=None):
    if n==1:return {'+','-'},[1,1,1,1,1,1]
    path=root/'constructions'/f'n{n}.txt'
    log=path.read_text()
    if exe:
        got=subprocess.check_output([str(exe),str(n)],text=True)
        assert got.splitlines()==log.splitlines()
    lines=log.splitlines()
    m,B,L,F,d,count=map(int,lines[0].split())
    assert m==n and len(set(lines[1:]))==count and 0<F<=L
    assert L==B*4*sum(math.comb(max(0,n-3),i)*2**i for i in range(4))
    X=set()
    for v in lines[1:]:
        assert len(v)==2*n-1 and set(v)<=set('+-') and abs(det(v))==d
        X.update(orbit(v))
    O=orth(n)
    if O:
        value=(n-1)**(n//2)
        if value>=d:
            Y=set(O)
            for v in O:
                for j in (0,-1):
                    if v[j]=='0':
                        for t in '+-':
                            r=list(v);r[j]=t;Y.add(''.join(r))
            X=Y if value>d else X|Y
    return closure(X),[n,B,L,F,d,count]
if __name__=='__main__':
    for n,S in data().items():
        U,_=generate(n)
        assert S==U,(n,len(S-U),len(U-S))
        counts=Counter()
        for w in sorted(U):
            a,q,I=recipe(w)
            assert restore(a,q,[(i,w[i]) for i in I])==w
            counts[sum(i not in (0,len(w)-1) for i in I)]+=1
        print(n,len(U),dict(counts))
