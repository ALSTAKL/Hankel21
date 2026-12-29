"""Hankel and Gram determinants, without third-party dependencies."""
from math import gcd
FLIP=str.maketrans('+-','-+')

def matrix(w):
    n=(len(w)+1)//2
    assert len(w)==2*n-1
    x=['-0+'.index(c)-1 for c in w]
    return [x[i:i+n] for i in range(n)]

def determinant(a):
    n=len(a)
    a=[r.copy() for r in a]
    prev=sgn=1
    for k in range(n-1):
        if a[k][k]==0:
            j=next((j for j in range(k+1,n) if a[j][k]),None)
            if j is None: return 0
            a[k],a[j]=a[j],a[k]
            sgn=-sgn
        p=a[k][k]
        for row in a[k+1:]:
            for j in range(k+1,n):
                row[j],r=divmod(p*row[j]-row[k]*a[k][j],prev)
                assert not r
        prev=p
    return a[-1][-1]*sgn

def det(w): return abs(determinant(matrix(w)))

def extend(s,q=1): return s+(s[:-1] if q==1 else s[:-1].translate(FLIP))

def wraps(w):
    n=(len(w)+1)//2
    return any(extend(w[:n],q)==w for q in [1,-1])

def signs(w,n): return ''.join('-' if w>>i&1 else '+' for i in range(n))

def twist(s): return ''.join(c.translate(FLIP) if i%2 else c for i,c in enumerate(s))

def gram(w):
    H=matrix(w)
    return [[sum(a*b for a,b in zip(r,t)) for t in H] for r in H]

def canonical(n,R):
    # Unit multipliers permute rows and columns of the cyclic Gram matrix.
    return min(tuple(R[min(i*j%n,(-i*j)%n)-1] for i in range(1,n//2+1))
               for j in range(1,n//2+1) if gcd(n,j)==1)

def gram_det(n,z,R):
    assert n%2==1
    a=[n-z]+list(R)+list(R[::-1])
    return determinant([[a[(j-i)%n] for j in range(n)] for i in range(n)])
