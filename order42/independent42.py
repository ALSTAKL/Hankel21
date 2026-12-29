"""A second finite check for the equality case of order 42.
No use of the necklace search or of its encoding and determinant functions.
Only the final comparison reads the TSV file.
"""
from itertools import product
from math import gcd
from fractions import Fraction
from pathlib import Path
import csv

if not __debug__:raise RuntimeError("Never run with -O")
D={1,2,4}
s=[1-2*(i in D) for i in range(7)]
def orbit(v):
    return {tuple(v[(d*i+b)%7] for i in range(7)) for b in range(7) for d in range(1,7)}
def corr(x,y,d):
    return sum(v*y[(j+d)%len(x)] for j,v in enumerate(x))

def check_compression():
    vec=list(product(range(4),repeat=7))
    V={v for v in vec if sum(v)==6 and sum(x*x for x in v)<=12}
    U=[u for u in vec if sum(u)==10]
    assert (len(U),len(V))==(2128,497)
    representatives={}
    while V:
        v=max(V)
        S=orbit(v)
        assert S<=V
        representatives[v]=len(S)
        V-=S
    assert len(representatives)==16
    good=[]
    for v in sorted(representatives):
        witness=None
        for p in [29,43]:
            for z in range(2,p):
                if pow(z,7,p)!=1:continue
                def val(z):return sum(c*pow(z,j,p) for j,c in enumerate(v))
                k=val(z)*val(pow(z,-1,p))%p
                t=k*(10-k)%p
                if pow(t,(p-1)//2,p)==p-1:
                    witness=(p,z,k,t)
                    break
            if witness:break
        possible=[u for u in U if all(corr(u,u,d)+corr(v,v,d)==18+10*(d==0)
                    and corr(u,v,d)==corr(v,u,d) for d in range(4))]
        print(''.join(map(str,v)),representatives[v],witness,possible)
        if witness:assert not possible
        for u in possible:
            good.append((u,v))
    assert good==[((2,2,1,2,1,1,1),(2,2,0,2,0,0,0))]
    assert len(orbit(good[0][1]))==14

def pair(f,g):
    A=[];B=[]
    for j in range(21):
        t,r=j%7,j%3
        A.append(s[t]*(-1 if g[t]==r else 1))
        B.append(-1 if t in D and f[t]!=r else 1)
    return A,B

def check_fg():
    def L(x,y,xp,yp,d):return (corr(x,yp,d)-corr(xp,y,d))%3
    accepted=[];reduced=set()
    b=[1+2*x for x in s]
    for f2,f4 in product(range(3),repeat=2):
        f={1:0,2:f2,4:f4}
        bp=[-f.get(t,0) for t in range(7)]
        for g in product(range(3),repeat=7):
            a1,b1=pair(f,g)
            # The full test is performed even if the linear test fails.
            if all(corr(a1,a1,d)+corr(b1,b1,d)==2 and corr(a1,b1,d)==corr(b1,a1,d)
                    for d in range(1,11)):
                accepted.append((f2,f4,g))
            ap=[t*r for t,r in zip(s,g)]
            if all((L(s,s,ap,ap,d)+L(b,b,bp,bp,d))%3==0 for d in (1,2,3)) and all(
                (L(s,b,ap,bp,d)-L(b,s,bp,ap,d))%3==0 for d in range(4)):
                reduced.add((f2,f4,g))
    assert accepted==[(0,0,(0,)*7)]
    sol=set()
    for u,v in product(range(3),repeat=2):
        g=tuple((v*p+u*q)%3 for p,q in zip(s,[0,0,-1,1,1,1,1]))
        sol.add((u,(-u)%3,g))
        a,b=pair({1:0,2:u,4:(-u)%3},g)
        scores=tuple(corr(a,a,d)+corr(b,b,d) for d in (1,2))
        print('u v',u,v,'lag 1 and 2',scores)
        assert (scores==(2,2))==(u==v==0)
    assert sol==reduced

def base(j):
    t=j if j%2==0 else j-21
    t//=2
    x=s[t%7]
    if j%2==0: y=-x if t%3==0 else x
    else: y=1 if t%3==0 else x
    return (-1)**t*y

def explicit():
    w=tuple(base(j) for j in range(83))
    assert all(base(j+42)==-base(j) for j in range(84))
    for i in range(42):
        for j in range(42):
            c=sum(w[i+k]*w[j+k] for k in range(42))
            assert c==(42 if i==j else 0 if (i-j)%2 else 2*(-1)**(abs(i-j)//2))
    assert {j for j in range(21) if (-1)**j*base(2*j)==-1}=={0,1,2,3,4,6,8,11,12,16}
    assert {j for j in range(21) if (-1)**j*base(2*j+21)==-1}=={1,2,4,8,11,16}
    target=set()
    for a in range(84):
        if gcd(a,84)!=1:continue
        for b,e in product(range(84),range(2)):
            target.add(''.join('+' if base(a*i+b)*(-1)**(i*e)==1 else '-' for i in range(83)))
    assert len(target)==336
    src=Path(__file__).with_name('order42.tsv')
    with src.open(encoding='utf8') as h:rows=list(csv.DictReader(h,delimiter='\t'))
    assert len(rows)==336 and {r['word'] for r in rows}==target
    assert all(int(r['det'])==-82*40**20 for r in rows)
    print('Affine orbit',len(target),'Gram and order42.tsv match.')
    print('Seed', ''.join('+' if s==1 else '-' for s in w[:42]))
    print('Primary and secondary case checks for order 42 passed.')

if __name__=='__main__':
    check_compression()
    check_fg()
    explicit()
