"""Exact classification of the supplied optima and of the order 27 trial family."""
import argparse,subprocess,tempfile,os
from construct import *
import gram_roots
from verify import tab
def invmap(P):
    def reverse(p):
        s=[0]*len(p)
        for j,x in enumerate(p):s[abs(x)-1]=(j+1)*(1 if x>0 else -1)
        return tuple(s)
    return tuple(reverse(p) for p in P)
def fmt(x):return ','.join(map(str,x))
def invariants(x):
    A=matrix(x)
    G=[[sum(i*j for i,j in zip(a,b)) for a in A] for b in A]
    E={sum(v*v for v in g) for g in G}
    q=four(x)
    return (zcount(x),sum(abs(v)==3 for g in G for v in g)//2,q[3],q[0]),sorted(E)
def report(build=False,exe=None):
    D=data().copy()
    results=[('n','normalized_bases','signed_trials','signed_scored','best_sign_in_family','signed_raw_winners','combined_winners')]
    for n in range(1,28):
        H,R=generate(n,exe)
        if n==27:D[n]=H
        else:assert H==D[n],(n,len(H-D[n]),len(D[n]-H))
        results.append((*R,len(H)))
    print('Restricted construction agrees with all 26 maximum lists.',flush=True)
    roots=gram_roots.run(D)
    special=defaultdict(list)
    for row in roots[1:]:
        n=row[0]
        a=''.join('-' if str(i) in row[-2].split(',') else '+' for i in range(n))
        special[n].append(a+a[:-1])
    stats=[('n','rank','abs_det','count','direct_period','negaperiod','neither','d0','d1','d2','d3','d4','universal_symmetry_classes','signed_permutation_classes','class_sizes')]
    classes=[('n','rank','class','count','example','zeros','pairs_abs3','Q3','Q0','row_square_sums','contains_periodic')]
    proof=[('n','rank','class','word','signed_rows','signed_columns')]
    recipes=[('n','rank','class','word','signed_det','mode','distance','base','boundary','edits','right','left')]
    for rank,T in [('M',D),('T',data(2))]:
        totals=Counter()
        for n,S in T.items():
            tag='trial' if n==27 else rank
            sizes=[]
            groups=classify(S)
            if tag!='T' and n in special:
                assert len(groups)==len(special[n])
                groups.sort(key=lambda item:next(i for i,x in enumerate(special[n]) if x in item[1]))
            else:groups.sort(key=lambda item:(-len(item[1]),item[0]))
            sep=set();found=set()
            for l,(x,C) in enumerate(groups):
                name='ABCD'[l];sizes.append(len(C))
                cyc=any(wrap(w) for w in C)
                if tag!='T' and n in special:x=special[n][l]
                elif not wrap(x) and cyc:x=min(w for w in C if wrap(w))
                inv,E=invariants(x)
                assert inv not in sep
                sep.add(inv)
                if tag!='T':assert (len(E)==1)==cyc
                classes.append((n,tag,name,len(C),x,*inv,fmt(E),int(cyc)))
                first=invmap(C[x])
                for w in sorted(C,key=lambda w:(w!=x,w)):
                    P=combine(first,C[w])
                    assert w not in found and test(P,x,w),(x,w)
                    found.add(w)
                    proof.append((n,tag,name,w,*map(fmt,P)))
                    if rank=='T':continue
                    a,q,I=recipe(w)
                    edits=[(i,w[i]) for i in I]
                    assert restore(a,q,edits)==w
                    assert len([i for i in I if i not in (0,len(w)-1)])<=3
                    R=''.join(c for c in '+-0' if w[1:]+c in S)
                    L=''.join(c for c in '+-0' if c+w[:-1] in S)
                    d=min(distance(w,1),distance(w,-1))
                    if 4<=n<=26:assert bool(L and R)==(d==0)
                    mode='direct' if d==0 else 'hidden' if cyc else 'noncyclic'
                    recipes.append((n,tag,name,w,det(w),mode,d,a,q,fmt(str(i)+':'+c for i,c in edits),R,L))
                    if tag=='M':totals[mode]+=1
            assert found==S
            h=Counter(wrap(w) for w in S)
            f=Counter(min(distance(w,1),distance(w,-1)) for w in S)
            assert max(f)<=4
            b=len({min(orbit(w)) for w in S})
            stats.append((n,tag,abs(det(min(S))),len(S),h[1],h[-1],h[0],*(f[i] for i in range(5)),b,len(groups),fmt(sizes)))
            if tag!='trial':
                totals.update(count=len(S),basic=b,classes=len(groups))
        print(rank,totals,flush=True)
        assert totals==({'count':7226,'basic':928,'classes':30,'direct':7010,'hidden':28,'noncyclic':188} if rank=='M' else {'count':2463,'basic':314,'classes':30})
    for name,rows in [('summary',stats),('classes',classes),('certificates',proof),('recipes',recipes),('roots',roots),('generators',results)]:
        p=root/(name+'.tsv')
        if build:p.write_text(tab(rows),encoding='utf-8')
        else:assert p.read_text(encoding='utf-8')==tab(rows),name
    print('PASS: all class maps and separating invariants, recipes, Gram roots, and tables')
def compile_program(tmp,src):
    exe=Path(tmp)/src.stem
    subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-O3','-march=native','-pthread',str(src),'-o',str(exe)],check=True)
    return exe
def logs(tmp,rerun,nt):
    subprocess.run([sys.executable,str(old/'verify.py')]+(['--rerun','--threads',str(nt)] if rerun else []),check=True)
    binaries={a:compile_program(tmp,root/'data'/(a+'.cpp')) if rerun else None for a in ('gram','project')}
    for n in [25,26]:
        A,B=[audit(n,k,binaries[k],nt) for k in binaries]
        assert A==B
        assert len(A)==n-24
        for rank,d in enumerate(sorted(A,reverse=True),1):assert A[d]==data(rank)[n]
    print('PASS: exhaustive logs and determinant checks',flush=True)
if __name__=='__main__':
    P=argparse.ArgumentParser()
    P.add_argument('--build',action='store_true',help='write the derived tables')
    P.add_argument('--classes-only',action='store_true',help='skip the audit of global search logs')
    P.add_argument('--regenerate',action='store_true',help='recompile and run the restricted construction only, in addition to checks')
    P.add_argument('--rerun',action='store_true',help='rerun all global searches and the restricted construction')
    P.add_argument('--threads',type=int,default=4)
    args=P.parse_args()
    assert not (args.rerun and args.classes_only) and 1<=args.threads<=128
    with tempfile.TemporaryDirectory() as tmp:
        if not args.classes_only:logs(tmp,args.rerun,args.threads)
        exe=compile_program(tmp,root/'build_signs.cpp') if args.regenerate or args.rerun else None
        report(args.build,exe)
