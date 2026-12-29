from pathlib import Path
import csv,itertools,sys
from collections import Counter,defaultdict
from functools import lru_cache
root=Path(__file__).resolve().parent
old=root/'data'/'hankel-lab'
sys.path.insert(0,str(old))
from verify import det,berkowitz,orbit,input_data,root_count,zcount,FLIP,matrix
if not __debug__:raise RuntimeError("Assertions required")
threshold={25:146322302697472000,26:1765150126076067840}
def raw(n):
    return (root/'data'/f'out{n}.txt').read_text().splitlines()
def audit(n,method="gram",exe=None,threads=4):
    L=threshold[n]
    cap,inp=input_data(n,L,method)
    lines=raw(n) if method=='gram' else (root/'data'/f'p{n}.txt').read_text().splitlines()
    if exe:
        import subprocess
        assert subprocess.check_output([str(exe),str(threads)],input=inp,text=True).splitlines()==lines
    m,z,seeds=map(int,lines[0].split())
    assert (n,cap,root_count(n,cap,'gram' if n%2 else method))==(m,z,seeds)
    live=0; nodes=0
    for i in range(1,n+1):
        j,a,b,c=map(int,lines[i].split())
        assert i==j and 0<=b<=a and 0<=c<=live
        assert a+c==(seeds if i==1 else 3*live)
        nodes+=a
        live=a-b
    words=lines[n+1:]
    assert len(set(words))==len(words)==live
    assert all(len(w)==2*n-1 and set(w)<=set('0+-') and zcount(w)<=cap for w in words)
    S=defaultdict(set)
    for w in words:
        h=det(w)
        if abs(h)<L:continue
        assert h==berkowitz(w)
        for x in orbit(w):
            assert abs(det(x))==abs(h)
            S[abs(h)].add(x)
    assert min(S)>=L
    print(method,n,'nodes',nodes,'leaves',live,[(k,len(v),Counter(det(x)>0 for x in v)) for k,v in sorted(S.items(),reverse=True)],flush=True)
    return dict(S)
@lru_cache(None)
def data(rank=1):
    out=defaultdict(set)
    with open(old/'levels.tsv') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if int(r['rank'])==rank:out[int(r['n'])].add(r['word'])
    for n in threshold:
        W=raw(n)[n+1:]
        scores=sorted(set(abs(det(w)) for w in W if abs(det(w))>=threshold[n]),reverse=True)
        if rank>len(scores):continue
        for w in W:
            if abs(det(w))==scores[rank-1]:out[n].update(orbit(w))
    return dict(out)
if __name__=='__main__':
    audit(25);audit(26)
    print([len(s) for s in data().values()],sum(map(len,data().values())))
