// Build structured sign candidates without any table of known words or determinants.
// One bit of a word stands for a minus. Compile with C++17 (GCC or Clang).
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using I=int64_t;
int n;
U m,high;
U trials,passed;
inline int pop(U x){return __builtin_popcountll(x);}
bool base_ok(U w){
    int first=0,count=0;
    int typical=n%4==1?1:n%4==3?-1:0;
    for(int d=1;d<=n/2;d++){
        int c=n-2*pop(m&(w^(w>>d)));
        if(n%4==2){
            if(abs(c)!=(d%2?0:2))return false;
        }else if(c!=typical){
            if(abs(c-typical)!=4 || (++count>3) || (first && first!=c-typical))return false;
            first=c-typical;
        }
    }
    return true;
}
bool peak(U x){
    for(int h=1;h<n;h++){
        U y=x^(x>>h);
        for(int i=0;i<n-h;i++){
            if(abs(n-2*pop(y&m))>4)return false;
            y>>=1;
        }
    }
    return true;
}
using V=__int128;
string decimal(V x){if(x<10)return string(1,char(x+48));return decimal(x/10)+char(x%10+48);}
V best=0;
set<U> answers;
V score(U x){
    I a[27][27];
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)a[i][j]=(x>>(i+j)&1)?-1:1;
    I d=1;
    for(int k=0;k<n-1;k++){
        int b=k;
        while(b<n && !a[b][k])b++;
        if(b==n)return 0;
        if(b!=k)for(int j=k;j<n;j++)swap(a[b][j],a[k][j]);
        I p=a[k][k];
        for(int i=k+1;i<n;i++)for(int j=k+1;j<n;j++){
            __int128 v=__int128(p)*a[i][j]-__int128(a[i][k])*a[k][j];
            if(k==n-2){V r=v/d;return r<0?-r:r;}
            a[i][j]=v/d;
        }
        d=p;
    }
    return abs(a[n-1][n-1]);
}
void gen(U x,int start,int budget){
    for(U f:{U(0),U(1),high,high+1}){
        trials++;
        U y=x^f;
        if((budget!=3 || f!=0) && !peak(y))continue;
        passed++;

        V d=score(y);
        if(d>best){best=d;answers.clear();}
        if(d==best)answers.insert(y);

    }
    if(budget>0)for(int j=start;j<=n-3;j++){
        gen(x^(U(1)<<j),j+1,budget-1);
        gen(x^(U(1)<<(n+j)),j+1,budget-1);
    }
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
    n=atoi(argv[1]);
    if(n<2||n>27)return 2;
    m=(U(1)<<n)-1;high=U(1)<<(2*n-2);
    int bases=0;
    // Only normalize the global sign in odd order. Alternating signs switch
    // the boundary convention there. In even order also normalize bit 1.
    for(U a=0;a<=m;a+=(n%2?2:4)){
        U w=a|((n%4==2?(m^a):a)<<n);
        if(!base_ok(w))continue;
        bases++;
        gen(w,1,3);
    }
    cout<<n<<" "<<bases<<" "<<trials<<" "<<passed<<" "<<decimal(best)<<" "<<answers.size()<<"\n";
    for(auto x:answers){
        for(int j=0;j<2*n-1;j++)cout<<((x>>j&1)?'-':'+');
        cout<<"\n";
    }
}
