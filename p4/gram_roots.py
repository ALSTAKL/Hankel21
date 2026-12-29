"""Symmetric ternary roots X^2=G in the displayed labelled cyclic ordering."""
from construct import *
from math import comb
def det_mod(A,p=101):
    a=[row[:] for row in A]
    t=1
    for i in range(len(a)):
        j=next((j for j in range(i,len(a)) if a[j][i]%p),None)
        if j is None:return 0
        if j!=i:a[i],a[j]=a[j],a[i];t=-t
        t=t*a[i][i]%p
        v=pow(a[i][i],-1,p)
        for j in range(i+1,len(a)):
            r=v*a[j][i]%p
            a[j]=[(x-r*y)%p for x,y in zip(a[j],a[i])]
    return t
def moments(R):
    n=len(R); t=n//2+1
    v=[1]+[0]*(n-1);A=[]
    for _ in range(t):
        A.append(v[:t])
        v=[sum(v[i]*R[(j-i)%n] for i in range(n))%101 for j in range(n)]
    return det_mod(A)
def enumerate_roots(n,k,R):
    dist=[(n-v)//2 for v in R]
    mask=(1<<n)-1
    assert 2*k>dist[1]
    for others in itertools.combinations(range(2,n),k-2):
        b=3+sum(1<<j for j in others)
        for d in range(1,n//2+1):
            if (b^(((b<<d)&mask)|(b>>(n-d)))).bit_count()!=dist[d]:break
        else:yield ''.join('-' if b>>j&1 else '+' for j in range(n))
def run(D):
    rows=[('n','k','lags','det_mod_101','trials','fixed_01','positive_sum','all_roots','seed_minus_positions','Q3')]
    for n,k,lags,typ,exc in [(15,6,[1],-1,3),(19,8,[1],-1,3),(25,10,[1,3,8],1,-3),(27,11,[1,3,4],-1,3)]:
        R=[n]+[exc if min(i,n-i) in lags else typ for i in range(1,n)]
        assert (n-2*k)**2==sum(R)
        residue=moments(R)
        assert residue!=0
        fixed=list(enumerate_roots(n,k,R))
        S={s[j:]+s[:j] for s in fixed for j in range(n)}
        A=set(S);Q=set()
        while A:
            x=min(A,key=lambda y:[i for i,c in enumerate(y) if c=='-'])
            B={u[j:]+u[:j] for u in (x,x[::-1]) for j in range(n)}
            assert len(B)==2*n and B<=A # rules out any reflection axis
            A-=B
            assert corr(x,1)==R[1:n//2+1]
            w=x+x[:-1]
            Q.update(y for y,_ in cyclic(w))
            rows.append((n,k,','.join(map(str,lags)),residue,comb(n-2,k-2),len(fixed),len(S),2*len(S),','.join(str(i) for i,c in enumerate(x) if c=='-'),four(w)[3]))
        assert Q==D[n],n
        print('labelled Gram',n,'roots',2*len(S),'expanded',len(Q),'det mod 101',residue,flush=True)
    return rows
if __name__=='__main__':
    print(*run({**data(),27:generate(27)[0]}),sep='\n')
