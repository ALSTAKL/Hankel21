"""A second certificate of P_27, without scanning 2^26 initial words."""
from profiles import *
from collections import defaultdict

def key(v):
    return min(a[i:]+a[:i] for a in [v,v[::-1]] for i in range(9))

def fold(v):
    return tuple(sum(x*v[(i+j)%9] for i,x in enumerate(v)) for j in range(5))

BLOCKS=[(1,2,6,7,12,14,16,22,23,25,26),
        (1,3,4,5,8,14,16,20,21,22,25)]
def generate():
    out=set()
    for B in BLOCKS:
        for a in range(1,27):
            if a%3==0: continue
            for b in range(27):
                w=extend(signs(sum(1<<((a*i+b)%27) for i in B),27))
                for t in [w,twist(w)]:
                    out.update([t,t.translate(FLIP)])
    assert len(out)==3888
    return out

def proof():
    D=TARGET[27]
    T=allowed(27,D)
    assert [(t[0],t[1],t[2],t[3],t[4]) for t in T]==[(0,3,-1,3,1),(0,5,-1,3,3)]
    # For S=3 the unique pair is impossible by the theorem on 3-power roots.
    # The following checks also exclude each of those profiles directly.
    lines=['S\tshifts\tformal_det\tcompressed_vectors\ttrials\thits']
    for t in T:
        s=t[1]
        k=(27-s)//2
        base=k-7
        C=defaultdict(list)
        for v in product(range(4),repeat=9):
            if sum(v)==k and key(v)==v: C[fold(v)].append(v)
        G=list(groups(27,t))
        assert len(G)==(3 if s==3 else 34)
        for R,g in G:
            if g<D*D: continue
            assert isqrt(g)**2==g
            J={i for i,r in enumerate(R,1) if r==3}
            m=[k]+[base+int(min(i,27-i) in J) for i in range(1,27)]
            c=tuple(sum(m[j::9]) for j in range(5))
            vectors=C[c]
            a=b=0
            if g==D**2:
                assert J=={6,10,11} and len(vectors)==2
                assert len({frozenset(min(i*u%27,(-i*u)%27) for i in J) for u in range(1,27) if u%3})==9
            for v in vectors:
                total=hits=0
                for x in product(*(list(combinations(range(i,27,9),r)) for i,r in enumerate(v))):
                    total+=1
                    w=sum(1<<j for col in x for j in col)
                    if all((w&((w>>i)|(w<<(27-i)))).bit_count()==base+(i in J) for i in range(1,14)):
                        assert det(extend(signs(w,27)))==D
                        hits+=1
                if hits:
                    assert hits==3 and len({t[i:]+t[:i] for t in (v,v[::-1]) for i in range(9)})==18
                a+=total
                b+=hits
            assert bool(b)==(g==D**2)
            lines.append('\t'.join(map(str,[s,','.join(map(str,sorted(J))),isqrt(g),
                           ','.join(''.join(map(str,v)) for v in vectors) or '-',a,b])))
    assert len(lines)==11
    assert len(generate())==3888
    for B in BLOCKS:
        seed=signs(sum(1<<j for j in B),27)
        assert det(extend(seed))==D
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    text=proof()
    assert text==Path(__file__).with_name('lift27.tsv').read_text()
    print(text+'Compressed certificate OK')
