#!/usr/bin/env python3
"""Verify the order-21 results with Python integers only. No third-party modules.
Without --sweep or --gram this checks the recorded logs, not the branch search.
Pass an executable path for each engine to repeat its full enumeration.
"""
import argparse
import itertools as it
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
N = 21
L = 7 * 28**3 * 16**7
T = L * 95 // 98
S = {0, 1, 2, 4, 8, 11, 16}
SIGNS = (-1, 1)


def require(flag, label):
    if not flag:
        raise ValueError("check failed: " + label)


def bareiss(word):
    a = [list(word[i:i+N]) for i in range(N)]
    den = sign = 1
    for k in range(N-1):
        if a[k][k] == 0:
            p = next((j for j in range(k+1, N) if a[j][k]), None)
            if p is None:
                return 0
            a[k], a[p] = a[p], a[k]
            sign *= -1
        pivot = a[k][k]
        for i in range(k+1, N):
            for j in range(k+1, N):
                a[i][j], rem = divmod(pivot*a[i][j] - a[i][k]*a[k][j], den)
                require(rem == 0, "nonexact Bareiss division")
        den = pivot
    return sign*a[-1][-1]


def newton(word):
    # Independent trace recursion for det(xI-H), with H symmetric.
    a = [word[i:i+N] for i in range(N)]
    powers = a
    c, traces = [1], [0]
    for k in range(1, N+1):
        if k > 1:
            powers = [[sum(x*y for x, y in zip(row, col)) for col in a]
                      for row in powers]
        traces.append(sum(powers[i][i] for i in range(N)))
        q, rem = divmod(-sum(c[k-j]*traces[j] for j in range(1, k+1)), k)
        require(rem == 0, "nonexact Newton division")
        c.append(q)
    return (-1)**N*c[-1]


def encode(w):
    return ''.join('-0+'[x+1] for x in w)


def expand(w):
    for base in (w, w[::-1]):
        for a, b in it.product(SIGNS, repeat=2):
            yield tuple(a*x if i%2 == 0 else b*x for i, x in enumerate(base))


def expected():
    # Map each matrix to its signed determinant, parameters, and deleted index.
    res = {}
    for e, d, a, b in it.product(SIGNS, SIGNS, SIGNS, range(21)):
        w = tuple(e*d**j*(1-2*int((a*j+b)%21 in S)) for j in range(41))
        require(w not in res, "duplicate top word")
        res[w] = (e*L, e, d, a, b, -1)
        for t in (0, 40):
            if (a*t+b)%7 in (3, 5, 6):
                v = w[:t]+(0,)+w[t+1:]
                require(v not in res, "duplicate second word")
                res[v] = (e*T, e, d, a, b, t)
    require(Counter(x[0] for x in res.values()) == {L:84, -L:84, T:72, -T:72},
            "signed family counts")
    return res


def constants():
    require(L == 41248865910784 and 98*T == 95*L, "target")
    require(414**21 < T*T*21**21 < 415**21, "zero bound")
    require(415**21 < L*L*21**21 < 416**21, "upper-level zero bound")
    for h in range(1, N):
        require(len(S & {(x+h)%N for x in S}) == (3 if h%7==0 else 2),
                "difference multiplicity")
    source = (HERE/'sweep.cpp').read_text(encoding='utf8')
    raw = re.search(r'limit\[28\]=\{([^}]+)\}', source).group(1)
    tab = [int(k) for k in raw.split(',')]
    exact = lambda q, s: (1<<q)*T**2*21**s // (21**21*20**s)
    require(tab == [exact(32, s) for s in range(28)], "sweep thresholds")
    source = (HERE/'gram.cpp').read_text(encoding='utf8')
    limit = int(re.search(r'threshold\[0\]=(\d+)LL', source).group(1))
    require(limit == exact(34, 0), "Gram base threshold")
    for s in range(27):
        require(0 < limit <= exact(34, s), "Gram lower thresholds")
        limit = limit*21//20
    # Bound the largest normalized integer, accounting for rounding, in gram.cpp.
    f, k = 1<<20, 1<<34
    v = k
    for j in range(21):
        num = v*(21*f+20*j) + 21*f-1
        require(num < 2**63, "Gram numerator")
        v = num//(21*f)
    require(v < 2*k and (21*f+400)**2 < 2**63, "Gram range")
    require(((1<<32)+1)*21*256**2 < 2**64, "sweep range")
    # Count central zeros by choosing their positions, without C++ masks.
    ways = Counter()
    for nz in (0, 1, 2):
        for subset in it.combinations(range(10,31), nz):
            if sum(min(t+1,41-t) for t in subset) <= 26:
                ways[nz] += 1
    return sum(v*2**(21-z) for z, v in ways.items()), ways


def readlog(name, program, threads):
    data = (HERE/(name+'.log')).read_text(encoding='ascii').splitlines()
    if program:
        print("Replaying", name, "using", threads, "threads", flush=True)
        run = subprocess.run([str(Path(program).resolve()), str(threads)],
                             capture_output=True, check=True)
        require(run.stdout.decode('ascii').splitlines() == data, "fresh "+name+" output")
    require(data[0].startswith(name+" order=21 "), name+" header")
    stats = [tuple(map(int, line.split())) for line in data[1:22]]
    for i, (depth, count, reject, *skip) in enumerate(stats):
        require(i+1 == depth and 0 <= reject <= count, name+" depth")
        if i:
            missed = 3*(stats[i-1][1]-stats[i-1][2]) - count
            require(missed>=0 and (not skip or skip == [missed]), name+" branches")
    ntr, nl = map(int, re.fullmatch(r'nodes=(\d+) retained=(\d+)', data[22]).groups())
    require(ntr == sum(row[1] for row in stats), name+" node total")
    words = [tuple('-0+'.index(x)-1 for x in s) for s in data[23:]]
    require(nl == len(words) == len(set(words)) == stats[-1][1]-stats[-1][2],
            name+" leaf total")
    require(all(len(w) == 41 for w in words), name+" length")
    print(f'{name}: {ntr:,} visited, {len(words)} terminal candidates')
    return stats, words


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sweep', help='run the sweep executable and compare every line')
    ap.add_argument('--gram', help='run the gram executable and compare every line')
    ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--write-tsv', action='store_true', help='regenerate the two tables')
    args = ap.parse_args()
    require(1 <= args.threads <= 128, "thread count")
    roots, ways = constants()
    a, wa = readlog('sweep', args.sweep, args.threads)
    b, wb = readlog('gram', args.gram, args.threads)
    require(roots == b[0][1], "central count")
    print("Central masks by number of zeros:", dict(ways), "words:", roots)
    coverage = 0
    table = ["depth\tsweep_seen\tsweep_cut\tsweep_skipped\tgram_seen\tgram_cut\tgram_skipped\tgram_words_pruned"]
    for i in range(21):
        parent = (b[i-1][1]-b[i-1][2])*3 if i else 3**21
        skipped = parent-b[i][1]
        dropped = (skipped+b[i][2])*3**(20-i)
        coverage += dropped
        table.append('\t'.join(map(str, [i+1,*a[i][1:],*b[i][1:],skipped,dropped])))
    require(coverage + len(wb) == 3**41, "coverage")
    print(f'Gram accounting: {coverage:,} excluded + {len(wb)} leaves = {3**41:,}')
    ea = {v for w in wa if abs(bareiss(w))>=T for v in expand(w)}
    eb = {w for w in wb if abs(bareiss(w))>=T}
    exp = expected()
    require(ea == eb == set(exp), "terminals vs predicted family")
    rows = ["word\tdeterminant\tepsilon\tdelta\ta\tb\tzero_index"]
    for w in sorted(exp):
        row = exp[w]
        require(bareiss(w) == row[0] == newton(w), "signed exact determinant")
        rows.append(encode(w)+'\t'+'\t'.join(map(str,row)))
    print('Signed extrema and runners-up:', sorted(Counter(x[0] for x in exp.values()).items()))
    for name, lines in [('coverage.tsv',table),('extrema.tsv',rows)]:
        path = HERE/name
        if args.write_tsv:
            path.write_bytes(('\n'.join(lines)+'\n').encode('ascii'))
        require(path.read_text(encoding='ascii').splitlines() == lines, name)
    print('PASS: logs, integer bounds, coverage accounting, determinants, family and counts.')
    print('Full search rerun in this invocation:',
          ', '.join(s for s, p in [('sweep', args.sweep), ('gram', args.gram)] if p)
          or 'none (saved logs only)')

if __name__ == '__main__':
    main()
