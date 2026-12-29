// Ternary Hankel search. C++17. Integer Gram elimination, ceiling products.
// Driver supplies n, a fixed-zero budget, and thresholds indexed by pending zeros.
// See README.md for the invariants. No dependency on saved results.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
using namespace std;
using I=int64_t;
using U=uint64_t;
constexpr int MAX=24;
constexpr I Q=I(1)<<20, K=I(1)<<34;
int n,mid,cap,ord[MAX];
unsigned full;
I cutoff[MAX*MAX+1], base;
struct Seed{unsigned s,p;int zeros;};
vector<Seed> seeds;
int cost(int i){return min(i+1,2*n-1-i);}
// Reduce global sign and alternating sign on the middle row only.
// For odd n also quotient by the reversal of this row.
bool first(unsigned s,unsigned p){
    int used=0, flips=0;
    for(int i=0;i<n;++i){
        int j=n-1-i, bit=1<<(i&1);
        int v=(s>>j&1)?((p>>j&1)?1:-1):0;
        if(v && !(used&bit)){ used|=bit; if(v<0)flips|=bit; }
        if(flips&bit)v=-v;
        int u=(s>>i&1)?((p>>i&1)?1:-1):0;
        if(v!=u)return u<v;
    }
    return true;
}
void make_seed(int i,unsigned s,unsigned p,int z,int used){
    if(i==n){
        if(n%2==0 || first(s,p))seeds.push_back({s,p,z});
        return;
    }
    unsigned v=1u<<i;
    int bit=1<<(i&1);
    make_seed(i+1,s|v,p|v,z,used|bit);
    if(used&bit)make_seed(i+1,s|v,p,z,used);
    int nz=z+cost(i+mid);
    if(nz<=cap)make_seed(i+1,s,p,nz,used);
}
struct Stat{
    U seen[MAX]{},cut[MAX]{},skip[MAX]{};
    vector<string> leaves;
    void join(const Stat& x){
        for(int i=0;i<n;i++){seen[i]+=x.seen[i];cut[i]+=x.cut[i];skip[i]+=x.skip[i];}
        leaves.insert(leaves.end(),x.leaves.begin(),x.leaves.end());
    }
};
struct Worker{
    Stat st;
    unsigned sign[MAX],supp[MAX];
    I A[MAX][MAX]{};
    static int cnt(unsigned a){return __builtin_popcount(a);}
    void visit(int k,U s,U p,int z,int pending,I b){
        st.seen[k]++;
        unsigned r=supp[k]=(s>>ord[k])&full,t=sign[k]=(p>>ord[k])&full;
        int weight=cnt(r);
        pending-=n-weight;
        if(pending<0 || pending>cap)abort();
        I* a=A[k];
        for(int i=0;i<k;i++){
            unsigned m=r&supp[i];
            a[i]=Q*(cnt(m)-2*cnt(m&(t^sign[i])));
        }
        a[k]=Q*weight;
        for(int j=0;j<k;j++){
            I x=a[j],d=A[j][j];
            if(x){
                for(int i=j+1;i<=k;i++)a[i]-=(x*A[i][j])/d;
            }
            a[k]+=n;   // positive diagonal slack per elimination
        }
        if(a[k]<0 || a[k]>base+MAX*MAX)abort();
        I up=(b*a[k]+base-1)/base;
        if(up>2*K)abort();
        if(up<cutoff[pending]){st.cut[k]++;return;}
        if(k==n-1){
            string w;
            for(int j=0;j<2*n-1;j++) w+=((s>>j)&1)?(((p>>j)&1)?'+':'-'):'0';
            st.leaves.push_back(w);
            return;
        }
        int j=ord[k+1],x=(j>mid)?j+n-1:j;
        U mask=U(1)<<x;
        visit(k+1,s|mask,p|mask,z,pending,up);
        visit(k+1,s|mask,p,z,pending,up);
        int c=cost(x);
        if(z+c<=cap && up>=cutoff[pending+c])visit(k+1,s,p,z+c,pending+c,up);
        else st.skip[k+1]++;
    }
};
int main(int argc,char** argv){
    int threads=argc>1?atoi(argv[1]):4;
    if(!(cin>>n>>cap)||n<2||n>MAX||cap<0||cap>n*n||threads<1||threads>128)return 2;
    for(int j=0;j<=cap;j++)if(!(cin>>cutoff[j])||cutoff[j]<1)return 2;
    mid=(n-1)/2; full=(1u<<n)-1; base=Q*n;
    for(int k=0;k<n;k++)ord[k]=mid+(k%2?(k+1)/2:-k/2);
    make_seed(0,0,0,0,0);
    atomic<size_t> next{0}; mutex m; Stat all;
    vector<thread> tt;
    for(int i=0;i<threads;i++)tt.emplace_back([&](){
        Worker b;
        for(;;){
            size_t j=next.fetch_add(32);
            if(j>=seeds.size())break;
            for(size_t h=j;h<j+32 && h<seeds.size();h++){
                Seed a=seeds[h];b.visit(0,U(a.s)<<mid,U(a.p)<<mid,a.zeros,a.zeros,K);
            }
        }
        lock_guard<mutex> l(m);all.join(b.st);
    });
    for(auto& t:tt)t.join();
    cout<<n<<" "<<cap<<" "<<seeds.size()<<"\n";
    for(int i=0;i<n;i++)cout<<i+1<<" "<<all.seen[i]<<" "<<all.cut[i]<<" "<<all.skip[i]<<"\n";
    sort(all.leaves.begin(),all.leaves.end());
    for(auto& s:all.leaves)cout<<s<<"\n";
}
