"""Hankel42. Independent of the earlier Hankel21 folder. Python 3.10+."""
from itertools import combinations, product
from collections import defaultdict, Counter
from fractions import Fraction
from math import isqrt, gcd
from pathlib import Path
from sys import argv
import io, csv

if not __debug__:
    raise RuntimeError('Use python without -O.')
ROOT=Path(__file__).resolve().parent

def table(name, rows):
    s=io.StringIO()
    csv.writer(s,delimiter='\t',lineterminator='\n').writerows(rows)
    out=ROOT/name
    if '--build' in argv:
        out.write_bytes(s.getvalue().encode())
    assert out.read_text(encoding="utf-8")==s.getvalue(), name

def rot(x,d,m):
    return (x>>d)|((x&((1<<d)-1))<<(m-d))

def necklaces(m,k):
    # In each rotation orbit use the smallest integer among rotations
    # having bit 0 set. Ties all give the very same word.
    if k==0:
        yield 0
        return
    for subset in combinations(range(1,m), k-1):
        z=1+sum(1<<i for i in subset)
        if all(rot(z,d,m)>=z for d in subset):
            yield z

def hits(z,m):
    return tuple((z&rot(z,i,m)).bit_count() for i in range(1,m//2+1))

def compatible(x,y,m):
    return all((x&rot(y,i,m)).bit_count()==(y&rot(x,i,m)).bit_count()
               for i in range(1,m//2+1))

def find_pairs(m,h,k):
    # Positive ordered row sums h<=k. Store all rotations, no reflection quotient.
    a,b=(m-h)//2,(m-k)//2
    target=a+b-(m-1)//2
    by=defaultdict(list)
    nx=ny=stage=0
    for y in necklaces(m,b):
        ny+=1
        by[tuple(target-v for v in hits(y,m))].append(y)
    sol=set()
    for x in necklaces(m,a):
        nx+=1
        for v in by.get(hits(x,m),()):
            stage+=1
            for j in range(m):
                y=rot(v,j,m)
                if compatible(x,y,m):
                    sol.update((rot(x,t,m),rot(y,t,m)) for t in range(m))
    return sol,(m,h,k,nx,ny,stage,len(sol))

def signs(x,m):
    return [1-2*((x>>i)&1) for i in range(m)]

def encode(a,b):
    m=len(a)
    assert m==len(b) and m%2==1
    n=2*m
    w=[0]*n
    for t in range(m):
        for j,x in ((2*t,a[t]),(2*t+m,b[t])):
            w[j%n]=(-1)**(t+j//n)*x
    assert set(w)<={1,-1}
    return tuple(w+[-z for z in w[:-1]])

def as_word(w):
    return ''.join('-0+'[x+1] for x in w)

def full_words(m,pairs):
    out=set()
    for x,y in pairs:
        for u,v in ((x,y),(y,x)):
            for e,f in product((1,-1),repeat=2):
                out.add(encode([e*a for a in signs(u,m)],[f*b for b in signs(v,m)]))
    return out

def bareiss(w):
    n=(len(w)+1)//2
    t=[list(w[i:i+n]) for i in range(n)]
    prev=sgn=1
    for k in range(n-1):
        if t[k][k]==0:
            j=next((i for i in range(k+1,n) if t[i][k]),None)
            if j is None:return 0
            t[k],t[j]=t[j],t[k]
            sgn=-sgn
        p=t[k][k]
        for r in t[k+1:]:
            v=r[k]
            for j in range(k+1,n):
                r[j],rem=divmod(p*r[j]-v*t[k][j],prev)
                assert rem==0
        prev=p
    return sgn*t[-1][-1]

def ew(n):
    return (2*n-2)*(n-2)**(n//2-1)

def challenge(m):
    return [(a,b) for a in range(1,isqrt(2*m-1)+1,2)
            for b in [isqrt(4*m-2-a*a)] if b*b==4*m-2-a*a]

def prime(p):
    return p>=2 and all(p%i for i in range(2,isqrt(p)+1))

def barbanon(m):
    if m in (25,41):
        e=next(j for j in range(1,m) if pow(2,j,m)==m-1)
        assert (m-1)%8==0
        return f'2^{e}=-1 mod {m}, (m-1)/4 even'
    q={61:61,85:5}[m]
    p=3
    k=next(j for j in range(1,q) if pow(p,j,q)==q-1)
    assert prime(q) and m%q==0 and (m-1)%p==0 and (m-1)%(p*p)
    return f'3^{k}=-1 mod {q}, v3(m-1)=1'

def obstructions(m):
    # Integer witnesses for the two arbitrary-order obstructions.
    for q in range(3,m+1,2):
        if m%q or not prime(q):continue
        for p in range(3,m,4):
            if not prime(p) or (m-1)%p or (m-1)%(p*p)==0:continue
            for j in range(1,q,2):
                if pow(p,j,q)==q-1:
                    return f'p={p}, q={q}, j={j}'
    if m%4==1:
        for k in range(1,m):
            if pow(2,k,m)==m-1:
                if m%8==1:return f'2^{k}=-1 mod {m}, m=1 mod 8'
                if isqrt(2*m-1)**2!=2*m-1:return f'2^{k}=-1 mod {m}, 2m-1 nonsquare'
    return None

def direct(n):
    # For n=5,6 brute force only the sign cube; equality excludes zeros.
    target=ew(n) if n%2==0 else isqrt(2*n-1)*(n-1)**((n-1)//2)
    return {w for w in product([-1,1],repeat=2*n-1) if abs(bareiss(w))==target}

def barrier():
    audit=[('n','bound','equality','reason')]
    logs=[('m','h','k','A_necklaces','B_necklaces','matched','normalized_solutions')]
    found={}
    for n in range(5,101):
        if n%4==1:
            if isqrt(2*n-1)**2!=2*n-1:s='2n-1 nonsquare'
            elif n in (5,13):
                A={0} if n==5 else {0,1,3,9}
                w=tuple(1-2*(j%n in A) for j in range(2*n-1))
                assert abs(bareiss(w))==isqrt(2*n-1)*(n-1)**((n-1)//2)
                if n==5:assert len(direct(5))==24
                s='cyclic construction'
            else:s=barbanon(n)
            audit.append((n,'Barba',int(s=='cyclic construction'),s))
        if n%4!=2:continue
        m=n//2
        pairs=challenge(m)
        if not pairs:
            audit.append((n,'EW',0,'4m-2 not sum of two odd squares'))
            continue
        reason=obstructions(m)
        if reason:
            audit.append((n,'EW',0,reason))
            continue
        S=set()
        for h,k in pairs:
            roots,log=find_pairs(m,h,k)
            S.update(full_words(m,roots))
            logs.append(log)
            print('pair search',log,flush=True)
        if n==6:
            all6=direct(6)
            assert len(all6)==44 and len(S)==24 and S=={w for w in all6 if all(w[j+n]==-w[j] for j in range(n-1))}
        audit.append((n,'EW',int(bool(S)),'sign enumeration' if n==6 else 'two sequences'))
        if S:found[n]=S
    assert {n:len(w) for n,w in found.items()}=={6:24,10:20,26:208,42:336}
    assert [r[0] for r in audit[1:] if r[2]]==[5,6,10,13,26,42]
    table('orders.tsv',audit)
    table('pairs.tsv',logs)
    return found

def study(found):
    results=[('word','det','zero_left_ratio','zero_right_ratio')]
    variants=[('word','abs_det')]
    for n,S in found.items():
        M=ew(n)
        counts=Counter()
        best={6:Fraction(9,10),10:Fraction(11,12),26:Fraction(29,30),42:Fraction(201,205)}[n]
        best_words=set()
        for w in sorted(S):
            assert bareiss(w)==-M and len(w)==2*n-1
            assert all(w[j+n]==-w[j] for j in range(n-1))
            assert all(sum(w[i]*w[i+d] for i in range(n))==(0 if d%2 else 2*(-1)**(d//2)) for d in range(1,n))
            R=[]
            for z in (w,w[::-1]):
                u=(0,)+z[1:]
                r=Fraction(abs(bareiss(u)),M)
                c=z[0]*sum((-1)**i*z[2*i] for i in range(n//2))
                assert r==1-Fraction(n-1-c,(n-1)*(n-2))
                R.append(r)
                counts[r]+=1
                if r==best:best_words.add(u if z==w else u[::-1])
            if n==42:results.append((as_word(w),-M,*R))
        assert max(counts)==best and len(best_words)=={6:24,10:32,26:288,42:240}[n]
        print('n',n,'M',M,'count',len(S),'best one-corner ratio',best,'distinct',len(best_words),flush=True)
        if n==42:
            assert counts=={Fraction(201,205):240,Fraction(40,41):176,Fraction(799,820):160,Fraction(159,164):96}
            for w in sorted(best_words):variants.append((as_word(w),int(best*M)))
    table('order42.tsv',results)
    table('corner42.tsv',variants)

if __name__=='__main__':
    study(barrier())
    print('EW 6..100 and Barba 5..100 (residues 2 and 1 respectively) verified.')
