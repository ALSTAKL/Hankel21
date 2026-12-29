// All odd-order sign Hankel matrices with off-diagonal Gram entries in {1,-1,3,-3}.
// Bit i = 1 represents w_i = -1. Global and alternating signs fix w_0=w_1=+1.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
using U = uint64_t;
using I = int64_t;
using V = __int128;
int n;
U mask, leaves, regular, exceptions, two, two_bad;
I best;
map<int,U> hist;
vector<U> winners;
string decimal(V x) {
    if (x<10) return string(1,char('0'+x));
    return decimal(x/10)+char('0'+int(x%10));
}
// Normalize signs to make first row and column positive, subtract the first
// row from the others, divide by -2, and apply fraction-free elimination.
I reduced_det(U w) {
    I a[32][32];
    for (int i=1;i<n;++i) for (int j=1;j<n;++j)
        a[i][j]=((w>>(i+j))^(w>>i)^(w>>j)^w)&1;
    I prev=1;
    for(int k=1;k<n-1;++k) {
        int r=k;
        while(r<n && !a[r][k]) ++r;
        if(r==n) return 0;
        if(k!=r) for(int j=k;j<n;++j) swap(a[k][j],a[r][j]);
        I pivot=a[k][k];
        for(int i=k+1;i<n;++i) for(int j=k+1;j<n;++j) {
            V t=V(pivot)*a[i][j]-V(a[i][k])*a[k][j];
            assert(t%prev==0);
            V u=t/prev;
            assert(u>-(V(1)<<50) && u<(V(1)<<50));
            a[i][j]=I(u);
        }
        prev=pivot;
    }
    I t=a[n-1][n-1];
    return t>=0?t:-t;
}
void finish(U w) {
    ++leaves;
    int d[32]={};
    for (int i=0;i<n;++i) for (int j=0;j<i;++j) {
        int r=abs(n-2*__builtin_popcountll(((w>>i)^(w>>j))&mask));
        assert(r==1 || r==3);
        if (r==3) { ++d[j]; ++d[i]; }
    }
    U cross=(w^(w>>n))&(mask>>1);
    bool periodic=(cross==0 || cross==(mask>>1));
    bool equal=all_of(d,d+n,[&](int v){return v==d[0];});
    assert(!periodic || equal);
    if (equal) {
        ++regular; ++hist[d[0]]; exceptions+=!periodic;
        if(d[0]==2) {++two; two_bad+=!periodic;}
    }
    I u=reduced_det(w);
    if(u>best) {best=u;winners.clear();}
    if(u==best) winners.push_back(w);
}
void extend(U w,int i) {
    U a=w>>i;
    for(int j=i-1;j>=0;--j) {
        int r=n-2*__builtin_popcountll((a^(w>>j))&mask);
        if(r>3 || r< -3) return;
    }
    if(i==n-1) {finish(w);return;}
    extend(w,i+1);
    extend(w|(U(1)<<(n+i)),i+1);
}
int main(int argc,char**argv) {
    if(argc!=2) return 1;
    n=stoi(argv[1]);assert(n>=5 && n<=31 && (n&1));
    mask=(U(1)<<n)-1;
    for(U w=0;w<=mask;w+=4) extend(w,0);
    sort(winners.begin(),winners.end());
    cout<<n<<'\t'<<leaves<<'\t'<<regular<<'\t'<<exceptions<<'\t'<<two<<'\t'<<two_bad
        <<'\t'<<decimal(V(best)<<(n-1))<<'\t'<<winners.size()*4<<'\t';
    for(auto const& [d,c]:hist) cout<<d<<'='<<c<<',';
    cout<<'\n';
    for(U w:winners) cout<<w<<'\n';
}
