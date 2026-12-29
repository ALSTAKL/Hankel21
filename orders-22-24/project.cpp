// Alternate search: integer row operations and Hadamard bounds.
// C++17. AVX512BW and AVX512F if available, scalar otherwise.
// Normalize signs separately on the two parities starting at the RIGHT
// end of the seed. Reversed words are never discarded.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
#ifdef __AVX512BW__
#include <immintrin.h>
#endif
using namespace std;
using U=uint64_t;
constexpr int Q=256,MAX=24;
constexpr U K=U(1)<<32;
struct Row{
#ifdef __AVX512BW__
    __m512i v;
    static Row read(const short* p,int n){return {_mm512_maskz_loadu_epi16((1u<<n)-1,p)};}
    Row times(int t) const{return {_mm512_mullo_epi16(v,_mm512_set1_epi16(t))};}
    void sub(const Row& a){v=_mm512_sub_epi16(v,a.v);}
    int dot(const Row& a) const{return _mm512_reduce_add_epi32(_mm512_madd_epi16(v,a.v));}
#else
    int v[MAX];
    static Row read(const short* p,int n){Row r{};for(int i=0;i<n;i++)r.v[i]=p[i];return r;}
    Row times(int t) const{Row a;for(int i=0;i<MAX;i++)a.v[i]=v[i]*t;return a;}
    void sub(const Row& a){for(int i=0;i<MAX;i++)v[i]-=a.v[i];}
    int dot(const Row& a) const{int s=0;for(int i=0;i<MAX;i++)s+=v[i]*a.v[i];return s;}
#endif
};
struct Totals{
    U seen[MAX]{},cut[MAX]{},miss[MAX]{};
    vector<string> leaves;
    void add(const Totals& x){
        for(int i=0;i<MAX;i++){seen[i]+=x.seen[i];cut[i]+=x.cut[i];miss[i]+=x.miss[i];}
        leaves.insert(leaves.end(),x.leaves.begin(),x.leaves.end());
    }
};
int cap;
U need[MAX*MAX+1];
template<int N> struct Worker{
    static constexpr int L=N/2, R=L+N-1,M=N*Q*Q;
    short a[2*MAX+32]{};
    Row rows[N];
    int nz[N]{};
    Totals stats;
    void update(int j,int value){
        for(int i=max(0,j-N+1);i<=min(j,N-1);i++)nz[i]+=value;
    }
    void recur(int k,int lo,int hi,int start,int total,int rem,U b){
        stats.seen[k]++;
        Row v=rows[k]=Row::read(a+start,N);
        Row u=v.times(Q);
        for(int i=0;i<k;i++){
            int t=(u.dot(rows[i])+512*N+N/2)/N-512;
            u.sub(rows[i].times(t));
        }
        int sq=min(u.dot(u),(N-nz[start])*Q*Q);
        rem-=nz[start];
        if(rem<0||rem>cap||sq<0)abort();
        U nb=(b*sq+M-1)/M;
        if(nb<need[rem]){stats.cut[k]++;return;}
        if(k==N-1){
            string x;for(int j=0;j<2*N-1;j++)x+="-0+"[a[j]+1];
            stats.leaves.push_back(x);return;
        }
        bool left=(k%2==0);
        int j=left?--lo:++hi;
        int s=left?j:j-N+1;
        for(int i:{-1,1}){a[j]=i;recur(k+1,lo,hi,s,total,rem,nb);}
        int c=N-abs(j-N+1);
        if(total+c>cap||nb<need[rem+c])stats.miss[k+1]++;
        else{
            a[j]=0; update(j,1);
            recur(k+1,lo,hi,s,total+c,rem+c,nb);
            update(j,-1);
        }
    }
    // Partition the seeds by ternary codes of their first (up to) 9 positions.
    void seed(int j,int z,int seen,int code){
        if(j<L){recur(0,L,R,L,z,z,K);return;}
        int pick=(R-j<9)?code%3:-1;
        int bit=1<<(j%2);
        if(pick<0||pick==1){a[j]=1;seed(j-1,z,seen|bit,code/3);}
        if((pick<0||pick==2)&&(seen&bit)){a[j]=-1;seed(j-1,z,seen,code/3);}
        int c=N-abs(j-N+1);
        if((pick<0||pick==0)&&z+c<=cap){
            a[j]=0;update(j,1);
            seed(j-1,z+c,seen,code/3);
            update(j,-1);
        }
    }
};
template<int N> void run(int n,int nt){
    if(n!=N){
        if constexpr (N>2)run<N-1>(n,nt);
        else abort();
        return;
    }
    int lim=1;for(int i=0;i<min(9,N);i++)lim*=3;
    atomic<int> index{0};
    mutex mx;
    Totals sum;
    vector<thread> pool;
    for(int j=0;j<nt;j++)pool.emplace_back([&](){
        Worker<N> w;
        for(;;){
            int i=index.fetch_add(1);
            if(i>=lim)break;
            w.seed(Worker<N>::R,0,0,i);
        }
        lock_guard<mutex> l(mx);sum.add(w.stats);
    });
    for(auto& j:pool)j.join();
    cout<<n<<" "<<cap<<" "<<sum.seen[0]<<"\n";
    for(int j=0;j<n;j++)cout<<j+1<<" "<<sum.seen[j]<<" "<<sum.cut[j]<<" "<<sum.miss[j]<<"\n";
    sort(sum.leaves.begin(),sum.leaves.end());
    for(auto& x:sum.leaves)cout<<x<<"\n";
}
int main(int argc,char** argv){
    int n,nt=argc>1?atoi(argv[1]):4;
    if(!(cin>>n>>cap)||n<2||n>MAX||nt<1||nt>128||cap<0||cap>n*n)return 2;
    for(int i=0;i<=cap;i++)if(!(cin>>need[i])||need[i]<1)return 2;
    run<MAX>(n,nt);
}
