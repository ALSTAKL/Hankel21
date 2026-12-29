"""Short certificate for the odd exceptional orders. No scan of sign words."""
from common import *
from bounds import *
from math import prod
from itertools import combinations, product
from pathlib import Path

def check_norm(n,ell):
    # Power sums of u = z + 1/z, evaluated at sigma*a.
    prime=lambda p: p>=2 and all(p%i for i in range(2,isqrt(p)+1))
    assert prime(n) and prime(ell) and ell%n==n-1
    sigma=(-1)**(n//2)
    u=sigma*((n-sigma)//4)
    A,B,total=2,u,1
    for _ in range(n//2):
        total+=B
        A,B=B,u*B-A
    assert total%ell==0 and total%(ell*ell)!=0
    return abs(total)

def allowed(n,D):
    """For these thresholds the sharp L range allows only the most
    balanced vector at a given (s,z), up to a coordinate permutation."""
    out=[]
    h=n//2
    assert D*D>(n-2)**n
    for z in (0,1):
        step=4 if z==0 else 2
        for s,c in enumerate(caps(n,z,D)):
            if c<0:continue
            B=(s*s-n+z)//2
            k=B//h-(B//h-n+2*z)%step
            b,r=divmod(B-h*k,step)
            if r:continue
            L=k*k*(h-b)+(k+step)**2*b
            if L>c:continue
            assert c<L+2*step**2
            out.append((z,s,k,k+step,b,L,c))
    return out

def groups(n,t):
    z,s,u,v,b,L,c=t
    orbits={canonical(n,tuple(v if i in I else u for i in range(n//2)))
            for I in combinations(range(n//2),b)}
    for R in sorted(orbits):
        assert sum(R)==(s*s-n+z)//2 and sum(i*i for i in R)==L
        yield R,gram_det(n,z,R)

def short_proof():
    for n,ell in [(17,101),(23,229),(43,5519909),(47,1281325091),
                  (67,47569),(71,1277),(79,2843)]:
        N=check_norm(n,ell)
        print('norm',n,N,ell,N//ell)
    lines=['n\tz\tS\tL\tcap\tR\tsqrt_det_gram\tstatus']
    for n,d in [(7,576),(9,12288),(11,327680),(17,14260174848),(23,2501739991269376)]:
        assert d>TARGET[n]
        for t in allowed(n,d):
            z,s,u,v,b,L,c=t
            assert z==0
            for R,q in groups(n,t):
                assert q>=0 and isqrt(q)**2==q
                status='below_witness'
                if q>=d*d:
                    assert n in [17,23] and R.count(-3*(-1)**(n//2))==1
                    check_norm(n,{17:101,23:229}[n])
                    status='excluded_by_norm'
                lines.append('\t'.join(map(str,[n,z,s,L,c,','.join(map(str,R)),isqrt(q),status])))
            G=list(groups(n,t))
            print('profile',n,t,len(G),max(isqrt(q) for _,q in G))
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    text=short_proof()
    assert text==Path(__file__).with_name('profiles.tsv').read_text()
    print('Short certificate OK')
