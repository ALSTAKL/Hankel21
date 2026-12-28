// sweep.cpp -- integer row reduction bound, using central reversals and signs.
// C++17. Optional USE_AVX2 uses 32 lanes (21 integers and 11 zeros).
// A full run uses: sweep 12  (12 is the requested thread count).
#include <string>
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <thread>
#include <vector>
#ifdef USE_AVX2
#include <immintrin.h>
#endif
using namespace std;
using U=uint64_t;
constexpr int N=21,Q=256;
constexpr U ONE=U(1)<<32, DEN=21*Q*Q;
// Entry s is floor(2^32 * 39986145525760^2 * 21^s / (21^21 * 20^s)).
// All 28 values are recomputed by verify.py.
constexpr U limit[28]={
    1175367712,1234136097,1295842902,1360635047,1428666800,1500100140,1575105147,
    1653860404,1736553424,1823381096,1914550150,2010277658,2110791541,2216331118,
    2327147674,2443505057,2565680310,2693964326,2828662542,2970095669,3118600453,
    3274530476,3438256999,3610169849,3790678342,3980212259,4179222872,4388184016};

#ifdef USE_AVX2
struct Vec {
    __m256i lo,hi;
    static Vec read(const short *p) {
        Vec r{_mm256_loadu_si256((const __m256i*)p),_mm256_loadu_si256((const __m256i*)(p+16))};
        r.hi=_mm256_blend_epi16(r.hi,_mm256_setzero_si256(),0xe0);
        r.hi=_mm256_blend_epi32(r.hi,_mm256_setzero_si256(),0xf0);
        return r;
    }
    Vec times(int n) const {
        auto v=_mm256_set1_epi16((short)n);
        return {_mm256_mullo_epi16(lo,v),_mm256_mullo_epi16(hi,v)};
    }
    Vec minus(Vec x) const {
        return {_mm256_sub_epi16(lo,x.lo),_mm256_sub_epi16(hi,x.hi)};
    }
    int dot(Vec x) const {
        __m256i t=_mm256_add_epi32(_mm256_madd_epi16(lo,x.lo),_mm256_madd_epi16(hi,x.hi));
        __m128i b=_mm_add_epi32(_mm256_castsi256_si128(t),_mm256_extracti128_si256(t,1));
        b=_mm_add_epi32(b,_mm_srli_si128(b,8));
        b=_mm_add_epi32(b,_mm_srli_si128(b,4));
        return _mm_cvtsi128_si32(b);
    }
};
#else
struct Vec {
    int a[N];
    static Vec read(const short *p) {
        Vec v;
        for(int j=0;j<N;j++)v.a[j]=p[j];
        return v;
    }
    Vec times(int t) const {
        Vec v;
        for(int j=0;j<N;j++)v.a[j]=a[j]*t;
        return v;
    }
    Vec minus(const Vec& x) const {
        Vec v;
        for(int j=0;j<N;j++)v.a[j]=a[j]-x.a[j];
        return v;
    }
    int dot(const Vec& x) const {
        int s=0;
        for(int j=0;j<N;j++)s+=a[j]*x.a[j];
        return s;
    }
};
#endif
// Make the first nonzero of each parity positive, then retain the smaller
// of a central word and its sign-normalized reverse (including ties).
struct Seed {unsigned plus,zero;};
vector<Seed> pool;
void build(int i,unsigned p,unsigned z,int price,int parity) {
    if(i==N) {
        int signs=0,set=0;
        for(int j=0;j<N;j++){
            int v=(z>>(20-j)&1)?0:(p>>(20-j)&1)?1:-1;
            int b=1<<(j%2);
            if(v && !(set&b)){if(v<0)signs|=b;set|=b;}
            if(signs&b)v=-v;
            int ref=(z>>j&1)?0:(p>>j&1)?1:-1;
            if(v!=ref){if(v<ref)return;break;}
        }
        pool.push_back({p,z});return;
    }
    int b=1<<(i%2),cost=21-abs(i-10);
    build(i+1,p|(1u<<i),z,price,parity|b);
    if(parity&b)build(i+1,p,z,price,parity);
    if(price+cost<=26)build(i+1,p,z|(1u<<i),price+cost,parity);
}
struct Count {
    U tried[22]{},cut[22]{},cover[22]{};
    U leaves=0;
    void add(const Count &v){
        for(int i=0;i<=21;i++){tried[i]+=v.tried[i];cut[i]+=v.cut[i];cover[i]+=v.cover[i];}
        leaves+=v.leaves;
    }
};
mutex outmut;
struct Job {
    short a[64]{};
    Vec row[21];
    Count stats;
    vector<string> words;
    inline void step(int k,int start,int nz,int z,int rem,U bound,int l,int h) {
        stats.tried[k+1]++;
        Vec r=Vec::read(a+start);
        row[k]=r;
        // Subtraction of earlier rows keeps the leading volume fixed
        // up to the factor Q. Rounded coefficients need not be optimal.
        Vec u=r.times(Q);
        for(int i=0;i<k;i++){
            int v=u.dot(row[i]);
            int c=(v+21000+10)/21-1000; // nearest integer to v/21
            u=u.minus(row[i].times(c));
        }
        int sq=min((21-nz)*Q*Q,u.dot(u));
        U b=(bound*sq+DEN-1)/DEN;
        rem-=nz; // zeros fixed in the still incomplete rows
        if(rem<0 || rem>26)abort();
        if(b<limit[rem]){stats.cut[k+1]++;return;}
        if(k==20){
            stats.leaves++;
            string w;for(int j=0;j<41;j++)w+="-0+"[a[j]+1];words.push_back(w);return;
        }
        // Grow the interval to the left, right, left, ... .
        bool left=(k%2==0);
        int pos=left? l-1:h+1, next=left?pos:pos-20;
        int l1=left?pos:l, h1=left?h:pos;
        int nz1=zcount[next];
        a[pos]=1;
        step(k+1,next,nz1,z,rem,b,l1,h1);
        a[pos]=-1;
        step(k+1,next,nz1,z,rem,b,l1,h1);
        int cost=min(pos+1,41-pos);
        // Only the new zero can be excluded before the next row.
        if(z+cost<=26 && b>=limit[rem+cost]){
            a[pos]=0;
            for(int d=max(0,pos-20);d<=min(20,pos);d++)zcount[d]++;
            step(k+1,next,nz1+1,z+cost,rem+cost,b,l1,h1);
            for(int d=max(0,pos-20);d<=min(20,pos);d++)zcount[d]--;
        }else stats.cover[k+2]++;
    }
    int zcount[21]{};
    void run(Seed s){
        memset(zcount,0,sizeof(zcount));int z=0;
        for(int i=0;i<21;i++){
            a[10+i]=(s.zero>>i&1)?0:(s.plus>>i&1)?1:-1;
            if(a[10+i]==0){
                z+=21-abs(i-10);
                for(int j=max(0,i-10);j<=min(20,i+10);j++)zcount[j]++;
            }
        }
        step(0,10,zcount[10],z,z,ONE,10,30);
    }
};
int main(int argc,char**argv){
    int threads=argc>1?atoi(argv[1]):4;
    if(threads<1||threads>128)return 2;
    build(0,0,0,0,0);
    printf("sweep order=21 center=%zu\n",pool.size());fflush(stdout);
    Count total;
    vector<string> finalw;
    vector<thread> runners;
    atomic<int> index{0};
    for(int t=0;t<threads;t++)runners.emplace_back([&](){
        Job job;
        while(true){
            int ii=index.fetch_add(16);
            if(ii>=(int)pool.size())break;
            for(int i=ii;i<ii+16 && i<(int)pool.size();++i)job.run(pool[i]);
        }
        lock_guard<mutex> guard(outmut);
        total.add(job.stats);finalw.insert(finalw.end(),job.words.begin(),job.words.end());
    });
    for(auto &t:runners)t.join();
    sort(finalw.begin(),finalw.end());
    U nodes=0;
    for(int i=1;i<=21;i++){
        printf("%d %llu %llu %llu\n",i,(unsigned long long)total.tried[i],(unsigned long long)total.cut[i],(unsigned long long)total.cover[i]);
        nodes+=total.tried[i];
    }
    printf("nodes=%llu retained=%zu\n",(unsigned long long)nodes,finalw.size());
    for(auto&s:finalw)puts(s.c_str());
}
