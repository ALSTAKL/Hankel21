// gram.cpp -- second, symmetry-free certificate for ternary Hankel order 21.
// C++17. Build without -ffast-math (all search arithmetic is integral).
// A full run uses: gram 12    (replace 12 by the desired thread count).
// Optional: gram 12 0 64 visits only sign indices 0 mod 64; never use a sample as a proof.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
#ifdef _MSC_VER
#include <intrin.h>
#endif
using I = std::int64_t;
using U = std::uint64_t;
using Mask = std::uint32_t;
constexpr int n=21;
constexpr Mask full=(1u<<n)-1;
constexpr I F=I(1)<<20, K=I(1)<<34, divisor=n*F;
constexpr int order[n]={10,11,9,12,8,13,7,14,6,15,5,16,4,17,3,18,2,19,1,20,0};
I threshold[27];
struct Pattern { Mask zero; int weight; };
std::vector<Pattern> patterns;

int bits(Mask x) {
#ifdef _MSC_VER
    return int(__popcnt(x));
#else
    return __builtin_popcount(x);
#endif
}
void prepare(){
    // floor(2^34 * (39986145525760)^2 / 21^21). Rechecked in verify.py.
    threshold[0]=4701470848LL;
    for(int j=1;j<=26;++j)threshold[j]=threshold[j-1]*21/20;
    // All central support patterns. A central zero occurs at least 11 times.
    for(Mask m=0;m<=full;++m){
        if(bits(m)>2)continue;
        int w=0;
        for(int j=0;j<n;++j)if((m>>j)&1)w+=21-std::abs(j-10);
        if(w<=26)patterns.push_back({m,w});
    }
}
struct Results {
    U count[n]{},rejected[n]{};
    std::vector<std::string> leaves;
    void merge(const Results& b){
        for(int i=0;i<n;++i){ count[i]+=b.count[i]; rejected[i]+=b.rejected[i]; }
        leaves.insert(leaves.end(),b.leaves.begin(),b.leaves.end());
    }
};
struct Search {
    Results result;
    Mask support[n], pos[n];
    // A[i][j], j<i, is a cross entry just before pivot j.
    // A[i][i] is the pivot in the inflated, integer Schur calculation.
    I A[n][n]{};

    void visit(int k,U supp,U plus,int total,int still,I fraction){
        ++result.count[k];
        Mask s=support[k]=Mask(supp>>order[k])&full;
        Mask p=pos[k]=Mask(plus>>order[k])&full;
        int nr=bits(s);
        still-=n-nr;
        if(still<0 || still>26)std::abort();
        I* row=A[k];
        for(int i=0;i<k;++i){
            Mask both=s&support[i];
            row[i]=F*(bits(both)-2*bits(both&(p^pos[i])));
        }
        row[k]=F*nr;
        for(int j=0;j<k;++j){
            const I cross=row[j],d=A[j][j];
            if(cross==0){
                row[k]+=20;
                continue;
            }
            for(int i=j+1;i<=k;++i)row[i]-=(cross*A[i][j])/d;
            row[k]+=20; // dominate all rounding errors in this Schur step
        }
        if(row[k]<0 || row[k]>divisor+400)std::abort();
        I b=(fraction*row[k]+divisor-1)/divisor;
        if(b>2*K)std::abort();
        if(b<threshold[still]){++result.rejected[k];return;}
        if(k==20){
            std::string w;
            for(int j=0;j<41;++j)w+=((supp>>j)&1)?(((plus>>j)&1)?'+':'-'):'0';
            result.leaves.push_back(w);
            return;
        }
        int t=order[k+1];
        int ix=t>10 ? t+20 : t;
        U z=U(1)<<ix;
        int cost=std::min(ix+1,41-ix);
        visit(k+1,supp|z,plus|z,total,still,b);
        visit(k+1,supp|z,plus,total,still,b);
        if(total+cost<=26)visit(k+1,supp,plus,total+cost,still+cost,b);
    }
    void run(Mask x){
        for(Pattern m:patterns)if(!(x&m.zero)){
            visit(0,U(full^m.zero)<<10,U(x)<<10,m.weight,m.weight,K);
        }
    }
};
int main(int argc,char**argv){
    int nt=argc>1?std::atoi(argv[1]):4;
    int offset=argc>2?std::atoi(argv[2]):0;
    int step=argc>3?std::atoi(argv[3]):1;
    if(nt<1 || nt>128 || step<1 || step>65536 || offset<0 || offset>=step)return 2;
    prepare();
    std::printf("gram order=21 patterns=%zu offset=%d step=%d\n",patterns.size(),offset,step);
    std::fflush(stdout);
    std::atomic<int> next{offset};
    std::mutex merge;
    Results all;
    std::vector<std::thread> pool;
    for(int i=0;i<nt;++i)pool.emplace_back([&](){
        Search job;
        for(;;){
            int x=next.fetch_add(8*step);
            if(x>int(full))break;
            for(int a=x;a<x+8*step&&a<=int(full);a+=step)job.run(Mask(a));
        }
        std::lock_guard<std::mutex> lock(merge);
        all.merge(job.result);
    });
    for(auto& w:pool)w.join();
    U total=0;
    for(int k=0;k<n;++k){
        total+=all.count[k];
        std::printf("%d %llu %llu\n",k+1,(unsigned long long)all.count[k],
                    (unsigned long long)all.rejected[k]);
    }
    std::sort(all.leaves.begin(),all.leaves.end());
    std::printf("nodes=%llu retained=%zu\n",(unsigned long long)total,all.leaves.size());
    for(const auto& w:all.leaves)std::puts(w.c_str());
}
