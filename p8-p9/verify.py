"""Default: read certificates. --rerun: regenerate both finite searches."""
import sys, csv, subprocess, os, tempfile, argparse
from pathlib import Path
from collections import defaultdict,Counter
from math import prod, gcd
from itertools import product
from common import *
from bounds import *
import profiles, lift27

ROOT=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions are required')
OTHERS={7:576,8:2560,9:12288,11:327680,16:2363752448,
        17:14260174848,23:2501739991269376}
def tab(rows): return ''.join('\t'.join(map(str,r))+'\n' for r in rows)

def examples():
    vals=defaultdict(set)
    totals=Counter()
    for r in csv.DictReader((ROOT/'samples.tsv').read_text().splitlines(),delimiter='\t'):
        n=int(r['n']);w=r['word']
        assert n*2-1==len(w) and '0' not in w and det(w)==int(r['abs_det'])
        g=gram(w)
        toeplitz=all(g[i][j]==g[i+1][j+1] for i in range(n-1) for j in range(n-1))
        assert toeplitz==wraps(w)
        if n in OTHERS:
            assert not wraps(w) and det(w)==OTHERS[n]>TARGET[n]
        if n in (8,16):
            p=''.join('+' if prod(row)==1 else '-' for row in matrix(w))
            assert p in (['+++--+++'] if n==8 else ['----++++--------','--------++++----'])
            a=sum(g[i][j]**2 for i in range(n) for j in range(i))
            assert a=={8:48,16:288}[n]
        elif n!=21:
            d=[sum(abs(v)==3 for v in row) for row in g]
            assert all(abs(g[i][j]) in (1,3) for i in range(n) for j in range(i))
            vals[n].add((min(d),max(d),sum(d)//2))
        else:
            assert all(sum(abs(t)==5 for t in row)==2 for row in g)
        totals[n]+=1
    assert vals=={7:{(0,1,3)},9:{(0,4,4)},11:{(1,2,7),(1,3,8)},15:{(2,2,15)},
                  17:{(1,8,29)},19:{(2,2,19)},23:{(1,7,43)},25:{(6,6,75)}}
    assert [totals[n] for n in OTHERS]==[44,4,4,40,8,8,8]
    w='++---+--+----+++-'
    assert not wraps(w) and all(sum(abs(v)==3 for v in r)==2 for r in gram(w))
    for n,b,q,changes in [(17,'++-+-++++------++',-1,[6,25,27]),(23,'+++---+---+-+--+--+---+',1,[35,44])]:
        x=list(extend(b,q))
        for j in changes: x[j]=x[j].translate(FLIP)
        assert det(''.join(x))==OTHERS[n]
    print('Examples OK',dict(totals))

def corr(n,z,w):
    m=(1<<n)-1
    a=w|(w<<n)
    return tuple(n-2*z-2*((w^(a>>(n-d)))&(m-(1+(1<<d) if z else 0))).bit_count()
                 for d in range(1,n//2+1))

def evens(n):
    # Both q. Global sign normalization, signed rotation for a unique zero.
    # Same q and first Gram row give the same full Gram matrix.
    best=0; answers=set(); scores={}; seen=0
    for z,q in product([0,1],[1,-1]):
        for w in range(0,1<<n,2<<z):
            seed=('0' if z else '')+signs(w,n)[z:]
            t=extend(seed,q)
            a=w|((w if q==1 else w^((1<<n)-1))<<n)
            R=tuple(n-2*z-2*((a^(a>>d))&(((1<<n)-1)-((1+(1<<(n-d))) if z else 0))).bit_count()
                    for d in range(1,n//2+1))
            key=(z,q,R);seen+=1
            if key not in scores: scores[key]=det(t)
            value=scores[key]
            if value<best: continue
            if value>best: best=value;answers.clear()
            double=seed+(seed if q==1 else seed.translate(FLIP))
            for k in range(n if z else 1):
                u=extend(double[k:k+n],q)
                answers.update((u,u.translate(FLIP)))
    assert best==TARGET[n] and best**2>(n-2)**n
    return best,answers,seen

def odds(src):
    counts=Counter()
    classes=defaultdict(list)
    for line in src:
        n,z,w=map(int,line.split())
        assert w%(2<<z)==0 and w<1<<n
        counts[n]+=1
        classes[n,z,corr(n,z,w)].append(w)
    answers=defaultdict(set)
    scores={}
    for (n,z,R),words in classes.items():
        key=(n,z,canonical(n,R))
        if key not in scores:
            seed=('0' if z else '')+signs(words[0],n)[z:]
            score=det(extend(seed))
            assert gram(extend(seed))[0][1:n//2+1]==list(R)
            assert score**2==gram_det(*key)
            scores[key]=score
        d=scores[key]
        assert d<=TARGET[n]
        if d==TARGET[n]:
            for w in words:
                seed=('0' if z else '')+signs(w,n)[z:]
                for k in range(n if z else 1):
                    t=extend(seed[k:]+seed[:k])
                    for u in (t,twist(t)):
                        answers[n].update((u,u.translate(FLIP)))
    assert set(answers)=={n for n in TARGET if n%2}
    return {n:(TARGET[n],a,counts[n]) for n,a in answers.items()}

def normalize(w):
    if w[0]=='-': w=w.translate(FLIP)
    if w[1]=='-': w=twist(w)
    return w

def combine(result,reads):
    res=[['n','det','all_winners','scan_reps','witness']]
    raw=[['n','leaves_norm','regular_norm','regular_nonperiodic_norm','d2_norm',
          'd2_nonperiodic_norm','max_abs_det','all_winners','degree_counts_norm']]
    archive=[['family','n','word']]
    for n in sorted(result):
        d,S,num=result[n]
        assert S and d==TARGET[n]
        if n==27: assert S==lift27.generate()
        if n==29:
            assert len(S)==3248
            for w in S:
                t=w if w==extend(w[:n]) else twist(w)
                assert t==extend(t[:n]) and '0' not in t
                m=sum((c=='-')<<i for i,c in enumerate(t[:n]))
                assert sorted(corr(n,0,m))==[-3,-3]+[1]*11+[5]
        if n==16:
            g=gram(min(S))
            assert sum(g[i][j]**2 for i in range(n) for j in range(i))==256
        res.append([n,d,len(S),num,min(S)])
        archive.extend(('P',n,w) for w in sorted(S))
    for n in range(5,32,2):
        r=reads[n].splitlines()
        raw.append(r[0].split('\t'))
        m,leaves,reg,bad,two,two_bad,d,num=map(int,raw[-1][:8])
        assert n==m and (n<11 or bad==two_bad==0)
        S={signs(int(v),2*n-1) for v in r[1:]}
        assert len(S)*4==num and all(w[:2]=='++' for w in S)
        if n in (27,31):
            assert d==TARGET[n] and S=={normalize(w) for w in result[n][1]}
        if n==29: assert d==662683160494703902720<TARGET[n]
        archive.extend(('C',n,w) for w in sorted(S))
    return {'periodic.tsv':tab(res),'restricted.tsv':tab(raw),'winners.tsv':tab(archive)}

def inspect_outputs(files):
    def rows(name):return list(csv.DictReader(files[name].splitlines(),delimiter='\t'))
    p={int(r['n']):r for r in rows('periodic.tsv')}
    c={int(r['n']):r for r in rows('restricted.tsv')}
    assert set(p)==set(TARGET) and set(c)==set(range(5,32,2))
    W=defaultdict(set)
    for r in rows('winners.tsv'):
        n=int(r['n']);f=r['family'];w=r['word']
        assert len(w)==2*n-1 and w not in W[f,n] and f in ['P','C']
        W[f,n].add(w)
    assert set(W)=={('P',n) for n in p}|{('C',n) for n in c}
    for n,r in p.items():
        S=W['P',n]
        assert len(S)==int(r['all_winners']) and int(r['det'])==TARGET[n]
        assert min(S)==r['witness'] and det(min(S))==TARGET[n]
        assert all(wraps(w) for w in S)
        if n>=27:assert all('0' not in w for w in S)
    for n,r in c.items():
        S=W['C',n]
        assert 4*len(S)==int(r['all_winners']) and det(min(S))==int(r['max_abs_det'])
        if n>=11:assert int(r['regular_nonperiodic_norm'])==0
    assert W['P',27]==lift27.generate()
    for n in (27,31):
        assert W['C',n]=={normalize(w) for w in W['P',n]}
        assert int(c[n]['max_abs_det'])==TARGET[n]
    assert int(c[29]['max_abs_det'])==662683160494703902720<TARGET[29]
    w=min(W['P',29]);t=w if w==extend(w[:29]) else twist(w)
    assert sorted(gram(t)[0][1:15])==[-3,-3]+[1]*11+[5]
    print(files['periodic.tsv'],flush=True)

def recompute_all(files):
    # Direct arbitrary-precision check for every archived word, independent
    # of the C++ reduction and of the grouping by cyclic autocorrelation.
    by_order={int(r['n']):int(r['max_abs_det']) for r in
              csv.DictReader(files['restricted.tsv'].splitlines(),delimiter='\t')}
    for r in csv.DictReader(files['winners.tsv'].splitlines(),delimiter='\t'):
        n=int(r['n']);w=r['word'];D=det(w)
        if r['family']=='C':
            assert D==by_order[n] and '0' not in w and w[:2]=='++'
            a=sum((c=='-')<<i for i,c in enumerate(w))
            assert all(abs(n-2*(((a>>i)^(a>>j))&((1<<n)-1)).bit_count())<=3
                       for i in range(n) for j in range(i))
        else:
            assert D==TARGET[n] and wraps(w)
    print('Direct determinant checks passed for every archived word.',flush=True)

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--rerun',action='store_true')
    ap.add_argument('--jobs',type=int,default=2)
    args=ap.parse_args()
    examples()
    assert profiles.short_proof()==(ROOT/'profiles.tsv').read_text()
    assert lift27.proof()==(ROOT/'lift27.tsv').read_text()
    files={name:(ROOT/name).read_text() for name in ['periodic.tsv','restricted.tsv','winners.tsv']}
    inspect_outputs(files)
    if not args.rerun:
        print('Short proofs and archived checks passed. Use --rerun for full restricted searches.')
        return
    from concurrent.futures import ThreadPoolExecutor
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for exe in ('cyclic','signs'):
            subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','-march=native',
                            str(ROOT/(exe+'.cpp')),'-o',str(tmp/exe)],check=True)
        def one(n):
            r=subprocess.check_output([str(tmp/'signs'),str(n)],text=True)
            print('Searched C',n,flush=True)
            return r
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            jobs={n:pool.submit(one,n) for n in range(31,4,-2)}
            recompute_all(files)
            selection=subprocess.check_output([str(tmp/'cyclic')],input=config(),text=True)
            result=odds(selection.splitlines())
            for n in (8,16): result[n]=evens(n)
            assert combine(result,{n:j.result() for n,j in jobs.items()})==files
    print('Both restricted searches and every winner set matched.')
if __name__=='__main__': run()
